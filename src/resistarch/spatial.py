"""Declared linear/circular annotation geometry; no functional interpretation."""
import hashlib
import json
from pathlib import Path
from xml.sax.saxutils import escape
from . import __version__
from .evidence import inspect_bytes, _object, _constant
from .reporting import _tsv
from .circular import circular_geometry, segments


def geometry(a, b, length, window, topology='linear'):
    """A resistance interval, B mobile annotation: closed 1-based coordinates."""
    if topology == 'circular':return circular_geometry(a,b,length,window)
    if topology != 'linear':raise ValueError('geometry requires declared linear or circular topology')
    for r in (a,b):
        if r.get('wraps_origin',False):raise ValueError('origin wrap requires declared closed circular topology')
        if type(r['start']) is not int or type(r['end']) is not int or not 1<=r['start']<=r['end']<=length:
            raise ValueError('invalid interval/bounds')
    overlap=max(0,min(a['end'],b['end'])-max(a['start'],b['start'])+1)
    gap=max(0,max(a['start'],b['start'])-min(a['end'],b['end'])-1)
    side='overlap' if overlap else ('left' if b['end']<a['start'] else 'right')
    relative='unresolved'
    if side!='overlap' and a['strand'] in ('+','-'):
        upstream=(side=='left')==(a['strand']=='+')
        relative='upstream_by_coordinates' if upstream else 'downstream_by_coordinates'
    orientation='unknown' if 'unknown' in (a['strand'],b['strand']) else ('same_strand' if a['strand']==b['strand'] else 'opposite_strand')
    return dict(relationship='overlap' if overlap else ('adjacent' if gap==0 else 'separated'),overlap_bp=overlap,gap_bp=gap,mobile_genomic_side=side,relative_position=relative,orientation=orientation,
        resistance_contains_mobile=a['start']<=b['start'] and a['end']>=b['end'],mobile_contains_resistance=b['start']<=a['start'] and b['end']>=a['end'],
        resistance_left_clearance=a['start']-1,resistance_right_clearance=length-a['end'],mobile_left_clearance=b['start']-1,mobile_right_clearance=length-b['end'])


def _json(raw):
    return json.loads(raw.decode('utf8'),object_pairs_hook=_object,parse_constant=_constant)


def _fasta(raw):
    sequences={};identifier=None
    for line in raw.decode('ascii').splitlines():
        if line.startswith('>'):
            identifier=line[1:].split()[0] if line[1:].split() else ''
            if not identifier or identifier in sequences or any(ord(c)<33 or ord(c)>126 for c in identifier):raise ValueError('duplicate/blank/nonprintable FASTA identifier')
            sequences[identifier]=''
        else:
            if identifier is None or not line or any(c.upper() not in 'ACGTRYSWKMBDHVN' for c in line):raise ValueError('invalid nucleotide FASTA')
            sequences[identifier]+=line.upper()
    if not sequences or any(not s for s in sequences.values()):raise ValueError('empty assembly/contig')
    return sequences


def load_bundle(evidence_paths,roles_path,context_path,fasta_path,config_path=None,*,config=None):
    receipt=dict(valid=False,software_version=__version__,schema_version=1,scientific_hold='NOT_ASSESSED',errors=[],warnings=[],input_hashes={},biological_validation='NOT_ASSESSED',phenotype_prediction='NOT_PERFORMED')
    try:
        if (config_path is None)==(config is None):raise ValueError('supply a config path or an explicit config object')
        paths=[roles_path,context_path,fasta_path,*evidence_paths]+([config_path] if config_path is not None else [])
        if any(Path(v).stat().st_size>20000000 for v in paths) or sum(Path(v).stat().st_size for v in paths)>100000000:raise ValueError('input budget exceeded: max 20 MB/file, 100 MB total')
        raw={k:Path(v).read_bytes() for k,v in [('roles',roles_path),('assembly_context',context_path),('assembly_fasta',fasta_path)]}
        raw['config']=Path(config_path).read_bytes() if config_path is not None else json.dumps(config,sort_keys=True).encode('utf8')
        receipt['input_hashes']={k:hashlib.sha256(v).hexdigest() for k,v in raw.items()}
        roles=_json(raw['roles']);context=_json(raw['assembly_context']);config=_json(raw['config'])
        if not isinstance(config,dict) or set(config)!={'max_gap','context_window'}:raise ValueError('config requires max_gap (null or nonnegative integer), context_window (nonnegative integer)')
        if any(type(config[k]) is not int or config[k]<0 for k in ('context_window',)) or (config['max_gap'] is not None and (type(config['max_gap']) is not int or config['max_gap']<0)):raise ValueError('invalid window/gap')
        receipt['configuration']=config
        fields={'schema_version','sample_id','assembly_accession_version','assembly_sha256','coordinate_system','contigs'}
        if not isinstance(context,dict) or set(context)!=fields or type(context['schema_version']) is not int or context['schema_version']!=1:raise ValueError('invalid assembly context schema')
        if context['coordinate_system']!='1-based-inclusive' or context['assembly_sha256']!=receipt['input_hashes']['assembly_fasta']:raise ValueError('assembly identity/coordinate mismatch')
        if any(not isinstance(context[k],str) or not context[k].strip() for k in ('sample_id','assembly_accession_version')):raise ValueError('missing exact sample/assembly version')
        sequences=_fasta(raw['assembly_fasta']);contigs={}
        if not isinstance(context['contigs'],list):raise ValueError('contigs must be an array')
        for row in context['contigs']:
            if not isinstance(row,dict) or set(row)!={'contig_id','length','sequence_sha256','topology','boundary','topology_evidence'}:raise ValueError('incomplete contig context')
            cid=row['contig_id']
            if not isinstance(cid,str) or cid in contigs or cid not in sequences:raise ValueError('duplicate/unmatched contig context')
            if type(row['length']) is not int or row['length']!=len(sequences[cid]) or row['sequence_sha256']!=hashlib.sha256(sequences[cid].encode()).hexdigest():raise ValueError('contig length/sequence digest mismatch')
            if row['topology'] not in ('linear','circular','unknown') or row['boundary'] not in ('known_closed','assembly_break','unknown') or not isinstance(row['topology_evidence'],str) or not row['topology_evidence'].strip():raise ValueError('invalid/undeclared topology or boundary')
            if row['topology']=='circular' and row['boundary']!='known_closed':raise ValueError('circular topology requires known_closed boundary; assembly_break/unknown is incompatible')
            contigs[cid]=row
        if set(contigs)!=set(sequences):raise ValueError('exact FASTA/context contig match required')
        records={};tools={};qcs=[];file_hashes={}
        if not evidence_paths:raise ValueError('supply evidence')
        for path in evidence_paths:
            snapshot=Path(path).read_bytes();qc=inspect_bytes(snapshot);qcs.append(qc)
            if qc['scientific_hold']=='HOLD':receipt['scientific_hold']='HOLD'
            if not qc['valid']:raise ValueError('invalid evidence schema')
            digest=qc['input_sha256']
            if digest in tools:raise ValueError('duplicate evidence file')
            data=_json(snapshot);tools[digest]=data['provenance']['source_tool'];file_hashes[str(Path(path).resolve())]=digest
            for row in data['observations']:
                if row['sample_id']!=context['sample_id']:raise ValueError('single-sample context does not match evidence')
                if row['start'] is not None and row['contig_id'] in contigs:
                    c=contigs[row['contig_id']]
                    segments(row,c['length'])
                    if row.get('wraps_origin',False) and c['topology']!='circular':raise ValueError('origin wrap requires declared closed circular topology')
                elif row.get('wraps_origin',False):raise ValueError('origin wrap needs a verified circular contig')
                key=(digest,row['sample_id'],row['evidence_id']);records[key]=row
        receipt['evidence_qc']=sorted(qcs,key=lambda q:q['input_sha256'])
        if not isinstance(roles,dict) or set(roles)!={'schema_version','roles'} or type(roles['schema_version']) is not int or roles['schema_version']!=1 or not isinstance(roles['roles'],list):raise ValueError('invalid role manifest')
        mapping={}
        for row in roles['roles']:
            if not isinstance(row,dict) or set(row)!={'source_sha256','sample_id','evidence_id','role','provenance','assembly_sha256'}:raise ValueError('invalid role fields')
            if any(not isinstance(v,str) or not v.strip() for v in row.values()):raise ValueError('blank/non-string role provenance or identifier')
            key=(row['source_sha256'],row['sample_id'],row['evidence_id'])
            if key not in records or key in mapping or row['assembly_sha256']!=context['assembly_sha256']:raise ValueError('duplicate/unmatched role or annotation assembly declaration mismatch')
            if row['role'] not in ('resistance_determinant','mobile_element','other','unresolved'):raise ValueError('unsupported role')
            if row['role']=='mobile_element' and tools[key[0]]=='AMRFinderPlus':raise ValueError('AMRFinderPlus annotations alone cannot establish mobile-element evidence')
            mapping[key]=row
        receipt['valid']=True
        return dict(records=records,mapping=mapping,context=context,contigs=contigs,tools=tools,evidence_file_hashes=file_hashes),receipt
    except (OSError,ValueError,TypeError,KeyError,RecursionError) as exc:
        receipt['errors'].append(str(exc));return None,receipt


def characterise(evidence_paths,roles_path,context_path,fasta_path,config_path):
    bundle,receipt=load_bundle(evidence_paths,roles_path,context_path,fasta_path,config_path)
    if bundle is None:return [],[],receipt
    records,mapping,context,contigs=(bundle[k] for k in ('records','mapping','context','contigs'))
    config=receipt['configuration']
    try:
        exclusions=[];usable={}
        def exclude(key,reason):exclusions.append(dict(source_sha256=key[0],sample_id=key[1],evidence_id=key[2],partner_id='',reason=reason))
        for key,row in sorted(records.items()):
            role=mapping.get(key,{}).get('role','unresolved')
            if role not in ('resistance_determinant','mobile_element'):exclude(key,'missing_or_non_pair_role');continue
            if row['start'] is None:exclude(key,'unresolved_location');continue
            if row['contig_id'] not in contigs:exclude(key,'unknown_contig');continue
            c=contigs[row['contig_id']]
            if row['end']>c['length']:raise ValueError('annotation outside verified contig bounds')
            if c['topology'] not in ('linear','circular'):exclude(key,'unsupported_'+c['topology']+'_topology');continue
            usable[key]=row
        aa=[k for k in usable if mapping[k]['role']=='resistance_determinant'];bb=[k for k in usable if mapping[k]['role']=='mobile_element']
        if len(aa)*len(bb)>10000:raise ValueError('candidate pair limit 10000 exceeded; use an explicitly restricted input set')
        pairs=[]
        for ak in aa:
            for bk in bb:
                a,b=usable[ak],usable[bk]
                reason=None
                if a['contig_id']!=b['contig_id']:reason='different_contig_distance_undefined'
                else:
                    c=contigs[a['contig_id']];g=geometry(a,b,c['length'],config['context_window'],c['topology'])
                    if config['max_gap'] is not None and g['gap_bp']>config['max_gap']:reason='outside_declared_window'
                if reason:
                    exclusions.append(dict(source_sha256=ak[0],sample_id=ak[1],evidence_id=ak[2],partner_id=bk[0]+':'+bk[2],reason=reason));continue
                pair=dict(pair_id=hashlib.sha256(json.dumps([ak,bk]).encode()).hexdigest(),sample_id=context['sample_id'],assembly_accession_version=context['assembly_accession_version'],assembly_sha256=context['assembly_sha256'],contig_id=a['contig_id'],contig_length=c['length'],**g)
                for prefix,key,r in [('resistance',ak,a),('mobile',bk,b)]:
                    for field in ('evidence_id','start','end','strand','label','evidence_status'):pair[prefix+'_'+field]=r[field]
                    pair[prefix+'_source_sha256']=key[0]
                    pair[prefix+'_role_provenance']=mapping[key]['provenance']
                    for side in ('left','right'):
                        pair[prefix+'_'+side+'_context_truncated']=c['topology']=='linear' and pair[prefix+'_'+side+'_clearance']<config['context_window'] and c['boundary']!='known_closed'
                pair['boundary_status']=c['boundary'];pair['annotation_uncertainty']='retained_partial_or_unresolved_status' if any(r['evidence_status']!='observed' for r in (a,b)) else 'annotation_observations_only'
                pairs.append(pair)
        receipt.update(valid=True,relationships=len(pairs),exclusions=len(exclusions),assembly_integrity='FASTA bytes, exact IDs, normalized uppercase sequence hashes and lengths verified',annotation_assembly_link='user declaration checked for consistency, not independently established',count_semantics='annotation pairs, not insertion events or physical copies')
        receipt['warnings'].append('Topology, boundary completeness and annotation-to-assembly links are supplied declarations; no closure or annotation correctness inferred.')
        if any(c['topology']=='circular' for c in contigs.values()):
            receipt['warnings'].append('Circular geometry uses the minimum of two directional gaps; equal arcs are ambiguous. Clockwise means increasing reference coordinates, not biological direction. No cross-contig distance or closure inference.')
        else:
            receipt['warnings'].append('Proximity/orientation is not insertion, regulatory action or phenotype. No cross-contig distance or circular geometry.')
        return pairs,exclusions,receipt
    except (OSError,ValueError,TypeError,KeyError,RecursionError) as exc:
        receipt['valid']=False;receipt['errors'].append(str(exc));return [],[],receipt


def context_svg(pairs):
    if any(p.get('contig_topology')=='circular' for p in pairs):
        from .topology_svg import topology_context_svg
        return topology_context_svg(pairs)
    width=1000;height=90+150*len(pairs)
    out=[f'<svg xmlns="http://www.w3.org/2000/svg" width="180mm" height="{height*.18}mm" viewBox="0 0 {width} {height}">','<rect width="100%" height="100%" fill="white"/>','<g font-family="Arial, sans-serif" fill="#263238">','<text x="24" y="28" font-size="20">Supplied annotation context (linear contigs only)</text>','<text x="24" y="52" font-size="13">Exact coordinates; panel scales vary • proximity is not function • boundaries are not inferred</text>']
    for i,p in enumerate(pairs):
        y=90+150*i;L=p['contig_length'];scale=820/L
        def x(v):return 100+(v-1)*scale
        out.extend([f'<text x="24" y="{y}" font-size="13">Pair {i+1} · {escape(p["contig_id"])} · {p["relationship"]} · gap {p["gap_bp"]} bp · {p["boundary_status"]}</text>',f'<path d="M 100 {y+75} H 920" stroke="#63747c"/>',f'<text x="100" y="{y+94}" font-size="12">1</text>',f'<text x="920" y="{y+94}" text-anchor="end" font-size="12">{L} bp</text>'])
        truncated=any(p[prefix+'_'+side+'_context_truncated'] for prefix in ('resistance','mobile') for side in ('left','right'))
        out.append(f'<text x="100" y="{y+115}" font-size="12">Requested context truncated: {str(truncated).lower()} · orientation: {p["orientation"]}</text>')
        for j,(prefix,color) in enumerate([('resistance','#247b8a'),('mobile','#896ca7')]):
            start,end=p[prefix+'_start'],p[prefix+'_end'];yy=y+14+j*27
            out.extend([f'<rect x="{x(start):.4f}" y="{yy}" width="{(end-start+1)*scale:.4f}" height="12" fill="{color}"/>',f'<text x="100" y="{yy+25}" font-size="11">{prefix}: {start}..{end}; strand {p[prefix+"_strand"]}; {p[prefix+"_evidence_status"]}</text>'])
    out.append('</g></svg>');return '\n'.join(out)+'\n'


def write_relationships(evidence,roles,context,fasta,config,output,figure=False):
    directory=Path(output);directory.mkdir()
    pairs,exclusions,receipt=characterise(evidence,roles,context,fasta,config)
    if receipt['valid']:
        if figure and len(pairs)>50:
            receipt['valid']=False;receipt['errors'].append('SVG limit 50 panels; use tables or explicitly restrict input set')
        else:
            # Empty tables still carry a minimal stable schema.
            base=['pair_id','sample_id','assembly_accession_version','assembly_sha256','contig_id','contig_length','relationship','overlap_bp','gap_bp','mobile_genomic_side','relative_position','orientation','resistance_contains_mobile','mobile_contains_resistance']
            for prefix in ('resistance','mobile'):
                base += [prefix+'_'+k for k in ('left_clearance','right_clearance','evidence_id','start','end','strand','label','evidence_status','source_sha256','role_provenance','left_context_truncated','right_context_truncated')]
            base += ['boundary_status','annotation_uncertainty']
            if any(p.get('contig_topology')=='circular' for p in pairs):
                base += ['contig_topology','distance_convention','clockwise_gap_bp','counterclockwise_gap_bp','shortest_arc_direction','direction_ambiguous','resistance_wraps_origin','mobile_wraps_origin']
                for p in pairs:
                    p.setdefault('contig_topology','linear')
                    p.setdefault('distance_convention','linear_inter_feature_gap')
            _tsv(directory/'relationships.tsv',base,pairs)
            _tsv(directory/'exclusions.tsv',['source_sha256','sample_id','evidence_id','partner_id','reason'],exclusions)
            if figure:(directory/'context.svg').write_text(context_svg(pairs),encoding='utf8')
            receipt['output_sha256']={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(directory.iterdir())}
    (directory/'receipt.json').write_text(json.dumps(receipt,sort_keys=True,indent=2)+'\n',encoding='utf8')
    return receipt
