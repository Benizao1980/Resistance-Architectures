# Generic annotation interoperability example

All sequences and annotations here are invented. No reference genomes, empirical
calls, alignments or private data are used. Roles are explicit synthetic assignments.

Install `.[annotations]` and follow the [import guide](../../docs/ANNOTATION_INTEROPERABILITY.md).
The checked-in `inputs` cover linear and circular 1,000 bp sequences in GenBank
and GFF3. `coordinate_oracle.tsv` specifies literal expected intervals independently
of the importer. The fixture generator uses Biopython's file writer, not an
annotation caller: `python examples/annotations/generate.py /tmp/new-fixtures`.

To reproduce all comparisons in a new directory:

```bash
python -m pip install -r examples/annotations/requirements-comparison.txt
python examples/annotations/compare_tools.py /tmp/new-interop-comparison
```

The script imports both formats, checks eight selected format/feature intervals,
and renders the same original feature locations through GenomeDiagram and
pyGenomeViz. `coordinates.tsv` audits location objects/input intervals, **not**
independent pixel accuracy, biological correctness or empirical validation.
The established tools retain their own source-axis layouts; ResistArch also
provides anchor-aligned neighbourhoods without changing native coordinates.

## ResistArch native coordinate panels

![Generic native-coordinate panels](figures/resistarch-native.svg)

## ResistArch aligned neighbourhoods

![Generic anchor-aligned neighbourhoods](figures/neighbourhoods.svg)

## GenomeDiagram

![Original features rendered by GenomeDiagram](figures/genomediagram.svg)

Native CompoundLocation rendering preserves the origin parts, but may repeat
labels/arrowheads across parts. Upright labels and matched track order are set
explicitly. This is a viewer policy difference, not different annotation geometry.

## pyGenomeViz

![Original feature parts rendered by pyGenomeViz](figures/pygenomeviz.svg)

Copied original simple-location parts are passed to its public `add_features`
API. Only the terminal biological part has an arrowhead; part labels identify the
single origin-spanning feature. No exon/intron model or alignment links are used.
The exon API was unsuitable here: its connector and sorting conventions could
misrepresent a circular join. Inputs are copied because rendering may modify
qualifiers. No annotation records are moved to improve this display.

All exports have white backgrounds. The full-axis external figures are readable for this sparse fixture, but differ
in whitespace, label policy and scale presentation. They do not establish
publication quality for dense empirical annotations. SVG text remains editable;
viewer-dependent fonts may change spacing. `comparison.json` records tool versions,
figure hashes, selections and scope. The evidence catalogue retains all source
features even when the figure selects two per sample. The fuzzy GenBank example
and exact partial GFF3 example intentionally differ and are not used as matched
coordinate claims.

## Side-by-side review

![Four synthetic views side by side](figures/side-by-side.svg)

Use the individual SVGs above at full width for reading; the contact sheet is for
comparison, not a reduced journal panel. All four now use circular-then-linear
row order, teal `#247b8a` and purple `#896ca7`. The linear mobile label is `B`
(the imported locus tag) in each labelled view. Source identities are not renamed.

| View | Review and interpretation |
| --- | --- |
| ResistArch native | Clearest exact interval/topology audit; separate coordinate text avoids crowded gene labels. Origin parts are visibly one wrapped interval. |
| ResistArch aligned | Most useful direct neighbourhood comparison. Shared relative bp scale and an explicit anchor; hatching preserves unavailable linear context. |
| GenomeDiagram | Compact native-feature display; larger upright labels/ticks and darker row labels improve readability. Its native CompoundLocation policy repeats an arrow and label at both ends: do not interpret these as two elements. |
| pyGenomeViz | Larger horizontal feature labels and a numbered bp axis improve interpretation. Explicit original-part boxes/arrows avoid a false intron connector. |

Each figure shares one bp scale **within its own panels**. Absolute native views
and the anchor-relative view have different ranges and plot widths; do not compare
pixel lengths between figures. External library axes show 0..1000 inter-base
boundaries (boundary 0 precedes native base 1), while ResistArch reports 1-based
inclusive intervals. No start/end arithmetic is hidden in the visual styling.
Native source geometry, selection and the eight format/feature checks are unchanged.
Dense empirical label readability remains untested. Known GenBank compound-arrow
and viewer font differences remain explicit limitations.

### What rendering can be reused?

Reuse [GenomeDiagram](https://biopython.org/docs/latest/Tutorial/chapter_graphics.html)
for generic SeqFeature tracks and vector output, and
[pyGenomeViz](https://moshi4.github.io/pyGenomeViz/api-docs/genomeviz/)
for optional comparative tracks, axes and figure export. These public APIs already
produce the external figures here; no new arrow/axis framework is needed.
ResistArch must retain its reviewed interval/anchor geometry, uncertainty semantics,
explicit evidence roles and provenance. A replacement renderer would need to consume
those results, including circular fragments and boundary hatching, without changing
coordinates. This PR retains the small dependency-free SVG renderer and demonstrates
library reuse rather than silently replacing its scientific display contract.
