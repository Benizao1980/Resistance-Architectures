"""Invented annotations only: dense/overlapping labels, topology and export stress."""
from pathlib import Path
import hashlib,json,sys
from resistarch.comparative import write_comparison
from resistarch.figure_export import export_figure


def dump(path,data):
    raw=(json.dumps(data,indent=2,sort_keys=True)+'\n').encode();path.write_bytes(raw)
    return hashlib.sha256(raw).hexdigest()


def make_inputs(directory):
    directory.mkdir();panels=[]
    for sample,topology,anchor in [('DENSE_A','linear',1501),('DENSE_B','circular',40),('DENSE_C','linear',140)]:
        folder=directory/sample;folder.mkdir();seq='A'*4000;raw=('>ctg1\n'+seq+'\n').encode();(folder/'assembly.fna').write_bytes(raw)
        assembly_hash=hashlib.sha256(raw).hexdigest()
        dump(folder/'context.json',dict(schema_version=1,sample_id=sample,assembly_accession_version='SYNTHETIC_'+sample,
            assembly_sha256=assembly_hash,coordinate_system='1-based-inclusive',contigs=[dict(contig_id='ctg1',length=4000,
            sequence_sha256=hashlib.sha256(seq.encode()).hexdigest(),topology=topology,boundary='known_closed' if topology=='circular' else 'assembly_break',topology_evidence='Invented coordinate example only')]))
        rows=[dict(evidence_id='anchor',sample_id=sample,contig_id='ctg1',start=anchor,end=anchor+99,strand='+',feature_kind='other',label='selected anchor',evidence_status='observed',wraps_origin=False)]
        for i in range(24):
            start=anchor-250+i*27
            if topology=='circular':start=(start-1)%4000+1
            else:start=max(1,start)
            end=(start+79-1)%4000+1 if topology=='circular' else start+79
            rows.append(dict(evidence_id=f'f{i:02}',sample_id=sample,contig_id='ctg1',start=start,end=end,strand='unknown' if i==5 else ('-' if i%2 else '+'),feature_kind='other',
                label=f'generic feature {i:02}'+(' overlapping annotation' if i%4==0 else ''),evidence_status=['observed','observed','partial','ambiguous'][i%4],wraps_origin=end<start))
        digest=dump(folder/'evidence.json',dict(schema_version=2,scientific_hold='HOLD',provenance=dict(source_tool='SyntheticAnnotations',source_version='1',database_version='SYNTHETIC',source_sha256=hashlib.sha256(sample.encode()).hexdigest(),coordinate_system='1-based-inclusive'),observations=rows))
        dump(folder/'roles.json',dict(schema_version=1,roles=[dict(source_sha256=digest,sample_id=sample,evidence_id=r['evidence_id'],role='resistance_determinant' if r['evidence_id']=='anchor' else ('mobile_element' if int(r['evidence_id'][1:])%4==0 else 'other'),provenance='Explicit invented role; no biological evidence',assembly_sha256=assembly_hash) for r in rows]))
        panels.append(dict(sample_id=sample,evidence=[sample+'/evidence.json'],roles=sample+'/roles.json',assembly_context=sample+'/context.json',assembly_fasta=sample+'/assembly.fna',anchor=dict(evidence=sample+'/evidence.json',evidence_id='anchor')))
    dump(directory/'cohort.json',dict(schema_version=1,title='Generic dense annotation neighbourhoods',panels=panels))
    return directory/'cohort.json'


def run(output):
    output.mkdir();manifest=make_inputs(output/'inputs')
    styles={'muted-all':dict(palette='muted',labels='all',width_mm=240,label_size_pt=8,label_wrap=18),
            'earth-anchors':dict(palette='earth',labels='anchors',width_mm=180,label_size_pt=8),
            'muted-none':dict(palette='muted',labels='none',width_mm=180)}
    for name,style in styles.items():
        receipt=write_comparison(manifest,output/name,450,style);assert receipt['valid'],receipt
        for dpi in ((300,) if name=='muted-all' else (300,600)):
            receipt=export_figure(output/name/'neighbourhoods.svg',output/(name+f'-{dpi}dpi'),['pdf','png'] if dpi==300 else ['png'],style['width_mm'],dpi)
            assert receipt['valid'],receipt
    style=dict(palette='muted',width_mm=180,labels='all',label_size_pt=8)
    receipt=write_comparison(Path(__file__).resolve().parents[1]/'comparative/cohort.json',output/'muted-overview',750,style);assert receipt['valid'],receipt
    for dpi in (300,600):
        receipt=export_figure(output/'muted-overview/neighbourhoods.svg',output/f'muted-overview-{dpi}dpi',['pdf','png'] if dpi==300 else ['png'],180,dpi);assert receipt['valid'],receipt
    print('Four synthetic views; PDF and 300/600 dpi PNG exports complete (all-label tall proof: 300 dpi).')


if __name__=='__main__':run(Path(sys.argv[1]))
