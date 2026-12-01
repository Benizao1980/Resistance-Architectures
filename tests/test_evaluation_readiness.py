"""Manifest gates use no empirical genomes, outputs or permissions claims."""
import importlib.util
from pathlib import Path
import pytest

spec=importlib.util.spec_from_file_location('readiness',Path(__file__).resolve().parents[1]/'evaluation/check_readiness.py')
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)


def manifest():
    entries=[]
    for i,species in enumerate(sorted(m.SPECIES)):
        row={k:'synthetic declaration' for k in m.FIELDS}
        row.update(sample_id=f'SYN_{i}',species=species,source_version='4.2.7',assembly_accession_version=f'GCA_00000000{i}.1',oracle_review='synthetic reviewer A',second_reviewer='synthetic reviewer B')
        for key in ('assembly_sha256','annotation_sha256','contig_lengths_sha256','oracle_sha256'):row[key]='0123456789abcdef'*4
        entries.append(row)
    return dict(schema_version=1,entries=entries)


def test_declarations_are_only_declarations():assert m.check(manifest())==[]

@pytest.mark.parametrize('field,value',[('source_version','3.12.8'),('species','other'),('annotation_sha256','0'*64),('license','UNKNOWN'),('assembly_accession_version','GCA_123'),('second_reviewer','synthetic reviewer A')])
def test_unresolved_manifest_fails(field,value):
    d=manifest();d['entries'][0][field]=value;assert m.check(d)

@pytest.mark.parametrize('data',[{},[],{'schema_version':True,'entries':[]},{'schema_version':1,'entries':[]}])
def test_malformed_manifest(data):assert m.check(data)
