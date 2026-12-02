# v0.1.0 research preview — requirements and release checks

**Proposed candidate only: no release, tag, DOI or validated-detector claim.**
Current package version remains0.1.0.dev1. Preview scope is retrospective evidence
import/QC, descriptive reports and supplied linear-annotation geometry. A synthetic
cohort comparison may be included only after its own review; it is not implemented
yet and must not be promised as shipped functionality.

## Required before a candidate is recommended

- [ ] Maintainer approves exact scope, contributor/author list and remaining limits.
- [ ] Clean wheel and sdist install in new environments, outside the checkout;
      CLI entry points and all synthetic worked examples run without caller/DB.
- [ ] Supported Python matrix3.10/3.12/3.14 passes on Linux; record actual macOS
      coverage separately. Do not imply untested Windows/Python support.
- [ ] Archive excluded from production imports/wheel. No private paths, genomic
      payloads, caller databases or frozen study outputs in distributions.
- [ ] Source archive includes README illustrations, citation metadata, docs and
      synthetic examples required by those docs; wheel contains implementation.
- [ ] Version/schema/CLI compatibility and new-output/no-overwrite behaviour checked.
      Distribution version, runtime version and citation version agree.
- [ ] Unit/scientific synthetic regressions and installed CLI smoke checks pass;
      cohort SVG, if included, independently checked against exact coordinates.
- [ ] Beginner tutorial: install -> input provenance/QC -> import -> report ->
      separate MGE/assembly/role inputs -> geometry -> interpretation/limitations.
      No automatic caller/database downloads during installation.
- [ ] Accepted two-reference evaluation remains archived with commands, approvals,
      software/wheel/input/output hashes, denominator definitions and9/9
      repeatability. Do not rerun or replace it just to make a new release record.
- [ ] Spatial claims remain synthetic-only unless a separate reviewer-approved
      empirical spatial assessment is completed; no biological detection claim.
- [ ] Existing licence preserved; per-file code/resource provenance and exact
      intended SPDX expression reviewed before formal release metadata. Do not
      assume new rights from old public presence. Issue2 stays a scoped gate.
- [ ] CITATION.cff validates against the official1.2 schema. Maintainer finalises
      author credit; proposed group author mirrors current packaging, not an
      invented individual/contribution/ORCID claim. Cite exact version/commit.
- [ ] No fabricated DOI/date-released/preferred manuscript citation. Propose archival
      DOI and release notes, but activate archive/release only after user approval.
- [ ] Maintainer reviews draft PR, release notes, known defects/limitations and exact
      candidate commit. No automatic merge/tag/publish from CI.

## Candidate contents and deferred work

Release notes must state supported4.2.7 import profile, explicit coordinates/hash
checks, uncertainty semantics, local outputs and export format. SVG is the current
editable figure export; PDF/PNG, broad cohort orchestration and circular geometry
are deferred unless separately implemented/tested. No placement of unknown features,
assembly closure or phenotype inferred from labels/proximity. Clarify same-environment
repeatability versus cross-platform or biological validation.

The first candidate can be useful without speculative detector integration or
new biological screening. Any blocked licence/packaging/scientific check is a
no-go for the candidate, not permission to clear a scientific HOLD.
