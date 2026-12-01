# ResistArch — Resistance Architecture Characterisation

Reproducible, retrospective characterisation and reporting of bacterial
antimicrobial-resistance annotation evidence, initially motivated by
*Acinetobacter baumannii* research.

**Status: Phase 1 software foundation, `0.1.0.dev0`; not a validated v0.1.0 release.**
The implemented command checks a normalized annotation-evidence JSON format and
writes a reproducible QC report. It does not detect insertion sequences, import
native detector formats, infer genomic architectures or predict resistance.

## Install and run the synthetic example

Python 3.10 or newer:

```sh
git clone https://github.com/Benizao1980/Resistance-Architectures.git
cd Resistance-Architectures
python -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[test]'
resistarch --version
mkdir -p outputs
resistarch inspect --input examples/synthetic_evidence.json --out outputs/synthetic-qc.json
python -m pytest -q
```

Use the Phase 1 PR branch until it is reviewed/merged; these commands describe the
implementation branch, not an assertion that default `main` already contains it.
Every output path must be new. Exit 0 means format QC passed, 1 means invalid input,
2 means command/output-path failure. `python -m resistarch` is also supported.
Production requires only the Python standard library; no BLAST, reference database,
network service, genome files or scientific execution is triggered at installation.

The fixture is entirely synthetic: its source-hash placeholder represents no real
annotation artifact. A technical PASS retains its **HOLD** and explicitly reports
biological validation as **NOT ASSESSED**. The source artifact hash in provenance
is declared, not independently verified by this command. Empty observations mean
no records supplied, never proven absence. Counts are annotation records, not
physical or functional IS copy numbers. See [the input schema](docs/EVIDENCE_SCHEMA.md).

## Scientific boundaries

- Observed annotation, partial/ambiguous evidence and not-assessed states remain distinct.
- Genome-wide homology, same-contig evidence and physical adjacency are different
  observations; none alone establishes expression, promoter activity, resistance
  activation, MIC effects or transmission.
- Draft-assembly gaps and coordinate uncertainty must not be repaired silently.
- No inherited scientific HOLD is lifted by tests, a QC PASS or a repository merge.
- Frozen study scripts/results, private metadata and sequences stay separate.

## Development and evidence

- [Architecture and reusable-component plan](docs/ARCHITECTURE.md)
- [Historical software inventory and evidence limits](docs/HISTORICAL_SOFTWARE.md)
- [Existing software comparison](docs/SOFTWARE_COMPARISON.md)
- [Licensing and transfer review](docs/PROVENANCE_AND_LICENSING.md)
- [Prioritised v0.1.0 roadmap](docs/ROADMAP.md)

`archive/study/aggregate_isaba1_scan.py` predates this package and remains byte-for-byte
unchanged. It has fixed cohort assumptions and is not imported or executed by the
package/tests. It is neither a general detector nor proof of biological validity.
No other historical source or third-party reference resource is transferred here.

The existing GPL licence file is preserved. See the licensing ledger before any
additional code/data transfer. No validated performance, clinical utility or novelty
relative to existing IS/AMR annotation software is claimed.

Hosted CI activation is pending workflow-scoped credentials; see
[CONTRIBUTING.md](CONTRIBUTING.md). The proposed workflow is a documented template.

## Offline annotation import

Phase 2 adds a strictly scoped AMRFinderPlus 4.2.7 saved-table adapter, source
artifact hashes, exact-ID/contig-bound validation and retained source rows. See
[the synthetic walkthrough and limitations](docs/AMRFINDER_IMPORT.md). No caller
is executed; no biological performance or resistance phenotype is validated.

## Descriptive evidence reports (0.1.0.dev1)

`resistarch report --input examples/reporting/evidence.json --samples
examples/reporting/samples.tsv --output-dir synthetic-report --figure` produces
record/isolate/cohort TSV inventories, a deterministic receipt and an editable
SVG. Run the command on one line. Missing rows are not negative screens; unresolved
locations overlap evidence-status counts. See [reporting](docs/REPORTING.md),
[the independent evaluation protocol](docs/INDEPENDENT_EVALUATION_PROTOCOL.md)
and [current maintainer CI instructions](docs/CI_MAINTAINER.md).

The CI credential blocker described above is historical: a maintainer activated
CI before Phase 3, and merged-main checks passed. New PR checks must still pass.

## Linear annotation geometry

`resistarch relationships` adds explicit same-contig relationships, strand-aware
position/orientation, exact gap/overlap/adjacency and boundary uncertainty. It needs
separate supplied MGE evidence and explicit assembly/role provenance. See
[the synthetic example and supported contracts](docs/LINEAR_RELATIONSHIPS.md).
AMRFinderPlus annotations alone never establish mobile-element evidence.
