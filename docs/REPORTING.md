# Descriptive evidence reporting (0.1.0.dev1)

`report` summarizes schema-1 normalized annotation records. It runs no annotation
caller, sequence analysis, historical script or biological interpretation.

```sh
python -m pip install .
resistarch report --input examples/reporting/evidence.json \
  --samples examples/reporting/samples.tsv --output-dir synthetic-report --figure
```

Repeat `--input` for additional explicitly supplied JSON files. `--samples` is a
one-column `sample_id` TSV with unique exact IDs defining the intended inventory
cohort. It is not a declaration that every isolate was screened. No file discovery,
metadata path following, deduplication, alias guessing or denominator inference.
Unmatched IDs, duplicate input bytes or repeated (sample_id,evidence_id) pairs
across files fail. Disjoint observations from different files are kept separately;
coordinate overlaps and different IDs do not prove distinct physical copies.

## Output contract

- `records.tsv`: all supplied observations, their original coordinates/strands and
  source normalized-file SHA256. Missing locations stay empty, not zero. Evidence
  IDs are scoped by sample and linked to source-file provenance. Source provenance
  declarations and QC are retained in the receipt, not independently authenticated.
- `isolates.tsv`: one row per roster ID; annotation counts by observed, partial,
  ambiguous and not_assessed; total records and unresolved-location counts.
- `cohort.tsv`: counts by exact feature kind, label and evidence status, plus
  number of distinct isolates contributing those records. No prevalence or rate.
- `receipt.json`: version, cohort/record totals, input/roster hashes, input QC,
  retained HOLD, output hashes and warnings. Outputs exclude runtime timestamps
  and private absolute paths for deterministic reproduction. Invalid input creates
  a failure receipt without report tables. Output I/O errors may leave incomplete
  files; treat them as failed runs and use a new directory.
- Optional `inventory.svg`: editable vector text/rectangles on white, 180 mm wide,
  consistent type and status colours, dynamic height. Bars encode annotation
  record counts, not genomic distances. No biological coordinates are plotted or
  altered; original coordinates remain in records.tsv. No embedded raster.

Outputs are deterministic for the same bytes/configuration, including input-file
order. Reformatting/reordering input JSON changes its hash and row-source linkage.
Existing directories are refused, even if empty. Inputs are snapshotted once for
QC/hash/aggregation. `HOLD` propagates if any inspected input carries HOLD;
otherwise status remains NOT_ASSESSED. This cannot clear a scientific HOLD.

## Evidence states and denominators

`observed` is a supplied annotation observation, not confirmed function. `partial`
is retained partial annotation evidence, not copy fragmentation inferred here.
`ambiguous` and `not_assessed` remain separate. Missing coordinates are an
**unresolved location** on an existing record; this overlaps status counts and
must not be added as another mutually exclusive bar category. An observed record
with missing location fails schema QC. `no_records_supplied` means a roster ID
has no rows in these inputs: missing submission, empty table, unassessed isolate
and a completed negative screen cannot be distinguished here. Never call it
absence. There is no absent status, imputed annotation or default negative.

The synthetic oracle has three roster IDs and five records: SYN_A has one each
observed/partial/ambiguous; SYN_B has one observed and one not_assessed; SYN_C has
no supplied rows. Two existing records have unresolved locations. All values are
invented software fixtures, not bacterial detection-performance evidence.

## Figure review and limits

The synthetic SVG is visually inspected after local rasterization; editable
source and plotted numbers are committed under examples/reporting/output. Inspect
at final journal dimensions. Labels over 30 characters are refused for graphics
rather than silently truncated/aliased; tables remain available. Numerous isolates
produce a tall figure: use an explicitly documented cohort subset or paginate
outside this increment. SVG is the supported export; PDF/PNG conversions and
font portability require independent export checks. No claim of acceptance by
a particular journal or scientific reviewer.

Reports may contain private IDs and annotations. Keep real outputs local and
outside GitHub. TSV preserves strings with standard quoting; it is a data file,
not a trusted spreadsheet. Disable formula evaluation when opening untrusted
strings in spreadsheet applications. Do not treat user-supplied labels as code.

## Accepted limited empirical check

The [two-reference milestone](evaluation/TWO_REFERENCE_MILESTONE.md) established
73/73 reported records,56/56 cohort entries and2/2 inventories in each run, with
9/9 byte-identical product outputs between runs. These are software-preservation
results for two inputs, not biological or spatial validation.
