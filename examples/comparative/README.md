# Entirely synthetic comparative example

All identifiers, repeated-base sequences and annotation records here are invented
for software testing. They are not bacterial genomes or caller performance data.
`coordinate_oracle.tsv` supplies literal coordinate expectations independently of
the comparison implementation. Source declarations identify synthetic tools only.

From the repository root:

```bash
resistarch compare --manifest examples/comparative/cohort.json --output-dir example-comparison
```

`output/` is the corresponding generated example. See `docs/COMPARATIVE.md` for
table fields, explicit anchor selection, clipping, boundary and evidence semantics.
