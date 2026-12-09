# Saved public annotations to neighbourhood figures

This example imports two author-supplied Bakta GenBank files, retains complete
annotation inventories, selects explicit CDS records for display, and produces
source tables and editable SVG/PDF plus 300 dpi PNG. It runs no annotation caller.

Data: Nooij and Ducarmon, [Genome collection of gut bacterium Ruminococcus gnavus](https://doi.org/10.5281/zenodo.17920699), CC BY 4.0.
The source headers declare Bakta 1.6.1, database 4.0. `inputs.json` pins the four
GenBank/GFF3 members and SHA-256 hashes. Raw genomes are not distributed here.

```sh
# From this development checkout (no release is implied):
python -m pip install '.[annotations,export]'
python examples/public_workflow/fetch.py /tmp/resistarch-public-inputs
python examples/public_workflow/run.py /tmp/resistarch-public-inputs /tmp/resistarch-public-results
```

Use new output paths. Fetch uses bounded HTTP ranges to retrieve four annotation
members, not the entire 6.9 GB archive, and refuses a server without range support.
The original FASTA names differ from Bakta contig identifiers: use the sequence
embedded in the GenBank file rather than guessing aliases. Both input formats
are preserved for a separate coordinate check.

## What this exercise establishes

The full imports retain 15,049 normalized records from 15,332 source features.
Gene and CDS records can describe the same locus; these are annotation counts,
not physical copy counts. The existing explicit-ID selector retains 7,356 CDS
records for comparison. Twenty-one are visible within the two 6 kb flanks; all
7,356 remain in comparative tables with explicit view exclusions.

Two supplied `rpoB`-labelled CDS records are explicit visual anchors, not inferred
orthologues or resistance determinants. `--anchor-mode annotation` permits these
anchors without inventing biological roles or resistance/mobile relationships.
Native coordinates and strands are retained. Lanes are layout rows, not contigs;
dashed glyphs retain the unresolved-role convention. This is a generic annotation
demonstration, not an AMR/mobile-element benchmark.

The standalone standard-library checker reads literal paired GFF3 CDS columns,
independently of the GenBank parser. Observed computational agreement is
**7,124/7,124 exact CDS intervals** and **283/283 embedded contig sequences**;
232 fuzzy CDS locations remain unresolved. There were no unmatched CDS records
or coordinate discrepancies. The two formats originate from the same annotation
run: agreement is not independent biological truth. **Independent human review
of the hash-bound expectations is pending. Issue #18 remains open.**

Inspect `coordinate-review/`, full `bundles/` inventories, comparative tables,
export receipts and `demonstration.json`. The latter records environment-specific
runtime, input-manifest hash and review status. Do not edit expectations to force
agreement. No functional resistance, detection accuracy or empirical spatial
validation claim follows from this example.

![Saved public CDS annotations, explicit anchors and shared bp scale](neighbourhoods.svg)

This derived illustration is attributed to the dataset creators under CC BY 4.0;
ResistArch code remains under its existing licence. Assembly identifiers wrap in
the current fixed panel-label width. Grey/dashed styling indicates unresolved
biological roles; it does not replace the exact/unresolved coordinate QC table.

**Figure key:** grey dashed glyphs indicate an unresolved biological role (or,
where recorded, uncertain evidence/unknown strand); they do not by themselves
indicate imprecise coordinates. A heavier dark outline identifies the explicitly
selected visual anchor without changing its biological role or evidence status.
Ben has approved the general figure appearance/readability. This approval is
separate from coordinate verification; independent human coordinate review remains
pending. The focused presentation refinements retain the same scientific tables.
