# Spatial annotation relationships — technical specification v1

Status: proposed, documentation only. Independent of empirical evaluation;
requires scientific review before implementation. No new caller, sequence
alignment, historical study run, promoter model or functional interpretation.

## Smallest scientifically useful increment

Describe pairs of **supplied annotations on the same verified linear contig**:
overlap, adjacency, inter-feature separation, genomic order, relative strand,
and distance to an assembly boundary. Preserve original endpoints and source
records. Never label proximity as insertion, transposition, gene activation,
regulation, resistance mechanism, physical linkage across contigs or phenotype.

Inputs are annotation evidence, not inferred mobile architecture. AMRFinderPlus
AMR labels alone do not supply mobile-element evidence: a separately reviewed,
versioned MGE adapter or explicit annotated MGE input is required. Do not infer
IS identity from an AMR name or generic efflux label. Generic/ambiguous MGE
fragments remain unresolved annotation evidence, not complete IS copies.

## Contracts and modular API

Retain schema-1 observations unchanged. Add a separate versioned annotation-role
mapping (`evidence_id`, `source_sha256`, `sample_id`, role resistance_determinant /
mobile_element / other / unresolved, role provenance). Role is a supplied/reviewed
annotation category, not a biological-function conclusion. Disambiguate identical
IDs across source files; refuse unresolved collisions.

Assembly-context manifest: exact sample and assembly accession/version/hash;
contig exact ID, length, sequence hash if available, topology linear / circular /
unknown, topology evidence and confidence, and contig-boundary completeness
known_closed / assembly_break / unknown. All coordinate sources must refer to
the same assembly bytes; same contig string in a different assembly is not a
match. Missing assembly identity remains unverified and blocks distance claims.

Proposed pure API:

```
characterise_pairs(observations, roles, assembly_context, config)
    -> relationship_rows, exclusion_rows, provenance_receipt
```

CLI (planned, not implemented): `resistarch relationships --evidence ... --roles
... --assembly-context ... --config ... --output-dir NEW`. Offline, explicit
paths only. Scientific HOLD propagates. No input modification or silent repairs.

## Coordinates and distances: exact integer conventions

All internal intervals are closed 1-based nucleotide intervals `[start,end]`,
with `1 <= start <= end <= contig_length`. Strand is separate (+, -, unknown).
Do not swap endpoints based on strand. Adapter conversion from another convention
requires an explicit tested profile and retained original coordinates.

For A=[a1,a2], B=[b1,b2] on one verified linear contig:

- Overlap length `max(0, min(a2,b2)-max(a1,b1)+1)`.
- If disjoint with A left of B: intervening bases `b1-a2-1`.
- If disjoint with B left of A: intervening bases `a1-b2-1`.
- Overlapping intervals have separation 0 **and** positive overlap length;
  touching consecutive bases have separation 0 **and** overlap 0. Keep distinct
  relation types overlap / adjacent / separated. Do not conflate them.
- Containment/equal interval flags are explicit; overlap does not identify an
  insertion event or establish a whole-element boundary.
- Boundary clearance for [s,e] is `(s-1, L-e)` bases. For a window radius W,
  left/right context is truncated if the corresponding clearance < W and the
  boundary is an assembly break or unknown; known closed linear chromosome ends
  still limit available coordinates, without implying a missing continuation.

Independent worked oracle (purely synthetic): A=[101,200], B=[211,250] has 10
intervening bases; B=[201,250] is adjacent; B=[200,250] overlaps by one base;
B=[150,250] overlaps by 51; [1,50] on length 100 has clearances (0,50).

## Orientation and position relative to a resistance annotation

Always store genomic left/right order independently of strand. Given a disjoint
MGE and a resistance annotation with known strand:

| Resistance strand | MGE left | MGE right |
|---|---|---|
| + | upstream_by_coordinates | downstream_by_coordinates |
| - | downstream_by_coordinates | upstream_by_coordinates |

This is a positional label relative to annotated coding direction, **not a
promoter or regulatory inference**. Overlap/containment has no upstream label;
unknown strand gives unresolved relative position. Record both strand fields.

Relative orientation same_strand / opposite_strand / unknown uses supplied
strands only. Convergent/divergent labels, if exposed, require ordered disjoint
features and both known strands; never assign them from gene names. No
transcriptional co-regulation or functional cassette inference.

## Assembly uncertainty and exclusions

Different contigs: distance/order/physical linkage **undefined**, never infinite,
zero, genome-coordinate concatenation or bridge inferred from taxonomy. Emit an
exclusion/unresolved record when requested rather than an invented relationship.
Unknown/missing endpoints, contig lengths, strand or role each have separate
reason codes. A valid coordinate distance may coexist with unknown orientation;
unknown role must not be silently promoted to MGE. Partial/ambiguous annotations
retain status; a fragment boundary does not establish a complete-element distance.

Circular contigs are **unsupported in the first increment**. Do not guess
circularity, treat an assembly label as closure proof, choose a silent shortest
arc or unwrap origin-spanning features. Later circular support requires verified
closure/length, explicit interval-unwrapping convention, both arc distances,
origin invariance tests, ties and strand-aware interpretation; it is separate.

Pair enumeration is scoped to the same sample and assembly/contig identity.
Config explicitly selects all pairs within a declared maximum intervening-base
window or all same-contig pairs. No biological default 'functional proximity'
threshold. Preserve ties/all candidates. Nearest-only results must identify
censored search window and incomplete boundaries; missing nearest is not absence.
Deduplication is not allowed based solely on equal coordinates or annotation name.

## Outputs and provenance

`relationships.tsv`: stable pair key; both input/source hashes and evidence IDs;
sample/assembly/contig; original coordinates, strands, roles and statuses;
relationship type, overlap length, intervening bases, coordinate relative position,
orientation, boundary clearances, truncated-context flags and reason codes.
Null distances remain null/empty, never zero. Include pair-count semantics.

`exclusions.tsv`: requested candidate identity/scope and exact reason for each
not-evaluable pair or source record. `receipt.json`: all input/config/output
hashes, software/schema version, exact window/pair policy, assembly identity
verification scope, coordinate convention, HOLD and unresolved counts. Distinguish
verified byte identity from biologically correct assembly/annotation boundaries.

Optional local neighbourhood SVG uses the verified contig axis and exact intervals
without independent aesthetic repositioning. Split missing context into labelled
panels; never draw cross-contig connectors. Scaling, clipped windows, strand
arrows, partial evidence and boundary uncertainty must be visible. Synthetic
preview first; no replacement of manuscript panels.

## Independent validation and acceptance gates

Before implementation freeze reviewed coordinate/role oracles, separate from
caller output. Unit/property cases: both strands/order, reversal of pair order,
adjacent/single-base/zero-gap overlaps, nested/equal intervals, unknown strand,
partial/unlocated records, duplicate IDs/aliases, different samples/assemblies,
contig endpoints, insufficient context, missing lengths, circular exclusions,
threshold equality, ties and deterministic stable outputs. Translation of all
coordinates by a safe fixed offset preserves pair gap/overlap; strand flips
change orientation labels but not distance. No algorithm labelled validated only
because synthetic tests pass.

Reference a brute-force independent interval oracle for optimized search. Begin
with bounded local synthetic cohorts; declare memory/runtime and pair explosion
limits; fail before unsafe allocations. A sorted interval index may follow after
correctness is independently demonstrated. Empirical review requires rights-cleared
assembly-linked annotations and a second reviewer, distinct from the reporting
concordance study. No phenotype or mechanism endpoint inferred from distance.

Implementation sequence: (1) approve role/assembly contracts and linear oracle;
(2) pure pair geometry plus exclusions; (3) CLI/provenance and deterministic TSV;
(4) boundary-aware SVG; (5) independent empirical review. Each is a small draft PR.
