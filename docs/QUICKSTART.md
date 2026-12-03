# Beginner worked example

This tutorial uses invented annotations and repeated-base sequences only. It does
not run an annotation caller, download databases or analyse real genomes.
Use the repository matching your installed version; no release is published yet.

## Install

With Python 3.10 or later, from the matching source checkout:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install .
resistarch --version
resistarch --help
```

For the candidate review, `--version` should print `0.1.0a1`. Python 3.10/3.12/3.14
are tested on Linux; local macOS verification is recorded separately. Windows is
not tested. Do not install caller software or databases for this tutorial.

## 1. Inspect normalized evidence

```bash
resistarch inspect --input examples/synthetic_evidence.json --out example-qc.json
```

A format PASS verifies the declared evidence schema, not the truth of a biological
annotation. HOLD stays HOLD. See [schema details](EVIDENCE_SCHEMA.md).

## 2. Import a saved annotation table

```bash
resistarch import-amrfinder --input examples/amrfinder/annotations.tsv \
  --metadata examples/amrfinder/metadata.json --contigs examples/amrfinder/contigs.tsv \
  --output-dir example-import
```

This supported offline profile is AMRFinderPlus 4.2.7, not arbitrary table formats.
Metadata declares the caller/database, coordinate convention and exact input hash.
The contig table provides assembly identifiers, lengths and provenance. The importer
checks identifiers/coordinates against those declarations; it does not rerun a
caller or establish functional activity. Inspect `receipt.json` for failures and
`evidence.json` for preserved normalized records. See [input guide](AMRFINDER_IMPORT.md).

## 3. Summarise a cohort

```bash
resistarch report --input examples/reporting/evidence.json \
  --samples examples/reporting/samples.tsv --output-dir example-report --figure
```

The supplied sample roster distinguishes missing annotation inputs from samples
with supplied records. Reported counts are annotation records, not physical copy
numbers. Partial, ambiguous and not-assessed records stay separate. SVG is editable;
keep its TSV and receipt with the figure. See [report guide](REPORTING.md).

## 4. Describe a supplied neighbourhood

```bash
resistarch relationships --evidence examples/spatial/resistance.json \
  --evidence examples/spatial/mobile.json --roles examples/spatial/roles.json \
  --assembly-context examples/spatial/context.json \
  --assembly-fasta examples/spatial/assembly.fna --config examples/spatial/config.json \
  --output-dir example-spatial --figure
```

The mobile annotation source is separate from resistance evidence. Explicit,
hash-bound roles and the corresponding assembly are mandatory. Native coordinates
are 1-based inclusive. Between [101,200] and [211,250] are 10 intervening bases;
[201,250] is adjacent and [200,250] overlaps by 1 bp. Circular/cross-contig distances
are unsupported. Proximity is not a mechanism. See [spatial guide](LINEAR_RELATIONSHIPS.md).

## 5. Compare five isolates

```bash
resistarch compare --manifest examples/comparative/cohort.json --output-dir example-comparison
```

The manifest explicitly selects each anchor by source and evidence ID. Its paths
are relative to the manifest. Panels align at the anchor's native start, with one
shared bp scale; minus-strand anchors are not reversed. The default flank is 750 bp.
Tables keep full native coordinates even when the displayed feature is clipped.
Hatching means unavailable assembly context. Omitted, unplaced or unassessed
annotations do not prove absence. See [comparison guide](COMPARATIVE.md).

Every command needs a new output path. Re-running into an existing path fails
rather than overwriting. Keep inputs, configuration and hash receipts together.
Do not compare a declared hash with a different version of its input file.

## What these examples establish

Synthetic examples demonstrate software behaviour. The accepted real-data check
is limited to import/reporting of 73 original records from two reference
assemblies; it does not validate these spatial relationships or biological
calling. [Exact accepted denominators and limitations](evaluation/TWO_REFERENCE_MILESTONE.md).

For an installed-wheel review from an empty directory outside the checkout:

```bash
/path/to/venv/bin/python /path/to/checkout/scripts/check_preview.py \
  --examples /path/to/checkout/examples --output-dir new-preview-check
```

This runs only the five bundled synthetic examples twice, checks identical
products and preserves input bytes. The resulting receipt is software smoke
evidence, not empirical or biological validation.
