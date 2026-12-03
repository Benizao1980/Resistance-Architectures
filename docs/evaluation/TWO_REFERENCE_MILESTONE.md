# Accepted import/reporting milestone — 2 December 2026

This is the accepted software-preservation evaluation, not a new analysis. The
machine-readable summary is [two_reference_summary.json](two_reference_summary.json).

## Exact scope

ResistArch 0.1.0.dev1 at a91c29a4e8357ee5ee67f97f6e5f25adb62c3a71,
fresh wheel installation, original saved AMRFinderPlus 4.2.7 tables from database
2026-03-24.1. Two public references: A. baumannii AYE GCF_000069245.1
(41 records) and K. pneumoniae HS11286 GCF_000240185.1 (32 records).
Source/expected-file hashes were checked before each CLI execution. No parser,
threshold or reviewed expectation was changed to obtain agreement.

| Endpoint | Agreement in each of two runs |
|---|---:|
| Imported rows / nine normalized fields | 73/73 rows; 657/657 field values |
| Exact coordinates, IDs and strands within supplied contig bounds | 73/73 |
| Original source-row dictionaries and row links retained | 73/73 |
| Descriptive report record rows | 73/73 |
| Cohort entries / their two numeric count values | 56/56; 112/112 |
| Isolate inventories | 2/2 |

Discrepancies: **0**. All **9/9** product files were byte-identical between runs,
including normalized evidence, importer/report receipts, three TSVs and SVG.
The generated cohort TSV also matched the reviewed oracle bytes. Measurement
logs/timestamps were outside the deterministic-output comparison. The counts
are annotation records, not physical gene/IS copies or prevalence.

## Evidence retention

The original report, full machine-readable results, reviewed source/expected
hashes, approval records, executable comparison scripts, commands, per-command
resource measurements, both run directories and exact wheel/sdist are retained
in the controlled software-review archive. A checksum inventory verifies that
archive; it was not regenerated for this milestone. Original caller outputs and
the earlier failed caller attempt remain preserved separately. No empirical
payloads, cluster logs, private paths or reference sequences are bundled here.

The public summary retains the software/wheel pin, approved manifest digest,
exact denominators and per-run output SHA-256s. It does not substitute for the
reviewed full archive or claim an openly redistributable benchmark dataset.

## Limits that remain

This establishes **import/reporting concordance only** for two deliberately small
examples. It does not validate biological detection, spatial geometry, function,
phenotype or population performance. Ambiguous/missing/empty/unsupported-version
and malformed strata remain synthetic-tested rather than empirically validated.
Same-environment repeatability is not cross-platform certification. Assembly-bound
checks are not independent confirmation of assembly or annotation correctness.
Scientific HOLDs and frozen manuscript values are unchanged.

Next: independently review spatial coordinate/role oracles and develop synthetic
cross-isolate neighbourhood views. Do not rerun this completed annotation
assessment or add a caller/HPC analysis as part of that development increment.
