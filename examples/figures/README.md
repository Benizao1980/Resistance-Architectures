# Figure styling and export

Start with an existing comparative manifest. No new annotations are generated.

```bash
resistarch compare --manifest examples/comparative/cohort.json \
  --output-dir /tmp/my-new-comparison \
  --palette muted --labels all --width-mm 180 --label-size 8
```

Muted is the preferred publication default; earth remains an alternative.
Styled commands default to muted; the no-option legacy command retains classic
for reproducibility. Choose `classic`, `muted` or `earth`; `--labels all`, `anchors` or `none` changes
labels only. All supplied glyphs and scientific tables remain present. Feature
label size is in points; `--label-wrap` controls characters per line. An optional
`--font-family` uses a locally installed font. `--height-mm` adds page space;
it fails if too short for the layout rather than squeezing labels. Widths of
180-240 mm are recommended for these examples; smaller figures require visual
review of the title/legend, which scale with width.

`--no-title`, `--no-legend` and `--no-footnotes` remove the visible heading,
legend and repeated panel notes independently. Scientific tables, uncertainty
hatching/dashes and feature glyphs remain complete. Supply an appropriate caption
when hiding context notes. Display lanes separate overlapping annotations visually;
they do **not** represent separate contigs.

Labels are wrapped and conservatively packed into deterministic lanes. Only
vertical display lanes and label offsets change; native genomic positions and
anchor-relative offsets do not. Different label lengths/fonts may still need
manual visual review. Default commands retain the previous byte-identical outputs.
Explicit styling and output hashes are recorded in the comparison receipt.

## Optional PDF and PNG

```bash
python -m pip install '.[export]'
resistarch export-figure --input /tmp/my-new-comparison/neighbourhoods.svg \
  --output-dir /tmp/my-new-export --width-mm 180 --dpi 600
```

The default exports both PDF and PNG, preserving SVG width in millimetres
(or using 180 mm if no millimetre width is declared). Repeat `--format pdf --format png`, or
request one format. PNG supports 300 and 600 dpi, with matching pixel dimensions
and embedded resolution metadata. PDF retains vector paths/text; SVG remains
the editable master. White backgrounds are explicit. Inputs are never changed,
and output directories must be new. Export receipts record input/output hashes,
physical size, pixel dimensions, DPI and Cairo/CairoSVG versions. Font substitution
can differ between machines; PDF bytes can contain backend timestamps. Do not
claim byte-identical PDFs across environments.

[CairoSVG](https://cairosvg.org/documentation/) supplies conversion; ResistArch
does not implement a PDF or PNG drawing engine. Cairo may need a separate system
installation (for example Homebrew `cairo` on macOS). The dependency-free core and
SVG comparison need neither CairoSVG nor its dependencies. Export is offline:
external resources, imported stylesheets and embedded images are refused; resource fetches
are disabled. Raster output is capped at 40 megapixels; reduce dimensions/DPI or
label density if a request exceeds that bound.

## Synthetic gallery

![Muted five-isolate comparison](previews/muted-overview.svg)

*The existing five-isolate synthetic example, with muted colours and 8 pt labels.*

![Dense annotation comparison with selected-anchor labels](previews/earth-anchors.svg)

*75 invented annotations across three isolates. Only anchor labels are shown;
all feature glyphs, partial/ambiguous evidence, circular origin and unavailable
assembly context remain visible. Display lanes are not separate contigs.*

[Unlabelled dense view](previews/muted-none.svg) offers a compact overview.
[Full-label proof](previews/muted-all.svg) is intentionally tall (about 729 mm at
240 mm width), not a journal-sized figure. Packing every long overlapping label
cannot make it readable in a small panel. Use anchor-only labels and the tables
for a compact figure; no evidence records are removed to achieve this.

Reproduce all four views and local exports in a new directory:

```bash
python -m pip install '.[export]'
python examples/figures/dense.py /tmp/new-figure-stress
```

The script constructs invented linear/circular inputs, preserves explicit anchor
selection and exports PDF plus 300 dpi PNG for all views, and 600 dpi PNG for the
three compact views. It deliberately avoids the oversized 600 dpi full-label
proof. Only small SVGs/provenance are committed; binary exports are generated
locally. These are readability/export tests, not empirical spatial validation.

## Hosted export validation

The maintainer workflow correction at `2ae8a00` installs both optional extras.
Hosted Python 3.10/3.12/3.14 jobs pass all 233 tests, including actual PDF/PNG
conversion; export tests are not skipped. `docs/ci/export-extras.patch` is retained
as the already-applied historical patch and must not be reapplied. This confirms
software functionality, not empirical spatial or biological accuracy.

The final owner-requested refinement reduces unused vertical space, adds subtle
contrasting feature outlines and strengthens anchor/origin guides. No further
aesthetic expansion is planned after integration; scientific interoperability
and the existing empirical-validation requirements take priority.
