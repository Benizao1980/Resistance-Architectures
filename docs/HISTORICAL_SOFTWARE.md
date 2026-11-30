# Historical software inventory — public overview

Phase 1 uses a **private per-file catalog**, not a public dump of study code,
execution logs, Box identities, sample metadata or manuscript results. The catalog
records source SHA256/size/version labels, static dependencies and declared I/O,
recorded command evidence, validation-evidence pointers, duplicate source versions,
ZIP source members and explicit scope/access gaps. It covers the known Acinetobacter
revision/source/Codex output roots; it is not a claim that unknown copies, nested
archives or missing runtime provenance have been recovered.

## Execution and validation vocabulary

- `recorded_exit0_exact_path`: an archived command at that source path records exit
  zero. Source-version hashes and output receipts still need reconciliation; a
  path alone does not prove that today's bytes were the executed version.
- `recorded_nonzero_exact_path`: a recorded attempt failed. Preserve it even if a
  separate version/retry later succeeded; do not overwrite history with one PASS.
- `command_reference_only`: nonidentifying command evidence, not proof of execution.
- `execution_unknown`: no identifying command receipt found in indexed evidence;
  this does **not** mean the script was never executed.
- Static parsing, test assertions, control results, independent data checks and
  biological validation are different evidence levels. Phase 1 does not rerun
  historical tests/analyses or independently validate historical detection.

## Historical families and reuse decisions

| Family | Existing role | Phase 1 decision |
|---|---|---|
| Legacy annotation/context scripts | Study-specific import, marker/context categorisation and reporting | Preserve original versions. Do not treat internal-marker matches or proximity as full-element/function evidence. Future I/O/coordinate ideas need review. |
| Control/parser development | Versioned synthetic/control parsing and assessment, including failed and bounded successful attempts | Preserve each version and original regression/truth/receipt evidence. No transfer of thresholds, query sequences or boundary inference into a generic package. |
| Exploratory run wrappers | Controlled, study-specific execution/provenance wrappers | Do not replay. A recorded run is not general detector validation or permission for another cohort. |
| Aggregation/adjudication | Read-only consolidation of saved run receipts/annotations, source/hash checks and uncertainty reporting | Candidate provenance/QC patterns; fixed-cohort/source assumptions must be removed only in a separately validated implementation. |
| Context/report/figure preparation | Retrospective joins and descriptive presentation of already existing results | Preserve frozen outputs and later versions separately. Versioned source-data/report links may be reusable after privacy/licence review. |
| Broader manuscript/model utilities | Related repository code, not necessarily IS-specific | Inventory separately; no model fitting, phenotype reinterpretation or automatic migration into ResistArch. |

Labels such as exploratory, historical or superseded describe a specific role/version,
not a score. A later parser does not invalidate an earlier manuscript snapshot; a
later bounded permission does not close unrelated scientific HOLDs. Where receipts,
version identity or output linkage remain unresolved, keep them unknown and queue
an evidence-reconciliation task rather than assume validation.

## Existing public source baselines

| Public source | Pinned origin | SHA256 / state |
|---|---|---|
| `archive/study/aggregate_isaba1_scan.py` | This repository base commit `fae193a510660c64ddb6ead28c9cfa5913088a82` | `ba5946db0d6a3598af78e521c13b1ee53359d67d7167adcbf12c0378afd620f2`; unchanged, not imported/executed by package/tests |
| `scripts/context/isaaba1_oxa_context.py` | [Acinetobacter manuscript repository at 0094d6e](https://github.com/Benizao1980/Acinetobacter-resistance-architectures/blob/0094d6eac4eaf5c0cdeede5c827efe2f215ef1c3/scripts/context/isaaba1_oxa_context.py) | `97d2df69ec184c260f0c28b7cd7a8232f982d4adb621405bfa6e1ea6134f9c44`; indexed reference only, no code transferred |

Private source hashes/paths and execution/validation findings remain in the
owner-facing inventory outside the repository. Public presence of a script is not
permission to publish its original inputs, references, logs or outputs. Additional
historical source/resource transfer stays gated by
[provenance and licensing review](PROVENANCE_AND_LICENSING.md).
