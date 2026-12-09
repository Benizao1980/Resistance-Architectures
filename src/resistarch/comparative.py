"""Explicit-anchor comparative views of declared linear/circular annotation evidence."""
from pathlib import Path
import hashlib
import json
import textwrap
import re
from xml.sax.saxutils import escape
from . import __version__
from .spatial import load_bundle, geometry, _json
from .reporting import _tsv
from .circular import display_fragments
from .figure_style import normalize_style, PALETTES

FEATURE_FIELDS=['sample_id','assembly_accession_version','assembly_sha256','contig_id','source_sha256','evidence_id','label','role','evidence_status','native_start','native_end','native_strand','anchor_source_sha256','anchor_evidence_id','anchor_native_start','offset_start','offset_end','display_start','display_end','clipped_left','clipped_right','view_state','relationship','gap_bp','overlap_bp','relative_position','orientation']
PANEL_FIELDS=['sample_id','anchor_evidence_id','anchor_source_sha256','anchor_label','anchor_native_start','anchor_native_end','anchor_native_strand','contig_id','contig_length','boundary','available_start','available_end','context_limited_left','context_limited_right','uncertain_boundary_left','uncertain_boundary_right','panel_state','supplied_records','visible_records','omitted_records','unresolved_role_records','located_mobile_records']
CIRCULAR_FEATURE_FIELDS=['contig_topology','wraps_origin','display_fragment_count','clockwise_gap_bp','counterclockwise_gap_bp','shortest_arc_direction','direction_ambiguous']
CIRCULAR_PANEL_FIELDS=['contig_topology','origin_offset','origin_visible']
FRAGMENT_FIELDS=['sample_id','source_sha256','evidence_id','fragment_index','offset_start','offset_end','display_start','display_end','clipped_left','clipped_right']
EXCLUSION_FIELDS=['sample_id','source_sha256','evidence_id','reason']


def _text(s):
    if not isinstance(s,str) or not s or s!=s.strip() or any(ord(c)<32 or 0xD800<=ord(c)<=0xDFFF or ord(c) in (0xFFFE,0xFFFF) for c in s):
        raise ValueError('nonblank exact identifiers/text without control characters required')
    return s


def compare_manifest(manifest_path,flank=750,anchor_mode="resistance"):
    receipt=dict(valid=False,software_version=__version__,schema_version=1,errors=[],warnings=[],scientific_hold='NOT_ASSESSED',biological_validation='NOT_ASSESSED',phenotype_prediction='NOT_PERFORMED',panels=[],flank_bp=flank,alignment='offset = native coordinate - selected anchor start; native strand retained',coordinate_system='1-based-inclusive; offsets signed and inclusive')
    try:
        if anchor_mode not in ('resistance','annotation'):raise ValueError('anchor mode must be resistance or annotation')
        if anchor_mode=='annotation':receipt['anchor_mode']='annotation'
        if type(flank) is not int or not 1<=flank<=100000:raise ValueError('display flank must be an integer from1to100000bp')
        path=Path(manifest_path)
        if path.stat().st_size>1000000:raise ValueError('manifest exceeds1MB')
        raw=path.read_bytes();receipt['manifest_sha256']=hashlib.sha256(raw).hexdigest();data=_json(raw)
        if not isinstance(data,dict) or set(data)-{'schema_version','panels','title'} or not {'schema_version','panels'}<=set(data) or type(data.get('schema_version')) is not int or data['schema_version']!=1:raise ValueError('manifest requires schema_version1, panels and optional title')
        title=_text(data.get('title','Selected-anchor neighbourhoods'))
        if len(title)>64:raise ValueError('figure title exceeds64characters')
        declared=data['panels']
        if not isinstance(declared,list) or not 2<=len(declared)<=50:raise ValueError('supply2to50explicit panels')
        paths=set()
        def local(value):
            _text(value)
            if '://' in value:raise ValueError('explicit offline file paths required')
            f=Path(value);f=f if f.is_absolute() else path.parent/f
            paths.add(f.resolve());return f
        parsed=[];seen=set()
        for panel in declared:
            if not isinstance(panel,dict) or set(panel)!={'sample_id','evidence','roles','assembly_context','assembly_fasta','anchor'}:raise ValueError('each panel needs sample_id, evidence, roles, assembly_context, assembly_fasta and anchor')
            sample=_text(panel['sample_id'])
            if len(sample)>128 or sample in seen:raise ValueError('duplicate or overlong sample identifier')
            seen.add(sample)
            if not isinstance(panel['evidence'],list) or not panel['evidence']:raise ValueError('panel evidence must be a nonempty file array')
            a=panel['anchor']
            if not isinstance(a,dict) or set(a) not in ({'source_sha256','evidence_id'},{'evidence','evidence_id'}) or any(not isinstance(v,str) or not v for v in a.values()):raise ValueError('anchor requires evidence file (or source_sha256) plus evidence_id; no label matching')
            files=([local(v) for v in panel['evidence']],local(panel['roles']),local(panel['assembly_context']),local(panel['assembly_fasta']))
            if 'evidence' in a:
                anchor_path=local(a['evidence']).resolve()
                if anchor_path not in {f.resolve() for f in files[0]}:raise ValueError('anchor evidence file must appear in the panel evidence list')
                a=dict(a,evidence=str(anchor_path))
            parsed.append((sample,a,files))
        if sum(f.stat().st_size for f in paths)>100000000:raise ValueError('cohort input budget exceeds100MB')
        features=[];panels=[];excluded=[];versions={};fragments=[];has_circular=False;topologies={};native_wraps={}
        for sample,selection,files in sorted(parsed,key=lambda x:x[0]):
            bundle,qc=load_bundle(*files,config={'max_gap':None,'context_window':flank})
            if qc['scientific_hold']=='HOLD':receipt['scientific_hold']='HOLD'
            receipt['panels'].append(dict(sample_id=sample,bundle_validation=qc))
            if bundle is None:raise ValueError('invalid panel '+sample+': '+'; '.join(qc['errors']))
            records,mapping,context,contigs=(bundle[k] for k in ('records','mapping','context','contigs'))
            topologies.update({(sample,cid):c['topology'] for cid,c in contigs.items()})
            if any(c['topology']=='circular' for c in contigs.values()):has_circular=True
            if context['sample_id']!=sample:raise ValueError('panel/context sample identifier mismatch')
            if anchor_mode=='annotation' and len(records)>20000:raise ValueError('annotation panel exceeds20000supplied records')
            if anchor_mode=='resistance' and len(records)>200:raise ValueError('panel exceeds200supplied records; restrict inputs explicitly')
            for item in qc['evidence_qc']:
                prov=item['declared_provenance'];tool=prov['source_tool'];v=(prov['source_version'],prov['database_version'])
                if tool in versions and versions[tool]!=v:raise ValueError('incompatible annotation version/database for '+tool)
                versions[tool]=v
            anchor_digest=selection.get('source_sha256') if 'source_sha256' in selection else bundle['evidence_file_hashes'][selection['evidence']]
            key=(anchor_digest,sample,selection['evidence_id'])
            if key not in records:raise ValueError('selected anchor does not exist in exact evidence source')
            if anchor_mode=='resistance' and mapping.get(key,{}).get('role')!='resistance_determinant':raise ValueError('anchor must have an explicit resistance_determinant role')
            anchor=records[key]
            if anchor_mode=='annotation' and anchor['start'] is None:raise ValueError('annotation anchor requires a located supported interval; unresolved locations are not anchors')
            for r in records.values():
                _text(r['label'])
                if len(r['label'])>128:raise ValueError('feature label exceeds128characters')
                if r['start'] is not None and r['contig_id'] in contigs and r['end']>contigs[r['contig_id']]['length']:raise ValueError('feature outside verified contig bounds')
            cid=anchor['contig_id'];c=contigs.get(cid);state='aligned'
            if anchor['start'] is None:state='anchor_unlocated'
            elif c is None:state='anchor_unknown_contig'
            elif c['topology'] not in ('linear','circular'):state='unsupported_'+c['topology']+'_topology'
            start=anchor['start'];length=c['length'] if c else None
            left=1-start if state=='aligned' else None;right=length-start if state=='aligned' else None
            circular=state=='aligned' and c['topology']=='circular'
            if circular:
                if 2*flank+1>length:raise ValueError('circular comparison window exceeds one revolution; reduce --flank')
                left,right=-flank,flank
                has_circular=True
            panel=dict(sample_id=sample,anchor_evidence_id=key[2],anchor_source_sha256=key[0],anchor_label=anchor['label'],anchor_native_start=start,anchor_native_end=anchor['end'],anchor_native_strand=anchor['strand'],contig_id=cid,contig_length=length,boundary=c['boundary'] if c else 'unknown',available_start=left,available_end=right,context_limited_left=left>-flank if left is not None else None,context_limited_right=right<flank if right is not None else None,uncertain_boundary_left=(left>-flank and c['boundary']!='known_closed') if left is not None else None,uncertain_boundary_right=(right<flank and c['boundary']!='known_closed') if right is not None else None,panel_state=state,supplied_records=len(records),visible_records=0,omitted_records=0,unresolved_role_records=0,located_mobile_records=0)
            if circular:
                origin=((1-start+flank)%length)-flank
                panel.update(contig_topology='circular',origin_offset=origin if origin<=flank else None,origin_visible=origin<=flank)
            for k,r in sorted(records.items()):
                role=mapping.get(k,{}).get('role','unresolved');view='visible'
                if role=='unresolved':panel['unresolved_role_records']+=1
                if state!='aligned':view=state
                elif r['start'] is None:view='unresolved_location'
                elif r['contig_id']!=cid:view='different_contig'
                else:
                    a,b=r['start']-start,r['end']-start
                    if b<-flank or a>flank:view='outside_display_window'
                parts=None
                if circular and r['start'] is not None and r['contig_id']==cid:
                    ca,cb,parts=display_fragments(r,start,length,flank)
                    view='visible' if parts else 'outside_display_window'
                located=view=='visible';a=r['start']-start if state=='aligned' and r['start'] is not None and r['contig_id']==cid else None;b=r['end']-start if a is not None else None
                row=dict(sample_id=sample,assembly_accession_version=context['assembly_accession_version'],assembly_sha256=context['assembly_sha256'],contig_id=r['contig_id'],source_sha256=k[0],evidence_id=k[2],label=r['label'],role=role,evidence_status=r['evidence_status'],native_start=r['start'],native_end=r['end'],native_strand=r['strand'],anchor_source_sha256=key[0],anchor_evidence_id=key[2],anchor_native_start=start,offset_start=a,offset_end=b,display_start=max(-flank,a) if located else None,display_end=min(flank,b) if located else None,clipped_left=(a<-flank) if located else None,clipped_right=(b>flank) if located else None,view_state=view,relationship=None,gap_bp=None,overlap_bp=None,relative_position=None,orientation=None)
                if circular:
                    row.update(contig_topology=contigs.get(r['contig_id'],{}).get('topology','unknown'),wraps_origin=r.get('wraps_origin',False),display_fragment_count=len(parts or []))
                    if parts is not None:
                        row.update(offset_start=ca,offset_end=cb,display_start=None,display_end=None,clipped_left=None,clipped_right=None)
                        if len(parts)==1:
                            for field in ('display_start','display_end','clipped_left','clipped_right'):row[field]=parts[0][field]
                        for index,part in enumerate(parts,1):
                            fragments.append(dict(sample_id=sample,source_sha256=k[0],evidence_id=k[2],fragment_index=index,**part))
                if anchor_mode=='resistance' and state=='aligned' and a is not None and role=='mobile_element':
                    g=geometry(anchor,r,length,flank,c['topology'])
                    for field in ('relationship','gap_bp','overlap_bp','relative_position','orientation'):row[field]=g[field]
                    if circular:
                        for field in ('clockwise_gap_bp','counterclockwise_gap_bp','shortest_arc_direction','direction_ambiguous'):row[field]=g[field]
                    panel['located_mobile_records']+=1
                if anchor_mode=='annotation' and state=='aligned' and a is not None and role=='mobile_element':panel['located_mobile_records']+=1
                if located:panel['visible_records']+=1
                else:panel['omitted_records']+=1;excluded.append(dict(sample_id=sample,source_sha256=k[0],evidence_id=k[2],reason=view))
                native_wraps[(sample,k[0],k[2])]=r.get('wraps_origin',False)
                features.append(row)
            if anchor_mode=='annotation' and panel['visible_records']>200:raise ValueError('neighbourhood exceeds 200 visible annotations; reduce --flank; no source records are silently dropped')
            panels.append(panel)
        features.sort(key=lambda r:(r['sample_id'],r['native_start'] is None,r['native_start'] or 0,r['source_sha256'],r['evidence_id']))
        receipt.update(valid=True,panel_count=len(panels),supplied_feature_records=len(features),visible_records=sum(p['visible_records'] for p in panels),excluded_records=len(excluded),annotation_versions={k:list(v) for k,v in sorted(versions.items())})
        receipt['warnings']=['Anchor selection is user supplied; alignment does not establish homology or function.','Topology/boundary and annotation-to-assembly links are declarations, not independently established.','Missing/unplaced/other-contig/unsupported records are not biological absence.','No individual feature repositioning or strand reversal; clipping is a display operation only.']
        result=dict(features=features,panels=panels,excluded=excluded,title=title)
        if has_circular:
            for row in features:
                row.setdefault('contig_topology',topologies.get((row['sample_id'],row['contig_id']),'unknown'))
                row.setdefault('wraps_origin',native_wraps[(row['sample_id'],row['source_sha256'],row['evidence_id'])])
                row.setdefault('display_fragment_count',1 if row['view_state']=='visible' else 0)
                if row['contig_topology']!='circular' and row['view_state']=='visible':
                    fragments.append(dict(sample_id=row['sample_id'],source_sha256=row['source_sha256'],evidence_id=row['evidence_id'],fragment_index=1,**{k:row[k] for k in ('offset_start','offset_end','display_start','display_end','clipped_left','clipped_right')}))
            for panel in panels:panel.setdefault('contig_topology',topologies.get((panel['sample_id'],panel['contig_id']),'unknown'))
            result.update(circular=True,fragments=sorted(fragments,key=lambda r:(r['sample_id'],r['source_sha256'],r['evidence_id'],r['fragment_index'])))
            receipt['circular_display']='one anchor-centred revolution at most; canonical signed start offsets, explicit lifted display fragments, native strands retained'
            receipt['warnings'].append('Circular origins are reference-coordinate seams, not assembly breaks. Split glyphs remain one evidence record; no duplicated base within a panel.')
        if anchor_mode=='annotation':
            receipt['warnings'].append('Annotation-only anchor: roles unchanged; resistance/mobile relationship fields are not calculated. All records retained; display limited to the explicit window.')
        return result,receipt
    except (OSError,ValueError,TypeError,KeyError,RecursionError) as exc:
        receipt['valid']=False;receipt['errors'].append(str(exc));return None,receipt


def comparative_svg(data,flank,style=None):
    """Shared scale; disjoint label lanes may move vertically, never genomically."""
    styled=bool(style)
    style=normalize_style(style)
    colors=PALETTES[style['palette'] if styled else 'classic']
    font=14 if style['label_size_pt'] is None else style['label_size_pt']*1000*25.4/(style['width_mm']*72)
    wrap=style['label_wrap']
    left,right=260,960;scale=(right-left)/(2*flank+1)
    def x(v):return left+(v+flank)*scale
    y=(18+ (62 if style['show_title'] else 0)+(58 if style['show_legend'] else 0)) if styled else 148
    layouts=[]
    for p in data['panels']:
        lanes=[];items=[]
        visible=[r for r in data['features'] if r['sample_id']==p['sample_id'] and r['view_state']=='visible']
        if p.get('contig_topology')=='circular':
            visible=[dict(r,**{k:v for k,v in part.items() if k not in ('sample_id','source_sha256','evidence_id')})
                     for r in visible for part in data['fragments']
                     if (r['sample_id'],r['source_sha256'],r['evidence_id'])==(part['sample_id'],part['source_sha256'],part['evidence_id'])]
            visible.sort(key=lambda r:(r['display_start'],r['source_sha256'],r['evidence_id']))
        if styled:visible.sort(key=lambda r:(r['display_start'],r['source_sha256'],r['evidence_id'],r.get('fragment_index',0)))
        for r in visible:
            center=(x(r['display_start'])+x(r['display_end']+1))/2
            label=r['label']+(f' [{r["fragment_index"]}/{r["display_fragment_count"]}]' if r.get('display_fragment_count',0)>1 else '')+(' · '+r['evidence_status'] if r['evidence_status']!='observed' else '')
            show_label=style['labels']=='all' or (style['labels']=='anchors' and (r['source_sha256'],r['evidence_id'])==(p['anchor_source_sha256'],p['anchor_evidence_id']))
            chunks=textwrap.wrap(label,width=wrap,break_on_hyphens=False) if show_label else []
            if not styled and p.get('contig_topology')!='circular':chunks=[label[i:i+16] for i in range(0,len(label),16)]
            extent=max(map(len,chunks),default=0)*font
            label_x=max(left+extent/2,min(right-extent/2,center))
            lo=min(x(r['display_start']),label_x-extent/2);hi=max(x(r['display_end']+1),label_x+extent/2)
            lane=next((i for i,last in enumerate(lanes) if lo>=last-0.00001),len(lanes))
            if lane==len(lanes):lanes.append(hi)
            else:lanes[lane]=hi
            items.append((r,lane,label_x,chunks))
        lane_height=max([42]+[(40+font*.35+(font+2)*len(item[3]) if styled and item[3] else 28+16*len(item[3])) for item in items])
        if styled:
            lane_height=[max([22]+[(26+font*.35+(font+2)*len(item[3]) if item[3] else 22) for item in items if item[1]==lane]) for lane in range(len(lanes))]
        labels=([p['sample_id']] if styled and re.fullmatch(r'GC[AF]_\d+\.\d+',p['sample_id']) else [p['sample_id'][i:i+12] for i in range(0,len(p['sample_id']),12)])
        if styled:
            h=max(78 if style['show_footnotes'] else 64,(44 if style['show_footnotes'] else 24)+sum(lane_height),48+len(labels)*18)
        else:h=max(100,52+max(1,len(lanes))*lane_height,48+len(labels)*18)
        layouts.append((p,y,h,lane_height,items,labels));y+=h
    height=y+80
    if height>20000:raise ValueError('figure too tall; restrict the explicit cohort or use shorter display labels')
    natural_height=height*style['width_mm']/1000
    page_height=style['height_mm'] or natural_height
    if page_height<natural_height:raise ValueError('height_mm is too small for the dense layout; increase height, reduce labels or use a smaller label size')
    out=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{style["width_mm"]}mm" height="{page_height:.2f}mm" viewBox="0 0 1000 {height}" data-bp-scale="{scale:.12f}">',
      '<title>Comparative supplied-annotation neighbourhoods</title>',
      '<desc>Explicit anchors aligned at native start. Native strands retained. All panels share the same base-pair scale. Not inferred homology or biological detection.</desc>',
      '<defs><pattern id="unavailable" patternUnits="userSpaceOnUse" width="8" height="8"><path d="M0 8L8 0" stroke="#cbd2d7" stroke-width="1"/></pattern></defs>',
      '<rect width="100%" height="100%" fill="white"/>',f'<g font-family="{style["font_family"]}" fill="#263238">']
    cursor=12
    if not styled or style['show_title']:
        out.extend([f'<text x="24" y="32" font-size="24">{escape(data["title"])}</text>',
          '<text x="24" y="58" font-size="14">Aligned at selected anchor start; native strands retained. Supplied annotations, not inferred homology.</text>'])
        if styled:out.append('<text x="24" y="76" font-size="12">Grey dashed: unresolved role / uncertain evidence / unknown strand · Dark outline: selected anchor, no role inferred</text>')
        cursor=74
    if not styled or style['show_legend']:
        for i,(label,color) in enumerate(zip(('Resistance annotation','Mobile annotation','Other / unresolved role'),colors)):
            xx=24+320*i;box_y=cursor+4 if styled else 78;text_y=cursor+16 if styled else 90
            out.extend([f'<rect x="{xx}" y="{box_y}" width="14" height="14" fill="{color}"/>',f'<text x="{xx+22}" y="{text_y}" font-size="14">{label}</text>'])
        key='Dashed: uncertain · Hatching: unavailable · Slashes: display cut · Flat: unknown strand · Gold: origin' if styled else 'Dashed: uncertain evidence · Hatching: unavailable context · Slashes: display cut · Flat glyph: unknown strand'
        out.append(f'<text x="24" y="{cursor+43 if styled else 117}" font-size="14">{key}</text>')
    for p,yy,h,lh,items,labels in layouts:
        bottom=yy+h-(10 if styled and not style['show_footnotes'] else 30)
        out.append(f'<g data-sample="{escape(p["sample_id"],{chr(34):"&quot;"})}">')
        for i,label in enumerate(labels):out.append(f'<text x="24" y="{yy+25+i*18}" font-size="18">{escape(label)}</text>')
        out.append(f'<text x="24" y="{yy+48+max(0,len(labels)-1)*18}" font-size="14">anchor strand {p["anchor_native_strand"]}</text>')
        if p['panel_state']!='aligned':
            out.append(f'<text x="{left}" y="{yy+40}" font-size="16">{escape(p["panel_state"].replace("_"," "))} — no features positioned</text>')
        else:
            lo=max(-flank,p['available_start']);hi=min(flank,p['available_end'])
            for a,b in [(-flank,lo),(hi+1,flank+1)]:
                if b>a:out.append(f'<rect x="{x(a):.4f}" y="{yy+5}" width="{(b-a)*scale:.4f}" height="{h-(15 if not style["show_footnotes"] else 35) if styled else h-47}" fill="url(#unavailable)"/>')
            boundaries=[] if p.get('contig_topology')=='circular' else [('left',p['available_start']),('right',p['available_end']+1)]
            if p.get('origin_visible'):
                origin=x(p['origin_offset'])
                if styled:
                    out.append(f'<path data-origin-offset="{p["origin_offset"]}" d="M{origin:.4f} {yy}V{bottom}" stroke="#986b1b" stroke-width="1.8" stroke-dasharray="3 3"><title>Native coordinate 1; reference origin, not an assembly break</title></path>')
                else:
                    out.append(f'<path data-origin-offset="{p["origin_offset"]}" d="M{origin:.4f} {yy}V{yy+34}M{origin:.4f} {bottom-10}V{bottom}" stroke="#b18b35" stroke-dasharray="2 3"><title>Native coordinate 1; reference origin, not an assembly break</title></path>')

            for boundary,offset in boundaries:
                if -flank<=offset<=flank+1:
                    dash=' stroke-dasharray="4 3"' if p['boundary']!='known_closed' else ''
                    out.append(f'<path d="M{x(offset):.4f} {yy+5}V{bottom}" stroke="#8b969d"{dash}><title>{boundary} contig boundary; {p["boundary"]}</title></path>')
            if styled:out.append(f'<path data-guide="anchor" d="M{x(0):.4f} {yy}V{bottom}" stroke="#52616b" stroke-width="1.4" stroke-dasharray="4 3"/>')
            else:out.append(f'<path d="M{x(0):.4f} {yy}V{bottom}" stroke="#8b969d" stroke-dasharray="3 4"/>')
            for r,lane,label_x,chunks in items:
                xx=x(r['display_start']);end=x(r['display_end']+1);cy=yy+18+(sum(lh[:lane]) if styled else lane*lh);tip=min(8,(end-xx)/3)
                strand=r['native_strand'];show_tip=(strand=='+' and not r['clipped_right']) or (strand=='-' and not r['clipped_left'])
                if show_tip and strand=='+':points=[(xx,cy),(end-tip,cy),(end,cy+7),(end-tip,cy+14),(xx,cy+14)]
                elif show_tip and strand=='-':points=[(xx+tip,cy),(end,cy),(end,cy+14),(xx+tip,cy+14),(xx,cy+7)]
                else:points=[(xx,cy),(end,cy),(end,cy+14),(xx,cy+14)]
                color=colors[0] if r['role']=='resistance_determinant' else (colors[1] if r['role']=='mobile_element' else colors[2])
                uncertain=r['evidence_status']!='observed' or r['role']=='unresolved' or strand=='unknown'
                dash=' stroke-dasharray="4 3" fill-opacity="0.55"' if uncertain else ''
                outline='#42535a' if styled else color
                outline_width='0.85' if styled else '1.3'
                selected=styled and (r['source_sha256'],r['evidence_id'])==(p['anchor_source_sha256'],p['anchor_evidence_id'])
                if selected:outline='#263238';outline_width='2.2'
                anchor_attribute=' data-selected-anchor="true"' if selected else ''
                coords=' '.join(f'{a:.4f},{b:.4f}' for a,b in points)
                out.append(f'<polygon points="{coords}" fill="{color}" stroke="{outline}" stroke-width="{outline_width}"{dash}{anchor_attribute} data-evidence-id="{escape(r["evidence_id"],{chr(34):"&quot;"})}" data-native-start="{r["native_start"]}" data-native-end="{r["native_end"]}" data-offset-start="{r["offset_start"]}" data-offset-end="{r["offset_end"]}" data-strand="{strand}"><title>{escape(r["evidence_id"]+": "+r["label"])}; native {r["native_start"]}..{r["native_end"]}; strand {strand}; {r["evidence_status"]}</title></polygon>')
                for cut,xxcut in [(r['clipped_left'],xx),(r['clipped_right'],end)]:
                    if cut:out.append(f'<path d="M{xxcut-4:.4f} {cy-3}l8 20M{xxcut-1:.4f} {cy-3}l8 20" stroke="#263238" stroke-width="1.3" fill="none"/>')
                if chunks and abs(label_x-(xx+end)/2)>1:out.append(f'<path d="M{(xx+end)/2:.4f} {cy+15}L{label_x:.4f} {cy+19}" stroke="#a5adb5" fill="none"/>')
                for j,c in enumerate(chunks):
                    label_y=f'{cy+18+font+j*(font+2):.4f}' if styled else str(cy+30+j*16)
                    label_font=f'{font:.4f}' if styled else '14'
                    out.append(f'<text x="{label_x:.4f}" y="{label_y}" text-anchor="middle" font-size="{label_font}">{escape(c)}</text>')
            boundary=('closed circle; gold ticks = origin' if p.get('origin_visible') else 'closed circle; origin outside view') if p.get('contig_topology')=='circular' else p['boundary'].replace('_',' ')
            note=f'{boundary}; omitted/unplaced: {p["omitted_records"]}'
            if not p['located_mobile_records']:note+='; no located mobile annotation supplied'
            if not styled or style['show_footnotes']:out.append(f'<text x="{left}" y="{bottom+19}" font-size="14">{escape(note)}</text>')
        out.append(f'<path d="M{left} {yy+h-8}H{right}" stroke="#dce1e4"/></g>')
    axis=y+8;out.append(f'<path d="M{left} {axis}H{right}" stroke="#53646b"/>')
    for tick in sorted(set([-flank,-flank//2,0,flank//2,flank])):
        out.extend([f'<path d="M{x(tick):.4f} {axis}v6" stroke="#53646b"/>',f'<text x="{x(tick):.4f}" y="{axis+24}" text-anchor="middle" font-size="14">{tick:+d}</text>'])
    axis_label='bp from selected anchor start · shared scale · lanes are not separate contigs' if styled else 'bp from selected anchor start · one scale for every isolate'
    out.append(f'<text x="{(left+right)/2}" y="{axis+50}" text-anchor="middle" font-size="16">{axis_label}</text></g></svg>')
    return '\n'.join(out)+'\n'


def write_comparison(manifest,output,flank=750,style=None,anchor_mode="resistance"):
    directory=Path(output);directory.mkdir()
    data,receipt=compare_manifest(manifest,flank,anchor_mode)
    if data is not None:
        try:
            svg=comparative_svg(data,flank,style)
            if style:receipt['figure_style']=normalize_style(style)
        except ValueError as exc:
            receipt['valid']=False;receipt['errors'].append(str(exc));data=None
    if data is not None:
        circular=data.get('circular',False)
        _tsv(directory/'comparative.tsv',FEATURE_FIELDS+(CIRCULAR_FEATURE_FIELDS if circular else []),data['features'])
        _tsv(directory/'panels.tsv',PANEL_FIELDS+(CIRCULAR_PANEL_FIELDS if circular else []),data['panels'])
        if circular:_tsv(directory/'fragments.tsv',FRAGMENT_FIELDS,data['fragments'])
        _tsv(directory/'exclusions.tsv',EXCLUSION_FIELDS,data['excluded'])
        (directory/'neighbourhoods.svg').write_text(svg,encoding='utf8')
        receipt['output_sha256']={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(directory.iterdir())}
    (directory/'receipt.json').write_text(json.dumps(receipt,indent=2,sort_keys=True)+'\n',encoding='utf8')
    return receipt
