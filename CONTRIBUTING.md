# Development

Use a focused `codex/*` branch and a draft PR. Preserve the study archive and all
scientific HOLDs. Do not add real sequences, metadata, logs or study results.

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[test]' build
python -m pytest -q
python -m build
```

A meaningful test verifies a contract or independent expected result. New native
adapters need synthetic source-format fixtures, malformed/version mismatch cases,
coordinate/strand oracles, exact ID joins, unknown/partial states and deterministic
receipts. Biological benchmarking requires separately approved rights-cleared
inputs and protocol; a technical PASS is not scientific validation.

Install the generated wheel in a separate clean environment and run `resistarch`
from an empty directory outside the checkout. CI tests supported Python versions
and this installed-wheel route. Production dependencies are intentionally empty.
Build/test tool versions are in the test receipt; no minimum/current matrix claim
is made beyond jobs actually observed passing.

`archive/` is not the supported package. Do not import or execute its study scripts
in tests or ship private inputs in a distribution. Licence/privacy review is a
prerequisite for additional transfers. Do not merge, tag a release or change
scientific interpretations without owner approval.

## GitHub CI

`.github/workflows/tests.yml` is active and tests Python 3.10, 3.12 and 3.14 on
Linux, including an installed-wheel route. `docs/ci/tests.yml.example` is a
historical activation template. No new workflow installation is needed.
Run the beginner tutorial with an installed wheel outside the checkout before
recommending a preview. Record the exact commit and archive hashes; never replace
an older validation receipt to make its version appear current.
