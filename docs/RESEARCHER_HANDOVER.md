# From approved saved annotations to descriptive tables and figures

Use previously established annotation evidence that you have permission to use.
ResistArch imports and describes supplied records; it does not generate annotations,
predict resistance or establish biological mechanisms from proximity. Manuscript
reviewers/research owners choose evidence, interpret it and integrate the results.
Keep unpublished files and outputs outside Git, for example under `private/` and
`outputs/` (both gitignored). Never overwrite frozen inputs or manuscript results.

## 1. Install and record the software

From the reviewed development checkout, in a new virtual environment:

```sh
python -m pip install '.[annotations,export]'
resistarch --version
git rev-parse HEAD
python -m pip freeze > environment.txt
```

The core has no runtime dependencies. Optional maintained parsers are Biopython
and gffutils; CairoSVG provides PDF/PNG export. Record the exact commit as the
current development version alone is not unique. No release or DOI is implied.

## 2. Import existing evidence

GenBank with embedded nucleotide sequence:

```sh
resistarch import-annotations --format genbank --input private/sampleA.gbff \
  --sample-id sampleA --assembly-id GCA_EXACT_VERSION \
  --source-tool Bakta --source-version RECORDED_VERSION \
  --database-version RECORDED_DATABASE --scientific-hold HOLD \
  --report --output-dir outputs/sampleA
```

Replace placeholders with source-supported values; retain `unknown` when metadata
is unavailable. Repeat for sampleB with its exact assembly identity. For GFF3 use
`--format gff3 --input private/sampleA.gff3 --assembly-fasta private/sampleA.fna`
with the same remaining options. Exact sequence IDs and coordinates must agree;
no alias guessing, rotation or coordinate remapping is performed. See
[format details](ANNOTATION_INTEROPERABILITY.md) for the supported profile and
[AMRFinderPlus import](AMRFINDER_IMPORT.md) for its separate saved-table interface.

Use `--topology circular` only with verified source evidence when a fallback is
needed; it cannot override a conflicting source declaration. Unknown topology is
not evidence of a closed replicon. Fuzzy/unsupported compound locations remain
unresolved rather than being flattened into apparently exact intervals.

## 3. Review provenance and uncertainty before plotting

Inspect `receipt.json`, `inventory.json`, `source_records.tsv`, `unresolved.tsv`
and `qc.json`, plus the descriptive reports under `report/`. Retain original
files, source/tool/database versions, input hashes, assembly identity and permission
records. Source records preserve qualifiers and location parts. Whole-contig
metadata, genes and CDS records are not interchangeable counts or physical copies.
Missing annotation records do not establish biological absence.

Choose exact generated evidence IDs from the inventory/source-record table.
Optional repeated `--feature-id ID` arguments select an explicit view on reimport
to a NEW directory; retain the complete original inventory and document every
selection. Do not invent a resistance/mobile role to obtain a figure.

## 4. Compare explicit neighbourhoods

```sh
resistarch compare --bundle outputs/sampleA --bundle outputs/sampleB \
  --anchor sampleA ann000001 --anchor sampleB ann000007 \
  --anchor-mode annotation --flank 6000 --palette muted --width-mm 180 \
  --output-dir outputs/comparison
```

The IDs above are examples: replace them with explicitly reviewed, located records.
Annotation mode uses visual anchors without assigning biological roles or computing
resistance/mobile relationships. The default resistance mode instead requires a
declared resistance anchor and suitable separately established roles. Neither mode
proves homology, mechanism or functional activity. A common anchor offset and shared
bp scale preserve native coordinates and strands; display lanes are not contigs.
Circular windows must not exceed one revolution. Reduce the window or explicitly
select records if display limits are exceeded; records are never silently sampled.

Use `comparison/comparative.tsv`, `panels.tsv`, `exclusions.tsv` and (for circular
views) `fragments.tsv`, alongside `neighbourhoods.svg` and receipts. Review clipped
features, unresolved locations, boundary uncertainty and all view exclusions.
Grey dashed glyphs can indicate unresolved role, uncertain evidence or unknown
strand, not necessarily uncertain endpoints. The heavier outline identifies the
chosen anchor only. Figures and tables require scientific review together.

## 5. Export and report methods

```sh
resistarch export-figure --input outputs/comparison/comparison/neighbourhoods.svg \
  --output-dir outputs/export300 --dpi 300
resistarch export-figure --input outputs/comparison/comparison/neighbourhoods.svg \
  --output-dir outputs/export600 --format png --dpi 600
```

SVG is the editable original; PDF retains vector graphics/text where supported.
Inspect exported PDFs and PNGs at intended journal dimensions. Record font/export
library versions, figure width, dpi, palette, window and anchor IDs. Keep original
SVG, exact source tables, command/configuration records and export receipts.

Suggested methods wording: “ResistArch [commit] descriptively imported saved
[tool/version/database] annotations for [assembly versions]. Explicit source-bound
anchors and a shared [N] bp window were used; native coordinates and strands were
retained. Incomplete/unresolved annotations and view exclusions were reported.”
Add only review/validation claims actually supported by the evidence.

The accepted import/reporting assessment, paired-format computational checks,
Ben's public-figure readability approval and outstanding human coordinate review
have distinct scopes. Independent AMR/MGE empirical spatial validation remains
open under issue #18. The Acinetobacter manuscript thread owns evidence selection,
interpretation and reviewer responses; no manuscript-specific evidence or private
correspondence belongs in this public guide. Report concrete software limitations
with a redacted schema, expected output and acceptance criteria; do not initiate
new screening to fill missing evidence.
