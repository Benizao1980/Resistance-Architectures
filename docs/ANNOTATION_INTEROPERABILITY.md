# Standard annotation interoperability

ResistArch imports existing annotations; it does not generate annotations, call
resistance or identify mobile elements. This adapter is offline and optional:

```bash
python -m pip install '.[annotations]'
resistarch import-annotations \
  --input examples/annotations/inputs/circular/annotations.gb --format genbank \
  --sample-id SYN_CIRCULAR --assembly-id SYNTHETIC_CIRCULAR \
  --output-dir /tmp/my-new-annotation-bundle
```

For GFF3 use `--format gff3 --input annotations.gff3 --assembly-fasta assembly.fna`.
Identifiers must match exactly. No download, annotation caller or external binary
runs. Use a new output directory; inputs are never rewritten. Failure produces a
receipt with an actionable error rather than a partial evidence bundle.

## Reuse decisions

| Component | Reused functionality | Decision |
| --- | --- | --- |
| Biopython SeqIO/SeqFeature | GenBank and FASTA parsing, typed fuzzy/compound locations and qualifiers | Optional import backend; preserve typed locations in catalogue |
| gffutils DataIterator | GFF3 attribute decoding and feature objects | Optional streaming parser; no database, inferred genes or ID merging |
| BCBio.GFF | GFF3 SeqRecord hierarchy and writing | Useful alternative, not a second parser dependency in this increment |
| GenomeDiagram | Original Biopython feature rendering | Synthetic external-view comparison |
| pyGenomeViz | Genome tracks and simple-feature rendering | Synthetic comparison with explicit circular part handling |

Primary documentation: [Biopython annotations](https://biopython.org/docs/latest/Tutorial/chapter_seq_annot.html),
[gffutils](https://daler.github.io/gffutils/),
[BCBio.GFF](https://biopython.org/wiki/GFF_Parsing),
[GenomeDiagram](https://biopython.org/docs/latest/Tutorial/chapter_graphics.html),
[pyGenomeViz](https://moshi4.github.io/pyGenomeViz/getting_started/).
These are optional dependencies, not copied third-party source or resources.

## Coordinates and evidence

Source files use 1-based coordinates. Biopython location objects use 0-based,
half-open intervals; normalization adds one to starts and preserves ends.
No sequence rotation, strand reversal or independent feature repositioning occurs.
Exact GenBank joins across a declared circular origin and explicit circular GFF3
end-overruns become schema-2 wrapped intervals. Original location parts, biological
order, strands, qualifiers and GFF3 lines remain in `inventory.json`.
GenBank complement syntax distinguishes reverse from forward strand; GFF3 `.` and
`?` are retained separately in the catalogue, both normalized as unknown.

Fuzzy, remote and unsupported compound locations remain catalogued and unresolved,
with null normalized coordinates. They are never flattened into exact intervals.
Topology comes from source declarations or an explicit `--topology` fallback;
contradictory declarations fail. An absent declaration stays unknown. Linear does
not imply complete assembly; circular is a declaration, not independently verified
closure. Whole-replicon source/region metadata is catalogued and explicitly excluded
from spatial evidence. Parent links and duplicate locus tags are retained without
inventing feature relationships or merging records.

All imported features initially have kind `other` and role `unresolved`. Names,
products, CDS types and file formats do not establish resistance or MGE roles.
Observed means an imported coordinate-bearing annotation record, not confirmed
biological presence or function. GFF3 partial declarations remain partial;
unsupported locations remain not-assessed.

## The simplest input choice

If you already have a sequence-containing GenBank file, start with the single-file
command above. GFF3 needs the matching FASTA as a second file. You do not need to
prepare evidence JSON, contig-length tables or context JSON manually: the importer
creates them. First inspect the catalogue; only assign roles if you need spatial
analysis and have supporting evidence. Unknown caller/database versions can remain
unknown; topology must never be guessed.

## Preparing a spatial comparison

1. Import once and inspect `inventory.json`, `receipt.json` and `role-map-template.json`.
2. Copy the role template; assign only independently supported resistance/MGE roles,
   each with an explicit provenance statement. Do not edit its two input hashes.
3. Import into another new directory using `--role-map roles-reviewed.json`.
   Optional repeated `--feature-id ann000002` selects a small set for analysis;
   unselected features remain in the catalogue and exclusions are recorded.
4. Use the generated evidence, context, roles and derived FASTA with the existing
   `relationships` or `compare` commands. Explicit anchors remain required.

`annNNNNNN` identifiers follow source feature order, not locus tags or inferred
homology. Role maps bind both annotation bytes and derived assembly bytes; stale
maps or active roles on omitted features fail. Outputs include a deterministic,
uppercase FASTA with unrotated bases, exact parser IDs and a separate SHA-256.
This derived artifact is **not** the original file; original annotation/FASTA/map
hashes, parser versions and output hashes are recorded separately. Caller and
database versions must be supplied when known; defaults remain `unknown` with a
warning. File integrity does not establish annotation correctness or permissions.

## Deliberately limited first increment

GenBank requires embedded nucleotide sequences; parser warnings require source
review. GFF3 requires an explicit version-3 header and external FASTA. Embedded
FASTA, when present, must agree. Sequence-region declarations must span the entire
matching replicon. Repeated/multipart GFF3 IDs, GTF/GFF2 and arbitrary compound
joins are not supported. No alias guessing or taxonomy-based ID reconciliation.
Inputs are bounded at 20 MB each, 20,000 features and 500 replicons; use an explicitly
prepared bounded input rather than silently dropping records. This is not yet a
whole-database importer or lossless format round-trip exporter.

See the [working synthetic example and visual comparison](../examples/annotations/README.md).
Issue #18 remains a separate, gated empirical spatial-validation task. These
synthetic checks do not validate biological detection or real-data spatial accuracy.

## Validation receipt — 7 December 2026

- Python 3.14: 213/213 synthetic tests pass from source and from an installed wheel
  outside the checkout (no source-path override).
- Wheel and sdist build succeeded using the isolated development environment's
  installed build tools (`build --no-isolation`). The default isolated build could
  not fetch build requirements under restricted network access.
- Core wheel installed without dependencies: existing inspect smoke test passed;
  missing optional parsers produced the expected failure receipt and install hint.
- Biopython 1.88 and gffutils 0.14 tested. Malformed files, identity/topology
  conflicts, unknown strands, stale role maps, exact/fuzzy/compound locations,
  native circular part order, deterministic outputs and input preservation covered.
- Eight selected format/feature coordinate checks passed in the viewer comparison.
  SVGs were visually inspected for readability and origin-fragment presentation.
  This is an input/location-object audit, not independent viewer pixel verification.
- Hosted parser-inclusive Python 3.10/3.12/3.14 runs at `4ac7791` each passed
  **213/213 tests**, with Biopython 1.88 and gffutils 0.14 installed. The actual
  logs confirm execution, not a skipped parser module.
  No new caller execution or empirical assessment was performed.

## Integration review update

The maintainer corrected the workflow at `4ac7791`; hosted parser testing is now
active and verified. `docs/ci/tests.yml.example` mirrors the corrected structure.
`docs/ci/annotation-extras.patch` is the historical repair diff for the superseded
`0be1dc2` edit; it is already applied and must not be reapplied.
The four SVGs have been reviewed together and refined; see the example review table.
No annotation evidence or interval geometry changed. The importer now prints record
counts, incomplete-provenance warnings, catalogue paths and the next role-template
step. The targeted installed-wheel parser/CLI tests pass 30/30 after that change.

## Optional source-linked inventories

Add `--report` to the import command to generate QC, a complete source-feature
TSV, unresolved issues and the existing descriptive inventories automatically.
The explicit sample ID supplies the roster; no intermediate JSON/roster preparation
is required. [Workflow and bundle comparison shortcut](../examples/workflow/README.md).
No new historical format is accepted or inferred by this option.
