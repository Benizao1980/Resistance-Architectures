"""Deterministic descriptive inventories, never absence or phenotype inference."""
import csv
import hashlib
import io
import json
from collections import Counter
from pathlib import Path
from xml.sax.saxutils import escape
from . import __version__
from .evidence import inspect_bytes, _object, _constant

STATUSES = ('observed', 'partial', 'ambiguous', 'not_assessed')
COLORS = ('#247b8a', '#d69b40', '#896ca7', '#a5adb5')


def summarize(inputs, samples):
    """Snapshot explicit local inputs. Roster means included IDs, not screened negatives."""
    receipt = dict(valid=False, software_version=__version__, report_schema_version=1,
                   errors=[], warnings=[], sources=[], scientific_hold='NOT_ASSESSED',
                   biological_validation='NOT_ASSESSED', phenotype_prediction='NOT_PERFORMED',
                   count_semantics='annotation records, not physical copies or prevalence')
    try:
        raw = Path(samples).read_bytes()
        receipt['roster_sha256'] = hashlib.sha256(raw).hexdigest()
        reader = csv.reader(io.StringIO(raw.decode('utf8')), delimiter='\t', strict=True)
        if next(reader,None) != ['sample_id']:
            raise ValueError('roster requires one sample_id column')
        roster = set()
        for row in reader:
            if len(row)!=1 or not row[0] or row[0]!=row[0].strip() or row[0] in roster:
                raise ValueError('roster IDs must be nonblank, unique and exact without surrounding whitespace')
            roster.add(row[0])
        if not roster: raise ValueError('supply a nonempty explicit cohort roster')
        if not inputs: raise ValueError('supply at least one normalized evidence file')
        records=[]; seen=set(); hashes=set()
        for path in inputs:
            raw=Path(path).read_bytes(); qc=inspect_bytes(raw)
            if qc['scientific_hold']=='HOLD': receipt['scientific_hold']='HOLD'
            receipt['sources'].append(dict(sha256=qc['input_sha256'],qc=qc))
            if not qc['valid']: raise ValueError('invalid normalized evidence; consult source QC in receipt')
            if qc['input_sha256'] in hashes: raise ValueError('duplicate evidence artifact; no repeated counting')
            hashes.add(qc['input_sha256'])
            data=json.loads(raw.decode('utf8'),object_pairs_hook=_object,parse_constant=_constant)
            for row in data['observations']:
                sample=row['sample_id']
                if sample not in roster: raise ValueError('annotation sample ID not in exact cohort roster')
                key=(sample,row['evidence_id'])
                if key in seen: raise ValueError('duplicate sample/evidence ID across inputs; resolve explicitly')
                seen.add(key)
                records.append(dict(row, source_sha256=qc['input_sha256']))
        records.sort(key=lambda r:(r['sample_id'],r['source_sha256'],r['evidence_id']))
        isolates=[]
        for sample in sorted(roster):
            rows=[r for r in records if r['sample_id']==sample]
            counts=Counter(r['evidence_status'] for r in rows)
            isolates.append(dict(sample_id=sample,records=len(rows),
                inventory_state='records_supplied' if rows else 'no_records_supplied',
                unresolved_location_records=sum(r['start'] is None for r in rows),
                **{status:counts[status] for status in STATUSES}))
        groups=Counter((r['feature_kind'],r['label'],r['evidence_status']) for r in records)
        cohort=[dict(feature_kind=k[0],label=k[1],evidence_status=k[2],records=v,
                     isolates_with_records=len({r['sample_id'] for r in records if (r['feature_kind'],r['label'],r['evidence_status'])==k})) for k,v in sorted(groups.items())]
        receipt['sources'].sort(key=lambda x:x['sha256'])
        receipt.update(valid=True,cohort_isolates=len(roster),records=len(records),
                       isolates_without_supplied_records=sum(not r['records'] for r in isolates),
                       unresolved_location_records=sum(r['start'] is None for r in records))
        receipt['warnings'].append('No records supplied does not establish absence or a completed negative screen. Unresolved location counts overlap evidence-status counts.')
        return dict(records=records,isolates=isolates,cohort=cohort),receipt
    except (OSError,ValueError,TypeError,csv.Error,RecursionError) as exc:
        receipt['errors'].append(str(exc))
        return None,receipt


def _tsv(path, fields, rows):
    with path.open('x',encoding='utf8',newline='') as handle:
        writer=csv.DictWriter(handle,fieldnames=fields,delimiter='\t',lineterminator='\n',extrasaction='raise')
        writer.writeheader();writer.writerows(rows)


def svg_inventory(isolates):
    """Editable vector count bars with deterministic journal-sized geometry."""
    width=900; height=190+34*len(isolates); left=290; span=490
    maximum=max(1,max(r['records'] for r in isolates))
    parts=[f'<svg xmlns="http://www.w3.org/2000/svg" width="180mm" height="{height/5:.1f}mm" viewBox="0 0 {width} {height}">',
           '<rect width="100%" height="100%" fill="white"/>',
           '<g font-family="Arial, sans-serif" fill="#263238">',
           '<text x="24" y="30" font-size="20">Annotation evidence inventory</text>',
           '<text x="24" y="53" font-size="13">Supplied records only • not biological absence, copy number or prevalence</text>']
    for j,(status,color) in enumerate(zip(STATUSES,COLORS)):
        x=24+j*205
        parts.extend([f'<rect x="{x}" y="72" width="12" height="12" fill="{color}"/>',f'<text x="{x+18}" y="83" font-size="14">{status.replace("_"," ")}</text>'])
    for i,row in enumerate(isolates):
        y=112+i*34; label=row['sample_id']
        # No truncation/aliasing: long labels wrap in the label column.
        chunks=[label[n:n+30] for n in range(0,len(label),30)]
        if any(ord(c)<32 or 0xD800<=ord(c)<=0xDFFF or ord(c) in (0xFFFE,0xFFFF) for c in label):
            raise ValueError('figure label contains characters incompatible with XML; use tables')
        if len(chunks)>1:
            raise ValueError('figure label exceeds 30 characters; use tables or explicit approved display labels (never silently truncate)')
        parts.append(f'<text x="24" y="{y+15}" font-size="14">{escape(label)}</text>')
        offset=0
        for status,color in zip(STATUSES,COLORS):
            w=span*row[status]/maximum
            if w: parts.append(f'<rect x="{left+offset:.3f}" y="{y}" width="{w:.3f}" height="20" fill="{color}"/>')
            offset+=w
        note=str(row['records']) if row['records'] else 'no records supplied'
        parts.append(f'<text x="{left+offset+8:.3f}" y="{y+15}" font-size="13">{note}</text>')
    axis=120+34*len(isolates)
    parts.extend([f'<path d="M {left} {axis} H {left+span}" fill="none" stroke="#53646b"/>',
        f'<text x="{left}" y="{axis+20}" font-size="12">0</text>',
        f'<text x="{left+span}" y="{axis+20}" text-anchor="end" font-size="12">{maximum}</text>',
        f'<text x="{left+span/2}" y="{axis+40}" text-anchor="middle" font-size="14">Annotation records</text>', '</g></svg>'])
    return '\n'.join(parts)+'\n'


def write_report(inputs,samples,output,figure=False):
    """Exclusive output directory; failures retain a machine-readable receipt."""
    directory=Path(output);directory.mkdir()
    data,receipt=summarize(inputs,samples)
    if data is not None:
        try:
            svg=svg_inventory(data['isolates']) if figure else None
            _tsv(directory/'records.tsv',['sample_id','evidence_id','source_sha256','contig_id','start','end','strand','feature_kind','label','evidence_status'] + (['wraps_origin'] if any('wraps_origin' in r for r in data['records']) else []),data['records'])
            _tsv(directory/'isolates.tsv',['sample_id','inventory_state','records',*STATUSES,'unresolved_location_records'],data['isolates'])
            _tsv(directory/'cohort.tsv',['feature_kind','label','evidence_status','records','isolates_with_records'],data['cohort'])
            if svg is not None: (directory/'inventory.svg').write_text(svg,encoding='utf8')
        except ValueError as exc:
            receipt['valid']=False;receipt['errors'].append(str(exc))
        if receipt['valid']:
            receipt['output_sha256']={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(directory.iterdir())}
    (directory/'receipt.json').write_text(json.dumps(receipt,indent=2,sort_keys=True)+'\n',encoding='utf8')
    return receipt
