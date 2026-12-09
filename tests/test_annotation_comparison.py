"""Generic annotation anchors cannot become resistance/MGE evidence implicitly."""
from pathlib import Path
import hashlib,json,csv,shutil
import pytest
pytest.importorskip('Bio');pytest.importorskip('gffutils')
from resistarch.annotations import write_annotations
from resistarch.workflow import write_bundle_comparison
EX=Path(__file__).resolve().parents[1]/'examples/annotations/inputs'

@pytest.fixture
def bundles(tmp_path):
    folders=[]
    for sample in ('A','B'):
        folder=tmp_path/sample
        r=write_annotations(folder,input_path=EX/'linear/annotations.gb',format_name='genbank',sample_id=sample,assembly_id='SYNTHETIC',scientific_hold='HOLD')
        assert r['valid'];folders.append(folder)
    return folders


def run(folders,output,flank=180,mode='annotation',anchor='ann000002'):
    return write_bundle_comparison(folders,[[s,anchor] for s in ('A','B')],output,flank,anchor_mode=mode)


def test_generic_anchor_preserves_unknown_roles_without_resistance_relationships(bundles,tmp_path):
    before={p:p.read_bytes() for folder in bundles for p in folder.iterdir()}
    r=run(bundles,tmp_path/'generic');assert r['valid'] and r['anchor_mode']=='annotation' and r['scientific_hold']=='HOLD'
    with (tmp_path/'generic/comparison/comparative.tsv').open() as h:rows=list(csv.DictReader(h,delimiter='\t'))
    assert len(rows)==12 and {row['role'] for row in rows}=={'unresolved'}
    assert all(row['relationship']==row['gap_bp']==row['orientation']=='' for row in rows)
    assert all(p.read_bytes()==raw for p,raw in before.items())
    assert not run(bundles,tmp_path/'legacy',mode='resistance')['valid']
    assert not run(bundles,tmp_path/'fuzzy',anchor='ann000006')['valid']


def add_rows(folder,count,start):
    p=folder/'evidence.json';data=json.loads(p.read_text());sample=data['observations'][0]['sample_id']
    data['provenance']['source_sha256']=hashlib.sha256(b'new synthetic table').hexdigest()
    for i in range(count):data['observations'].append(dict(evidence_id=f'extra{i}',sample_id=sample,contig_id='SYN_LINEAR.1',start=start,end=start+5,strand='+',feature_kind='other',label='synthetic',evidence_status='observed',wraps_origin=False))
    p.write_text(json.dumps(data,indent=2,sort_keys=True)+'\n');digest=hashlib.sha256(p.read_bytes()).hexdigest()
    roles=json.loads((folder/'roles.json').read_text());assembly=json.loads((folder/'context.json').read_text())['assembly_sha256']
    for row in roles['roles']:row['source_sha256']=digest
    roles['roles'] += [dict(evidence_id=f'extra{i}',sample_id=sample,source_sha256=digest,assembly_sha256=assembly,role='unresolved',provenance='Explicit synthetic table only') for i in range(count)]
    (folder/'roles.json').write_text(json.dumps(roles,indent=2,sort_keys=True)+'\n')


def test_large_source_table_kept_when_only_neighbourhood_is_visible(bundles,tmp_path):
    for folder in bundles:add_rows(folder,300,800)
    assert not run(bundles,tmp_path/'legacy',20,'resistance')['valid']
    r=run(bundles,tmp_path/'generic',20);assert r['valid'],r
    with (tmp_path/'generic/comparison/comparative.tsv').open() as h:rows=list(csv.DictReader(h,delimiter='\t'))
    assert len(rows)==612
    assert sum(row['view_state']=='outside_display_window' for row in rows)>=600


def test_overfull_display_fails_without_dropping_source_records(bundles,tmp_path):
    for folder in bundles:add_rows(folder,201,110)
    r=run(bundles,tmp_path/'crowded',20)
    assert not r['valid'] and 'reduce --flank' in r['errors'][0]
    assert not (tmp_path/'crowded/comparison/comparative.tsv').exists()


def test_generic_mode_does_not_reinterpret_declared_mobile_roles(bundles,tmp_path):
    for folder in bundles:
        p=folder/'roles.json';data=json.loads(p.read_text());data['roles'][1]['role']='mobile_element';p.write_text(json.dumps(data))
    r=run(bundles,tmp_path/'out');assert r['valid'],r
    with (tmp_path/'out/comparison/comparative.tsv').open() as h:rows=list(csv.DictReader(h,delimiter='\t'))
    assert sum(row['role']=='mobile_element' for row in rows)==2
    assert all(row['relationship']==row['gap_bp']=='' for row in rows)


def test_styled_accessions_and_neutral_anchor_leave_scientific_rows_unchanged(bundles,tmp_path):
    from resistarch.comparative import compare_manifest,comparative_svg
    import xml.etree.ElementTree as ET
    assert run(bundles,tmp_path/'prepared')['valid']
    data,receipt=compare_manifest(tmp_path/'prepared/manifest.json',180,'annotation')
    assert receipt['valid']
    data['panels'][0]['sample_id']='GCA_003436535.1'
    for r in data['features']:
        if r['sample_id']=='A':r['sample_id']='GCA_003436535.1'
    before=json.dumps(data,sort_keys=True)
    svg=comparative_svg(data,180,dict(palette='muted',show_legend=False))
    assert 'Grey dashed: unresolved role' in svg and 'Dark outline: selected anchor' in svg
    root=ET.fromstring(svg);ns={'s':'http://www.w3.org/2000/svg'}
    assert len([t for t in root.findall('.//s:text',ns) if t.text=='GCA_003436535.1'])==1
    anchors=[p for p in root.findall('.//s:polygon',ns) if p.get('data-selected-anchor')=='true']
    assert len(anchors)==2
    assert all(p.get('stroke')=='#263238' and p.get('stroke-width')=='2.2' and p.get('stroke-dasharray')=='4 3' for p in anchors)
    assert json.dumps(data,sort_keys=True)==before
