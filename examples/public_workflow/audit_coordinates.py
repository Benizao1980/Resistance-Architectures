"""Independent source-column check; no Biopython, gffutils or ResistArch parsing."""
import csv,json,hashlib
from pathlib import Path
from urllib.parse import unquote
import sys
inputs=Path(sys.argv[1]);bundles=Path(sys.argv[2]);output=Path(sys.argv[3]);output.mkdir()
summaries=[];checks=[];exceptions=[]
def fasta_hashes(lines):
 result={};current=None;sequence=[]
 for line in lines:
  if line.startswith('>'):
   if current is not None:result[current]=hashlib.sha256(''.join(sequence).upper().encode()).hexdigest()
   current=line[1:].split()[0];sequence=[]
  else:sequence.append(line.strip())
 if current is not None:result[current]=hashlib.sha256(''.join(sequence).upper().encode()).hexdigest()
 return result

for assembly in ('GCA_003436535.1','GCA_003438585.1'):
 expected={};duplicates=set()
 with (inputs/(assembly+'.gff3')).open() as handle:
  for line in handle:
   if line.startswith('##FASTA'):break
   if not line.strip() or line.startswith('#'):continue
   cols=line.rstrip('\n').split('\t')
   if cols[2]!='CDS':continue
   attrs={k:unquote(v) for k,v in (item.split('=',1) for item in cols[8].split(';') if '=' in item)}
   tag=attrs.get('locus_tag')
   if not tag:continue
   if tag in expected:duplicates.add(tag)
   expected[tag]=(cols[0],int(cols[3]),int(cols[4]),cols[6])
 with (inputs/(assembly+'.gff3')).open() as handle:
  for line in handle:
   if line.startswith('##FASTA'):break
  source_sequences=fasta_hashes(handle)
 with (bundles/assembly/'assembly.fna').open() as handle:imported_sequences=fasta_hashes(handle)
 if not source_sequences:raise ValueError('paired GFF3 lacks embedded sequence oracle')
 sequence_agreement=sum(imported_sequences.get(k)==v for k,v in source_sequences.items())
 counts=dict(source_contigs=len(source_sequences),sequence_agreement=sequence_agreement,sequence_discrepancies=len(set(source_sequences)|set(imported_sequences))-sequence_agreement,source_cds=len(expected),exact_coordinate_checks=0,exact_agreement=0,unresolved_locations_retained=0,unmatched=0,discrepancies=0)
 with (bundles/assembly/'source_records.tsv').open() as handle:
  for row in csv.DictReader(handle,delimiter='\t'):
   if row['source_feature_type']!='CDS':continue
   tags=json.loads(row['qualifiers_json']).get('locus_tag',[])
   tag=tags[0] if len(tags)==1 else None
   if tag not in expected or tag in duplicates:
    counts['unmatched']+=1;exceptions.append(dict(assembly=assembly,evidence_id=row['evidence_id'],reason='missing_or_ambiguous_source_locus'));continue
   if not row['start']:
    counts['unresolved_locations_retained']+=1;exceptions.append(dict(assembly=assembly,evidence_id=row['evidence_id'],reason=row['unresolved_reason'],gff_interval=expected[tag],original_parts=json.loads(row['original_parts_json'])));continue
   actual=(row['contig_id'],int(row['start']),int(row['end']),row['strand']);counts['exact_coordinate_checks']+=1
   agreement=actual==expected[tag];counts['exact_agreement']+=agreement;counts['discrepancies']+=not agreement
   checks.append(dict(assembly=assembly,evidence_id=row['evidence_id'],source_locus=tag,contig=expected[tag][0],expected_start=expected[tag][1],expected_end=expected[tag][2],expected_strand=expected[tag][3],agreement=agreement))
 summaries.append(dict(assembly=assembly,**counts))
with (output/'coordinate-expectations.tsv').open('w') as handle:
 writer=csv.DictWriter(handle,fieldnames=list(checks[0]),delimiter='\t',lineterminator='\n');writer.writeheader();writer.writerows(checks)
(output/'coordinate-exceptions.json').write_text(json.dumps(exceptions,indent=2)+'\n')
(output/'coordinate-review-summary.json').write_text(json.dumps(dict(scope='paired saved GFF3 CDS coordinates versus GenBank-imported exact CDS; not biological annotation truth',independent_human_review='PENDING',summary=summaries),indent=2)+'\n')
print(json.dumps(summaries,indent=2))
