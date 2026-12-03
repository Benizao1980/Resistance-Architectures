# Provenance, licensing and historical transfer ledger

The existing `LICENSE` is retained byte-for-byte. On 3 December 2026 the owner
confirmed **GPL-3.0-or-later** for the research-preview candidate, **subject to
necessary institutional and contributor permissions**. Candidate package, citation
and Zenodo metadata reflect that intended expression. This does not certify those
permissions, relicense historical/third-party material or clear scientific HOLDs.
Final publication remains subject to their confirmation.

| Material | Phase 1 treatment / gate |
|---|---|
| Existing repository README/roadmap | Renamed from working AbaScope to requested ResistArch; limitations retained and implementation status made explicit. |
| Existing `archive/study/aggregate_isaba1_scan.py` | Preserve exact bytes from base commit `fae193a`; remains archive-only, outside package imports, tests and wheel. Prior public presence is not fresh scientific validation or a generalization licence for unpublished inputs. |
| New scaffold/tests/docs | Newly written for Phase 1; no private historical implementation, reference sequence or third-party source copied. Governed by the existing repository licence. |
| Historical private source, receipts and Box archives | Read-only inventory outside this public repository. Source authorship, original permission/licence, dependencies/resources, privacy and cohort assumptions must be resolved per file before transfer. No blanket clearance from an aggregate hash match. |
| Third-party caller source/resources | No copies or runtime dependencies added. Audit the exact intended release and its code/database/reference terms independently before an adapter or resource transfer. |
| Unpublished study metadata/results | Not transferred, even when the associated script is public. No identifiers, private absolute paths, figures, genome sequences, promoter references or raw run logs in commits/issues/PRs. |
| Scientific HOLDs / author reviews | Carried as constraints; technical tests or new software versions cannot close them. Frozen analyses and historical decisions remain unchanged. |

Before a transfer, record origin repository/commit or Box file/version, SHA256,
author/maintainer and permission evidence, dependency versions, explicit inputs
and outputs, executed-versus-proposed status, validation scope, scientific HOLDs,
privacy scan, modification list and attribution. Review database-specific terms,
including external IS/AMR references; do not infer redistribution rights from a
software licence. Unknown provenance is a blocker, not permission to copy.

The full owner-facing software inventory and evidence excerpts remain private.
The public [historical overview](HISTORICAL_SOFTWARE.md) describes method/version
families without unpublished findings or sample metadata. This Phase 1 PR is not
authorization to rerun or replace any Acinetobacter manuscript analysis.

## Phase 2 review — 1 December 2026

The existing private inventory was reviewed without repeating collection. No
per-file author/rights grants were supplied that clear additional historical
components for public transfer. **Issue #2 remains open**: private source,
resources and version-to-output links retain their unresolved gates. Public
archive and LICENSE remain byte-identical to PR #8; archive is still excluded
from package imports/tests/wheel. Technical validation is not release permission.

The new adapter is independently written against an upstream table interface.
Only official 4.2.7 format documentation/header was consulted; no caller source,
reference database, biological test records or historical study code was copied.
No additional runtime dependency is introduced. The synthetic example contains
invented identifiers and no sequences. Future use/redistribution of actual caller
outputs must separately satisfy their data/database permissions and privacy
requirements. Existing repository licence governs new code; no licence regrant
or upstream resource redistribution is asserted. Maintainer review remains a
release gate, not something an agent can certify on behalf of contributors.

## Research-preview metadata decision — 3 December 2026

Owner-confirmed sole named creator: **Dr Ben Pascoe**. Affiliation: **Ineos Oxford
Institute for Antimicrobial Research, University of Oxford, UK**. Normalized
citation/deposit name: Ben Pascoe (family name Pascoe). ORCID:
https://orcid.org/0000-0001-6376-5121, verified through both the
[Oxford CampyUK organiser profile](https://campyuk.web.ox.ac.uk/organisers) and the
[Pascoe Lab people page](https://pascoelab.com/people.html), whose Ben Pascoe links
resolve to that same identifier. This verifies public identity association, not
a newly authenticated ORCID assertion.

CITATION.cff records the affiliation and ORCID; standard Python metadata records
the creator name and ORCID project URL (PEP 621 has no author-affiliation field).
README and `.zenodo.json` use the same identity, affiliation and intended licence.
Other documented contributor/reviewer work remains acknowledged in
ACKNOWLEDGEMENTS.md; no additional named creators or contribution roles invented.

These explicit owner choices supersede the earlier contributor-group placeholder
and unresolved SPDX choice, while historical per-file rights and institutional/
contributor permission checks remain open. No original LICENSE, archived source,
third-party notices, study outputs or accepted evaluation files were rewritten.
No DOI, publication date, release, deposit or final publication permission is
implied by this metadata update. Issue #2 remains open for scoped transfer rights.
