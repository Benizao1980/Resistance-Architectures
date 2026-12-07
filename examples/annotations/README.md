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

The full-axis external figures are readable for this sparse fixture, but differ
in whitespace, label policy and scale presentation. They do not establish
publication quality for dense empirical annotations. SVG text remains editable;
viewer-dependent fonts may change spacing. `comparison.json` records tool versions,
figure hashes, selections and scope. The evidence catalogue retains all source
features even when the figure selects two per sample. The fuzzy GenBank example
and exact partial GFF3 example intentionally differ and are not used as matched
coordinate claims.
