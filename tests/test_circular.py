"""Literal interval oracles plus independent base-set and rotation checks."""
from pathlib import Path
import csv,hashlib,json,shutil,subprocess,sys
import xml.etree.ElementTree as ET
import pytest
from resistarch.circular import circular_geometry,display_fragments,segments
from resistarch.evidence import inspect_bytes
from resistarch.spatial import characterise,write_relationships
from resistarch.comparative import compare_manifest,write_comparison
from resistarch.reporting import write_report

ROOT=Path(__file__).resolve().parents[1]
EX=ROOT/'examples/circular'
CASES=list(csv.DictReader((EX/'coordinate_oracle.tsv').open(),delimiter='\t'))


def interval(start,end,strand='+'):
    return dict(start=start,end=end,strand=strand,wraps_origin=start>end)


def base_set(start,end,length):
    # Deliberately enumerate forward coordinates, not the implementation's segments.
    bases={start};current=start
    while current!=end:
        current=current%length+1;bases.add(current)
    return bases


@pytest.mark.parametrize('case',CASES,ids=[r['case'] for r in CASES])
def test_literal_independent_oracles(case):
    a=interval(int(case['a_start']),int(case['a_end']),case['a_strand'])
    b=interval(int(case['b_start']),int(case['b_end']),case['b_strand'])
    g=circular_geometry(a,b,int(case['length']),180)
    for key in ('overlap_bp','gap_bp','clockwise_gap_bp','counterclockwise_gap_bp','shortest_arc_direction','resistance_contains_mobile','mobile_contains_resistance','relative_position'):
        value=case[key]
        expected=None if value=='' else value=='True' if value in ('True','False') else int(value) if key.endswith('_bp') else value
        assert g[key]==expected,(case['case'],key,g,expected)
    assert g['direction_ambiguous']==(case['shortest_arc_direction']=='equal_arcs')
    assert g['resistance_left_clearance'] is None


def test_exhaustive_small_circle_independent_base_sets_and_rotation():
    L=7
    for a1 in range(1,L+1):
        for a2 in range(1,L+1):
            aa=base_set(a1,a2,L)
            for b1 in range(1,L+1):
                for b2 in range(1,L+1):
                    bb=base_set(b1,b2,L);a=interval(a1,a2);b=interval(b1,b2)
                    g=circular_geometry(a,b,L,0)
                    expected_gap=max(0,min(min((x-y)%L,(y-x)%L) for x in aa for y in bb)-1)
                    assert g['overlap_bp']==len(aa&bb)
                    assert g['gap_bp']==expected_gap
                    assert g['resistance_contains_mobile']==(bb<=aa)
                    assert g['mobile_contains_resistance']==(aa<=bb)
                    reverse=circular_geometry(b,a,L,0)
                    assert (g['gap_bp'],g['overlap_bp'])==(reverse['gap_bp'],reverse['overlap_bp'])
                    rotate=lambda x:(x+2-1)%L+1
                    moved=circular_geometry(interval(rotate(a1),rotate(a2)),interval(rotate(b1),rotate(b2)),L,0)
                    for key in ('gap_bp','overlap_bp','clockwise_gap_bp','counterclockwise_gap_bp','shortest_arc_direction','relative_position'):
                        assert moved[key]==g[key]


@pytest.fixture
def bundle(tmp_path):
    shutil.copytree(EX/'inputs',tmp_path/'inputs');return tmp_path/'inputs'


def read(p):return json.loads(p.read_text())

def edit(p,fn):
    d=read(p);fn(d);p.write_text(json.dumps(d))


def spatial(b,sample='RING_PLUS',out=None):
    d=b/sample;args=([d/'resistance.json',d/'mobile.json'],d/'roles.json',d/'context.json',d/'assembly.fna',d/'config.json')
    return characterise(*args) if out is None else write_relationships(*args,out,True)


def rewrite(b,sample,name,fn):
    p=b/sample/(name+'.json');old=hashlib.sha256(p.read_bytes()).hexdigest();edit(p,fn);new=hashlib.sha256(p.read_bytes()).hexdigest()
    edit(b/sample/'roles.json',lambda d:[r.update(source_sha256=new) for r in d['roles'] if r['source_sha256']==old])


def test_schema2_wraps_require_explicit_flag_and_schema1_stays_strict(bundle):
    raw=read(bundle/'RING_PLUS/resistance.json');assert inspect_bytes(json.dumps(raw).encode())['valid']
    for mutate in [lambda d:d.update(schema_version=1),lambda d:d['observations'][0].update(wraps_origin=False),lambda d:d['observations'][0].update(wraps_origin='true'),lambda d:d['observations'][0].pop('wraps_origin'),lambda d:d['observations'][0].update(start=0),lambda d:d['observations'][0].update(start=True)]:
        value=json.loads(json.dumps(raw));mutate(value);assert not inspect_bytes(json.dumps(value).encode())['valid']
    raw['schema_version']=1;raw['observations'][0].pop('wraps_origin')
    assert not inspect_bytes(json.dumps(raw).encode())['valid']


@pytest.mark.parametrize('topology,boundary',[('circular','assembly_break'),('circular','unknown'),('linear','known_closed'),('unknown','unknown')])
def test_incompatible_wrap_or_topology_fails_without_geometry(bundle,topology,boundary):
    edit(bundle/'RING_PLUS/context.json',lambda d:d['contigs'][0].update(topology=topology,boundary=boundary))
    pairs,excluded,receipt=spatial(bundle);assert not receipt['valid'] and not pairs
    assert any('circular' in error for error in receipt['errors'])


@pytest.mark.parametrize('field,value',[('start',1001),('end',1001),('start',-1)])
def test_wrapped_native_bounds_are_both_checked(bundle,field,value):
    rewrite(bundle,'RING_PLUS','resistance',lambda d:d['observations'][0].update({field:value}))
    assert not spatial(bundle)[2]['valid']


def test_threshold_both_arcs_strands_and_no_boundary_truncation(bundle):
    pairs,_,r=spatial(bundle);assert r['valid'] and len(pairs)==2 and r['scientific_hold']=='HOLD'
    near=next(p for p in pairs if p['mobile_evidence_id']=='near')
    assert (near['resistance_start'],near['resistance_end'])==(950,20)
    assert (near['gap_bp'],near['clockwise_gap_bp'],near['counterclockwise_gap_bp'])==(10,10,889)
    assert not any(near[p+'_'+s+'_context_truncated'] for p in ('resistance','mobile') for s in ('left','right'))
    edit(bundle/'RING_PLUS/config.json',lambda d:d.update(max_gap=10));assert len(spatial(bundle)[0])==1
    edit(bundle/'RING_PLUS/config.json',lambda d:d.update(max_gap=9));pairs,x,r=spatial(bundle);assert r['valid'] and not pairs and len(x)==2
    minus=spatial(bundle,'RING_MINUS')[0];assert next(p for p in minus if p['mobile_evidence_id']=='near')['relative_position']=='upstream_by_coordinates'


def test_unlocated_unknown_strand_cross_contig_not_invented(bundle):
    rewrite(bundle,'RING_PLUS','mobile',lambda d:d['observations'][0].update(strand='unknown'))
    pairs,_,r=spatial(bundle);assert r['valid']
    assert next(p for p in pairs if p['mobile_evidence_id']=='near')['orientation']=='unknown'
    rewrite(bundle,'RING_PLUS','mobile',lambda d:d['observations'][0].update(start=None,end=None,contig_id=None,evidence_status='not_assessed',wraps_origin=False))
    pairs,x,r=spatial(bundle);assert r['valid'] and len(pairs)==1 and any(e['reason']=='unresolved_location' for e in x)
    rewrite(bundle,'RING_PLUS','mobile',lambda d:d['observations'][1].update(contig_id='not_supplied'))
    pairs,x,r=spatial(bundle);assert r['valid'] and not pairs and any(e['reason']=='unknown_contig' for e in x)


def test_comparative_fragments_native_coords_counts_and_rotation(bundle,tmp_path):
    d,r=compare_manifest(bundle/'cohort.json',180);assert r['valid'],r
    a=next(f for f in d['features'] if f['sample_id']=='RING_PLUS' and f['evidence_id']=='anchor')
    assert (a['native_start'],a['native_end'],a['offset_start'],a['offset_end'])==(950,20,0,70)
    for eid in ('anchor','near','left'):
        one=next(f for f in d['features'] if f['sample_id']=='RING_PLUS' and f['evidence_id']==eid)
        rotated=next(f for f in d['features'] if f['sample_id']=='SHIFTED' and f['evidence_id']==eid)
        for key in ('offset_start','offset_end','gap_bp','overlap_bp','relative_position'):assert one[key]==rotated[key]
    parts=[p for p in d['fragments'] if p['sample_id']=='SPLIT_VIEW' and p['evidence_id']=='long']
    assert [(p['display_start'],p['display_end']) for p in parts]==[(-180,-150),(150,180)]
    row=next(f for f in d['features'] if f['sample_id']=='SPLIT_VIEW' and f['evidence_id']=='long')
    assert row['display_fragment_count']==2 and row['display_start'] is None
    assert len([f for f in d['features'] if f['sample_id']=='SPLIT_VIEW'])==2
    assert next(p for p in d['panels'] if p['sample_id']=='RING_PLUS')['origin_offset']==51
    assert not next(p for p in d['panels'] if p['sample_id']=='RING_PLUS')['context_limited_right']
    assert next(p for p in d['panels'] if p['sample_id']=='LINEAR')['context_limited_right']
    assert not compare_manifest(bundle/'cohort.json',500)[1]['valid']


def test_every_visible_circular_base_once_without_rotation_of_strand():
    L=11
    for a in range(1,L+1):
        for start in range(1,L+1):
            for end in range(1,L+1):
                r=interval(start,end,'-');_,_,parts=display_fragments(r,a,L,5)
                offsets=[v for p in parts for v in range(p['display_start'],p['display_end']+1)]
                assert len(set(offsets))==len(offsets)
                actual={(a+v-1)%L+1 for v in offsets}
                assert actual==base_set(start,end,L)
                assert r['strand']=='-' and r['start']==start and r['end']==end


def test_svg_exact_fragments_origins_and_native_pair_segments(bundle,tmp_path):
    assert write_comparison(bundle/'cohort.json',tmp_path/'comparison',180)['valid']
    root=ET.parse(tmp_path/'comparison/neighbourhoods.svg').getroot();ns={'s':'http://www.w3.org/2000/svg'}
    assert root.attrib['width']=='180mm' and not root.findall('.//s:image',ns)
    scale=700/361
    for polygon in root.findall('.//s:polygon',ns):
        start,end=int(polygon.attrib['data-offset-start']),int(polygon.attrib['data-offset-end'])
        xs=[float(x.split(',')[0]) for x in polygon.attrib['points'].split()]
        assert min(xs)==pytest.approx(260+(max(-180,start)+180)*scale,abs=.0001)
        assert max(xs)==pytest.approx(260+(min(180,end)+181)*scale,abs=.0001)
    assert root.find('.//s:path[@data-origin-offset="51"]',ns) is not None
    assert spatial(bundle,out=tmp_path/'spatial')['valid']
    root=ET.parse(tmp_path/'spatial/context.svg').getroot()
    resistance=[p for p in root.findall('.//s:polygon',ns) if p.attrib['data-role']=='resistance']
    assert {(int(p.attrib['data-segment-start']),int(p.attrib['data-segment-end'])) for p in resistance}=={(950,1000),(1,20)}
    assert all(p.attrib['data-native-start']=='950' and p.attrib['data-native-end']=='20' for p in resistance)


def test_report_preserves_wraps_without_counting_segments(bundle,tmp_path):
    p=bundle/'RING_PLUS/resistance.json';roster=tmp_path/'samples.tsv';roster.write_text('sample_id\nRING_PLUS\n')
    assert write_report([p],roster,tmp_path/'report')['valid']
    rows=list(csv.DictReader((tmp_path/'report/records.tsv').open(),delimiter='\t'))
    assert len(rows)==1 and rows[0]['wraps_origin']=='True' and rows[0]['start']=='950' and rows[0]['end']=='20'


def test_deterministic_installed_cli_and_input_preservation(bundle,tmp_path):
    before={str(p.relative_to(bundle)):p.read_bytes() for p in bundle.rglob('*') if p.is_file()}
    args=[sys.executable,'-m','resistarch','compare','--manifest',str(bundle/'cohort.json'),'--flank','180','--output-dir']
    for name in ('one','two'):
        result=subprocess.run(args+[str(tmp_path/name)],cwd=tmp_path,capture_output=True,text=True)
        assert result.returncode==0,result.stdout+result.stderr
    for p in (tmp_path/'one').iterdir():assert p.read_bytes()==(tmp_path/'two'/p.name).read_bytes()
    assert before=={str(p.relative_to(bundle)):p.read_bytes() for p in bundle.rglob('*') if p.is_file()}
    assert subprocess.run(args+[str(tmp_path/'one')],cwd=tmp_path,capture_output=True).returncode==2


def test_old_linear_comparison_products_remain_byte_identical(tmp_path):
    ex=ROOT/'examples/comparative'
    assert write_comparison(ex/'cohort.json',tmp_path/'linear')['valid']
    for p in (ex/'output').iterdir():
        actual=tmp_path/'linear'/p.name
        if p.name=='receipt.json':
            from resistarch import __version__
            def update_version(value):
                if isinstance(value,dict):return {k:(__version__ if k=='software_version' else update_version(v)) for k,v in value.items()}
                if isinstance(value,list):return [update_version(v) for v in value]
                return value
            assert json.loads(actual.read_text())==update_version(json.loads(p.read_text()))
        else:assert p.read_bytes()==actual.read_bytes(),p.name


def test_schema1_circular_nonwrapping_requires_no_evidence_migration(bundle):
    for name in ('resistance','mobile'):
        def migrate(d):
            d['schema_version']=1
            for row in d['observations']:row.pop('wraps_origin')
        rewrite(bundle,'SHIFTED',name,migrate)
    pairs,_,r=spatial(bundle,'SHIFTED')
    assert r['valid'] and next(p for p in pairs if p['mobile_evidence_id']=='near')['gap_bp']==10


def test_exact_tie_unknown_anchor_and_malformed_wraps():
    a=interval(1,10,'unknown');b=interval(501,510,'-')
    assert circular_geometry(a,b,1000,0)['relative_position']=='ambiguous_equal_arcs'
    a=interval(950,20,'unknown');b=interval(31,60)
    g=circular_geometry(a,b,1000,0);assert g['gap_bp']==10 and g['relative_position']=='unresolved' and g['orientation']=='unknown'
    for bad in [dict(start=10,end=20,wraps_origin=True),dict(start=20,end=10,wraps_origin=False),dict(start=20,end=10,wraps_origin=1)]:
        with pytest.raises(ValueError):segments(bad,1000)


def test_pair_svg_and_tables_deterministic(bundle,tmp_path):
    for name in ('one','two'):assert spatial(bundle,out=tmp_path/name)['valid']
    for p in (tmp_path/'one').iterdir():assert p.read_bytes()==(tmp_path/'two'/p.name).read_bytes()
    table=list(csv.DictReader((tmp_path/'one/relationships.tsv').open(),delimiter='\t'))
    assert len(table)==2 and all(p['contig_topology']=='circular' and p['resistance_wraps_origin']=='True' for p in table)


def test_wrapped_report_can_mix_schema1_and_schema2_without_losing_counts(bundle,tmp_path):
    schema1=ROOT/'examples/synthetic_evidence.json'
    samples={r['sample_id'] for r in read(schema1)['observations']}|{'RING_PLUS'}
    roster=tmp_path/'samples.tsv';roster.write_text('sample_id\n'+'\n'.join(sorted(samples))+'\n')
    assert write_report([schema1,bundle/'RING_PLUS/resistance.json'],roster,tmp_path/'mixed')['valid']
    rows=list(csv.DictReader((tmp_path/'mixed/records.tsv').open(),delimiter='\t'))
    assert len(rows)==3 and sum(r['wraps_origin']=='True' for r in rows)==1


def test_fragment_label_numbering_without_extra_feature_counts(bundle,tmp_path):
    assert write_comparison(bundle/'cohort.json',tmp_path/'fig',180)['valid']
    text=(tmp_path/'fig/neighbourhoods.svg').read_text()
    assert '[1/2]' in text and '[2/2]' in text and 'origin outside view' in text
    ET.fromstring(text)


def test_mixed_unknown_topology_is_not_relabelled_linear(bundle,tmp_path):
    edit(bundle/'SHIFTED/context.json',lambda d:d['contigs'][0].update(topology='unknown',boundary='unknown'))
    assert write_comparison(bundle/'cohort.json',tmp_path/'unknown',180)['valid']
    panels=list(csv.DictReader((tmp_path/'unknown/panels.tsv').open(),delimiter='\t'))
    panel=next(p for p in panels if p['sample_id']=='SHIFTED')
    assert panel['contig_topology']=='unknown' and panel['panel_state']=='unsupported_unknown_topology'
    rows=list(csv.DictReader((tmp_path/'unknown/comparative.tsv').open(),delimiter='\t'))
    assert all(r['contig_topology']=='unknown' and r['gap_bp']=='' for r in rows if r['sample_id']=='SHIFTED')


def test_other_contig_retains_its_own_topology(bundle):
    folder=bundle/'RING_PLUS';raw=(folder/'assembly.fna').read_bytes()+b'>SECOND\n'+b'C'*1000+b'\n'
    (folder/'assembly.fna').write_bytes(raw);digest=hashlib.sha256(raw).hexdigest()
    edit(folder/'context.json',lambda d:d.update(assembly_sha256=digest))
    edit(folder/'context.json',lambda d:d['contigs'].append(dict(contig_id='SECOND',length=1000,sequence_sha256=hashlib.sha256(b'C'*1000).hexdigest(),topology='linear',boundary='assembly_break',topology_evidence='Invented separate linear contig')))
    edit(folder/'roles.json',lambda d:[r.update(assembly_sha256=digest) for r in d['roles']])
    rewrite(bundle,'RING_PLUS','mobile',lambda d:d['observations'][0].update(contig_id='SECOND'))
    data,r=compare_manifest(bundle/'cohort.json',180);assert r['valid']
    row=next(f for f in data['features'] if f['sample_id']=='RING_PLUS' and f['evidence_id']=='near')
    assert row['contig_topology']=='linear' and row['view_state']=='different_contig' and row['gap_bp'] is None


def test_unselected_circular_contig_retains_wrap_metadata_with_linear_anchors(bundle,tmp_path):
    folder=bundle/'LINEAR';raw=(folder/'assembly.fna').read_bytes()+b'>SECOND\n'+b'C'*1000+b'\n'
    (folder/'assembly.fna').write_bytes(raw);digest=hashlib.sha256(raw).hexdigest()
    edit(folder/'context.json',lambda d:d.update(assembly_sha256=digest))
    edit(folder/'context.json',lambda d:d['contigs'].append(dict(contig_id='SECOND',length=1000,sequence_sha256=hashlib.sha256(b'C'*1000).hexdigest(),topology='circular',boundary='known_closed',topology_evidence='Invented separate closed contig')))
    edit(folder/'roles.json',lambda d:[r.update(assembly_sha256=digest) for r in d['roles']])
    rewrite(bundle,'LINEAR','mobile',lambda d:d['observations'][0].update(contig_id='SECOND',start=950,end=20,wraps_origin=True))
    edit(bundle/'SHIFTED/context.json',lambda d:d['contigs'][0].update(topology='linear',boundary='assembly_break'))
    edit(bundle/'cohort.json',lambda d:d.update(panels=[p for p in d['panels'] if p['sample_id'] in ('LINEAR','SHIFTED')]))
    assert write_comparison(bundle/'cohort.json',tmp_path/'unselected',180)['valid']
    rows=list(csv.DictReader((tmp_path/'unselected/comparative.tsv').open(),delimiter='\t'))
    row=next(r for r in rows if r['sample_id']=='LINEAR' and r['evidence_id']=='near')
    assert row['wraps_origin']=='True' and row['contig_topology']=='circular' and row['view_state']=='different_contig'
    assert row['native_start']=='950' and row['native_end']=='20' and row['gap_bp']==''


def test_every_visible_glyph_has_a_counted_fragment_in_mixed_views(bundle):
    d,r=compare_manifest(bundle/'cohort.json',180);assert r['valid']
    for row in d['features']:
        count=sum((f['sample_id'],f['source_sha256'],f['evidence_id'])==(row['sample_id'],row['source_sha256'],row['evidence_id']) for f in d['fragments'])
        assert row['display_fragment_count']==count
        assert bool(count)==(row['view_state']=='visible')
