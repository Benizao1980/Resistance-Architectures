# Declared circular coordinates — working synthetic examples

This development branch extends the spatial/comparative interfaces, independently
of the frozen 0.1.0a1 candidate. No release, DOI work or empirical analysis is
included. All sequences and records below are invented; closure is not inferred.

![Conceptual circular coordinate representation](images/circular-coordinate-concept.svg)

*The reference origin is not an assembly break. Two display fragments represent one annotation. Conceptual illustration, not empirical data or software output.*

## Run a comparison

```bash
resistarch compare --manifest examples/circular/inputs/cohort.json \
  --flank 180 --output-dir circular-comparison
```

![Actual comparison of invented circular and linear annotation bundles](../examples/circular/comparison/neighbourhoods.svg)

`RING_PLUS` and `SHIFTED` are independently specified rotationally equivalent
synthetic fixtures, not software-rotated inputs. Their offsets match. `RING_MINUS`
retains its native minus strand. `SPLIT_VIEW` contains one long annotation displayed
as two numbered edge fragments, counted once. `LINEAR` retains assembly-break
hatching. Gold ticks mark a visible circular origin; an origin outside the view
is stated. No selected feature is repositioned independently.

## Run native-coordinate pair panels

```bash
resistarch relationships \
  --evidence examples/circular/inputs/RING_PLUS/resistance.json \
  --evidence examples/circular/inputs/RING_PLUS/mobile.json \
  --roles examples/circular/inputs/RING_PLUS/roles.json \
  --assembly-context examples/circular/inputs/RING_PLUS/context.json \
  --assembly-fasta examples/circular/inputs/RING_PLUS/assembly.fna \
  --config examples/circular/inputs/RING_PLUS/config.json \
  --output-dir circular-spatial --figure
```

![Actual native-coordinate panels with joined origin ends](../examples/circular/spatial/context.svg)

These panels show the full native coordinate axis. The left/right ends of a
circular panel join at the reference origin; they are not assembly breaks. Wrapped
features are split into native-axis glyphs, retaining their original endpoints
and strand. All pair panels share a bp scale. Small features can be difficult to
see on a whole-genome axis; the comparison view supplies genuine local context.

## Small input extension

The CLI, roles, assembly context and configuration interfaces stay the same.
Declare the actual supplied contig `topology: "circular"`, `boundary: "known_closed"`
and nonblank `topology_evidence`; FASTA identity, contig IDs, hashes and length are
checked. A contradictory circular/assembly_break or circular/unknown declaration
fails. Unknown topology is never guessed; it remains excluded/unpositioned.
User declarations and file integrity do not independently establish closure.

Normal nonwrapping annotations can still use schema1. Origin-spanning annotations
require **schema_version2**, with boolean `wraps_origin` on every observation:

```json
{"start":950,"end":20,"strand":"+","wraps_origin":true}
```

This endpoint fragment illustrates a field set, not a complete evidence object.
On a 1000bp circle it means [950,1000] plus [1,20], 71 inclusive bases. It does not
mean the complement [20,950]. Keep start/end and strand separate. Every located
endpoint must be within1..L. Nonwrapping start<=end requires wraps_origin=false;
start=end denotes one base. A full-circle interval can be [1,L] or an explicitly
wrapped [s,s-1]. Unlocated/partial evidence keeps its existing status; unlocated
records cannot declare a wrap. No compound spliced/discontinuous intervals or
implicit reversal are supported. Existing callers are not rerun, and the
AMRFinderPlus adapter still emits schema1; no automatic origin-wrap conversion.

## Geometry convention

For disjoint intervals, report both numbers of intervening bases:

- Clockwise (increasing reference coordinates): `(mobile.start - resistance.end - 1) mod L`.
- Counterclockwise: `(resistance.start - mobile.end - 1) mod L`.
- `gap_bp` is their minimum. Equal arcs have explicit `direction_ambiguous=true`
  and `relative_position=ambiguous_equal_arcs`; no arbitrary side is chosen.
  The numerical minimum gap remains exact; only arc direction is ambiguous.

Clockwise is a reference-coordinate convention, not inferred biological direction.
Strand-relative position uses the shorter arc to the nearest annotation boundary;
it does not claim that every base of a long mobile annotation lies exclusively
upstream/downstream. An unknown anchor strand remains unresolved. Overlap counts shared bases exactly, including two disjoint overlap
pieces around the origin. Overlaps have gap0 and undefined directional gaps;
containment is set containment only. Adjacency has gap0/overlap0. A closed circular
contig has no assembly-end clearances (null) or end-truncation flags (false).
Threshold filtering uses the declared minimum gap. Different contigs never have
a finite pair distance, even if both are circular.

Circular relationship outputs append topology, origin-wrap, directional-gap and
tie columns; all-linear tables/receipts/SVG remain byte-identical. Comparative
circular outputs add an explicit fragment table; see [details](COMPARATIVE.md).

## Independent synthetic checks and limitations

`examples/circular/coordinate_oracle.tsv` specifies13 literal cases independently
of the implementation: origin adjacency, both strands, overlap, containment,
two overlap components, shorter opposite arc, equal arcs and whole-circle cases.
Tests also exhaustively compare small-circle geometry with enumerated base sets,
check rotational invariance and verify every displayed circular base occurs once.
SVG vertices are checked against coordinates independently of visual appearance.
Both native endpoints, flags and input bytes are retained. The fixture generator
writes only invented sequences/annotations into a NEW directory:

```bash
python examples/circular/generate.py new-synthetic-circular-inputs
```

These are software geometry tests, not empirical or biological validation.
Partial/ambiguous calls are not completed by geometry; proximity is not functional
or phenotypic evidence. Separate MGE evidence is still required. Issue18 remains
open and empirical execution requires approved inputs and an independently
reviewed coordinate oracle. No original genome, frozen manuscript analysis,
release candidate or reference database is modified.
