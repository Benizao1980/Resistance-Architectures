# ResistArch 0.1.0a1 — draft research preview

Proposed tag: `v0.1.0-alpha.1`. Source baseline: integrated main
`2fa7f5d867a3a38117f690f813e4bc10fdf2a9f6` (PR #26), followed only by preview
metadata, packaging and installation-check changes. This is a new candidate;
PR #21 and its frozen `8660100` commit/artifacts are preserved, not replaced.
No publication date or DOI has been assigned. No Zenodo deposit/reservation is made.

## Included functionality

- Offline AMRFinderPlus 4.2.7, GenBank and GFF3 import with provenance/coordinate QC.
- Descriptive annotation inventories with partial, ambiguous and unresolved states.
- Declared linear/circular geometry, including supported origin-spanning intervals.
- Explicit-anchor shared-scale comparisons, native strands, source tables and
  editable SVG; optional CairoSVG PDF and300/600dpi PNG.
- Installation/worked synthetic examples and the approved-public-data recipe.
  Raw public genomes are fetched only by explicit example command, never installed.

Core installation has no runtime dependencies. From the unpacked source archive:

```sh
python -m venv .venv
. .venv/bin/activate
python -m pip install '.[annotations,export,test]'
resistarch --version
python -m pytest -q
python scripts/check_preview_install.py --examples examples --output-dir /tmp/resistarch-preview-check
```

Use new output paths; keep original input files unchanged. Read
[researcher handover](RESEARCHER_HANDOVER.md) for standard-file commands, explicit
anchors, table review and export. Cite exact source/asset hashes and record tool,
database, assembly, software and export versions; development receipts retain
the actual software version used when produced.

## Validation and limitations

The accepted two-reference import/reporting assessment remains unchanged:
73/73 source-row mappings,73/73 coordinate/identifier checks,56/56 cohort-count
entries and2/2 inventories agree, with zero discrepancies and9/9 repeatable
products. It is not biological detection or AMR/MGE spatial validation.

The public saved-annotation example retains prior paired-format computational
agreement (7124/7124 exact CDS intervals,283/283 contig sequences;232 fuzzy CDS
locations unresolved). These are two formats from the same saved annotation run.
Ben approved the final figure readability and reported independent checksum
verification. **Independent human coordinate approval is still pending.**
Synthetic tests and AI-assisted technical inspections do not substitute for it.
Issue #18 remains OPEN for independent AMR/MGE empirical spatial validation.

Supplied annotation counts/proximity do not establish physical element copy
number, complete elements from partial markers, expression, resistance mechanism,
phenotype, homology or biological absence. No annotation generation, screening,
HPC execution or manuscript-result changes are part of this preview.

## Permissions and publication gates

The owner confirmed sole creator Dr Ben Pascoe, verified ORCID and the
GPL-3.0-or-later code licence. On9December2026 the owner determined that a separate
departmental approval process is not required for this release and authorised
final preparation with historical/private/unapproved material excluded. This
records the owner's determination, not an invented institutional approval reference.
The existing LICENSE remains unchanged; no blanket transfer grant is inferred.
Historical study code/resources, raw genomes, unpublished manuscript data, private
review packages and local outputs are excluded from built distributions. The
tracked historical script is also removed from this preview branch's release tree
so GitHub's automatic source archives do not redistribute it. Its original commits,
the2fa7f5d baseline and frozen PR #21 retain the original bytes.
Public derived examples retain explicit source attribution (CC BY4.0 where stated);
synthetic examples contain invented evidence. Optional dependencies are installed
separately, not bundled or relicensed. Issue #2 historical-transfer gates remain.

This draft is prepared for the owner to publish through GitHub and obtain a DOI
through Zenodo. The agent does not publish the release/tag, upload to PyPI, reserve
a DOI or contact Zenodo. No DOI or publication date is invented. The original
frozen candidate remains untouched.
