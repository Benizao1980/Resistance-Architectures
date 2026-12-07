"""Invent generic paired GenBank/GFF3 annotations; no caller, genome download or inference."""
from pathlib import Path
import argparse,json,hashlib
from Bio import SeqIO
from Bio.Seq import Seq
from Bio.SeqRecord import SeqRecord
from Bio.SeqFeature import SeqFeature,SimpleLocation,CompoundLocation,BeforePosition


def generate(root):
    root.mkdir()
    for topology in ('linear','circular'):
        sid='SYN_'+topology.upper()+'.1';folder=root/topology;folder.mkdir()
        r=SeqRecord(Seq('A'*1000),id=sid,name=sid.split('.')[0],description='Entirely invented generic annotation interoperability fixture')
        r.annotations={'molecule_type':'DNA','topology':topology,'date':'01-JAN-2000'}
        features=[SeqFeature(SimpleLocation(0,1000,strand=1),type='source',qualifiers={'organism':['synthetic construct'],'mol_type':['genomic DNA']}),
                  SeqFeature(SimpleLocation(100,200,strand=1),type='gene',qualifiers={'locus_tag':['A'],'gene':['alpha'],'note':['first note','second note']}),
                  SeqFeature(SimpleLocation(300,400,strand=-1),type='CDS',qualifiers={'locus_tag':['B'],'product':['generic beta'],'codon_start':['2'],'db_xref':['SYN:1','SYN:2']}),
                  SeqFeature(SimpleLocation(400,450,strand=1),type='misc_feature',qualifiers={'label':['gamma'],'note':['semi; comma, equals= and spaces']})]
        if topology=='circular':
            features += [SeqFeature(CompoundLocation([SimpleLocation(949,1000,strand=1),SimpleLocation(0,20,strand=1)]),type='misc_feature',qualifiers={'label':['wrap_plus']}),
                         SeqFeature(CompoundLocation([SimpleLocation(0,10,strand=-1),SimpleLocation(979,1000,strand=-1)]),type='misc_feature',qualifiers={'label':['wrap_minus']})]
        else:
            features += [SeqFeature(SimpleLocation(899,950,strand=1),type='misc_feature',qualifiers={'label':['edge']}),
                         SeqFeature(SimpleLocation(BeforePosition(500),600,strand=1),type='misc_feature',qualifiers={'label':['fuzzy']})]
        features.append(SeqFeature(SimpleLocation(300,400,strand=-1),type='gene',qualifiers={'locus_tag':['B'],'gene':['beta']}))
        r.features=features;SeqIO.write(r,folder/'annotations.gb','genbank');SeqIO.write(r,folder/'assembly.fna','fasta')
        rows=[f'##gff-version 3',f'##sequence-region {sid} 1 1000',
              f'{sid}\tSynthetic\tregion\t1\t1000\t.\t+\t.\tID=region;Is_circular={str(topology=="circular").lower()}',
              f'{sid}\tSynthetic\tgene\t101\t200\t.\t+\t.\tID=A;Name=alpha;Note=first%20note,second%20note',
              f'{sid}\tSynthetic\tCDS\t301\t400\t.\t-\t1\tID=B;Parent=gene_B;Name=generic%20beta;Dbxref=SYN:1,SYN:2',
              f'{sid}\tSynthetic\tmisc_feature\t401\t450\t.\t+\t.\tID=C;Name=gamma;Note=semi%3B%20comma%2C%20equals%3D%20and%20spaces']
        if topology=='circular':
            rows += [f'{sid}\tSynthetic\tmisc_feature\t950\t1020\t.\t+\t.\tID=W;Name=wrap_plus',f'{sid}\tSynthetic\tmisc_feature\t980\t1010\t.\t-\t.\tID=V;Name=wrap_minus']
        else:
            rows += [f'{sid}\tSynthetic\tmisc_feature\t900\t950\t.\t+\t.\tID=E;Name=edge',f'{sid}\tSynthetic\tmisc_feature\t501\t600\t.\t+\t.\tID=F;Name=fuzzy;partial=true']
        rows.append(f'{sid}\tSynthetic\tgene\t301\t400\t.\t-\t.\tID=gene_B;Name=beta;locus_tag=B')
        (folder/'annotations.gff3').write_text('\n'.join(rows)+'\n')
        roles={'ann000002':{'role':'resistance_determinant','provenance':'Explicit synthetic anchor role; not biological evidence'},'ann000003':{'role':'mobile_element','provenance':'Explicit synthetic comparison role; not biological evidence'},'ann000005':{'role':'mobile_element','provenance':'Explicit synthetic comparison role; not biological evidence'}}
        for format_name,source in [('genbank','annotations.gb'),('gff3','annotations.gff3')]:
            declaration=dict(schema_version=1,annotation_sha256=hashlib.sha256((folder/source).read_bytes()).hexdigest(),assembly_sha256=hashlib.sha256(('>'+sid+'\n'+'A'*1000+'\n').encode()).hexdigest(),assignments=roles)
            (folder/('roles-'+format_name+'.json')).write_text(json.dumps(declaration,indent=2)+'\n')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('output',type=Path);generate(p.parse_args().output)
