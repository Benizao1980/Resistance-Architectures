# Comparative genomic neighbourhoods

Run the entirely invented five-isolate example from the repository root:

```bash
resistarch compare --manifest examples/comparative/cohort.json --output-dir example-comparison
```

No caller, database or network access is needed. Output must be a new directory.
An optional `--flank 1500` changes only the display window; default 750 bp.

## Minimal manifest

`schema_version` is 1. `panels` contains 2–50 explicit isolate bundles; optional
`title` supplies a short figure heading. Every panel has these fields:

```json
{
  "sample_id": "SYN_A",
  "evidence": ["SYN_A/resistance.json", "SYN_A/mobile.json", "SYN_A/other.json"],
  "roles": "SYN_A/roles.json",
  "assembly_context": "SYN_A/context.json",
  "assembly_fasta": "SYN_A/assembly.fna",
  "anchor": {"evidence": "SYN_A/resistance.json", "evidence_id": "anchor"}
}
```

Paths are offline and relative to the manifest, or explicit absolute paths.
The selected evidence file must be in that panel's evidence list. An advanced
anchor can instead specify `source_sha256` (the normalized evidence file hash)
and `evidence_id`. No anchor is guessed from a label or a first matching record.
Anchors require an explicit resistance-determinant role. Each panel uses the
[existing spatial bundle contracts](LINEAR_RELATIONSHIPS.md): normalized evidence,
hash-bound roles, assembly context and the corresponding FASTA. FASTA identity,
contig lengths, coordinates, sample identity and annotation provenance are checked.
Versions/databases for a shared annotation tool must agree across the cohort.
AMRFinderPlus output alone is never assigned a mobile-element role.

## Coordinate and evidence contract

Native coordinates remain 1-based inclusive. Display offset equals native
coordinate minus the selected anchor's native start. Every panel has the same bp
scale; negative-strand anchors are **not** reversed. Only label lanes move
vertically. Alignment is an explicit visual reference, not evidence of homology.

Features remain in the tables even when outside the window, on another contig or
unlocated. These cases are separately identified in the exclusion table. Unknown-topology anchor contigs get an unpositioned panel. Declared closed
circular contigs use the explicit modular-coordinate extension below. Boundary hatching means unavailable context, not absent genes. Partial,
ambiguous and unresolved-role records remain distinct. No supplied mobile records
means unassessed absence. Existing scientific HOLDs propagate to the receipt.

## Outputs

- `comparative.tsv`: every supplied record, original and display coordinates,
  provenance, status and anchor-to-mobile distance/orientation where defined.
- `panels.tsv`: anchors, assembly boundaries, context availability and record counts.
- `exclusions.tsv`: explicit reasons records cannot appear in the displayed panel.
- `neighbourhoods.svg`: editable text and vector features, white background,
  restrained shared colours, 180 mm width and a common genomic axis.
- `receipt.json`: validity, input/config hashes, per-panel QC, exclusions/warnings
  and output hashes. Invalid input yields a failure receipt without partial tables.

Inputs are read only. Identical inputs produce byte-identical products. Panel and
source ordering does not change tables or SVG; manifest hashes still record order.
Up to 200 supplied records per panel and 100 MB of unique cohort inputs are
supported; excessively tall figures fail clearly. Restrict annotation inputs
explicitly rather than silently dropping records. Long labels wrap into lanes;
large cohorts may need separate figures. Fonts remain editable and require a
compatible sans-serif font in the viewing/export environment.

## Validation scope

`examples/comparative/coordinate_oracle.tsv` contains literal, independently
specified coordinate expectations: translation, opposite anchor strands,
adjacency and overlap. Tests check those values, SVG polygon positions, input
preservation, deterministic outputs, malformed bundles and installed CLI use.
The included sequences and annotations are invented; their hashes verify only
these fixtures. No historical code or real sequence was transferred.
The rendered example has been inspected for readability, but human figure review
remains welcome. Independent empirical spatial evaluation is still pending.
The accepted two-reference import/reporting evaluation is unchanged and does not
validate this new spatial comparison or biological detection.

## Circular and mixed-topology comparisons

[Working circular examples](CIRCULAR_COORDINATES.md) use the same manifest and
anchor interface. Explicit circular/known_closed context is required; origin wraps
use opt-in evidence schema2. Every view uses a common bp scale with native strands
retained. Gold ticks mark native coordinate1, not an assembly break. A closed circle
has no end truncation; linear controls retain their real boundary uncertainty.

The view window must satisfy `2*flank+1 <= contig_length` for each circular panel.
An oversized circular window fails with an actionable request to reduce `--flank`;
it never repeats a revolution or silently changes panel scales. Canonical circular
start offsets are the nearest signed modular offsets (exact antipodal starts use
+L/2), with end=start+inclusive arc length-1. These are display conventions, not a
preferred biological direction. The original endpoints/wrap declarations remain.

When circular panels are present, additional topology/wrap/fragment-count and
directional-distance columns are included, and `fragments.tsv` records every
visible fragment with its evidence/source key, offsets and clipping flags,
including a single fragment for each visible linear annotation in a mixed view.
A feature can appear at both view edges but remains one record in comparative.tsv
and all annotation counts. Its numbered glyphs refer to that one annotation. For
multiple display fragments, scalar display fields are blank; use fragments.tsv.
All-linear output headers, receipts and figures remain unchanged.

## Generic supplied-annotation anchors

For saved GenBank/GFF3 inventories without declared resistance roles, explicitly
choose `compare --anchor-mode annotation` with the usual exact anchor IDs.
The default remains `resistance`, including its existing role checks and limits.
Annotation mode preserves declared roles, requires a located anchor, and leaves
resistance/mobile relationship fields empty. It does not infer biological roles.

This mode accepts up to 20,000 supplied records per panel, retaining all records
in scientific tables, but permits at most 200 visible annotations per panel.
Reduce `--flank` or select source records explicitly if that display limit is
exceeded; nothing is silently discarded. Existing file/cohort byte limits remain.
See the [public saved-annotation workflow](../examples/public_workflow/README.md)
for full inventories followed by an explicit CDS-only view and paired-format QC.
