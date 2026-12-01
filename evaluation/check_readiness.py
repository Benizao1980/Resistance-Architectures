"""Offline declared-manifest gate, not dataset verification or analysis."""
import json
import re
import sys
from pathlib import Path

FIELDS = {'sample_id','species','assembly_accession_version','assembly_sha256',
          'annotation_sha256','contig_lengths_sha256','oracle_sha256','source_url',
          'source_version','database_version','license','permission_evidence',
          'rights_review','oracle_review','second_reviewer'}
SPECIES = {'Acinetobacter baumannii','Klebsiella pneumoniae'}


def check(data):
    errors=[]
    if not isinstance(data,dict) or set(data)!={'schema_version','entries'} or type(data.get('schema_version')) is not int or data['schema_version']!=1:
        return ['require schema_version=1 and entries only']
    rows=data['entries']
    if not isinstance(rows,list) or not 2<=len(rows)<=12:
        return ['require 2..12 entries covering both species']
    seen=set(); species=set()
    for i,row in enumerate(rows):
        if not isinstance(row,dict) or set(row)!=FIELDS:
            errors.append(f'entry {i}: incomplete/unknown fields');continue
        if any(not isinstance(v,str) or not v.strip() or v.upper() in ('REQUIRED','UNKNOWN','PENDING') for v in row.values()):
            errors.append(f'entry {i}: unresolved manifest values');continue
        if row['sample_id'] in seen: errors.append(f'entry {i}: duplicate sample ID')
        seen.add(row['sample_id']);species.add(row['species'])
        if row['species'] not in SPECIES or row['source_version']!='4.2.7':
            errors.append(f'entry {i}: incompatible species/version')
        if not re.fullmatch(r'GC[AF]_[0-9]+[.][0-9]+',row['assembly_accession_version']):
            errors.append(f'entry {i}: require exact assembly accession.version')
        for name in ('assembly_sha256','annotation_sha256','contig_lengths_sha256','oracle_sha256'):
            if not re.fullmatch(r'[0-9a-f]{64}',row[name]) or len(set(row[name]))==1:
                errors.append(f'entry {i}: invalid/placeholder {name}')
        if row['oracle_review']==row['second_reviewer']:
            errors.append(f'entry {i}: independent second reviewer required')
    if species!=SPECIES: errors.append('both target species required')
    return errors


def main():
    try:
        data=json.loads(Path(sys.argv[1]).read_text());errors=check(data)
    except (OSError,ValueError,IndexError):errors=['supply a readable JSON manifest']
    print(json.dumps(dict(declared_manifest_ready=not errors,errors=errors,
                         file_integrity_verified=False,permission_verified=False,
                         biological_validation='NOT_ASSESSED'),indent=2))
    return bool(errors)

if __name__=='__main__':sys.exit(main())
