# Provenance, licensing and historical transfer ledger

The existing `LICENSE` is retained byte-for-byte. Packaging includes that file
without inventing a new SPDX-only/or-later grant from a repository badge. No new
licence choice is made here. Obtain owner/contributor clarification before any
formal release metadata requires a more specific expression.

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
