# Maintainer CI instructions and current state

PR #9 was merged into #8, then #8 into main at 8306b1f. The maintainer activated
`.github/workflows/tests.yml` in 413ffde. Main's
[hosted run](https://github.com/Benizao1980/Resistance-Architectures/actions/runs/46545302468)
completed successfully. Earlier credential-blocked receipts are historical records,
not the current activation state. No authentication scope change was made by the
agent. Existing workflow uses read-only contents permissions, Python 3.10/3.12/3.14,
build, wheel installation, pytest and installed CLI/adapter smoke checks.

Phase 3 adds reporting smoke coverage in pytest using `sys.executable -m resistarch`
from an outside-checkout directory, so the active workflow exercises it without
requiring a workflow edit. Verify all three hosted jobs on the new PR; local
Python 3.14 success is not proof of the other interpreters. No broad workflow
permission is needed for this increment.

If reactivating in a fork/new repository:

1. A maintainer with authorised workflow-write access reviews the existing active
   YAML (the docs/ci template is a historical starting point), confirms read-only
   permissions and no private data/secrets are needed, and commits it under
   `.github/workflows/tests.yml`. Never paste tokens into issues/logs.
2. Enable Actions under repository Settings if organisational policy permits.
   Use the normal review process; do not bypass organisation restrictions.
3. Run the synthetic push/pull-request workflow. Inspect all matrix jobs and logs,
   wheel installation and both CLI checks. Confirm report smoke tests pass.
4. Configure required checks/branch protection only with owner approval. Review
   dependency updates; do not merge or publish a release automatically.

For local reproduction: `python -m pip install build pytest`, `python -m build`,
install `dist/*.whl` in a clean environment, then run the synthetic tests from the
checkout and documented commands from a different working directory. No caller
or reference database is needed. Empirical evaluation remains a separate gate.
