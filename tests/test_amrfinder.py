"""Independent synthetic contracts; no upstream caller or study data."""
import hashlib
import json
from pathlib import Path
import pytest
from resistarch.amrfinder import import_amrfinder
from resistarch.cli import main
from resistarch.evidence import inspect_evidence

EXAMPLE=Path(__file__).resolve().parents[1]/'examples/amrfinder'

@pytest.fixture
def bundle(tmp_path):
    for name in ('annotations.tsv','metadata.json','contigs.tsv'):
        (tmp_path/name).write_bytes((EXAMPLE/name).read_bytes())
    return tmp_path

def run(b):
    return import_amrfinder(b/'annotations.tsv',b/'metadata.json',b/'contigs.tsv')

def editmeta(b, **values):
    p=b/'metadata.json'; m=json.loads(p.read_text());m.update(values);p.write_text(json.dumps(m))

def editrow(b,column,value):
    p=b/'annotations.tsv';lines=p.read_text().splitlines();h=lines[0].split('\t');r=lines[1].split('\t');r[h.index(column)]=value;lines[1]='\t'.join(r);p.write_text('\n'.join(lines)+'\n');editmeta(b,source_sha256=hashlib.sha256(p.read_bytes()).hexdigest())

def test_oracle_and_schema(bundle,tmp_path):
    before={p.name:p.read_bytes() for p in bundle.iterdir()}
    e,r=run(bundle)
    assert r['valid'] and r['scientific_hold']=='HOLD'
    assert e['observations'][0]==dict(evidence_id='amrfinder:row:2',sample_id='SYN_SAMPLE',contig_id='SYN_C1',start=1,end=90,strand='-',feature_kind='AMR',label='SYN_SYMBOL',evidence_status='observed')
    out=tmp_path/'normalized.json';out.write_text(json.dumps(e));assert inspect_evidence(out)['valid']
    assert r['source_rows'][0]['fields']['Method']=='EXACTP'
    assert before=={p.name:p.read_bytes() for p in bundle.iterdir() if p.name in before}
    assert run(bundle)==(e,r)

@pytest.mark.parametrize('field,value',[('source_version','4.0.0'),('source_tool','other'),('source_sha256','0'*64),('coordinate_system','0-based-half-open'),('database_version','unknown'),('sample_id',' '),('scientific_hold','GO')])
def test_bad_metadata(bundle,field,value):
    editmeta(bundle,**{field:value});e,r=run(bundle);assert e is None and not r['valid']

@pytest.mark.parametrize('column,value',[('Start','0'),('Start','91'),('Stop','101'),('Start','NA'),('Start','1.0'),('Strand','?'),('Contig id','SYN_C1_alias'),('Element symbol','NA'),('Type','IS'),('Element symbol',' SYN_SYMBOL')])
def test_invalid_rows(bundle,column,value):
    editrow(bundle,column,value);e,r=run(bundle);assert e is None and not r['valid']

@pytest.mark.parametrize('method,status',[('PARTIALP','partial'),('PARTIAL_CONTIG_ENDX','partial'),('HMM','ambiguous'),('FUTURE_METHOD','ambiguous'),('PARTIAL_FUTURE','ambiguous'),('INTERNAL_STOP','ambiguous')])
def test_unresolved_not_absence(bundle,method,status):
    editrow(bundle,'Method',method);e,r=run(bundle);assert r['valid'];assert e['observations'][0]['evidence_status']==status

@pytest.mark.parametrize('text',['contig_id\tlength\nSYN_C1\t100\nSYN_C1\t100\n','contig_id\tlength\nSYN_C1\t0\n','contig_id\tlength\n','contig_id\tlength\n SYN_C1\t100\n'])
def test_contig_ambiguity(bundle,text):
    (bundle/'contigs.tsv').write_text(text);assert not run(bundle)[1]['valid']

@pytest.mark.parametrize('name,text',[('metadata.json','{}'),('metadata.json','{"a":1,"a":2}'),('metadata.json','[]'),('annotations.tsv','wrong\theader\n'),('metadata.json','{invalid')])
def test_malformed(bundle,name,text):
    (bundle/name).write_text(text);assert not run(bundle)[1]['valid']

def test_empty_not_negative(bundle):
    p=bundle/'annotations.tsv';p.write_text(p.read_text().splitlines()[0]+'\n');editmeta(bundle,source_sha256=hashlib.sha256(p.read_bytes()).hexdigest())
    e,r=run(bundle);assert r['valid'] and not e['observations'];assert 'not evidence of biological absence' in r['warnings'][0]

def test_duplicate_row(bundle):
    p=bundle/'annotations.tsv';p.write_text(p.read_text()+p.read_text().splitlines()[1]+'\n');editmeta(bundle,source_sha256=hashlib.sha256(p.read_bytes()).hexdigest());assert not run(bundle)[1]['valid']

def test_cli_exclusive_failure_receipt(bundle):
    args=['import-amrfinder','--input',str(bundle/'annotations.tsv'),'--metadata',str(bundle/'metadata.json'),'--contigs',str(bundle/'contigs.tsv'),'--output-dir',str(bundle/'out')]
    assert main(args)==0
    assert json.loads((bundle/'out/receipt.json').read_text())['valid']
    with pytest.raises(SystemExit):main(args)
    editmeta(bundle,source_sha256='bad');args[-1]=str(bundle/'failed');assert main(args)==1
    assert (bundle/'failed/receipt.json').exists() and not (bundle/'failed/evidence.json').exists()

def test_no_network_or_subprocess(bundle,monkeypatch):
    import socket,subprocess
    def forbidden(*a,**k):raise AssertionError('external operation')
    monkeypatch.setattr(socket,'socket',forbidden);monkeypatch.setattr(subprocess,'Popen',forbidden)
    assert run(bundle)[1]['valid']
