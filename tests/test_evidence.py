import copy
import hashlib
import json
from pathlib import Path
import socket
from unittest.mock import patch
import pytest
from resistarch.evidence import inspect_evidence
from resistarch.cli import main

EXAMPLE = Path(__file__).resolve().parents[1]/'examples/synthetic_evidence.json'


@pytest.fixture
def evidence(tmp_path):
    p=tmp_path/'evidence.json'; p.write_bytes(EXAMPLE.read_bytes()); return p


def write(path,edit):
    obj=json.loads(path.read_text()); edit(obj); path.write_text(json.dumps(obj))


def codes(report): return {e['code'] for e in report['errors']}


def test_preserves_hold_inputs_and_provenance_without_network(evidence):
    before=evidence.read_bytes()
    with patch.object(socket,'create_connection',side_effect=AssertionError('no network')):
        report=inspect_evidence(evidence)
    assert report['valid']
    assert report['scientific_hold']=='HOLD'
    assert report['biological_validation']=='NOT_ASSESSED'
    assert report['phenotype_prediction']=='NOT_PERFORMED'
    assert report['summary']['records']==2
    assert report['input_sha256']==hashlib.sha256(before).hexdigest()
    assert evidence.read_bytes()==before
    assert inspect_evidence(evidence)==report


@pytest.mark.parametrize('field,value,code', [
    ('start',True,'invalid_coordinates'),('start',0,'invalid_coordinates'),
    ('end',1,'invalid_coordinates'),('start',None,'invalid_coordinates'),
    ('strand','forward','strand'),('evidence_status','absent','invalid_status'),
    ('feature_kind','resistant','feature_kind'),('sample_id','','blank_identifier'),
    ('contig_id',None,'invalid_coordinates'),('contig_id',[],'invalid_coordinates'),
])
def test_rejects_ambiguous_or_malformed_fields(evidence,field,value,code):
    write(evidence,lambda d:d['observations'][0].update({field:value}))
    report=inspect_evidence(evidence)
    assert not report['valid'] and code in codes(report)
    assert report['scientific_hold']=='HOLD'


def test_duplicate_evidence_is_not_silently_deduplicated(evidence):
    write(evidence,lambda d:d['observations'].append(copy.deepcopy(d['observations'][0])))
    report=inspect_evidence(evidence)
    assert 'duplicate_evidence_id' in codes(report) and report['summary']['records']==3


def test_empty_records_are_not_biological_absence(evidence):
    write(evidence,lambda d:d.update(observations=[]))
    report=inspect_evidence(evidence)
    assert report['valid']
    assert report['warnings'][0]['code']=='no_records_supplied'
    assert report['biological_validation']=='NOT_ASSESSED'


@pytest.mark.parametrize('change,code', [
    ({'schema_version':True},'unsupported_schema'),({'scientific_hold':'CLEARED'},'invalid_hold'),
    ({'observations':{}},'invalid_observations'),({'observations':[None]},'invalid_row'),
    ({'provenance':None},'missing_provenance'),({'resistance_prediction':True},'unknown_fields'),
])
def test_fail_closed_on_unsupported_claims_and_types(evidence,change,code):
    write(evidence,lambda d:d.update(change))
    report=inspect_evidence(evidence)
    assert not report['valid'] and code in codes(report)
    assert report['biological_validation']=='NOT_ASSESSED'


@pytest.mark.parametrize('content',['{','[]','{"schema_version":1,"schema_version":2}','{"schema_version":NaN}'])
def test_bad_json_returns_failure(evidence,content):
    evidence.write_text(content)
    assert not inspect_evidence(evidence)['valid']


def test_provenance_coordinate_and_digest_contract(evidence):
    write(evidence,lambda d:d['provenance'].update(coordinate_system='0-based',source_sha256='bad'))
    report=inspect_evidence(evidence)
    assert {'coordinate_system','invalid_source_hash'} <= codes(report)


def test_cli_failures_never_replace_reports_or_inputs(evidence,tmp_path,capsys):
    out=tmp_path/'report.json'; args=['inspect','--input',str(evidence),'--out',str(out)]
    assert main(args)==0
    assert 'HOLD' in capsys.readouterr().out
    before=out.read_bytes()
    with pytest.raises(SystemExit) as exc: main(args)
    assert exc.value.code==2 and out.read_bytes()==before
    args[-1]=str(evidence); before=evidence.read_bytes()
    with pytest.raises(SystemExit): main(args)
    assert evidence.read_bytes()==before
    args[-1]=str(tmp_path/'bad.json'); evidence.write_text('{')
    assert main(args)==1
    assert not json.loads(Path(args[-1]).read_text())['valid']


def test_nonexistent_input_produces_failure_receipt(tmp_path):
    out=tmp_path/'report.json'
    assert main(['inspect','--input',str(tmp_path/'absent.json'),'--out',str(out)])==1
    assert json.loads(out.read_text())['errors'][0]['code']=='invalid_input'
