# Controlled empirical software evaluation — protocol v2

Phase 5 explicitly authorises a small new AMRFinderPlus 4.2.7 run on independent
public references, subject to documented permissions. This supersedes the v1
restriction to historical saved tables; **stop searching exclusively for old
4.2.7 outputs**. It does not approve a large genomic screen, study reanalysis,
biological detection benchmark, unreviewed publication or merge.

## Fixed initial collection and provenance

Start with two assemblies, not six: A. baumannii AYE **GCF_000069245.1** (Genoscope,
current complete genome, 4,048,735 bp) and K. pneumoniae HS11286
**GCF_000240185.1** (current complete genome, 5,682,322 bp; paired GenBank assembly
**GCA_000240185.2**, which must not be silently substituted). NCBI Datasets report
metadata checked 1 December 2026; exact URLs and declared statuses in
controlled_run_plan.json. These are independent of the frozen Acinetobacter
manuscript collection; no historical study results used as truth.

The initially checked ATCC17978 RefSeq GCF_000015425.1 is suppressed, so excluded.
Two candidate accession guesses resolved to other species and were rejected on
metadata, before selection. Record these selection discrepancies rather than
silently omitting them. No selected accession is inferred from a strain name.

NCBI's [GenBank policy](https://www.ncbi.nlm.nih.gov/genbank/about/) places no NCBI
restrictions but notes potential submitter rights. Record submitter/publication,
source policy and any additional conditions for **each exact assembly** before
retrieval. Public access is not a blanket contributor permission certificate.
Per-artifact review remains pending; do not copy genomes, clinical metadata or
caller/database resources into this repository. Retain downloaded inputs locally
read-only, with SHA256 of exact FASTA/package and assembly reports, not invented
hashes of metadata declarations. No contributor permission is asserted here.

## Caller, database and environment pins

Caller 4.2.7, upstream source commit 76bf8527b3cabc6a08fdc0e20783e594bba162e3.
Official asset metadata gives SHA256
68045a8bccdbe3c5dcdf941bebe2352ed419758a9914c41f48f0bbbd6fbade56 for
amrfinder_binaries_v4.2.7.tar.gz. Verify it against downloaded bytes before use;
a release tag alone is not a runtime pin. Do not execute a foreign-architecture
binary on this macOS arm64 host or silently use an unpinned emulator/container.
No caller/container runtime is currently installed; an isolated compatible runtime
must be provisioned and its binary/dependency/image hashes recorded first.

Database is **4.2/2026-03-24.1**, official versioned directory verified. Do not use
`latest` or a guessed date-only path. Freeze every downloaded file hash and database
version/format files; record local BLAST/HMMER index creation and dependency
versions. Versioned directory is not proof of immutable file bytes. Review code,
database/reference terms independently; do not redistribute payloads in GitHub.

## Bounded execution plan

Two selected FASTAs total approximately 9.8 Mb, downloaded only after permissions
review. At most six references (three per species) remain the hard authorisation
cap; adding any beyond the two initial references requires an updated fixed
manifest and rationale before outcome inspection. No reads, phenotype metadata,
new assembly, phylogeny, inference, HPC or broad reference screening.

The old 100 MB/10-minute software-only budget excluded caller setup. Proposed
local caller budget: <=2 CPU threads, <=4 GB peak memory, <=30 minutes combined
caller runtime, <=1 GB workspace and <=300 MB database payload transfer. Confirm
exact transfer sizes before download; stop if exceeded or if runtime platform
requires larger/unreviewed setup. Software import/report phase retains <=10 min,
<=1 GB memory and <=100 MB evidence inputs. Record actual wall time, peak memory,
exit status, warnings, versions and hashes; no guessed resource figures.

On a reviewed compatible runtime, commands (paths are explicit local inputs):

```sh
amrfinder --version
amrfinder --database /approved/pinned-db --database_version
amrfinder --nucleotide /approved/AYE.fna --organism Acinetobacter_baumannii \
  --database /approved/pinned-db --threads 2 --plus --print_node \
  --output /new-run/AYE.amrfinder.tsv
amrfinder --nucleotide /approved/HS11286.fna --organism Klebsiella_pneumoniae \
  --database /approved/pinned-db --threads 2 --plus --print_node \
  --output /new-run/HS11286.amrfinder.tsv
```

Use a new run directory with exclusive output preparation; no command targets an
old study path. Record stderr, actual invocation and all options. Do not change
thresholds to obtain desired counts. Capture failure outputs/exclusions separately.

## Independent oracle gate before running ResistArch

Caller outputs are source evidence, **not biological truth**. Before any ResistArch
import/report, an independent reviewer freezes exact expected sample/contig IDs,
row numbers, labels/types/method-to-status mappings, inclusive coordinates/strand,
partial/ambiguous/unlocated expectations, and per-isolate/status/cohort counts.
A second reviewer checks them against raw source bytes and exact assembly lengths;
preserve disagreement/adjudication and signed/detailed review evidence. Do not
have ResistArch produce its own expected results. A separate script can count and
extract fields, but does not substitute for the protocol's independent review.

Then freeze oracle/source/contig-length hashes and manifest. Use existing documented
`import-amrfinder` and `report` commands, with no parser/threshold changes after
oracle unblinding unless recorded as corrected-method versions. Compare each field,
endpoint, strand, row identity, status, source-row retention and count against the
frozen oracle; retain all mismatches, unsupported rows and failed receipts.
Repeat new-directory runs for output byte/hash reproducibility. Report n eligible,
excluded and evaluated isolates/rows, strata denominators, resources and all
limitations. Concordance is software mapping/reporting correctness, never caller
sensitivity, biological detection accuracy, phenotype or functional mechanism.

## Current receipt and blockers

Metadata and official asset/database index verified; **no genomes/database/caller
payloads downloaded and no caller or ResistArch empirical execution performed**.
Independent expected fields/coordinates/counts are not yet established. Runtime,
per-artifact permissions and independent reviewer gates remain; metrics are NOT
ASSESSED. This is a reproducible execution plan and source shortlist, not an
empirical evaluation report. Frozen manuscript analyses and HOLDs remain unchanged.
