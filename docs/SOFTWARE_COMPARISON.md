# Existing software and ResistArch's candidate contribution

Primary software documentation inspected 2026-11-30. This is a capability/scope
comparison, not a benchmark or an assertion that undocumented features are absent.
None of these tools was installed or run for Phase 1. Database and code versions
must be pinned independently before a future adapter or comparison is validated.

| Software | Documented input/task and outputs | Relationship to ResistArch |
|---|---|---|
| [ISMapper](https://github.com/jhawkey/IS_mapper) | Paired-end short reads, query IS sequence(s) and reference genome(s); reference-relative insertion-site reporting. | Existing read-based mapping method; do not reimplement or claim that annotation-only QC replaces junction/read evidence. |
| [ISEScan](https://github.com/xiezhq/ISEScan) | Genome assemblies, predicted/annotated proteins and transposase models; complete/partial IS predictions with tabular/GFF and sequence outputs. | Candidate future format adapter retaining original prediction categories, coordinates, software/database provenance and uncertainty. Predictions remain method-dependent. |
| [ISseeker](https://pmc.ncbi.nlm.nih.gov/articles/PMC5343135/) | Published assembly-based IS/flank analysis, including complete and contig-edge/partial alignments, mapping flanks to a common reference. | Direct conceptual overlap with assembly-aware IS evidence. Do not describe IS-flank/fragment handling as a new ResistArch invention. |
| [MobileElementFinder](https://pypi.org/project/MobileElementFinder/) | Assembled bacterial sequence compared with known mobile-element references; quality metrics and CSV, optional JSON/GFF, and sequence output. | A potential imported evidence source, not a resource to bundle implicitly. Preserve upstream method/reference identity and limitations. |
| [BacAnt](https://github.com/xthua/bacant) | FASTA/GenBank AMR, transposon and integron annotation with tabular, GenBank and HTML outputs. | Already combines AMR/mobile-element annotation and visualization. Integrated annotation/reporting alone is not established novelty for ResistArch. |
| [AMRFinderPlus](https://www.ncbi.nlm.nih.gov/pathogens/antimicrobial-resistance/AMRFinder/) | Protein/nucleotide annotations or assembled sequence; curated AMR genes, selected point mutations and other gene classes. | Preserve exact caller/database versions and original evidence. Historical annotations are not freshly verified calls. No reinterpretation as phenotype or IS-mediated activation. |

The ISseeker primary paper describes finished/Illumina assemblies and contig-edge
classes. Some secondary summaries categorize tools differently; future comparison
must follow each tool's actual supported version/input, not broad tool labels.
Its repository URL is https://github.com/JCVI-VIRIFX/ISseeker; source availability,
licence and installability need an explicit version-level review before reuse.

## Candidate value, requiring validation

A small independent layer may make heterogeneous **existing annotation evidence**
more reproducible through versioned provenance, exact identifiers/coordinates,
partial/ambiguous/not-assessed states, unchanged HOLD decisions and consistent
retrospective reports. This is an engineering hypothesis. It is not a new IS
finding algorithm, evidence of better detection, a calibrated risk model or a
validated phenotype predictor. Assembly limitations and source-tool disagreement
must be visible, not averaged away into false certainty.

Before any performance/novelty claim: define an intended-user task and comparator
versions, use independently adjudicated rights-cleared examples, separate format
agreement from biological accuracy, report false/unresolved calls and sampling
limitations, and publish reproducible benchmark methods. No such benchmark result
is generated in Phase 1. Reuse upstream callers via adapters where justified;
never silently rerun frozen manuscript inputs with new tools/databases.

Code licensing, database redistribution, model/reference files, citations and
sample-data permissions are separate checks; a repository licence is not blanket
permission for every bundled resource. See [transfer gates](PROVENANCE_AND_LICENSING.md).
