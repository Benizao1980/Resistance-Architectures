"""Native-coordinate topology panels; circular origins are not assembly boundaries."""
from xml.sax.saxutils import escape
from .circular import segments


def topology_context_svg(pairs):
    height=126+158*len(pairs)
    scale=800/max((p['contig_length'] for p in pairs),default=1)
    out=[f'<svg xmlns="http://www.w3.org/2000/svg" width="180mm" height="{height*.18:.2f}mm" viewBox="0 0 1000 {height}" data-bp-scale="{scale:.12f}">',
         '<rect width="100%" height="100%" fill="white"/>',
         '<g font-family="Arial, sans-serif" fill="#263238">',
         '<text x="24" y="30" font-size="23">Supplied annotation coordinates and topology</text>',
         '<text x="24" y="55" font-size="14">Native strands retained · one bp scale · circle ends join at reference origin</text>',
         '<text x="24" y="78" font-size="14">Teal: resistance · purple: mobile evidence · gold: origin seam, not assembly break</text>']
    for i,p in enumerate(pairs):
        yy=112+158*i;length=p['contig_length'];right=120+length*scale
        circular=p.get('contig_topology')=='circular'
        topology='declared closed circle' if circular else 'linear contig'
        label=f"{p['sample_id']} · {topology} · {p['relationship']} · gap {p['gap_bp']} bp"
        out.append(f'<text x="24" y="{yy}" font-size="15">{escape(label)}</text>')
        out.append(f'<path d="M120 {yy+94}H{right:.4f}" stroke="#63747c"/>')
        if circular:
            for x in (120,right):
                out.append(f'<path d="M{x:.4f} {yy+10}V{yy+94}" stroke="#b18b35" stroke-dasharray="2 3"/>')
        out.extend([f'<text x="120" y="{yy+112}" font-size="12">1</text>',
                    f'<text x="{right:.4f}" y="{yy+112}" text-anchor="end" font-size="12">{length} bp</text>'])
        for index,(prefix,color) in enumerate([('resistance','#247b8a'),('mobile','#896ca7')]):
            r={k:p[prefix+'_'+k] for k in ('start','end','strand')}
            r['wraps_origin']=p.get(prefix+'_wraps_origin',False)
            y=yy+18+index*35
            for a,b in segments(r,length):
                x=120+(a-1)*scale;end=120+b*scale;tip=min(8,(end-x)/3)
                if r['strand']=='+' and b==r['end']:
                    points=[(x,y),(end-tip,y),(end,y+12),(end-tip,y+24),(x,y+24)]
                elif r['strand']=='-' and a==r['start']:
                    points=[(x+tip,y),(end,y),(end,y+24),(x+tip,y+24),(x,y+12)]
                else:points=[(x,y),(end,y),(end,y+24),(x,y+24)]
                coords=' '.join(f'{xx:.4f},{vv:.4f}' for xx,vv in points)
                dashed=' stroke-dasharray="4 3" fill-opacity="0.55"' if p[prefix+'_evidence_status']!='observed' or r['strand']=='unknown' else ''
                out.append(f'<polygon points="{coords}" fill="{color}" stroke="{color}"{dashed} data-role="{prefix}" data-segment-start="{a}" data-segment-end="{b}" data-native-start="{r["start"]}" data-native-end="{r["end"]}" data-strand="{r["strand"]}"><title>{escape(p[prefix+"_label"])}; native {r["start"]}..{r["end"]}; strand {r["strand"]}</title></polygon>')
            # Source coordinates remain visible even for short features near the origin.
        direction=p.get('shortest_arc_direction','linear')
        note=f"R {p['resistance_start']}..{p['resistance_end']} ({p['resistance_strand']}); M {p['mobile_start']}..{p['mobile_end']} ({p['mobile_strand']}); arc: {direction}"
        out.append(f'<text x="120" y="{yy+135}" font-size="12">{escape(note)}</text>')
    out.append('</g></svg>')
    return '\n'.join(out)+'\n'
