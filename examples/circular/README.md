# Entirely synthetic circular-coordinate examples

All sequences are repeated A bases, all identifiers/annotations are invented.
`coordinate_oracle.tsv` contains literal expected values independently of the
geometry implementation. `generate.py` reproduces the five input bundles into a
new path. The two *-source.tsv files per sample are the synthetic sources hashed
by normalized evidence; they are not biological caller outputs.

`comparison/` and `spatial/` contain actual generated tables, SVG and hash receipts.
The commands, interpretation and figures are in docs/CIRCULAR_COORDINATES.md.
No empirical detection, closure, mechanism or phenotype is validated by this fixture.
