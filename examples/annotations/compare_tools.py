"""Generic synthetic parser/rendering interoperability; no annotation or alignment caller."""
from pathlib import Path
import csv,hashlib,json,sys
from copy import deepcopy
import xml.etree.ElementTree as ET
import matplotlib
matplotlib.use('Agg')
matplotlib.rcParams.update({'svg.fonttype':'none','svg.hashsalt':'resistarch-synthetic-interop','font.size':8})
from Bio import SeqIO
from Bio.SeqFeature import SeqFeature
from Bio.Graphics import GenomeDiagram
from reportlab.lib.colors import HexColor
from reportlab.lib.units import mm
from pygenomeviz import GenomeViz
from importlib.metadata import version
from resistarch.annotations import write_annotations
from resistarch.spatial import characterise,context_svg
from resistarch.comparative import write_comparison
from resistarch.circular import segments



def contact_sheet(output):
    """Arrange unchanged SVG views; individual figures remain the full-size exports."""
    ns='http://www.w3.org/2000/svg';ET.register_namespace('',ns)
    root=ET.Element('{'+ns+'}svg',dict(width='360mm',height='198mm',viewBox='0 0 2000 1100'))
    ET.SubElement(root,'{'+ns+'}rect',dict(width='2000',height='1100',fill='white'))
    views=[('resistarch-native.svg','A · ResistArch native coordinates'),
           ('comparison/neighbourhoods.svg','B · ResistArch anchor-aligned'),
           ('genomediagram.svg','C · GenomeDiagram'),('pygenomeviz.svg','D · pyGenomeViz')]
    for i,(name,label) in enumerate(views):
        x=(i%2)*1000;y=(i//2)*550
        ET.SubElement(root,'{'+ns+'}text',dict(x=str(x+20),y=str(y+30),**{'font-family':'Arial, sans-serif','font-size':'22'})).text=label
        view=ET.fromstring((output/name).read_text());view.set('x',str(x));view.set('y',str(y+45));view.set('width','1000');view.set('height','480');root.append(view)
    ET.ElementTree(root).write(output/'side-by-side.svg',encoding='unicode')


def run(output):
    output.mkdir();inputs=Path(__file__).resolve().parent/'inputs'
    coordinate_rows=[];panels=[];all_pairs=[];raw_records={};selected={}
    summary={'scope':'generic synthetic annotation interoperability only','empirical_validation':'NOT_PERFORMED','alignment_or_annotation_callers':'NOT_RUN','input_coordinate_checks':[],
             'versions':{p:version(p) for p in ('biopython','gffutils','pygenomeviz','reportlab','matplotlib')}}
    for topology in ('linear','circular'):
        sample='SYN_'+topology.upper();folder=inputs/topology
        chosen=['ann000002','ann000003' if topology=='linear' else 'ann000005'];selected[sample]=chosen
        raw_records[sample]=SeqIO.read(folder/'annotations.gb','genbank')
        source_features={f'ann{i:06d}':f for i,f in enumerate(raw_records[sample].features,1)}
        mapped={}
        for kind in ('genbank','gff3'):
            role=json.loads((folder/('roles-'+kind+'.json')).read_text())
            role['assignments']={chosen[0]:dict(role='resistance_determinant',provenance='Explicit synthetic anchor role only'),chosen[1]:dict(role='mobile_element',provenance='Explicit synthetic comparison role only')}
            role_path=output/(topology+'-'+kind+'-roles.json');role_path.write_text(json.dumps(role,indent=2)+'\n')
            target=output/(topology+'-'+kind)
            options=dict(input_path=folder/('annotations.gb' if kind=='genbank' else 'annotations.gff3'),format_name=kind,sample_id=sample,assembly_id='SYNTHETIC_'+topology,
                         fasta_path=folder/'assembly.fna' if kind=='gff3' else None,role_map=role_path,feature_ids=chosen,scientific_hold='HOLD',source_tool='Synthetic',source_version='1',database_version='SYNTHETIC')
            receipt=write_annotations(target,**options);assert receipt['valid'],receipt
            evidence=json.loads((target/'evidence.json').read_text());mapped[kind]={r['evidence_id']:r for r in evidence['observations']}
            for eid,row in mapped[kind].items():
                pieces=segments(row,1000)
                original=source_features[eid]
                expected={(int(part.start)+1,int(part.end),{1:'+',-1:'-'}.get(part.strand,'unknown')) for part in original.location.parts}
                actual={(a,b,row['strand']) for a,b in pieces}
                assert actual==expected,(topology,kind,eid,actual,expected)
                for a,b in pieces:coordinate_rows.append(dict(tool='ResistArch-'+kind,sample=sample,evidence_id=eid,start=a,end=b,strand=row['strand']))
                summary['input_coordinate_checks'].append(dict(format=kind,sample=sample,evidence_id=eid,agreement=True))
        gb=output/(topology+'-genbank')
        config=output/(topology+'-config.json');config.write_text('{"max_gap":null,"context_window":360}\n')
        pairs,excluded,receipt=characterise([gb/'evidence.json'],gb/'roles.json',gb/'context.json',gb/'assembly.fna',config)
        assert receipt['valid'] and len(pairs)==1 and not excluded
        all_pairs.extend(pairs)
        panels.append(dict(sample_id=sample,evidence=[str((gb/'evidence.json').resolve())],roles=str((gb/'roles.json').resolve()),assembly_context=str((gb/'context.json').resolve()),assembly_fasta=str((gb/'assembly.fna').resolve()),anchor=dict(evidence=str((gb/'evidence.json').resolve()),evidence_id=chosen[0])))
    (output/'resistarch-native.svg').write_text(context_svg(sorted(all_pairs,key=lambda p:p['sample_id'])))
    manifest=output/'cohort.json';manifest.write_text(json.dumps(dict(schema_version=1,title='Generic standard-annotation import',panels=panels),indent=2)+'\n')
    assert write_comparison(manifest,output/'comparison',360)['valid']
    # Both established renderers receive the same selected ORIGINAL SeqFeatures.
    # Their display API is0-based half-open; audit below converts once to1-based inclusive.
    gd=GenomeDiagram.Diagram('Generic annotations — GenomeDiagram')
    gv=GenomeViz(fig_width=180/25.4,fig_track_height=.85,feature_track_ratio=.5)
    for level,(sample,r) in enumerate(sorted(raw_records.items()),1):
        topology='circular' if r.annotations['topology']=='circular' else 'linear'
        label=topology
        track=gd.new_track(3-level,name=label,greytrack=True,greytrack_labels=1,greytrack_fontsize=9,greytrack_fontcolor=HexColor('#263238'),height=1,
                           scale_largetick_interval=200,scale_smalltick_interval=100,scale_largetick_labels=True,scale_smalltick_labels=False,scale_fontsize=8,scale_fontangle=0)
        feature_set=track.new_set()
        pt=gv.add_feature_track(label,1000,labelsize=9,label_kws={'rotation':0})
        for index,eid in enumerate(selected[sample]):
            feature=r.features[int(eid[3:])-1]
            name=next((feature.qualifiers[k][0] for k in ('label','gene','locus_tag','product') if k in feature.qualifiers),eid)
            color='#247b8a' if index==0 else '#896ca7'
            wrapped=feature_set.add_feature(deepcopy(feature),name=name,label=True,label_size=8,label_angle=0,label_strand=1,sigil='ARROW',color=HexColor(color))
            native={(a+1,b) for a,b in wrapped.locations}
            original={(int(p.start)+1,int(p.end)) for p in feature.location.parts}
            assert native==original
            for tool in ('GenomeDiagram','pyGenomeViz'):
                for a,b in sorted(original):coordinate_rows.append(dict(tool=tool,sample=sample,evidence_id=eid,start=a,end=b,strand='+' if feature.location.strand==1 else '-'))
            # Public simple-feature API for each ORIGINAL part: no intron model.
            # Only the terminal biological part gets an arrowhead; others are boxes.
            for part_index,part in enumerate(feature.location.parts,1):
                qualifiers=deepcopy(feature.qualifiers)
                qualifiers['comparison_label']=[name+(f' [{part_index}/{len(feature.location.parts)}]' if len(feature.location.parts)>1 else '')]
                item=SeqFeature(deepcopy(part),type=feature.type,qualifiers=qualifiers)
                pt.add_features(item,plotstyle='arrow' if part_index==len(feature.location.parts) else 'box',
                                label_type='comparison_label',fc=color,ec=color,text_kws={'size':9,'rotation':0})
    gd.draw(format='linear',pagesize=(180*mm,65*mm),fragments=1,start=0,end=1000,track_size=.55)
    gd.write(str(output/'genomediagram.svg'),'SVG')
    # Explicit white page for consistent embedding on light or dark sites.
    page=ET.parse(output/'genomediagram.svg');page.getroot().insert(0,ET.Element('{http://www.w3.org/2000/svg}rect',dict(width='100%',height='100%',fill='white')))
    page.write(output/'genomediagram.svg',encoding='unicode')
    gv.set_scale_xticks(labelsize=8,unit='bp');fig=gv.plotfig(fast_render=False);fig.savefig(output/'pygenomeviz.svg',format='svg',metadata={'Date':None},bbox_inches='tight')
    svg=output/'pygenomeviz.svg'
    svg.write_text('\n'.join(line.rstrip() for line in svg.read_text().splitlines())+'\n')
    with (output/'coordinates.tsv').open('w',newline='') as handle:
        writer=csv.DictWriter(handle,fieldnames=['tool','sample','evidence_id','start','end','strand'],delimiter='\t',lineterminator='\n');writer.writeheader();writer.writerows(coordinate_rows)
    summary.update(selected_features=selected,coordinate_check_count=len(summary['input_coordinate_checks']),
                   scope_limits='input/location-object audit and visual inspection; not external-renderer pixel equivalence, independent empirical validation or annotation correctness',
                   coordinate_conventions='source GenBank1-based; Biopython/visualizer objects0-based-half-open; ResistArch1-based-inclusive; original circular parts retained',
                   compound_display='GenomeDiagram native CompoundLocation parts; pyGenomeViz public add_features on copied original simple parts with explicit part labels; no exon/intron model, no alignment links')
    contact_sheet(output)
    summary['figure_sha256']={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in output.glob('*.svg')}
    summary['figure_sha256']['comparison/neighbourhoods.svg']=hashlib.sha256((output/'comparison/neighbourhoods.svg').read_bytes()).hexdigest()
    (output/'comparison.json').write_text(json.dumps(summary,indent=2,sort_keys=True)+'\n')
    print(json.dumps({'synthetic_format_feature_checks':summary['coordinate_check_count'],'figures':list(summary['figure_sha256']),'annotation_callers':'NOT_RUN'}))


if __name__=='__main__':run(Path(sys.argv[1]))
