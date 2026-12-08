# Existing annotations to inventories and neighbourhoods

These commands use the already reviewed synthetic format fixtures. They do not
call an annotator, infer element boundaries or change manuscript evidence.

## Import, QC and inventory in one command

```bash
python -m pip install '.[annotations]'
resistarch import-annotations \
  --input examples/annotations/inputs/linear/annotations.gb --format genbank \
  --sample-id SYN_A --assembly-id SYNTHETIC_A --scientific-hold HOLD \
  --report --output-dir /tmp/new-inventory
```

For GFF3, replace the format/input and add `--assembly-fasta` with matching exact
sequence IDs. Caller/database declarations can be supplied through the existing
options; missing versions remain unknown and trigger a warning.

Alongside the existing evidence/catalogue/assembly/role-template outputs:

- `source_records.tsv` lists **all** original feature records, including metadata
  and excluded records, native parts, source categories, qualifiers and source IDs.
  GFF3 original feature lines are retained. Original bytes remain hash-bound inputs.
- `qc.json` is the existing normalized-evidence QC report; source-input checks and
  their hashes remain in the import receipt. QC is not biological validation.
- `unresolved.tsv` distinguishes partial/ambiguous/not-assessed annotations,
  unsupported locations and unresolved biological roles. One record can have
  several issues; issue-row counts are not gene or element counts.
- `samples.tsv` is generated from the explicitly supplied sample ID.
- `report/records.tsv`, `report/isolates.tsv`, `report/cohort.tsv` and its receipt
  reuse the existing descriptive reporter. Whole-replicon metadata is excluded
  from these normalized spatial inventories, not silently lost from the catalogue.

No manual roster, evidence JSON or context JSON is needed. An observed coordinate
annotation with an unresolved role remains an observed annotation, not a confirmed
MGE and not biological absence. Fuzzy GenBank bounds remain unresolved; no exact
interval is invented. Default imports without `--report` retain existing behavior.

## Explicit roles and anchors, without writing a comparison manifest

Only assign roles after reviewing the catalogue and independent supporting evidence.
The importer generates a hash-bound `role-map-template.json`; review a copy and
reimport into another new directory using `--role-map`. This explicit scientific
step cannot safely be replaced by guessing from a product name.

The following fully synthetic example uses predeclared invented role maps:

```bash
resistarch import-annotations --format genbank \
  --input examples/annotations/inputs/circular/annotations.gb \
  --sample-id SYN_A --assembly-id SYNTHETIC_A --scientific-hold HOLD \
  --role-map examples/annotations/inputs/circular/roles-genbank.json \
  --report --output-dir /tmp/new-a
resistarch import-annotations --format genbank \
  --input examples/annotations/inputs/circular/annotations.gb \
  --sample-id SYN_B --assembly-id SYNTHETIC_B --scientific-hold HOLD \
  --role-map examples/annotations/inputs/circular/roles-genbank.json \
  --report --output-dir /tmp/new-b
resistarch compare --bundle /tmp/new-a --bundle /tmp/new-b \
  --anchor SYN_A ann000002 --anchor SYN_B ann000002 \
  --flank 180 --palette muted --output-dir /tmp/new-neighbourhoods
```

This duplicate synthetic sequence is a workflow example, not evidence of independent
isolates, conserved architecture or homology. Every bundle requires an exact sample
ID, assembly/evidence/role hashes and an explicit resistance-role anchor. Duplicate,
missing or unmatched anchors fail. Unreviewed default roles are refused as anchors.

The command saves `manifest.json` and runs the existing comparison in `comparison/`:
scientific TSVs, exclusions, SVG and provenance receipts. Outputs include supplied
local input paths; keep real inputs and outputs private/local/gitignored. The
original `--manifest` interface remains available, especially for multiple evidence
files per sample. The bundle shortcut accepts the standard single-evidence import
layout; it does not automatically combine different annotation tools.

Export using the existing functionality, without changing scientific source tables:

```bash
python -m pip install '.[export]'
resistarch export-figure --input /tmp/new-neighbourhoods/comparison/neighbourhoods.svg \
  --output-dir /tmp/new-publication-export --dpi 600
```

Always choose new output directories. Missing inputs, failed QC or uncertain roles
must be resolved from source evidence, never by editing expected scientific values.
This example adds no new renderer, palette, detector or historical-format parser.

Selected actual outputs from the first command: [source records](output/source_records.tsv),
[unresolved issues](output/unresolved.tsv), [isolate inventory](output/isolates.tsv).
The fixture contains seven source features, including one whole-replicon metadata
record; six normalized annotation records are inventoried. All six roles remain
unresolved without a role map; the fuzzy record also retains its unresolved
location/not-assessed status. These overlapping issue counts must not be summed
as biological copy counts. The remaining generated artifacts are reproduced by
the command rather than duplicated in the repository.
