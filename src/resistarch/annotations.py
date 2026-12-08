"""Offline standard-file normalization using optional established parsers only."""
import hashlib
import io
import json
import math
from pathlib import Path
import tempfile
import warnings
from . import __version__
from .evidence import inspect_bytes
from .spatial import _json


def _dump(data):
    return (json.dumps(data,indent=2,sort_keys=True,ensure_ascii=False)+'\n').encode()


def _sha(raw):return hashlib.sha256(raw).hexdigest()


def _text(value):
    if not isinstance(value,str) or not value or value!=value.strip() or any(ord(c)<32 or 0xD800<=ord(c)<=0xDFFF for c in value):
        raise ValueError('supply exact nonblank identifiers/declarations without control characters')
    return value


def _snapshot(path):
    p=Path(path)
    if p.stat().st_size>20000000:raise ValueError('annotation/sequence input exceeds20MB')
    return p.read_bytes()


def _sequence_records(raw,SeqIO):
    records={}
    for r in SeqIO.parse(io.StringIO(raw.decode('utf8')),'fasta'):
        _text(r.id)
        sequence=str(r.seq).upper()
        if r.id in records or not sequence or any(c not in 'ACGTRYSWKMBDHVN' for c in sequence):
            raise ValueError('duplicate sequence ID or empty/invalid nucleotide sequence')
        records[r.id]=sequence
    if not records:raise ValueError('no nucleotide sequences supplied')
    return records


def _resolved_topology(declared,override):
    if declared not in ('linear','circular','unknown'):raise ValueError('unsupported source topology')
    if override!='unknown' and declared!='unknown' and override!=declared:raise ValueError('explicit topology contradicts source declaration')
    return declared if declared!='unknown' else override


def _genbank(raw,SeqIO,override):
    from Bio.SeqFeature import ExactPosition
    sequences={};records=[];features=[]
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter('always')
        parsed=list(SeqIO.parse(io.StringIO(raw.decode('utf8')),'genbank'))
    if caught:raise ValueError('GenBank parser warnings require source review: '+'; '.join(str(w.message) for w in caught))
    for r in parsed:
        _text(r.id);sequence=str(r.seq).upper()
        if r.id in sequences or not sequence or any(c not in 'ACGTRYSWKMBDHVN' for c in sequence):raise ValueError('duplicate GenBank ID or missing/invalid nucleotide sequence')
        sequences[r.id]=sequence
        declared=r.annotations.get('topology','unknown')
        topology=_resolved_topology(declared,override)
        records.append(dict(id=r.id,name=r.name,description=r.description,dbxrefs=r.dbxrefs,source_topology=declared,topology=topology,
                            molecule_type=r.annotations.get('molecule_type'),accessions=r.annotations.get('accessions',[]),sequence_version=r.annotations.get('sequence_version')))
        for feature in r.features:
            loc=feature.location;parts=[];reason=None
            if loc is None:reason='missing_location'
            else:
                for part in loc.parts:
                    parts.append(dict(start=str(part.start),end=str(part.end),start_type=type(part.start).__name__,end_type=type(part.end).__name__,strand=part.strand,ref=part.ref,ref_db=part.ref_db))
                if any(part.ref or part.ref_db for part in loc.parts):reason='remote_location_not_supported'
                elif any(not isinstance(part.start,ExactPosition) or not isinstance(part.end,ExactPosition) for part in loc.parts):reason='fuzzy_location_retained_not_coerced'
                elif loc.strand not in (-1,1,None,0):reason='unsupported_location_strand'
            interval=None
            if reason is None:
                native=[(int(part.start)+1,int(part.end)) for part in loc.parts]
                if any(not 1<=s<=e<=len(sequence) for s,e in native):raise ValueError('GenBank location outside source sequence')
                if len(native)==1:interval=(*native[0],False)
                elif len(native)==2 and getattr(loc,'operator',None)=='join':
                    low,high=sorted(native)
                    if low[0]==1 and high[1]==len(sequence) and low[1]<high[0] and topology=='circular' and len({part.strand for part in loc.parts})==1:
                        expected_order=[high,low] if loc.strand==1 else [low,high] if loc.strand==-1 else None
                        if native==expected_order:interval=(high[0],low[1],True)
                        else:reason='non_native_compound_order_retained_not_flattened'
                    else:reason='compound_location_retained_not_flattened'
                else:reason='compound_location_retained_not_flattened'
            features.append(dict(seqid=r.id,type=feature.type,qualifiers={k:list(v) for k,v in feature.qualifiers.items()},
                                 parser_location=str(loc),parser_coordinate_system='0-based-half-open',parts=parts,operator=getattr(loc,'operator',None),
                                 source_id=feature.id,strand=loc.strand if loc is not None else None,interval=interval,unresolved_reason=reason))
    if not sequences:raise ValueError('no GenBank records supplied')
    return sequences,records,features,[]


def _gff3(raw,fasta_raw,SeqIO,override):
    from gffutils.iterators import DataIterator
    from gffutils.constants import dialect
    text=raw.decode('utf8');lines=text.splitlines()
    if not lines or lines[0]!='##gff-version 3':raise ValueError('explicit ##gff-version 3 header required; GTF/GFF2 are not this adapter')
    sequences=_sequence_records(fasta_raw,SeqIO);body=[];raw_rows=[];embedded=None;directives=[]
    for i,line in enumerate(lines):
        if line=='##FASTA':embedded='\n'.join(lines[i+1:])+'\n';break
        body.append(line)
        if line.startswith('##'):directives.append(line)
        if line.startswith('##sequence-region '):
            pieces=line.split()
            if len(pieces)!=4 or pieces[1] not in sequences or pieces[2:]!=['1',str(len(sequences[pieces[1]]))]:
                raise ValueError('supported GFF3 sequence-region must match the full supplied replicon1..length')
        if line and not line.startswith('#'):
            if len(line.split('\t'))!=9:raise ValueError('GFF3 feature requires exactly9tab-separated columns')
            attributes=line.split('\t')[8]
            if attributes!='.' and any('=' not in a or not a.split('=',1)[0] for a in attributes.rstrip(';').split(';')):
                raise ValueError('GFF3 attributes require tag=value entries; parser will not repair dialect')
            raw_rows.append(line)
    if embedded is not None and _sequence_records(embedded.encode(),SeqIO)!=sequences:raise ValueError('embedded GFF3 FASTA does not exactly match supplied FASTA IDs/sequences')
    # The public iterator parses features/attributes; no SQL inference/merging or URL input.
    with tempfile.TemporaryDirectory(prefix='resistarch-gff-') as td:
        snapshot=Path(td)/'snapshot.gff3';snapshot.write_text('\n'.join(body)+'\n',encoding='utf8')
        parsed=[]
        for feature in DataIterator(str(snapshot),dialect=dict(dialect),checklines=0):
            if len(parsed)>=20000:raise ValueError('annotation feature limit20000 exceeded')
            parsed.append(feature)
    if len(parsed)!=len(raw_rows):raise ValueError('GFF3 parser/feature-row count disagreement')
    if len(parsed)>20000:raise ValueError('annotation feature limit20000 exceeded')
    declared={sid:'unknown' for sid in sequences};seen=set();features=[]
    for f,line in zip(parsed,raw_rows):
        if f.seqid not in sequences:raise ValueError('GFF3 seqid not an exact FASTA identifier; no alias guessing')
        attrs={k:list(v) for k,v in f.attributes.items()}
        ids=attrs.get('ID',[])
        if len(ids)>1:raise ValueError('ambiguous multiple GFF3 ID attributes')
        if ids:
            if ids[0] in seen:raise ValueError('repeated/multipart GFF3 ID requires explicit source review; not merged or renamed')
            seen.add(ids[0])
        if type(f.start) is not int or type(f.end) is not int or not 1<=f.start<=f.end:raise ValueError('invalid GFF3 endpoints; minus strand does not reverse coordinate order')
        if f.strand not in ('+','-','.','?') or f.frame not in ('0','1','2','.'):raise ValueError('invalid GFF3 strand/phase')
        if f.score!='.' and not math.isfinite(float(f.score)):raise ValueError('invalid nonfinite GFF3 score')
        values=attrs.get('Is_circular',[])
        if values:
            if f.featuretype!='region' or f.start!=1 or f.end!=len(sequences[f.seqid]) or values not in (['true'],['false']):raise ValueError('Is_circular requires one full-length region and explicit true/false')
            topology='circular' if values==['true'] else 'linear'
            if declared[f.seqid] not in ('unknown',topology):raise ValueError('conflicting GFF3 topology declarations')
            declared[f.seqid]=topology
        features.append(dict(seqid=f.seqid,type=f.featuretype,qualifiers=attrs,source_id=ids[0] if ids else None,source=f.source,score=f.score,phase=f.frame,
                             source_line=line,parser_coordinate_system='1-based-inclusive',parts=[dict(start=f.start,end=f.end,strand=f.strand)],
                             strand={'+':1,'-':-1,'.':None,'?':None}[f.strand],interval=None,unresolved_reason=None))
    records=[dict(id=sid,source_topology=declared[sid],topology=_resolved_topology(declared[sid],override)) for sid in sequences]
    topologies={r['id']:r['topology'] for r in records}
    for feature in features:
        sid=feature['seqid'];L=len(sequences[sid]);part=feature['parts'][0];s,e=part['start'],part['end']
        if s>L:raise ValueError('GFF3 start outside source sequence')
        if e<=L:feature['interval']=(s,e,False)
        elif topologies[sid]=='circular' and e-s+1<=L:feature['interval']=(s,(e-1)%L+1,True)
        else:raise ValueError('GFF3 end beyond sequence needs explicit circular topology and at most one revolution')
        if feature['qualifiers'].get('partial')==['true']:
            feature['unresolved_reason']='partial_source_annotation'
    return sequences,records,features,directives


def import_annotations(input_path,format_name,sample_id,assembly_id,*,fasta_path=None,topology='unknown',role_map=None,
                       source_tool='unknown',source_version='unknown',database_version='unknown',scientific_hold='NOT_ASSESSED',feature_ids=None):
    receipt=dict(valid=False,software_version=__version__,scope='offline_annotation_import_only',errors=[],warnings=[],input_sha256={},
                 biological_validation='NOT_ASSESSED',phenotype_prediction='NOT_PERFORMED',scientific_hold=scientific_hold)
    try:
        from Bio import SeqIO,__version__ as bio_version
        import gffutils
        receipt['parsers']={'biopython':bio_version,'gffutils':gffutils.__version__}
        for value in (sample_id,assembly_id,source_tool,source_version,database_version):_text(value)
        if topology not in ('linear','circular','unknown') or scientific_hold not in ('HOLD','NOT_ASSESSED'):raise ValueError('invalid topology or scientific HOLD declaration')
        raw=_snapshot(input_path);receipt['input_sha256']['annotations']=_sha(raw)
        fasta_raw=_snapshot(fasta_path) if fasta_path is not None else None
        if fasta_raw is not None:receipt['input_sha256']['assembly_fasta']=_sha(fasta_raw)
        roles_raw=_snapshot(role_map) if role_map is not None else None
        if roles_raw is not None:receipt['input_sha256']['role_map']=_sha(roles_raw)
        if format_name=='genbank':
            sequences,records,features,directives=_genbank(raw,SeqIO,topology)
            if fasta_raw is not None and _sequence_records(fasta_raw,SeqIO)!=sequences:raise ValueError('GenBank/external FASTA identity mismatch')
        elif format_name=='gff3':
            if fasta_raw is None:raise ValueError('GFF3 import requires explicitly supplied --assembly-fasta')
            sequences,records,features,directives=_gff3(raw,fasta_raw,SeqIO,topology)
        else:raise ValueError('select genbank or gff3 format')
        if len(features)>20000 or len(sequences)>500:raise ValueError('annotation feature/replicon limit exceeded')
        # A deterministic derived FASTA, never represented as the original file bytes.
        assembly=''.join('>'+sid+'\n'+seq+'\n' for sid,seq in sequences.items()).encode('ascii')
        if len(assembly)>20000000:raise ValueError('derived assembly exceeds20MB')
        assembly_hash=_sha(assembly);contigs=[]
        for record in records:
            sid=record['id'];t=record['topology']
            contigs.append(dict(contig_id=sid,length=len(sequences[sid]),sequence_sha256=_sha(sequences[sid].encode()),topology=t,
                                boundary='known_closed' if t=='circular' else 'unknown',
                                topology_evidence=('Source declaration: '+record['source_topology'] if record['source_topology']!='unknown' else 'User declaration: '+topology)+'; consistency only, no closure inferred'))
        context=dict(schema_version=1,sample_id=sample_id,assembly_accession_version=assembly_id,assembly_sha256=assembly_hash,coordinate_system='1-based-inclusive',contigs=contigs)
        observations=[];exclusions=[]
        all_ids={f'ann{i:06d}' for i in range(1,len(features)+1)}
        selected=set(feature_ids) if feature_ids is not None else all_ids
        if feature_ids is not None and (len(selected)!=len(feature_ids) or selected-all_ids):raise ValueError('feature selection contains duplicate/unknown IDs; use the source-bound inventory')
        for index,f in enumerate(features,1):
            eid=f'ann{index:06d}';f['evidence_id']=eid
            interval=f.pop('interval');reason=f.get('unresolved_reason')
            metadata=f['type'] in ('source','region') and interval==(1,len(sequences[f['seqid']]),False)
            if metadata or eid not in selected:
                f['normalization_state']='replicon_metadata' if metadata else 'not_selected'
                exclusions.append(dict(evidence_id=eid,reason=f['normalization_state']))
                if metadata and feature_ids is not None and eid in selected:raise ValueError('selected whole-replicon source/region is metadata, not a spatial feature')
                continue
            f['normalization_state']='spatial_evidence' if interval is not None else 'unresolved_spatial_evidence'
            if interval is None:start=end=None;wrap=False;status='not_assessed'
            else:
                start,end,wrap=interval
                status='partial' if reason or (format_name=='genbank' and 'partial' in f['qualifiers']) else 'observed'
            label=next((values[0] for key in ('label','Name','gene','locus_tag','product','ID') if (values:=f['qualifiers'].get(key))),f['type'])
            observations.append(dict(evidence_id=eid,sample_id=sample_id,contig_id=f['seqid'],start=start,end=end,strand={1:'+',-1:'-'}.get(f['strand'],'unknown'),
                                     feature_kind='other',label=label,evidence_status=status,wraps_origin=wrap))
        provenance=dict(source_tool=source_tool,source_version=source_version,database_version=database_version,source_sha256=_sha(raw),coordinate_system='1-based-inclusive')
        evidence=dict(schema_version=2,scientific_hold=scientific_hold,provenance=provenance,observations=observations)
        qc=inspect_bytes(_dump(evidence))
        if not qc['valid']:raise ValueError('normalized evidence validation failed: '+str(qc['errors']))
        declaration=_json(roles_raw) if roles_raw is not None else dict(schema_version=1,annotation_sha256=_sha(raw),assembly_sha256=assembly_hash,assignments={})
        if not isinstance(declaration,dict) or set(declaration)!={'schema_version','annotation_sha256','assembly_sha256','assignments'} or type(declaration['schema_version']) is not int or declaration['schema_version']!=1:
            raise ValueError('role map requires schema_version1, annotation_sha256, assembly_sha256 and assignments')
        if declaration['annotation_sha256']!=_sha(raw) or declaration['assembly_sha256']!=assembly_hash:
            raise ValueError('role map annotation/assembly hash mismatch; never reuse ordinal IDs across changed inputs')
        selection=declaration['assignments']
        if not isinstance(selection,dict) or set(selection)-all_ids:raise ValueError('role map contains unknown/ambiguous evidence IDs')
        imported_ids={r['evidence_id'] for r in observations}
        for eid,assignment in selection.items():
            if eid not in imported_ids and (not isinstance(assignment,dict) or assignment.get('role') not in ('unresolved','other')):
                raise ValueError('active role assigned to metadata/unselected feature; selection and roles must agree')
        digest=_sha(_dump(evidence));roles=[]
        for row in observations:
            explicit=selection.get(row['evidence_id'],dict(role='unresolved',provenance='No biological role supplied'))
            if not isinstance(explicit,dict) or set(explicit)!={'role','provenance'} or explicit['role'] not in ('resistance_determinant','mobile_element','other','unresolved'):raise ValueError('role map values require role and provenance')
            _text(explicit['provenance'])
            roles.append(dict(evidence_id=row['evidence_id'],sample_id=sample_id,source_sha256=digest,assembly_sha256=assembly_hash,**explicit))
        if source_tool=='AMRFinderPlus' and any(r['role']=='mobile_element' for r in roles):raise ValueError('AMRFinderPlus alone is not mobile-element evidence')
        inventory=dict(schema_version=1,format=format_name,input_sha256=_sha(raw),records=records,features=features,directives=directives,
                       original_bytes='preserved in supplied input; hash bound, not rewritten',qualifier_semantics='parser-decoded values; raw GFF3 feature lines also retained')
        if not features:receipt['warnings'].append('No feature records supplied; not evidence of biological absence.')
        if 'unknown' in (source_tool,source_version,database_version):receipt['warnings'].append('Annotation tool/version/database provenance is incomplete; not inferred from file format.')
        receipt.update(valid=True,format=format_name,feature_records=len(features),normalized_records=len(observations),exclusions=exclusions,explicit_feature_selection=feature_ids,unresolved_locations=sum(r['start'] is None for r in observations),
                       source_coordinate_system='1-based-inclusive source file; GenBank library locations are0-based-half-open' if format_name=='genbank' else '1-based-inclusive source; explicit circular end-overrun retained in inventory',
                       normalization='GenBank starts+1, ends unchanged; circular parts or GFF3 overruns mapped explicitly, never reverse/rotate sequences',
                       assembly_derivation='deterministic uppercase FASTA with exact parser IDs and unrotated bases; distinct from original file bytes',
                       topology_scope='source/user declaration checked, not independently established',roles_scope='explicit user assignments only; product names never imply roles',normalized_evidence_sha256=digest)
        return dict(assembly=assembly,context=context,evidence=evidence,roles=dict(schema_version=1,roles=roles),inventory=inventory,role_template=dict(schema_version=1,annotation_sha256=_sha(raw),assembly_sha256=assembly_hash,assignments={r['evidence_id']:dict(role='unresolved',provenance='No biological role supplied') for r in observations})),receipt
    except ImportError:
        receipt['errors'].append('Optional parsers unavailable; install resistarch[annotations].')
    except (OSError,ValueError,TypeError,KeyError,UnicodeError,RecursionError) as exc:
        receipt['errors'].append(str(exc))
    return None,receipt


def _write_annotation_report(directory,data,receipt,sample_id):
    """Source catalogue and existing inventory reporter; never adjudicate roles."""
    from .reporting import _tsv,write_report
    evidence_path=directory/'evidence.json'
    observations={row['evidence_id']:row for row in data['evidence']['observations']}
    roles={row['evidence_id']:row['role'] for row in data['roles']['roles']}
    records=[];unresolved=[]
    for feature in data['inventory']['features']:
        eid=feature['evidence_id'];row=observations.get(eid,{})
        records.append(dict(evidence_id=eid,contig_id=feature['seqid'],source_record_id=feature.get('source_id'),
            source_feature_type=feature['type'],normalization_state=feature['normalization_state'],
            evidence_status=row.get('evidence_status'),role=roles.get(eid),start=row.get('start'),end=row.get('end'),
            strand=row.get('strand'),wraps_origin=row.get('wraps_origin'),unresolved_reason=feature.get('unresolved_reason'),
            original_location=feature.get('parser_location'),
            original_parts_json=json.dumps(feature['parts'],sort_keys=True,ensure_ascii=False,separators=(',',':')),
            qualifiers_json=json.dumps(feature['qualifiers'],sort_keys=True,ensure_ascii=False,separators=(',',':')),
            source_line=feature.get('source_line')))
        issues=[]
        if row:
            if row['start'] is None:issues.append(('location_unresolved',feature.get('unresolved_reason') or 'No exact supported interval'))
            if row['evidence_status']!='observed':issues.append(('annotation_'+row['evidence_status'],feature.get('unresolved_reason') or 'Supplied annotation status'))
            if roles[eid]=='unresolved':issues.append(('role_unresolved','No evidence-supported biological role supplied'))
        for issue,detail in issues:unresolved.append(dict(evidence_id=eid,issue=issue,detail=detail))
    _tsv(directory/'source_records.tsv',['evidence_id','contig_id','source_record_id','source_feature_type','normalization_state','evidence_status','role','start','end','strand','wraps_origin','unresolved_reason','original_location','original_parts_json','qualifiers_json','source_line'],records)
    _tsv(directory/'unresolved.tsv',['evidence_id','issue','detail'],unresolved)
    _tsv(directory/'samples.tsv',['sample_id'],[dict(sample_id=sample_id)])
    (directory/'qc.json').write_bytes(_dump(inspect_bytes(evidence_path.read_bytes())))
    report=write_report([evidence_path],directory/'samples.tsv',directory/'report')
    receipt['reporting']=dict(valid=report['valid'],source_feature_records=len(records),issue_rows=len(unresolved),
        records_with_issues=len({row['evidence_id'] for row in unresolved}),issue_semantics='multiple issues can describe one source record; role uncertainty is separate from annotation status')
    if not report['valid']:
        receipt['valid']=False;receipt['errors'].extend(report['errors'])


def write_annotations(output,report=False,**kwargs):
    directory=Path(output);directory.mkdir()
    data,receipt=import_annotations(**kwargs)
    if data is not None:
        (directory/'assembly.fna').write_bytes(data['assembly'])
        for name in ('context','evidence','roles','inventory'):(directory/(name+'.json')).write_bytes(_dump(data[name]))
        (directory/'role-map-template.json').write_bytes(_dump(data['role_template']))
        if report:_write_annotation_report(directory,data,receipt,kwargs['sample_id'])
        receipt['output_sha256']={p.relative_to(directory).as_posix():_sha(p.read_bytes()) for p in sorted(directory.rglob('*')) if p.is_file()}
    (directory/'receipt.json').write_bytes(_dump(receipt))
    return receipt
