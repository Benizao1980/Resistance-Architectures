# First empirical checkpoint — 1 December 2026

This records actual input acquisition and runtime inspection, not completed
concordance evaluation. No broad audit or historical-table search repeated.

## Acquired public inputs

The two selected exact NCBI reference versions were downloaded locally with the
Datasets API, with genomic FASTA and exact assembly report. No genome bytes,
private paths, clinical metadata or database payload are committed here.
`first_reference_inputs_20261201.json` contains exact download URLs, ZIP/FASTA/
assembly-report/contig-table hashes and the data-use basis. NCBI's published usage
policy places no NCBI restrictions and notes possible submitter rights; retain
that caveat and no blanket third-party permission claim. No additional restriction
was identified in the acquired public assembly reports.

- GCF_000069245.1 (A. baumannii AYE): 5 sequences, 4,048,735 bp.
- GCF_000240185.1 (K. pneumoniae HS11286): 7 sequences, 5,682,322 bp.

FASTA IDs are unique. Summed sequence lengths match each NCBI exact-accession
assembly report. No sequence inference, AMR calling, annotation generation or
ResistArch empirical import has occurred. Payloads remain outside the public tree.

## Existing Arizona environment: inspected, not altered

The authorised arizona-login connection works. Its existing amrfinder environment
has caller **4.0.23**, BLAST **2.16.0**, HMMER **3.4**. The caller's default
share/amrfinderplus/data/latest path is absent. No environment activation, install,
upgrade, database update or original research file access was performed. No
pending unrelated research jobs were modified or reused; no running compute
allocation was available in the read-only queue check.

Do not run4.0.23 and relabel it4.2.7. A separately staged4.2.7 binary with pinned
database may reuse read-only existing dependencies only after version/runtime
compatibility checks. It must not replace any binary, symlink, environment or
shared database. Caller/database file hashes must be frozen before execution.

Arizona prohibits computation on login nodes:
https://hpcdocs.hpc.arizona.edu/quick_start/logging_in/
Use a specifically approved compute allocation, never the login host. Earlier
programme instructions prohibit new HPC submissions without permission. The
requested concrete scope is one two-reference job,2 CPUs,4 GB,30 minutes, with
isolated paths. Approval was requested; no submission yet. The companion batch
script is deliberately not self-submitting and refuses a non-Slurm context.

## Before ResistArch

After permitted caller execution, independently review expected source-row field
mappings, exact inclusive coordinates/strands, source-row counts/status counts,
contig membership/bounds and expected descriptive totals. Freeze that oracle and
review evidence **before** invoking ResistArch. The software implementer or a
second parser alone cannot certify the independent-human-review requirement.
Reviewer identity/second check remains outstanding. Source annotations are not
biological detection truth. Until these steps, concordance stays NOT ASSESSED.

Run new-directory import/report commands from protocol v2 only after those gates.
Retain every caller/import failure, mismatch, exclusion, runtime and hash. No
replacements of historical manuscript results and no scientific HOLD clearance.
