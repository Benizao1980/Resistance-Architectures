"""Descriptive output oracles, duplicate protection and installed-CLI contracts."""
import csv
import json
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
import pytest
from resistarch.reporting import summarize, write_report

EXAMPLE=Path(__file__).resolve().parents[1]/'examples/reporting'

@pytest.fixture
def bundle(tmp_path):
    for name in ('evidence.json','samples.tsv'):
        (tmp_path/name).write_bytes((EXAMPLE/name).read_bytes())
    return tmp_path

def test_independent_counts(bundle):
    data,r=summarize([bundle/'evidence.json'],bundle/'samples.tsv')
    assert r['valid'] and r['scientific_hold']=='HOLD'
    assert r['records']==5 and r['cohort_isolates']==3
    assert r['unresolved_location_records']==2
    assert data['isolates']==[
      dict(sample_id='SYN_A',inventory_state='records_supplied',records=3,observed=1,partial=1,ambiguous=1,not_assessed=0,unresolved_location_records=1),
      dict(sample_id='SYN_B',inventory_state='records_supplied',records=2,observed=1,partial=0,ambiguous=0,not_assessed=1,unresolved_location_records=1),
      dict(sample_id='SYN_C',inventory_state='no_records_supplied',records=0,observed=0,partial=0,ambiguous=0,not_assessed=0,unresolved_location_records=0)]
    assert sum(x['records'] for x in data['cohort'])==5
    assert all('prevalence' not in x for x in data['cohort'])

def test_deterministic_tsv_svg_and_input_preservation(bundle):
    original=(bundle/'evidence.json').read_bytes()
    for directory in ('one','two'):assert write_report([bundle/'evidence.json'],bundle/'samples.tsv',bundle/directory,True)['valid']
    for p in (bundle/'one').iterdir():assert p.read_bytes()==(bundle/'two'/p.name).read_bytes()
    assert (bundle/'evidence.json').read_bytes()==original
    records=list(csv.DictReader((bundle/'one/records.tsv').open(),delimiter='\t'))
    assert len(records)==5 and records[2]['start']==''
    svg=(bundle/'one/inventory.svg').read_text();ET.fromstring(svg)
    assert 'no records supplied' in svg and '<image' not in svg and '180mm' in svg
    with pytest.raises(FileExistsError):write_report([bundle/'evidence.json'],bundle/'samples.tsv',bundle/'one')

@pytest.mark.parametrize('roster',['sample_id\nSYN_A\nSYN_A\n','sample_id\n SYN_A\n','sample_id\n','wrong\nSYN_A\n','sample_id\nSYN_A\n'])
def test_bad_roster_or_unmatched_ids(bundle,roster):
    (bundle/'samples.tsv').write_text(roster);data,r=summarize([bundle/'evidence.json'],bundle/'samples.tsv');assert data is None and not r['valid']

def test_repeated_artifact_and_crossfile_ids(bundle):
    f=bundle/'evidence.json';assert not summarize([f,f],bundle/'samples.tsv')[1]['valid']
    d=json.loads(f.read_text());d['provenance']['database_version']='different';g=bundle/'second.json';g.write_text(json.dumps(d))
    assert not summarize([f,g],bundle/'samples.tsv')[1]['valid']

def test_invalid_snapshot_failure_receipt(bundle):
    (bundle/'evidence.json').write_text('{invalid')
    r=write_report([bundle/'evidence.json'],bundle/'samples.tsv',bundle/'bad',True)
    assert not r['valid'] and [p.name for p in (bundle/'bad').iterdir()]==['receipt.json']

def test_empty_not_negative(bundle):
    f=bundle/'evidence.json';d=json.loads(f.read_text());d['observations']=[];f.write_text(json.dumps(d))
    data,r=summarize([f],bundle/'samples.tsv');assert r['valid'];assert r['isolates_without_supplied_records']==3
    assert all(row['inventory_state']=='no_records_supplied' for row in data['isolates'])

def test_unlocated_observed_refused(bundle):
    f=bundle/'evidence.json';d=json.loads(f.read_text());d['observations'][2]['evidence_status']='observed';f.write_text(json.dumps(d));assert not summarize([f],bundle/'samples.tsv')[1]['valid']

def test_source_order_independence(bundle):
    f=bundle/'evidence.json';d=json.loads(f.read_text());a=dict(d);b=dict(d);a['observations']=d['observations'][:3];b['observations']=d['observations'][3:]
    f.write_text(json.dumps(a));g=bundle/'second.json';g.write_text(json.dumps(b))
    assert summarize([f,g],bundle/'samples.tsv')==summarize([g,f],bundle/'samples.tsv')

def test_xml_escaping(bundle):
    f=bundle/'evidence.json';d=json.loads(f.read_text());d['observations'][0]['sample_id']='SYN_&<';f.write_text(json.dumps(d));(bundle/'samples.tsv').write_text('sample_id\nSYN_&<\nSYN_A\nSYN_B\n')
    assert write_report([f],bundle/'samples.tsv',bundle/'figure',True)['valid']
    ET.parse(bundle/'figure/inventory.svg')

def test_figure_label_failure_no_partial_tables(bundle):
    f=bundle/'evidence.json';d=json.loads(f.read_text());long='X'*31
    for row in d['observations']:row['sample_id']=long
    f.write_text(json.dumps(d));(bundle/'samples.tsv').write_text('sample_id\n'+long+'\n')
    assert not write_report([f],bundle/'samples.tsv',bundle/'figure',True)['valid']
    assert [p.name for p in (bundle/'figure').iterdir()]==['receipt.json']
    assert write_report([f],bundle/'samples.tsv',bundle/'tables')['valid']

def test_installed_cli_outside_checkout(tmp_path):
    result=subprocess.run([sys.executable,'-m','resistarch','report','--input',str(EXAMPLE/'evidence.json'),'--samples',str(EXAMPLE/'samples.tsv'),'--output-dir',str(tmp_path/'out'),'--figure'],cwd=tmp_path,text=True,capture_output=True)
    assert result.returncode==0,result.stderr
    r=json.loads((tmp_path/'out/receipt.json').read_text());assert r['records']==5 and r['scientific_hold']=='HOLD'


def test_xml_invalid_control_refused(bundle):
    f=bundle/'evidence.json';d=json.loads(f.read_text())
    for row in d['observations']:row['sample_id']='SYN_\x01'
    f.write_text(json.dumps(d));(bundle/'samples.tsv').write_text('sample_id\nSYN_\x01\n')
    assert not write_report([f],bundle/'samples.tsv',bundle/'invalid_xml',True)['valid']
