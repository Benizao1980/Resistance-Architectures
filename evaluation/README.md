# Historical Phase 4 intake record

This is a preserved historical checkpoint, superseded for import/reporting by the
[accepted two-reference milestone](../docs/evaluation/TWO_REFERENCE_MILESTONE.md).
Do not repeat its search or interpret its zero-admission counts as current results.
Independent spatial evaluation remains separate and incomplete; see
[its protocol](../docs/SPATIAL_EMPIRICAL_EVALUATION_PLAN.md).

# Phase 4 empirical evaluation — intake report

**No eligible two-species collection has yet passed the gates. No empirical
performance metrics or annotation-concordance percentages are reported.**
This is a reproducible bounded candidate/provenance review, not a completed
empirical evaluation or a claim that suitable data do not exist.

## Software integration checkpoint

PR #10 at a03c799 has successful Python 3.10/3.12/3.14 hosted CI. On 1 December
2026 it remained open/unmerged, with no submitted approval review or inline
review comments. The only conversation receipt was automated agent validation.
That does not establish maintainer scientific review. This increment depends on
#10; no merge was performed. Review/approve #10 before integration.

## Sources and decisions

`candidate_register.json` records immutable repository commits/blob IDs, file-size
metadata, declared tool/database versions and explicit exclusions. Git blob IDs
are not SHA256 of downloaded dataset bytes: none were downloaded, so no dataset
SHA256 is claimed. Dates/version declarations come from upstream source metadata.

| Candidate | Finding | Decision |
|---|---|---|
| interpretAMR/AllTheBacteria A. baumannii and K. pneumoniae tables | Saved calls declared 3.12.8 / DB 2024-01-31.1; repository GPL-3.0 | Exclude from 4.2.7 adapter evaluation; no relabelling, lossy conversion or bulk download |
| AcinetoScope repository | MIT software; tree contains bundled upstream caller tests | Not a verified independent species-labelled per-assembly collection; no tests treated as empirical truth |
| Published K. pneumoniae collection, DOI 10.3390/microorganisms14102402 | Declares 4.2.7 / DB 2026-03-24.1 and Table S10; exact released assembly versions and raw supported TSV unverified | Pending; not selected/downloaded; no clinical supplement inspection |
| NCBI Pathogen Detection | Per-isolate caller versions are available; Isolates AMR_genotypes is deduplicated and MicroBIGG-E is updated, not historical archive | Discovery avenue, not frozen coordinate-bearing 4.2.7 input. Do not convert deduplicated symbols into source rows |

Primary sources (reviewed 1 December 2026):
- [Pinned AllTheBacteria README](https://github.com/interpretAMR/datacuration/blob/bac5e224ea95187f81141920bb7f6f36798aa6d6/README.md)
- [Repository licence](https://github.com/interpretAMR/datacuration/blob/bac5e224ea95187f81141920bb7f6f36798aa6d6/LICENSE)
- [Pinned AcinetoScope tree](https://github.com/bbeckley-hub/acinetoscope/tree/571a97124f6041a3dda883797168769a4e4b954c)
- [Published K. pneumoniae methods/data statement](https://pmc.ncbi.nlm.nih.gov/articles/PMC13707901/)
- [NCBI field/retention documentation](https://www.ncbi.nlm.nih.gov/pathogens/pathogens_help/)

No source-specific performance/novelty assertion is made. Repository licences
are recorded as evidence, not blanket data permission. No original assemblies,
annotation archives, third-party implementations or confidential data transferred.
No annotation caller, database update, genomic screening or historical code run.

## Reproduce metadata review

With authorised GitHub read access (no secrets in logs):

```sh
gh api repos/Benizao1980/Resistance-Architectures/pulls/10
gh api repos/Benizao1980/Resistance-Architectures/pulls/10/reviews
gh api repos/interpretAMR/datacuration/commits/bac5e224ea95187f81141920bb7f6f36798aa6d6
gh api 'repos/interpretAMR/datacuration/git/trees/bac5e224ea95187f81141920bb7f6f36798aa6d6?recursive=1'
gh api 'repos/bbeckley-hub/acinetoscope/git/trees/571a97124f6041a3dda883797168769a4e4b954c?recursive=1'
python evaluation/check_readiness.py evaluation/intake_template.json
```

The template intentionally fails: placeholders are not permission or empirical
inputs. No downloader or caller is included. Readiness checks only a declared
manifest; human provenance/rights/oracle review is still required. It does not
execute an empirical evaluation. Tests use invented identifiers only.

## Evaluation status and next necessary evidence

Assemblies admitted: 0; imported/evaluated: 0; coordinate/field/summary concordance:
**not assessed**, not 0% and not 100%. No discrepancy data can honestly be
reported yet. Exclusions above are feasibility exclusions, not biological errors.

Supply or identify 1–2 assemblies per requested species with **original saved
4.2.7 coordinate-bearing TSV**, exact assembly accession/version and hash, contig
length/assembly identity proof, caller/database/run provenance and per-artifact
permission evidence. Freeze original input hashes and independently reviewed
expected rows/counts before running ResistArch. The software author cannot
self-certify the protocol's independent human oracle/second-reviewer gate.

Then run the already documented import and report commands separately in new
local output directories under the <=12 assemblies / <=100 MB / <=10 min / <=1 GB
budget. Record original-row denominators, exact endpoints/strand, status mapping,
source-row preservation, report counts and every exclusion/failure. Repeat and
compare output hashes. Independent annotation concordance remains software
validation, not biological detection accuracy or phenotype prediction.

See the existing independent protocol; no threshold or version broadening is
proposed to remove these gates. Frozen analyses and scientific HOLDs remain.
