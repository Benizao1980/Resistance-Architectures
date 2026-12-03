# v0.1.0 research preview — requirements and release checks

**Proposed candidate only: no release, tag, DOI or validated-detector claim.**
Candidate package version is 0.1.0a1; it is not published. Preview scope is
retrospective evidence import/QC, descriptive reports and supplied linear-annotation
geometry. The synthetic cohort comparison was integrated through PR #20 after
engineering figure review. Its coordinate tests are not independent empirical validation.

## Required before a candidate is recommended

- [ ] Maintainer approves exact scope, contributor/author list and remaining limits.
- [x] Clean wheel and sdist install in new environments, outside the checkout;
      CLI entry points and all synthetic worked examples run without caller/DB.
- [ ] Supported Python matrix3.10/3.12/3.14 passes on Linux; record actual macOS
      coverage separately. Do not imply untested Windows/Python support.
- [x] Archive excluded from production imports/wheel. No private paths, genomic
      payloads, caller databases or frozen study outputs in distributions.
- [x] Source archive includes README illustrations, citation metadata, docs and
      synthetic examples required by those docs; wheel contains implementation.
- [x] Version/schema/CLI compatibility and new-output/no-overwrite behaviour checked.
      Distribution version, runtime version and citation version agree.
- [x] Unit/scientific synthetic regressions and installed CLI smoke checks pass;
      cohort SVG, if included, independently checked against exact coordinates.
- [x] Beginner tutorial: install -> input provenance/QC -> import -> report ->
      separate MGE/assembly/role inputs -> geometry -> interpretation/limitations.
      No automatic caller/database downloads during installation.
- [x] Accepted two-reference evaluation remains archived with commands, approvals,
      software/wheel/input/output hashes, denominator definitions and9/9
      repeatability. Do not rerun or replace it just to make a new release record.
- [ ] Spatial claims remain synthetic-only unless a separate reviewer-approved
      empirical spatial assessment is completed; no biological detection claim.
- [ ] Existing licence preserved; per-file code/resource provenance and exact
      intended SPDX expression reviewed before formal release metadata. Do not
      assume new rights from old public presence. Issue2 stays a scoped gate.
- [ ] CITATION.cff validates against the official1.2 schema. Maintainer finalises
      author credit: Dr Ben Pascoe is now owner-confirmed sole named creator;
      verified ORCID/affiliation agree across candidate metadata. Institutional/
      contributor permissions remain subject to confirmation. Cite exact version/commit.
- [ ] No fabricated DOI/date-released/preferred manuscript citation. Propose archival
      DOI and release notes, but activate archive/release only after user approval.
- [ ] Maintainer reviews draft PR, release notes, known defects/limitations and exact
      candidate commit. No automatic merge/tag/publish from CI.

## Candidate contents and deferred work

Release notes must state supported4.2.7 import profile, explicit coordinates/hash
checks, uncertainty semantics, local outputs and export format. SVG is the current
editable figure export; PDF/PNG, automatic cohort discovery and circular geometry
are deferred unless separately implemented/tested. No placement of unknown features,
assembly closure or phenotype inferred from labels/proximity. Clarify same-environment
repeatability versus cross-platform or biological validation.

The first candidate can be useful without speculative detector integration or
new biological screening. Any blocked licence/packaging/scientific check is a
no-go for the candidate, not permission to clear a scientific HOLD.

## Candidate verification checkpoint — 3 December 2026

145 tests pass. Wheel/sdist build; clean installed-wheel synthetic smoke on macOS
Python 3.14 runs all five commands twice with 17/17 byte-identical products and
59/59 input files unchanged. Source archive includes the working examples and
tutorial/script; historical archive is excluded from distributions. CFF1.2 schema
validation and 26 local documentation-link checks pass. Existing licence, archive,
illustrations, synthetic saved outputs and accepted empirical documents remain
byte-identical. Spatial empirical, final metadata and publication gates stay open.
Issue #18 stays execution-gated: no approved spatial dataset is available. The
owner authorised software-preview preparation independently of that evaluation;
synthetic-only spatial claims are mandatory, not an empirical completion claim.
A checked installation item records the checks described here, not untested
platforms or a published release. The integrated main Linux CI matrix is green;
candidate hosted CI is recorded in its own PR.
