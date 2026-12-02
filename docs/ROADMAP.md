# ResistArch development roadmap

Current code: **0.1.0.dev1**, integrated on main. No release is published. The
[accepted two-reference import/report evaluation](evaluation/TWO_REFERENCE_MILESTONE.md)
is complete within its stated scope. Do not repeat it. Earlier checkpoints are
retained in [DEVELOPMENT_HISTORY.md](DEVELOPMENT_HISTORY.md).

## Next focused increments

| Priority | Increment | Acceptance gate |
|---|---|---|
| P1 | Synthetic comparative genomic-neighbourhood views | Explicit anchor selection, common bp scale, reversible offset coordinates, separate missing/unresolved/boundary states; independent synthetic coordinate oracles |
| P2 | Independent empirical spatial evaluation | Separate resistance and MGE annotation evidence, exact assembly/role provenance, frozen reviewer-approved pair oracle, permissions and bounded execution plan |
| P3 | v0.1.0 research preview candidate | Installation/distribution/citation/documentation checks, declared scope and limits, maintainer review; no automatic tag/release |

The first P1 PR should implement cohort validation and comparative TSV from
already supplied per-assembly evidence; the next should add editable small-multiple
SVG using the same contract. See [COHORT_ARCHITECTURE_PLAN.md](COHORT_ARCHITECTURE_PLAN.md).
Start with the proposed synthetic acceptance cases, not new genomic screening.

Import/reporting concordance, spatial-coordinate accuracy and biological detection
performance are separate evidence claims. Only the first has the accepted limited
empirical milestone. AMRFinderPlus annotations alone are not MGE evidence. No
functional/phenotypic, physical-copy or prevalence inference is introduced.

## Continuing constraints

Historical code/resource transfer rights remain per-file gates; no private study
code or new references are copied by this roadmap. Preserve original inputs,
frozen manuscript outputs, scientific HOLDs, existing environments and source
selection. No new caller execution/HPC job is authorised here. No release/DOI/tag
without approval. Existing CLI/schema and synthetic examples remain compatible.
