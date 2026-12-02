# Offline AMRFinderPlus annotation import

This adapter reads saved local files. It never runs AMRFinderPlus, downloads a
reference, opens metadata-specified paths or infers phenotype. Supported profile:
**AMRFinderPlus 4.2.7**, coordinate-bearing TSV with the 22 exact header columns
listed by `HEADER` in `src/resistarch/amrfinder.py`, optionally followed by
`Hierarchy node`. No extra/reordered/duplicate columns or protein-only tables.

Format reference: [official pinned test header](https://github.com/ncbi/amr/blob/76bf8527b3cabc6a08fdc0e20783e594bba162e3/test_both.expected)
(release `amrfinder_v4.2.7`). Only the header/format was consulted; no upstream
reference sequences, biological rows or implementation were copied. These are
new synthetic fixtures, not output of a caller run. See also the
[official interpretation guidance](https://github.com/ncbi/amr/wiki/Interpreting-results).

## Three explicitly supplied inputs

1. Annotation TSV for **one sample**. Exact contig IDs, Start/Stop positive
   integers with Start <= Stop, Strand +/-, Element symbol and Type required.
   Missing/unavailable upstream values use `NA`; located identifiers/coordinates
   cannot be NA. Type must be AMR, STRESS or VIRULENCE; the latter two normalize
   to `other`. No inference of IS type from gene names.
2. Metadata JSON: exactly `source_tool` (AMRFinderPlus), `source_version` (4.2.7),
   `database_version` (actual declared version), `source_sha256` (lowercase SHA256
   of the annotation bytes), `coordinate_system` (1-based-inclusive), `sample_id`
   (exact nonblank ID), and `scientific_hold` (HOLD or NOT_ASSESSED). No aliases
   or path fields. Versions are declarations, not independently authenticated
   run provenance. Unknown/incompatible versions are rejected, not upgraded.
3. Contig-length TSV: `contig_id<TAB>length`, unique exact IDs and positive
   integer lengths. Additional contigs are allowed. Every annotation contig must
   match exactly, with end <= supplied length. This validates against supplied
   lengths, not the original assembly; no sequence file is opened. No alias
   resolution, trimming, coordinate swapping or origin conversion.

## Reproducible synthetic example

From the repository root, after `python -m pip install .`:

```sh
resistarch import-amrfinder --input examples/amrfinder/annotations.tsv \
  --metadata examples/amrfinder/metadata.json \
  --contigs examples/amrfinder/contigs.tsv --output-dir synthetic-import
resistarch inspect --input synthetic-import/evidence.json --out synthetic-qc.json
```

Choose a new output directory/report each run. Outputs may contain private IDs
and source rows: keep real outputs outside the public checkout or gitignored.
The illustrative database name is explicitly synthetic; it establishes no real
organism or database performance. A single minus-strand synthetic observation is
at inclusive coordinates 1..90 on a length-100 contig; these coordinates are not
reversed to indicate strand.

## Evidence and failure semantics

`evidence.json` uses existing schema 1, so `inspect` remains compatible.
`receipt.json` records SHA256 of all three input files, adapter profile, exact
source fields and row-line linkage, HOLD, errors and limitations. A successful
import preserves all rows. It does not merge overlaps or count physical copies.
Exact duplicate rows fail rather than silently deduplicate; distinct overlapping
annotations remain separate source observations.

Known EXACT/ALLELE/BLAST/POINT methods normalize to `observed`, PARTIAL methods
to `partial`; HMM/internal-stop/unrecognized methods conservatively normalize to
`ambiguous`. These are annotation-evidence statuses, not functional assertions.
Original Method/Type/Subtype and all other fields remain in the receipt. No
numeric confidence threshold is inferred; numeric score fields are retained
verbatim and are not analytically validated or interpreted by this adapter.

Missing coordinates/IDs or metadata are unresolved import errors, not absent
genes. Failed imports emit only `receipt.json`, never partial evidence. Empty
valid tables emit zero records with an explicit warning: no records supplied
is not biological absence. `not_assessed` remains supported by schema 1 but is
not manufactured from an upstream missing row. No negative-screen inference.

Exit codes: 0 successful format import, 1 input validation failure with receipt,
2 CLI/output error. The output directory must not exist. Output I/O failures may
leave an incomplete directory; inspect the error and choose another path. Inputs
are never edited. File hashes demonstrate bytes, not annotation correctness,
assembly identity, authorship, database authenticity or release permission.

## Remaining gates

Import/reporting preservation has an accepted two-reference real-output
assessment: [scope and denominators](evaluation/TWO_REFERENCE_MILESTONE.md).
Biological detection accuracy and spatial accuracy are not established.
Other versions, name-prefixed/reordered tables, protein-only/unlocated reports,
and other adapters require separate reviewed profiles/fixtures. No functional,
resistance, copy-number, prevalence or novelty claims. Historical HOLDs remain.
