"""Offline import of the explicitly supported AMRFinderPlus 4.2.7 table."""
import csv
import hashlib
import io
import json
from pathlib import Path
from .evidence import _object, _constant

HEADER = "Protein id|Contig id|Start|Stop|Strand|Element symbol|Element name|Scope|Type|Subtype|Class|Subclass|Method|Target length|Reference sequence length|% Coverage of reference|% Identity to reference|Alignment length|Closest reference accession|Closest reference name|HMM accession|HMM description".split('|')
METHODS = {'HMM', 'INTERNAL_STOP', 'INTERNAL_STOPX', 'INTERNAL_STOPP'} | {a+b for a in ('ALLELE','EXACT','BLAST','PARTIAL','PARTIAL_CONTIG_END','POINT') for b in ('X','P','N')}


def import_amrfinder(table, metadata, contigs):
    """Return evidence and receipt. Never execute tools or follow metadata paths."""
    receipt = dict(valid=False, errors=[], scientific_hold='NOT_ASSESSED',
                   biological_validation='NOT_ASSESSED', phenotype_prediction='NOT_PERFORMED',
                   adapter='amrfinder-4.2.7-v1', input_hashes={}, source_rows=[], warnings=[])
    evidence = None
    try:
        raw = {}
        for name, path in [('annotation',table),('metadata',metadata),('contigs',contigs)]:
            raw[name] = Path(path).read_bytes()
            receipt['input_hashes'][name] = hashlib.sha256(raw[name]).hexdigest()
        meta = json.loads(raw['metadata'].decode('utf8'), object_pairs_hook=_object, parse_constant=_constant)
        required = {'source_tool','source_version','database_version','source_sha256','coordinate_system','sample_id','scientific_hold'}
        if not isinstance(meta, dict) or set(meta) != required:
            raise ValueError('metadata: supply exactly the documented fields')
        if any(not isinstance(v,str) or not v.strip() or v != v.strip() for v in meta.values()):
            raise ValueError('metadata: require nonblank exact strings without surrounding whitespace')
        if meta['scientific_hold'] not in ('HOLD','NOT_ASSESSED'):
            raise ValueError('metadata: scientific HOLD cannot be cleared')
        receipt['scientific_hold'] = meta['scientific_hold']
        if meta['source_tool'] != 'AMRFinderPlus' or meta['source_version'] != '4.2.7':
            raise ValueError('unsupported tool/version: only AMRFinderPlus 4.2.7 is supported')
        if meta['database_version'].lower() in ('unknown','na','none'):
            raise ValueError('metadata: database version must be supplied')
        if meta['coordinate_system'] != '1-based-inclusive':
            raise ValueError('incompatible coordinates: require declared 1-based-inclusive; no conversion or swapping')
        if meta['source_sha256'] != receipt['input_hashes']['annotation']:
            raise ValueError('annotation SHA256 mismatch: check source artifact and metadata')
        lengths = {}
        cr = csv.reader(io.StringIO(raw['contigs'].decode('utf8')), delimiter='\t', strict=True)
        if next(cr, None) != ['contig_id','length']:
            raise ValueError('contigs: require contig_id and length TSV header')
        for row in cr:
            if len(row)!=2 or not row[0] or row[0]!=row[0].strip() or row[0] in ('NA','-') or row[0] in lengths:
                raise ValueError('contigs: duplicate, missing or ambiguous exact identifier')
            if not row[1].isascii() or not row[1].isdigit() or int(row[1])<1:
                raise ValueError('contigs: require positive integer lengths')
            lengths[row[0]]=int(row[1])
        reader = csv.reader(io.StringIO(raw['annotation'].decode('utf8')), delimiter='\t', strict=True)
        header = next(reader,None)
        if header not in (HEADER, HEADER+['Hierarchy node']):
            raise ValueError('unsupported table header: supply the documented 4.2.7 coordinate-bearing TSV')
        rows=[]; seen=set()
        for number, values in enumerate(reader,2):
            if len(values)!=len(header) or any(not v or v!=v.strip() for v in values):
                raise ValueError(f'row {number}: malformed/missing field; use upstream NA for unavailable values')
            r=dict(zip(header,values))
            if tuple(values) in seen:
                raise ValueError(f'row {number}: duplicate annotation; no silent deduplication')
            seen.add(tuple(values))
            if r['Contig id'] not in lengths:
                raise ValueError(f'row {number}: missing exact contig identifier/length; aliases are not resolved')
            if any(not r[k].isascii() or not r[k].isdigit() for k in ('Start','Stop')):
                raise ValueError(f'row {number}: missing or noninteger coordinates are unresolved, not absence; import refused')
            start,end=int(r['Start']),int(r['Stop'])
            if not 1<=start<=end<=lengths[r['Contig id']] or r['Strand'] not in ('+','-'):
                raise ValueError(f'row {number}: incompatible coordinates/strand or out of bounds; no automatic swapping')
            if r['Element symbol'] in ('NA','-') or r['Type'] not in ('AMR','STRESS','VIRULENCE'):
                raise ValueError(f'row {number}: unresolved symbol or unsupported annotation category')
            method=r['Method']
            status='partial' if method in METHODS and method.startswith('PARTIAL') else ('observed' if method in METHODS and method not in ('HMM','INTERNAL_STOP','INTERNAL_STOPX','INTERNAL_STOPP') else 'ambiguous')
            eid=f'amrfinder:row:{number}'
            rows.append(dict(evidence_id=eid,sample_id=meta['sample_id'],contig_id=r['Contig id'],start=start,end=end,strand=r['Strand'],feature_kind='AMR' if r['Type']=='AMR' else 'other',label=r['Element symbol'],evidence_status=status))
            receipt['source_rows'].append(dict(evidence_id=eid,line=number,fields=r))
        evidence=dict(schema_version=1,scientific_hold=meta['scientific_hold'],provenance={k:meta[k] for k in ('source_tool','source_version','database_version','source_sha256','coordinate_system')},observations=rows)
        receipt['valid']=True
        receipt['records']=len(rows)
        receipt['coordinate_validation']='bounds_checked_against_supplied_lengths_only'
        if not rows: receipt['warnings'].append('no_records_supplied; not evidence of biological absence')
        receipt['warnings'].append('tool/database versions and contig lengths are declarations; artifact integrity is not biological correctness')
    except (OSError, ValueError, TypeError, csv.Error, RecursionError) as exc:
        receipt['errors'].append(str(exc))
        receipt['source_rows']=[]
    return evidence, receipt
