# Scientific applicability and current limits

ResistArch characterises **supplied annotation evidence**, initially motivated by
the Acinetobacter manuscript's resistance/insertion-sequence context questions.
It does not generate annotations or adjudicate the manuscript's biological claims.
This assessment uses the existing [historical inventory overview](HISTORICAL_SOFTWARE.md),
implemented interfaces and accepted evaluation receipts. No private manuscript
files were reopened, historical analyses repeated or scientific HOLDs lifted.
Applicability to particular unpublished artifacts remains conditional on their
exact format, native coordinates, provenance and approved use.

## What can be used now?

| Existing evidence or question | Implemented contribution | Scientific limit |
| --- | --- | --- |
| Saved coordinate-bearing AMRFinderPlus 4.2.7 tables | Preserve source rows/fields and identifiers; QC and descriptive isolate/cohort inventories | Annotation counts are not gene-copy counts, phenotypic resistance or prevalence |
| Sequence-containing GenBank or supported GFF3 plus matching FASTA | Offline import; native strands/qualifiers/location catalogue; exact coordinate and topology checks | A product/name/feature type does not establish a resistance or mobile-element role |
| Separate resistance and MGE intervals on the same verified assembly | Distance, adjacency, overlap, strand-aware relative position/orientation, circular origin handling and boundary uncertainty | Proximity does not establish promoter activity, insertion history, expression, functional linkage or mobilisation |
| Explicit anchors across isolates | Common-scale comparative tables and editable neighbourhood figures, with omitted/unlocated records retained separately | Alignment is a display reference, not inferred homology, orthology, conserved architecture or transmission |
| Historical internal-marker/HSP and control-parser results | Can be retained as their original evidence type after a reviewed mapping to supported records | No direct historical parser/HSP adapter; no conversion into complete IS elements, termini or physical copies merely because a coordinate exists |

The accepted [two-reference milestone](evaluation/TWO_REFERENCE_MILESTONE.md)
showed 73/73 row mappings, 56/56 cohort entries and 2/2 isolate inventories agreeing
with reviewed expectations, with zero discrepancies. It validates limited
**import/reporting preservation**, not detection accuracy or spatial inference.
Spatial geometry, comparative layouts and circular examples are synthetic-tested.
Independent empirical spatial validation remains open under issue #18; prior
annotation-evaluation permission is not extended to new spatial use.

## Applicability to the frozen manuscript evidence

The software is suitable for a separately versioned descriptive supplement when
saved records have exact assembly/contig identity, coordinate conventions, tool
and database versions, hashes and an independently justified role assignment.
Partial and ambiguous observations must retain those states. Unavailable context
must not become absence. Historical HSP matches and retained parser calls must
remain distinct from complete element annotations.

The archived consolidation script is study-specific and records pending scientific
adjudication. ResistArch neither executes it nor replaces its frozen tables,
thresholds, manuscript values or decisions. A successful import cannot retrospectively
validate the detector or resolve a HOLD. These software-validation records do not establish a validated manuscript-cohort
spatial benchmark or empirically validated ResistArch architecture figure.

## Remaining interoperability limitations

- AMRFinderPlus import supports the declared 4.2.7 coordinate-bearing table profile;
  newer/other headers, protein-only calls and arbitrary historical TSV/HSP formats
  are not automatically compatible. AMRFinderPlus alone is not MGE evidence.
- GenBank needs embedded nucleotide sequences. Fuzzy/remote/unsupported compound
  locations remain catalogued but unresolved; there is no lossless round-trip
  exporter. Exact supported circular joins require a declared circular replicon.
- GFF3 requires explicit version 3 and matching FASTA. Repeated/multipart feature
  IDs and arbitrary discontinuous feature graphs are rejected. This is not blanket
  compatibility certification for every Prokka, Bakta or PGAP export.
- Exact identifiers are required. No alias guessing, assembly liftover, inferred
  contig joins, automatic role adjudication or cross-isolate orthology assignment.
  Shared locus tags are not unique evidence identities; role maps bind source hashes.
- Reference topology and caller/database declarations are checked for consistency,
  not independently established. Source hashes prove file identity, not scientific
  correctness, permissions or genome closure.
- Imports are bounded (20 MB/input, 20,000 features, 500 replicons); comparative
  manifests accept 2-50 explicit bundles. This is not an unrestricted cohort loader.
- Figure labels use conservative packing, not a universal collision guarantee.
  Dense all-label proofs can be very tall; hidden labels do not remove glyphs or
  table records. Fonts and PDF timestamps can vary between environments.

## Scientific priority after this integration

Prefer existing standard-file import over another study-specific detector. For
manuscript use, the next useful step is a bounded compatibility check of explicitly
supplied, approved saved annotation copies, preserving source evidence categories
and frozen outputs. If only historical marker/HSP tables are available, specify
one provenance-preserving offline mapping from the actual reviewed schema before
implementing an adapter; do not invent missing intervals or copy unapproved code.

Real-data spatial execution remains subject to the existing
[permission and independent coordinate-oracle protocol](SPATIAL_EMPIRICAL_EVALUATION_PLAN.md).
No new dataset/resource search, annotation calling or empirical execution is
required by this assessment. Release and DOI activities remain suspended.


## Minimum requirements for an unsupported saved interval format

No additional historical format is implemented or approved by this specification.
An actual approved header/schema is needed before a new adapter is written.
The smallest generic adapter should require:

- Exact isolate/assembly/contig identifiers and independently supplied assembly
  identity/length/topology provenance, without alias or contig-join guessing.
- A source record ID, or an explicit original line/record index bound to the
  unchanged input hash; preserve all original columns and row links.
- Declared coordinate convention, native interval and strand when available.
  Missing endpoints stay unresolved; alignment coordinates describe an alignment,
  not inferred full-element boundaries. No query-to-genome endpoint extrapolation.
- Original evidence category and uncertainty retained verbatim, plus a reviewed
  mapping to observed/partial/ambiguous/not-assessed states. An HSP, internal-marker
  match, full-span candidate and complete element annotation are distinct records.
- Source file SHA-256, format version, caller/parser and database/reference
  declarations (including explicit unknowns), rights and inherited HOLDs.
- Separate, hash-bound role assignments with provenance. Feature names, HSP scores
  and proximity must not automatically create resistance or mobile-element roles.

Synthetic fixtures must cover exact row/field preservation, malformed and missing
fields, ambiguous identifiers, coordinate/strand conventions, unsupported categories
and uncertainty. A successful mapping is not independent empirical spatial validation.
The existing two-reference AMRFinder import evaluation remains frozen; no newly
approved empirical GenBank/GFF3 or historical table locations have been supplied
for this next increment. No private evidence compatibility claim is made.
