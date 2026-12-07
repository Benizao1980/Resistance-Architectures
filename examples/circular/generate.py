"""Write invented annotation/FASTA bundles only, into a NEW explicit directory."""
import argparse,csv,hashlib,io,json
from pathlib import Path


def generate(root):
    root.mkdir()
    cases=[('RING_PLUS',950,20,'+',[(31,60,'-','near'),(900,930,'+','left')],'circular'),
           ('SHIFTED',450,520,'+',[(531,560,'-','near'),(400,430,'+','left')],'circular'),
           ('RING_MINUS',950,20,'-',[(31,60,'+','near'),(900,930,'-','left')],'circular'),
           ('SPLIT_VIEW',500,520,'+',[(650,350,'-','long')],'circular'),
           ('LINEAR',950,970,'+',[(981,1000,'-','near')],'linear')]
    panels=[]
    def write(path,data):path.write_text(json.dumps(data,indent=2,sort_keys=True)+'\n')
    for sample,a,b,strand,mobile,topology in cases:
        folder=root/sample;folder.mkdir();raw=b'>SYN_CONTIG\n'+b'A'*1000+b'\n'
        (folder/'assembly.fna').write_bytes(raw);assembly=hashlib.sha256(raw).hexdigest()
        context=dict(schema_version=1,sample_id=sample,assembly_accession_version='SYNTHETIC_'+sample+'.1',assembly_sha256=assembly,coordinate_system='1-based-inclusive',contigs=[dict(contig_id='SYN_CONTIG',length=1000,sequence_sha256=hashlib.sha256(b'A'*1000).hexdigest(),topology=topology,boundary='known_closed' if topology=='circular' else 'assembly_break',topology_evidence='Explicit invented fixture; not inferred from sequence')])
        write(folder/'context.json',context);roles=[]
        for kind,coordinates in [('resistance',[(a,b,strand,'anchor')]),('mobile',mobile)]:
            rows=[dict(evidence_id=name,sample_id=sample,contig_id='SYN_CONTIG',start=s,end=e,strand=t,feature_kind='AMR' if kind=='resistance' else 'IS',label='anchor_R' if kind=='resistance' else 'MGE_'+name,evidence_status='partial' if name=='long' else 'observed',wraps_origin=s>e) for s,e,t,name in coordinates]
            buffer=io.StringIO();writer=csv.DictWriter(buffer,fieldnames=list(rows[0]),delimiter='\t',lineterminator='\n');writer.writeheader();writer.writerows(rows)
            source=buffer.getvalue().encode();(folder/(kind+'-source.tsv')).write_bytes(source)
            data=dict(schema_version=2,scientific_hold='HOLD',provenance=dict(source_tool='Synthetic'+kind.title(),source_version='1',database_version='SYNTHETIC_NO_DATABASE',source_sha256=hashlib.sha256(source).hexdigest(),coordinate_system='1-based-inclusive'),observations=rows)
            file=folder/(kind+'.json');write(file,data);digest=hashlib.sha256(file.read_bytes()).hexdigest()
            roles.extend(dict(source_sha256=digest,sample_id=sample,evidence_id=r['evidence_id'],role='resistance_determinant' if kind=='resistance' else 'mobile_element',provenance='Explicit invented role; no biological claim',assembly_sha256=assembly) for r in rows)
        write(folder/'roles.json',dict(schema_version=1,roles=roles));write(folder/'config.json',dict(max_gap=None,context_window=180))
        panels.append(dict(sample_id=sample,evidence=[sample+'/resistance.json',sample+'/mobile.json'],roles=sample+'/roles.json',assembly_context=sample+'/context.json',assembly_fasta=sample+'/assembly.fna',anchor=dict(evidence=sample+'/resistance.json',evidence_id='anchor')))
    write(root/'cohort.json',dict(schema_version=1,title='Synthetic circular and linear neighbourhoods',panels=panels))
    (root/'samples.tsv').write_text('sample_id\n'+'\n'.join(p[0] for p in cases)+'\n')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('output',type=Path)
    generate(parser.parse_args().output)
