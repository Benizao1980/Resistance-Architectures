"""Versioned normalized evidence QC. Does not infer IS structure or function."""
from __future__ import annotations
from collections import Counter
import hashlib
import json
from pathlib import Path

from . import __version__

ROOT_FIELDS = {'schema_version', 'scientific_hold', 'provenance', 'observations'}
ROW_FIELDS = {'evidence_id', 'sample_id', 'contig_id', 'start', 'end', 'strand',
              'feature_kind', 'label', 'evidence_status'}


def _object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError('Duplicate JSON key')
        result[key] = value
    return result


def _constant(value):
    raise ValueError('Nonfinite JSON constant')


def inspect_evidence(path):
    """Read one explicit local JSON file. No external paths/URIs are followed."""
    try:
        raw = Path(path).read_bytes()
    except OSError:
        raw = None
    return inspect_bytes(raw)


def inspect_bytes(raw):
    """QC an immutable byte snapshot; shared by inspection and reporting."""
    report = dict(report_schema_version=1, software_version=__version__, valid=False,
                  scope='normalized_annotation_format_qc_only', errors=[], warnings=[],
                  input_sha256=None, scientific_hold='NOT_ASSESSED',
                  biological_validation='NOT_ASSESSED', phenotype_prediction='NOT_PERFORMED')
    def error(code, location, action):
        report['errors'].append(dict(code=code, location=location, action=action))
    try:
        if raw is None:
            raise OSError('Unreadable input')
        report['input_sha256'] = hashlib.sha256(raw).hexdigest()
        data = json.loads(raw.decode('utf8'), object_pairs_hook=_object, parse_constant=_constant)
    except (OSError, ValueError, RecursionError) as exc:
        error('invalid_input', 'input', f'Supply readable UTF-8 JSON with unique keys ({type(exc).__name__}).')
        return report
    if not isinstance(data, dict):
        error('invalid_root', 'input', 'Supply a versioned normalized evidence object.')
        return report
    if set(data) - ROOT_FIELDS:
        error('unknown_fields', 'input', 'Use only documented evidence fields; functional claims are not supported.')
    schema = data.get('schema_version')
    if type(schema) is not int or schema not in (1, 2):
        error('unsupported_schema', 'schema_version', 'Use integer schema_version=1 or opt-in schema_version=2 with wraps_origin.')
    hold = data.get('scientific_hold')
    if hold not in ('HOLD', 'NOT_ASSESSED'):
        error('invalid_hold', 'scientific_hold', 'Declare HOLD or NOT_ASSESSED; this software cannot clear a scientific HOLD.')
    else:
        report['scientific_hold'] = hold
    provenance = data.get('provenance')
    allowed = {'source_tool', 'source_version', 'database_version', 'source_sha256', 'coordinate_system'}
    if not isinstance(provenance, dict):
        error('missing_provenance', 'provenance', 'Supply source tool/version, database version, source hash and coordinate system.')
    else:
        if set(provenance) - allowed:
            error('unknown_provenance', 'provenance', 'Use documented provenance fields; no additional files are opened.')
        for key in allowed:
            if not isinstance(provenance.get(key), str) or not provenance[key].strip():
                error('missing_provenance', 'provenance.'+key, 'Supply a nonblank declaration; use unknown when honestly unavailable.')
        source_hash = provenance.get('source_sha256')
        if isinstance(source_hash, str) and (len(source_hash) != 64 or any(c not in '0123456789abcdefABCDEF' for c in source_hash)):
            error('invalid_source_hash', 'provenance.source_sha256', 'Supply SHA256 hex of the source annotation artifact; its bytes are not verified by this command.')
        if provenance.get('coordinate_system') != '1-based-inclusive':
            error('coordinate_system', 'provenance.coordinate_system', 'Normalize coordinates explicitly to 1-based-inclusive before inspection.')
        report['declared_provenance'] = provenance
        if any(provenance.get(k) == 'unknown' for k in ('source_tool','source_version','database_version')):
            report['warnings'].append(dict(code='incomplete_provenance', action='Recover provenance before any scientific validation claim.'))
    rows = data.get('observations')
    if not isinstance(rows, list):
        error('invalid_observations', 'observations', 'Supply an array; an empty array means no records supplied, not biological absence.')
        return report
    seen = set(); statuses = Counter()
    for i, row in enumerate(rows):
        location = f'observations[{i}]'
        if not isinstance(row, dict):
            error('invalid_row', location, 'Supply an observation object.'); continue
        if set(row) != (ROW_FIELDS | {'wraps_origin'} if schema == 2 else ROW_FIELDS):
            error('row_fields', location, 'Supply all documented observation fields and no additional claims.')
        for field in ('evidence_id','sample_id','label'):
            if not isinstance(row.get(field), str) or not row[field].strip():
                error('blank_identifier', location+'.'+field, 'Supply a nonblank string; IDs are never guessed or repaired.')
        identity = row.get('evidence_id')
        if isinstance(identity, str):
            if identity in seen: error('duplicate_evidence_id', location, 'Keep unique evidence IDs; do not silently deduplicate annotations.')
            seen.add(identity)
        status = row.get('evidence_status')
        if status not in ('observed','partial','ambiguous','not_assessed'):
            error('invalid_status', location+'.evidence_status', 'Use observed/partial/ambiguous/not_assessed, never inferred absence or function.')
        else: statuses[status] += 1
        if row.get('feature_kind') not in ('IS','AMR','other'):
            error('feature_kind', location, 'Use IS, AMR or other as a supplied annotation category, not a phenotype.')
        if row.get('strand') not in ('+','-','unknown'):
            error('strand', location, 'Use +, - or unknown; no orientation is inferred.')
        wrap = row.get('wraps_origin', False)
        if schema == 2 and type(wrap) is not bool:
            error('invalid_origin_wrap', location, 'Schema 2 requires boolean wraps_origin on every observation.')
        start, end, contig = row.get('start'), row.get('end'), row.get('contig_id')
        if start is None and end is None:
            if wrap is not False:error('invalid_origin_wrap', location, 'Unlocated evidence cannot declare an origin wrap.')
            if contig is not None and (not isinstance(contig,str) or not contig.strip()):
                error('contig_id', location, 'Supply a nonblank contig ID or null.')
            if status == 'observed':
                error('missing_coordinates', location, 'Observed located evidence needs coordinates; use an explicit unresolved status otherwise.')
        elif (type(start) is not int or type(end) is not int or start < 1 or end < 1
              or (start > end and not (schema == 2 and wrap is True))
              or (start <= end and wrap is not False)
              or not isinstance(contig,str) or not contig.strip()):
            error('invalid_coordinates', location, 'Require positive integer endpoints and a contig ID; schema 1 requires start <= end. Schema 2 start > end requires wraps_origin=true and verified circular context for geometry. Never swap endpoints.')
    report['summary'] = dict(records=len(rows), supplied_status_counts=dict(sorted(statuses.items())),
                             count_semantics='annotation records, not physical or functional IS copies')
    if not rows:
        report['warnings'].append(dict(code='no_records_supplied', action='Do not interpret an empty file as a completed negative screen.'))
    report['valid'] = not report['errors']
    return report
