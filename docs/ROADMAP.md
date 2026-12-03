# ResistArch development roadmap

Main integration checkpoint: PRs #19/#20 merged. Candidate code: **0.1.0a1**
on the separate research-preview branch. No release is published. The
[accepted two-reference import/report evaluation](evaluation/TWO_REFERENCE_MILESTONE.md)
is complete within its stated scope. Do not repeat it. Earlier checkpoints are
retained in [DEVELOPMENT_HISTORY.md](DEVELOPMENT_HISTORY.md).

## Next focused increments

| Priority | Increment | Acceptance gate |
|---|---|---|
| P1 | Synthetic comparative genomic-neighbourhood views | Explicit anchor selection, common bp scale, reversible offset coordinates, separate missing/unresolved/boundary states; independent synthetic coordinate oracles |
| Gated | Independent empirical spatial evaluation (#18) | No approved dataset available; no execution/screening. Requires separate resistance/MGE evidence and reviewed provenance/oracle. |
| Active | v0.1.0 research preview candidate (independent of #18) | Installation/distribution/citation/documentation checks, declared scope and limits, maintainer review; no automatic tag/release |

The integrated P1 implementation supplies comparative TSV and editable SVG together,
with five synthetic isolates, literal coordinate oracles and deterministic output
checks. See [COMPARATIVE.md](COMPARATIVE.md). Review the generated figure and
independent spatial-evaluation gates before extending the supported scope.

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
