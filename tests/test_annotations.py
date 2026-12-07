"""Standard parser integration with literal coordinate and qualifier expectations."""
from pathlib import Path
import csv,hashlib,json,shutil,subprocess,sys
import pytest
pytest.importorskip("Bio", reason="optional annotation parser tests require resistarch[annotations]")
pytest.importorskip("gffutils", reason="optional annotation parser tests require resistarch[annotations]")
from resistarch.annotations import import_annotations,write_annotations
from resistarch.spatial import load_bundle,characterise
from resistarch.evidence import inspect_bytes

EX=Path(__file__).resolve().parents[1]/'examples/annotations'
ORACLE=list(csv.DictReader((EX/'coordinate_oracle.tsv').open(),delimiter='\t'))


def options(b,kind='genbank',topology='circular',roles=True):
    folder=b/topology
    return dict(input_path=folder/('annotations.gb' if kind=='genbank' else 'annotations.gff3'),format_name=kind,
                sample_id='SYN_'+topology,assembly_id='SYNTHETIC_'+topology,
                fasta_path=folder/'assembly.fna' if kind=='gff3' else None,
                role_map=folder/('roles-'+kind+'.json') if roles else None,source_tool='Synthetic',source_version='1',database_version='SYNTHETIC',scientific_hold='HOLD')


@pytest.fixture
def bundle(tmp_path):
    shutil.copytree(EX/'inputs',tmp_path/'inputs');return tmp_path/'inputs'


@pytest.mark.parametrize('kind',['genbank','gff3'])
@pytest.mark.parametrize('topology',['linear','circular'])
def test_literal_coordinate_oracle_and_existing_geometry(bundle,kind,topology,tmp_path):
    data,r=import_annotations(**options(bundle,kind,topology));assert r['valid'],r
    assert r['scientific_hold']=='HOLD' and r['biological_validation']=='NOT_ASSESSED'
    obs={r['evidence_id']:r for r in data['evidence']['observations']}
    for case in ORACLE:
        if case['topology']!=topology:continue
        row=obs[case['evidence_id']]
        assert (row['start'],row['end'],row['strand'],row['wraps_origin'])==(int(case['start']),int(case['end']),case['strand'],case['wraps_origin']=='True')
    out=tmp_path/'out';assert write_annotations(out,**options(bundle,kind,topology))['valid']
    files=([out/'evidence.json'],out/'roles.json',out/'context.json',out/'assembly.fna')
    validated,qc=load_bundle(*files,config={'max_gap':None,'context_window':180});assert validated and qc['valid']
    config=tmp_path/'config.json';config.write_text('{"max_gap":null,"context_window":180}')
    pairs,_,receipt=characterise(*files,config);assert receipt['valid'] and len(pairs)==2
    assert next(p for p in pairs if p['mobile_evidence_id']=='ann000003')['gap_bp']==100
    if topology=='circular':
        assert next(p for p in pairs if p['mobile_evidence_id']=='ann000005')['gap_bp']==80
        assert data['context']['contigs'][0]['boundary']=='known_closed'
    else:assert data['context']['contigs'][0]['boundary']=='unknown'


def test_qualifiers_parts_phase_hierarchy_and_raw_lines_are_retained(bundle):
    gb,_=import_annotations(**options(bundle));gf,_=import_annotations(**options(bundle,'gff3'))
    a=gb['inventory']['features'];b=gf['inventory']['features']
    assert a[1]['qualifiers']['note']==['first note','second note']
    assert a[2]['qualifiers']['db_xref']==['SYN:1','SYN:2']
    assert a[2]['qualifiers']['codon_start']==['2'] and b[2]['phase']=='1'
    assert b[2]['qualifiers']['Parent']==['gene_B']
    assert b[3]['qualifiers']['Note']==['semi; comma, equals= and spaces']
    assert 'Note=semi%3B' in b[3]['source_line']
    assert len(a[4]['parts'])==len(a[5]['parts'])==2
    assert a[5]['strand']==-1 and a[5]['operator']=='join'
    assert b[4]['parts'][0]['end']==1020 # source overrun retained, not rewritten
    assert a[2]['qualifiers']['locus_tag']==a[6]['qualifiers']['locus_tag']==['B']
    assert a[2]['evidence_id']!=a[6]['evidence_id'] # no gene/CDS deduplication


def test_default_roles_never_inferred_from_product_or_feature_type(bundle):
    data,r=import_annotations(**options(bundle,roles=False));assert r['valid']
    assert {r['role'] for r in data['roles']['roles']}=={'unresolved'}
    assert {r['feature_kind'] for r in data['evidence']['observations']}=={'other'}


def test_fuzzy_and_non_origin_compound_locations_are_not_flattened(bundle):
    d,r=import_annotations(**options(bundle,topology='linear',roles=False));assert r['valid']
    row=next(r for r in d['evidence']['observations'] if r['evidence_id']=='ann000006')
    assert row['start'] is row['end'] is None and row['evidence_status']=='not_assessed'
    assert d['inventory']['features'][5]['parts'][0]['start_type']=='BeforePosition'
    path=bundle/'linear/annotations.gb';text=path.read_text();text=text.replace('<501..600','join(501..520,550..600)');path.write_text(text)
    d,r=import_annotations(**options(bundle,topology='linear',roles=False));assert r['valid'],r
    assert next(r for r in d['evidence']['observations'] if r['evidence_id']=='ann000006')['start'] is None
    assert d['inventory']['features'][5]['unresolved_reason']=='compound_location_retained_not_flattened'


@pytest.mark.parametrize('kind',['genbank','gff3'])
def test_determinism_and_no_input_mutation(bundle,kind,tmp_path):
    before={str(p.relative_to(bundle)):p.read_bytes() for p in bundle.rglob('*') if p.is_file()}
    for name in ('a','b'):assert write_annotations(tmp_path/name,**options(bundle,kind))['valid']
    for p in (tmp_path/'a').iterdir():assert p.read_bytes()==(tmp_path/'b'/p.name).read_bytes()
    assert before=={str(p.relative_to(bundle)):p.read_bytes() for p in bundle.rglob('*') if p.is_file()}
    with pytest.raises(FileExistsError):write_annotations(tmp_path/'a',**options(bundle,kind))


@pytest.mark.parametrize('old,new',[
 ('##gff-version 3','##gff-version 2'),
 ('##sequence-region SYN_CIRCULAR.1 1 1000','##sequence-region SYN_CIRCULAR.1 1 999'),
 ('ID=B;Parent=gene_B','ID=A;Parent=gene_B'),
 ('\t301\t400\t','\t400\t301\t'),
 ('\t950\t1020\t','\t950\t2020\t'),
 ('Is_circular=true','Is_circular=maybe'),
 ('ID=C;Name=gamma','ID=C;bad_attribute'),
 ('\t-\t1\t','\tforward\t1\t'),
 ('\t-\t1\t','\t-\t9\t'),
 ('SYN_CIRCULAR.1\tSynthetic\tCDS','UNMATCHED\tSynthetic\tCDS')])
def test_malformed_gff3_fails_with_receipt_only(bundle,tmp_path,old,new):
    p=bundle/'circular/annotations.gff3';p.write_text(p.read_text().replace(old,new))
    receipt=write_annotations(tmp_path/'failed',**options(bundle,'gff3'))
    assert not receipt['valid'] and receipt['errors']
    assert [p.name for p in (tmp_path/'failed').iterdir()]==['receipt.json']


def test_topology_conflicts_unknown_and_external_fasta_identity(bundle):
    for kind in ('genbank','gff3'):
        args=options(bundle,kind);args['topology']='linear';assert not import_annotations(**args)[1]['valid']
    args=options(bundle);args['fasta_path']=bundle/'linear/assembly.fna';assert not import_annotations(**args)[1]['valid']
    p=bundle/'linear/annotations.gff3';p.write_text(p.read_text().replace(';Is_circular=false',''))
    d,r=import_annotations(**options(bundle,'gff3','linear',roles=False));assert r['valid'] and d['context']['contigs'][0]['topology']=='unknown'
    args=options(bundle,'gff3','linear',roles=False);args['topology']='linear'
    assert import_annotations(**args)[0]['context']['contigs'][0]['topology']=='linear'


def test_embedded_fasta_must_match_and_roles_require_exact_ids(bundle):
    p=bundle/'circular/annotations.gff3';text=p.read_text();p.write_text(text+'##FASTA\n'+(bundle/'circular/assembly.fna').read_text())
    assert import_annotations(**options(bundle,'gff3',roles=False))[1]['valid']
    p.write_text(text+'##FASTA\n>WRONG\nAAAA\n');assert not import_annotations(**options(bundle,'gff3'))[1]['valid']
    p=bundle/'circular/roles-genbank.json';d=json.loads(p.read_text());d['assignments']['missing']={'role':'mobile_element','provenance':'Synthetic'};p.write_text(json.dumps(d))
    assert not import_annotations(**options(bundle))[1]['valid']


def test_duplicate_genbank_ids_truncation_and_missing_gff_fasta_fail(bundle):
    p=bundle/'circular/annotations.gb';raw=p.read_text();p.write_text(raw+raw)
    assert not import_annotations(**options(bundle))[1]['valid']
    p.write_text(raw.replace('     1000 bp','      999 bp'))
    assert not import_annotations(**options(bundle))[1]['valid']
    args=options(bundle,'gff3');args['fasta_path']=None
    assert not import_annotations(**args)[1]['valid']


def test_provenance_hashes_and_explicit_unknowns(bundle):
    args=options(bundle);args.update(source_tool='unknown',source_version='unknown',database_version='unknown')
    d,r=import_annotations(**args);assert r['valid'] and r['warnings']
    assert r['input_sha256']['annotations']==hashlib.sha256(args['input_path'].read_bytes()).hexdigest()
    assert d['evidence']['provenance']['source_tool']=='unknown'
    assert inspect_bytes((json.dumps(d['evidence'],indent=2,sort_keys=True,ensure_ascii=False)+'\n').encode())['valid']


def test_no_amrfinder_mobile_role_and_no_output_overwrite(bundle,tmp_path):
    args=options(bundle);args['source_tool']='AMRFinderPlus'
    assert not import_annotations(**args)[1]['valid']
    args=[sys.executable,'-m','resistarch','import-annotations','--input',str(bundle/'circular/annotations.gb'),'--format','genbank','--sample-id','S','--assembly-id','SYN','--output-dir',str(tmp_path/'out')]
    run=subprocess.run(args,cwd=tmp_path,capture_output=True,text=True);assert run.returncode==0,run.stdout+run.stderr
    assert 'Imported 7 feature records; 6 spatial records; 0 unresolved locations.' in run.stdout
    assert 'role-map-template.json' in run.stdout and 'provenance is incomplete' in run.stdout
    assert subprocess.run(args,cwd=tmp_path,capture_output=True).returncode==2


@pytest.mark.parametrize('strand',['.','?'])
def test_gff_unknown_and_unstranded_markers_retained_separately(bundle,strand):
    p=bundle/'circular/annotations.gff3';p.write_text(p.read_text().replace('401\t450\t.\t+\t.','401\t450\t.\t'+strand+'\t.'))
    d,r=import_annotations(**options(bundle,'gff3',roles=False));assert r['valid']
    assert next(r for r in d['evidence']['observations'] if r['evidence_id']=='ann000004')['strand']=='unknown'
    assert d['inventory']['features'][3]['parts'][0]['strand']==strand


def test_role_map_hash_binding_and_generated_template(bundle,tmp_path):
    out=tmp_path/'catalogue';assert write_annotations(out,**options(bundle,roles=False))['valid']
    template=out/'role-map-template.json';value=json.loads(template.read_text())
    value['assignments']['ann000002']={'role':'resistance_determinant','provenance':'Synthetic explicit role'}
    template.write_text(json.dumps(value))
    args=options(bundle);args['role_map']=template
    assert import_annotations(**args)[1]['valid']
    p=bundle/'circular/annotations.gb';p.write_text(p.read_text().replace('generic beta','changed beta'))
    assert 'hash mismatch' in import_annotations(**args)[1]['errors'][0]
    args=options(bundle,'gff3');args['role_map']=bundle/'circular/roles-genbank.json'
    assert not import_annotations(**args)[1]['valid']


def test_explicit_selection_retains_catalogue_and_refuses_active_omitted_roles(bundle):
    args=options(bundle,roles=False);args['feature_ids']=['ann000002','ann000005']
    d,r=import_annotations(**args);assert r['valid']
    assert len(d['inventory']['features'])==7 and len(d['evidence']['observations'])==2
    assert {r['evidence_id'] for r in d['evidence']['observations']}=={'ann000002','ann000005'}
    assert any(e['reason']=='replicon_metadata' for e in r['exclusions'])
    args['role_map']=bundle/'circular/roles-genbank.json'
    assert not import_annotations(**args)[1]['valid'] # B has an active role but was not selected
    for ids in [['ann000001'],['ann000002','ann000002'],['missing']]:
        args=options(bundle,roles=False);args['feature_ids']=ids
        assert not import_annotations(**args)[1]['valid']


def test_metadata_qualifiers_retained_without_counting_as_annotation_features(bundle):
    d,r=import_annotations(**options(bundle));assert r['valid']
    assert r['feature_records']==7 and r['normalized_records']==6
    assert d['inventory']['features'][0]['normalization_state']=='replicon_metadata'
    assert d['inventory']['features'][0]['qualifiers']['organism']==['synthetic construct']
    assert all(row['evidence_id']!='ann000001' for row in d['evidence']['observations'])


def test_non_native_compound_order_is_preserved_not_reinterpreted(bundle):
    p=bundle/'circular/annotations.gb';text=p.read_text().replace('join(950..1000,1..20)','join(1..20,950..1000)');p.write_text(text)
    d,r=import_annotations(**options(bundle,roles=False));assert r['valid']
    row=next(r for r in d['evidence']['observations'] if r['evidence_id']=='ann000005')
    assert row['start'] is row['end'] is None
    feature=next(f for f in d['inventory']['features'] if f['evidence_id']=='ann000005')
    assert feature['unresolved_reason']=='non_native_compound_order_retained_not_flattened'
    assert feature['parts'][0]['start']=='0'
