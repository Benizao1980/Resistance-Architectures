# Independent empirical spatial evaluation — focused plan

**Proposed only. No new data retrieval, caller execution, HPC job or spatial
analysis is authorised or performed by this document.** The accepted two-reference
annotation import/report assessment remains frozen and is not repeated.

## Question and minimal dataset

Test whether ResistArch preserves independently established **annotation interval
relationships**: same-contig distance, adjacency, overlap, genomic order, strand-
relative position/orientation and boundary uncertainty. This is not biological
IS detection, a resistance mechanism or physical insertion-event validation.

Propose 2–3 permission-cleared precomputed assemblies with existing independently
sourced resistance **and separate MGE annotations**, selecting approximately
8–12 reviewable pairs before inspecting ResistArch results. Record every selected
and excluded pair. No broad screening to fill categories. If a category is not
available empirically, report it missing and keep its synthetic test separate.

First target verified linear draft contigs with declared assembly-break provenance.
The two complete references used for import/reporting must NOT be relabelled linear
if their replicons are circular. Current circular geometry is unsupported; retain
that exclusion. Do not silently linearise, rotate, splice or concatenate contigs.

## Required intake and rights

Per assembly: exact accession/version and FASTA SHA-256; per-contig ID, sequence
hash, length and supported topology/boundary evidence. Per annotation: exact saved
artifact/version/hash, original coordinates/convention, evidence ID, uncertainty
status and explicit source-to-assembly link. Per role: reviewed resistance/MGE
category and provenance. Taxonomy, gene names and AMRFinderPlus AMR results alone
cannot supply MGE evidence. A partial homology annotation remains partial.

Verify exact dataset/annotation/reference licences and redistribution permission;
public access or software licence alone is not blanket resource permission. Retain
raw material locally outside GitHub unless separately cleared. No unpublished
manuscript inputs, clinical metadata or old cohort results are eligible by default.

## Oracle and independent review before execution

Freeze a per-pair oracle from original annotation records and exact assembly
lengths, without using ResistArch to generate expected values. Primary reviewer
and independent second reviewer/check record identity, date, scope, disagreements
and the exact oracle/input hashes. Computational extraction remains labelled an
aid; no replacement of required human sign-off. Include expected exclusions/nulls.

For each resistance/MGE pair, independently record IDs, assembly/contig, inclusive
intervals, strands, roles/statuses, genomic side, overlap length, intervening bases,
relative position, orientation, boundary clearance/context truncation, evaluated/
excluded status and reason. Apply the accepted integer conventions (e.g. [101,200]
and [211,250] have 10 intervening bases; [201,250] is adjacent; [200,250] overlaps1).

## Comparisons and denominators

Compare every eligible pair and every excluded record, reporting numerator and
denominator separately for: pair membership, coordinates/roles preserved, exact
gap/overlap, adjacency/containment, orientation/position, boundary flags and explicit
exclusion reasons. Retain missing/unexpected/duplicate pairs and all discrepant
fields; never change the oracle simply to match software. Unknown strand may have
a valid distance but unresolved orientation. Different contigs have undefined
distance, not zero. No pooled 'accuracy' concealing category failures.

Repeat approved software-only runs into new directories and compare TSV/JSON/SVG
hashes. Check plotted intervals against machine-readable source coordinates and
shared scale independently of visual appeal. Report wall time, peak memory,
configuration, software commit and every exclusion. Initial proposed cap: <=3
assemblies, <=12 intended pairs, <=10minutes and <=1GB RAM; do not override existing
input/pair/figure safety limits. A permission/identity/topology failure stops that
case; no silent repair or extra analysis. No HPC/caller job in this plan.

## Acceptance and reporting

Require exact declared geometry/pair/exclusion agreement or document unresolved
issues as blockers. Review the report before public spatial-validation claims.
Small purposive examples cannot establish population prevalence, organism-wide
performance, functional cassette equivalence or genotype-to-phenotype causality.
Synthetic cohort visualisation can proceed independently while intake/review is
pending. Do not wait for or expand the accepted annotation evaluation.

## Pair-oracle intake template

`evaluation/spatial_pair_oracle_template.tsv` is an empty intake template, not
evaluation results. Record literal native coordinates, exact artifact hashes,
separate resistance/mobile source records, topology/boundary status and expected
geometry or exclusion for each pair. Freeze the completed table with independent
reviewer/date and documented dataset permissions before running the spatial
evaluation. Derive expectations by independent coordinate inspection, not by
copying ResistArch outputs. This planning increment authorises no screening,
caller execution or new empirical import/reporting evaluation.
