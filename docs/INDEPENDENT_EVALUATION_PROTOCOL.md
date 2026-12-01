> Phase 5 update: controlled new caller runs are now conditionally authorised.
> See [protocol v2](../evaluation/CONTROLLED_RUN_PROTOCOL_V2.md) and pinned plan.
> The v1 historical-table-only restriction below is superseded; retain v1 as the
> original protocol record. No empirical execution/results are claimed yet.

# Independent evaluation protocol — draft v1, 1 December 2026

**Status: proposed, not externally preregistered; no empirical execution approved
or performed.** Owner scientific/rights review and a frozen dated accession and
artifact manifest are gates before execution. Synthetic tests validate software
contracts only. This protocol does not reopen manuscript analyses or lift HOLDs.

## Scope and independently answerable questions

Primary task: accurately import and descriptively report saved annotation evidence.
Measure parsing/field preservation, coordinate conventions and record aggregation.
This is distinct from accuracy of the upstream biological caller. No phenotype,
expression, promoter activity, physical IS copy-number or novelty endpoint.

1. Format concordance: do all supported source rows map exactly to specified
   normalized fields, retained unresolved states and source-row IDs?
2. Coordinate correctness: are inclusive endpoints, strand, contig matching and
   supplied bounds preserved against an independently written annotation oracle?
3. Reporting correctness: do per-isolate/group totals and denominators agree with
   a second independent count, including empty/missing/unresolved records?
4. Separate future caller study: biological detection would require independently
   adjudicated locus truth, complete/partial/ambiguous negatives and an approved
   analysis plan. Annotation agreement alone is not biological ground truth.

## Dataset and permission gate (before selection or download)

Use a small, openly accessible, published assembly/annotation collection with
explicit reuse/redistribution permission, initially including A. baumannii and a
second bacterial species for species-independent format testing. No unpublished
Acinetobacter study samples, private metadata, frozen study outputs or HPC input.

Candidate sources are NCBI RefSeq/GenBank published assemblies and independently
archived annotation supplements with explicit licences. **No collection is yet
rights-cleared or selected.** Public availability alone is insufficient: the
[GenBank data-usage policy](https://www.ncbi.nlm.nih.gov/genbank/about/) notes
possible submitter rights; [NCBI policies](https://www.ncbi.nlm.nih.gov/home/about/policies/)
also distinguish government-created information and protected third-party items.
Verify the exact accession/revision, publication supplement licence, source-code
licence and caller database terms separately. If rights are unclear, seek owner
review or replace the candidate; do not infer permission from a download link.

Freeze a reviewed manifest before any run, with one entry per input: accession
version/DOI, origin URL, file SHA256, publication, author/rights holder, licence
and permission evidence/URL/date, redistribution decision, tool/database version,
assembly/annotation provenance, coordinate convention and scope, planned expected
outputs, exclusions and reviewer. No clinical metadata needed. Data stays outside
the source tree unless explicit redistribution clearance is recorded.

## Sampling and comparator plan

Propose at most 12 assemblies (up to six per species), with existing saved output
if permission-cleared. Select without reference to ResistArch success; include
complete and fragmented assemblies, both strands, contig-end/partial records,
non-AMR plus annotations, ambiguous methods and zero-record reports. Track
ascertainment limits; neither this small purposive set nor caller databases
represent population prevalence. Missing edge cases stay explicit, not fabricated
as empirical observations. Synthetic challenge cases remain separately labelled.

For primary software agreement, use the exact pinned AMRFinderPlus 4.2.7 TSV
profile and archived version-matched output; format audit against the official
upstream file and independent human table extraction. Do not run a caller to
manufacture an expected answer. Other versions are unsupported test exclusions,
not successful imports. Actual tool execution, if needed later, requires a
separate approved plan with pinned database, resources and commands.

ISMapper, ISEScan, ISseeker, MobileElementFinder and BacAnt address partly different
tasks/inputs; consult the existing software comparison. Do not pool their counts
or rank detection sensitivity as if they share a truth definition. A future
comparison must pin exact versions/reference releases, harmonize IS-family/locus
units and assembly/read requirements, and distinguish homology hits from events
and functional effects. They are not required dependencies for reporting QC.

## Blinding, outcomes and discrepancies

A reviewer independent of adapter implementation records expected field mappings,
strand/endpoints and manual totals before running ResistArch. A second reviewer
adjudicates discrepancies using the original source bytes and approved reference
annotation; preserve disagreements and uncertainty. Never alter an expected value
solely to make a test pass. Version corrections as new fixtures with rationale.

Report n eligible/excluded artifacts and rows; exact field/coordinate agreement
numerators and denominators; missing/partial/ambiguous/not-assessed strata;
parse failures, unsupported versions, hash/bounds mismatches; unique-isolate and
record totals; runtime and peak-memory measurement method/environment. Publish
per-artifact discrepancies where permitted, not solely a pooled percentage.
No confidence interval across correlated annotation rows. If inferential intervals
are later justified, resample independent assemblies (not HSPs/rows), retain
sampling limits, predeclare seeds and avoid population-performance claims.

## Budget, stopping and reproducibility

Proposed software-only pass: local CPU, <=12 saved tables, <=100 MB total inputs,
<=10 minutes and <=1 GB memory; no database downloads/inference/HPC. Measure and
stop if exceeded; request a revised plan. Fail closed on permissions, unsupported
format, unknown assembly match or irreconcilable coordinate provenance. Retain
original inputs/read-only hashes and all failure receipts. No silent exclusion.

Archive environment/lock or resolved dependency list, software commit, commands,
configuration, roster, oracle, input/output hashes and exclusions. Run twice and
compare report bytes. A corrected-method result is a separate version, never a
replacement of frozen historical manuscript values. Review and sign off findings
before publishing any empirical validation claim or a validated release.
