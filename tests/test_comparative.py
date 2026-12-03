"""Independent synthetic coordinate, assembly, determinism and SVG contracts."""
from pathlib import Path
import csv,hashlib,json,shutil,subprocess,sys
import xml.etree.ElementTree as ET
import pytest
from resistarch.comparative import compare_manifest,write_comparison
from resistarch.spatial import write_relationships

EX=Path(__file__).resolve().parents[1]/'examples/comparative'

@pytest.fixture
def bundle(tmp_path):
    shutil.copytree(EX,tmp_path/'input',ignore=shutil.ignore_patterns('output'))
    return tmp_path/'input'

def read(p):return json.loads(p.read_text())
def edit(p,fn):
    d=read(p);fn(d);p.write_text(json.dumps(d))

def records(b):return compare_manifest(b/'cohort.json')[0]['features']
def find(data,sample,eid):return next(r for r in data if r['sample_id']==sample and r['evidence_id']==eid)

def test_frozen_independent_coordinate_oracle(bundle):
    data,r=compare_manifest(bundle/'cohort.json');assert r['valid'] and r['scientific_hold']=='HOLD'
    with (bundle/'coordinate_oracle.tsv').open() as h:
        for oracle in csv.DictReader(h,delimiter='\t'):
            row=find(data['features'],oracle['sample_id'],oracle['evidence_id'])
            for k,v in oracle.items():
                if not v:continue
                expected=int(v) if k in ('native_start','native_end','offset_start','offset_end','gap_bp','overlap_bp') else v
                assert row[k]==expected,(k,row,oracle)
    a=find(data['features'],'SYN_A','anchor');b=find(data['features'],'SYN_B','anchor')
    assert (a['offset_start'],a['offset_end'])==(b['offset_start'],b['offset_end'])==(0,199)
    assert a['native_strand']=='+' and b['native_strand']=='-'

def test_native_bytes_unchanged_and_full_determinism(bundle,tmp_path):
    original={str(p.relative_to(bundle)):p.read_bytes() for p in bundle.rglob('*') if p.is_file()}
    for name in ('one','two'):assert write_comparison(bundle/'cohort.json',tmp_path/name)['valid']
    for p in (tmp_path/'one').iterdir():assert p.read_bytes()==(tmp_path/'two'/p.name).read_bytes()
    assert original=={str(p.relative_to(bundle)):p.read_bytes() for p in bundle.rglob('*') if p.is_file()}
    with pytest.raises(FileExistsError):write_comparison(bundle/'cohort.json',tmp_path/'one')

def test_input_order_does_not_change_tables_or_svg(bundle,tmp_path):
    assert write_comparison(bundle/'cohort.json',tmp_path/'one')['valid']
    edit(bundle/'cohort.json',lambda d:d['panels'].reverse())
    edit(bundle/'cohort.json',lambda d:[p['evidence'].reverse() for p in d['panels']])
    assert write_comparison(bundle/'cohort.json',tmp_path/'two')['valid']
    for name in ('comparative.tsv','panels.tsv','exclusions.tsv','neighbourhoods.svg'):
        assert (tmp_path/'one'/name).read_bytes()==(tmp_path/'two'/name).read_bytes()
    assert read(tmp_path/'one/receipt.json')['manifest_sha256']!=read(tmp_path/'two/receipt.json')['manifest_sha256']

def test_boundaries_clipping_and_unplaced_are_not_absence(bundle):
    data,r=compare_manifest(bundle/'cohort.json');assert r['valid']
    p=next(p for p in data['panels'] if p['sample_id']=='SYN_D')
    assert p['available_start']==-100 and p['context_limited_left'] and p['uncertain_boundary_left']
    assert find(data['features'],'SYN_A','mobile_right')['clipped_right']
    assert find(data['features'],'SYN_A','mobile_right')['offset_end']==799
    assert find(data['features'],'SYN_A','mobile_right')['display_end']==750
    assert find(data['features'],'SYN_D','mobile_unplaced')['offset_start'] is None
    assert find(data['features'],'SYN_D','mobile_other_contig')['view_state']=='different_contig'
    assert find(data['features'],'SYN_D','mobile_unknown')['orientation']=='unknown'
    assert next(p for p in data['panels'] if p['sample_id']=='SYN_E')['located_mobile_records']==0
    assert len(data['excluded'])==2

@pytest.mark.parametrize('mutate',[
 lambda d:d['panels'].append(d['panels'][0]),
 lambda d:d['panels'][0]['anchor'].update(evidence_id='not_present'),
 lambda d:d['panels'][0]['anchor'].update(source_sha256='0'*64),
 lambda d:d['panels'][0].update(sample_id='WRONG'),
 lambda d:d.update(schema_version=True),
 lambda d:d['panels'][0].update(assembly_fasta='https://example.org/genome.fa'),
 lambda d:d['panels'][0].update(roles='missing.json'),
 lambda d:d['panels'][0].pop('anchor')])
def test_actionable_invalid_manifest_failure_receipt(bundle,tmp_path,mutate):
    edit(bundle/'cohort.json',mutate);r=write_comparison(bundle/'cohort.json',tmp_path/'invalid')
    assert not r['valid'] and r['errors'];assert [p.name for p in (tmp_path/'invalid').iterdir()]==['receipt.json']

@pytest.mark.parametrize('flank',[0,-1,True,100001,1.5])
def test_invalid_display_flank(bundle,flank):assert not compare_manifest(bundle/'cohort.json',flank)[1]['valid']

def rewrite_evidence(b,sample,name,fn):
    path=b/sample/(name+'.json');old=hashlib.sha256(path.read_bytes()).hexdigest();edit(path,fn);new=hashlib.sha256(path.read_bytes()).hexdigest()
    edit(b/sample/'roles.json',lambda d:[r.update(source_sha256=new) for r in d['roles'] if r['source_sha256']==old])
    edit(b/'cohort.json',lambda d:[p['anchor'].update(source_sha256=new) for p in d['panels'] if p['sample_id']==sample and p['anchor'].get('source_sha256')==old])

def test_version_mismatch_and_amrfinder_not_mge(bundle):
    rewrite_evidence(bundle,'SYN_A','mobile',lambda d:d['provenance'].update(source_version='2'))
    assert not compare_manifest(bundle/'cohort.json')[1]['valid']

def test_amrfinder_cannot_be_silent_mobile_evidence(bundle):
    rewrite_evidence(bundle,'SYN_A','mobile',lambda d:d['provenance'].update(source_tool='AMRFinderPlus'))
    assert not compare_manifest(bundle/'cohort.json')[1]['valid']

def test_unsupported_circular_anchor_panel_is_explicit(bundle,tmp_path):
    edit(bundle/'SYN_A/context.json',lambda d:d['contigs'][0].update(topology='circular'))
    data,r=compare_manifest(bundle/'cohort.json');assert r['valid']
    assert next(p for p in data['panels'] if p['sample_id']=='SYN_A')['panel_state']=='unsupported_circular_topology'
    assert all(r['offset_start'] is None for r in data['features'] if r['sample_id']=='SYN_A')
    write_comparison(bundle/'cohort.json',tmp_path/'figure')
    assert 'unsupported circular topology' in (tmp_path/'figure/neighbourhoods.svg').read_text()

def test_unknown_role_is_not_automatically_mobile(bundle):
    edit(bundle/'SYN_A/roles.json',lambda d:d['roles'].pop(1))
    data,r=compare_manifest(bundle/'cohort.json');assert r['valid']
    row=find(data['features'],'SYN_A','mobile_left');assert row['role']=='unresolved' and row['gap_bp'] is None

def test_source_bounds_and_identity_fail(bundle):
    edit(bundle/'SYN_A/context.json',lambda d:d.update(assembly_sha256='0'*64));assert not compare_manifest(bundle/'cohort.json')[1]['valid']

def test_svg_geometry_independent_of_appearance(bundle,tmp_path):
    assert write_comparison(bundle/'cohort.json',tmp_path/'figure')['valid']
    root=ET.parse(tmp_path/'figure/neighbourhoods.svg').getroot();ns={'s':'http://www.w3.org/2000/svg'}
    assert float(root.attrib['data-bp-scale'])==pytest.approx(700/1501)
    assert root.attrib['width']=='180mm' and root.find('.//s:image',ns) is None
    scale=700/1501
    for group in root.findall('s:g/s:g',ns):
        for polygon in group.findall('s:polygon',ns):
            start=int(polygon.attrib['data-offset-start']);end=int(polygon.attrib['data-offset-end'])
            xs=[float(pair.split(',')[0]) for pair in polygon.attrib['points'].split()]
            assert min(xs)==pytest.approx(260+(max(start,-750)+750)*scale,abs=0.0001)
            assert max(xs)==pytest.approx(260+(min(end,750)+751)*scale,abs=0.0001)
    text=(tmp_path/'figure/neighbourhoods.svg').read_text();assert 'url(#unavailable)' in text and 'no located mobile annotation supplied' in text

def test_labels_wrapped_escaped_and_lane_layout(bundle,tmp_path):
    rewrite_evidence(bundle,'SYN_A','other',lambda d:d['observations'][0].update(label='W'*80+'&<'))
    assert write_comparison(bundle/'cohort.json',tmp_path/'long')['valid']
    ET.parse(tmp_path/'long/neighbourhoods.svg');assert '&amp;&lt;' in (tmp_path/'long/neighbourhoods.svg').read_text()

def test_old_relationship_snapshot_preserved(tmp_path):
    root=EX.parent/'spatial'
    assert write_relationships([root/'resistance.json',root/'mobile.json'],root/'roles.json',root/'context.json',root/'assembly.fna',root/'config.json',tmp_path/'old',True)['valid']
    for p in (root/'output').iterdir():
        actual=tmp_path/'old'/p.name
        if p.name=='receipt.json':
            # Frozen dev1 receipt remains historical; only the executing version changes.
            expected=read(p);current=read(actual)
            from resistarch import __version__
            assert current['software_version']==__version__
            def update_expected_version(value):
                if isinstance(value,dict):
                    return {k:(__version__ if k=='software_version' else update_expected_version(v)) for k,v in value.items()}
                if isinstance(value,list):return [update_expected_version(v) for v in value]
                return value
            assert current==update_expected_version(expected)
        else:assert p.read_bytes()==actual.read_bytes()

def test_compare_installed_cli_outside_checkout(tmp_path):
    args=[sys.executable,'-m','resistarch','compare','--manifest',str(EX/'cohort.json'),'--output-dir',str(tmp_path/'out')]
    p=subprocess.run(args,cwd=tmp_path,capture_output=True,text=True);assert p.returncode==0,p.stderr
    r=read(tmp_path/'out/receipt.json');assert r['valid'] and r['panel_count']==5
    assert subprocess.run(args,cwd=tmp_path,capture_output=True).returncode==2


def test_anchor_path_and_explicit_hash_are_equivalent(bundle,tmp_path):
    assert write_comparison(bundle/'cohort.json',tmp_path/'path')['valid']
    data=read(bundle/'cohort.json')
    for panel in data['panels']:
        path=bundle/panel['anchor']['evidence'];panel['anchor']={'source_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'evidence_id':'anchor'}
    (bundle/'cohort.json').write_text(json.dumps(data))
    assert write_comparison(bundle/'cohort.json',tmp_path/'hash')['valid']
    for name in ('comparative.tsv','panels.tsv','exclusions.tsv','neighbourhoods.svg'):
        assert (tmp_path/'path'/name).read_bytes()==(tmp_path/'hash'/name).read_bytes()


def test_anchor_source_must_be_explicit_panel_input(bundle):
    edit(bundle/'cohort.json',lambda d:d['panels'][0]['anchor'].update(evidence='SYN_B/resistance.json'))
    assert not compare_manifest(bundle/'cohort.json')[1]['valid']
