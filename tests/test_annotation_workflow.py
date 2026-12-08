"""Single-command reporting preserves source categories and location/role uncertainty."""
from pathlib import Path
import csv,hashlib,json,shutil,subprocess,sys
import pytest
pytest.importorskip('Bio')
pytest.importorskip('gffutils')
from resistarch.annotations import write_annotations

EX=Path(__file__).resolve().parents[1]/'examples/annotations/inputs'


def read(path):
    with path.open() as h:return list(csv.DictReader(h,delimiter='\t'))


def options(kind='genbank',topology='linear'):
    folder=EX/topology
    return dict(input_path=folder/('annotations.gb' if kind=='genbank' else 'annotations.gff3'),format_name=kind,sample_id='SYN',assembly_id='SYNTHETIC',scientific_hold='HOLD',fasta_path=folder/'assembly.fna' if kind=='gff3' else None)


@pytest.mark.parametrize('kind',['genbank','gff3'])
@pytest.mark.parametrize('topology',['linear','circular'])
def test_report_preserves_import_products_and_original_categories(tmp_path,kind,topology):
    args=options(kind,topology);raw=args['input_path'].read_bytes()
    assert write_annotations(tmp_path/'base',**args)['valid']
    r=write_annotations(tmp_path/'report',report=True,**args);assert r['valid'],r
    for name in ('assembly.fna','context.json','evidence.json','roles.json','inventory.json','role-map-template.json'):
        assert (tmp_path/'base'/name).read_bytes()==(tmp_path/'report'/name).read_bytes()
    records=read(tmp_path/'report/source_records.tsv');assert len(records)==7
    assert records[0]['normalization_state']=='replicon_metadata'
    assert records[2]['source_feature_type']=='CDS'
    assert json.loads(records[2]['qualifiers_json'])==json.loads((tmp_path/'report/inventory.json').read_text())['features'][2]['qualifiers']
    assert {row['role'] for row in records[1:]}=={'unresolved'}
    issues=read(tmp_path/'report/unresolved.tsv')
    assert sum(row['issue']=='role_unresolved' for row in issues)==6
    assert read(tmp_path/'report/report/isolates.tsv')[0]['records']=='6'
    assert args['input_path'].read_bytes()==raw
    for name,digest in r['output_sha256'].items():assert hashlib.sha256((tmp_path/'report'/name).read_bytes()).hexdigest()==digest
    if kind=='genbank' and topology=='linear':
        fuzzy=records[5];assert fuzzy['start']==fuzzy['end']==''
        assert 'BeforePosition' in fuzzy['original_parts_json'] and fuzzy['evidence_status']=='not_assessed'
        assert any(row['evidence_id']==fuzzy['evidence_id'] and row['issue']=='location_unresolved' for row in issues)
    if kind=='gff3' and topology=='linear':
        assert records[5]['evidence_status']=='partial'
        assert any(row['issue']=='annotation_partial' for row in issues)


def test_default_report_is_deterministic_and_failure_has_no_false_inventories(tmp_path):
    for name in ('a','b'):assert write_annotations(tmp_path/name,report=True,**options())['valid']
    for p in (tmp_path/'a').rglob('*'):
        if p.is_file():assert p.read_bytes()==(tmp_path/'b'/p.relative_to(tmp_path/'a')).read_bytes()
    with pytest.raises(FileExistsError):write_annotations(tmp_path/'a',report=True,**options())
    bad=tmp_path/'bad.gb';bad.write_text('not a GenBank file')
    args=options();args['input_path']=bad
    assert not write_annotations(tmp_path/'bad',report=True,**args)['valid']
    assert [p.name for p in (tmp_path/'bad').iterdir()]==['receipt.json']


def test_installed_single_command_report(tmp_path):
    args=options()
    run=subprocess.run([sys.executable,'-m','resistarch','import-annotations','--input',str(args['input_path']),'--format','genbank','--sample-id','SYN','--assembly-id','SYNTHETIC','--scientific-hold','HOLD','--report','--output-dir',str(tmp_path/'out')],cwd=tmp_path,capture_output=True,text=True)
    assert run.returncode==0,run.stdout+run.stderr
    assert 'unresolved.tsv' in run.stdout
    r=json.loads((tmp_path/'out/receipt.json').read_text());assert r['reporting']['valid'] and r['scientific_hold']=='HOLD'


@pytest.fixture
def comparison_bundles(tmp_path):
    folders=[]
    for sample in ('SYN_A','SYN_B'):
        args=options('genbank','circular');args['sample_id']=sample
        args['role_map']=EX/'circular/roles-genbank.json'
        folder=tmp_path/sample;assert write_annotations(folder,report=True,**args)['valid'];folders.append(folder)
    return folders


def test_bundle_workflow_matches_existing_manifest_comparison(comparison_bundles,tmp_path):
    from resistarch.workflow import write_bundle_comparison
    from resistarch.comparative import write_comparison
    folders=comparison_bundles;anchors=[['SYN_A','ann000002'],['SYN_B','ann000002']]
    r=write_bundle_comparison(folders,anchors,tmp_path/'prepared',180);assert r['valid'],r
    assert write_comparison(tmp_path/'prepared/manifest.json',tmp_path/'manual',180)['valid']
    for p in (tmp_path/'manual').iterdir():assert p.read_bytes()==(tmp_path/'prepared/comparison'/p.name).read_bytes()
    assert r['scientific_hold']=='HOLD'
    for name,h in r['output_sha256'].items():assert hashlib.sha256((tmp_path/'prepared'/name).read_bytes()).hexdigest()==h


@pytest.mark.parametrize('case',['missing','duplicate','unknown','unreviewed'])
def test_bundle_workflow_never_guesses_anchors_or_roles(comparison_bundles,tmp_path,case):
    from resistarch.workflow import write_bundle_comparison
    folders=comparison_bundles;anchors=[['SYN_A','ann000002'],['SYN_B','ann000002']]
    if case=='missing':anchors.pop()
    if case=='duplicate':anchors.append(anchors[0])
    if case=='unknown':anchors[1][1]='not-present'
    if case=='unreviewed':
        args=options('genbank','circular');args['sample_id']='SYN_B'
        folder=tmp_path/'no-role';assert write_annotations(folder,**args)['valid'];folders[1]=folder
    r=write_bundle_comparison(folders,anchors,tmp_path/'out',180)
    assert not r['valid'] and r['errors']
    assert not (tmp_path/'out/comparison/neighbourhoods.svg').exists()


def test_installed_bundle_cli(comparison_bundles,tmp_path):
    run=subprocess.run([sys.executable,'-m','resistarch','compare','--bundle',str(comparison_bundles[0]),'--bundle',str(comparison_bundles[1]),'--anchor','SYN_A','ann000002','--anchor','SYN_B','ann000002','--flank','180','--output-dir',str(tmp_path/'out')],cwd=tmp_path,capture_output=True,text=True)
    assert run.returncode==0,run.stdout+run.stderr
    assert (tmp_path/'out/comparison/neighbourhoods.svg').exists()
