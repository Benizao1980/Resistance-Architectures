# ResistArch architecture and reusable components

## Current implementation

The dependency-free core now includes evidence QC, offline AMRFinderPlus import,
descriptive inventories, linear/circular spatial relationships and explicit-anchor
comparative views. Optional Biopython/gffutils adapters import standard annotations;
optional CairoSVG exports figures. See [scientific applicability](SCIENTIFIC_SCOPE.md)
for current capabilities, validation scope and interoperability limits. The sections
below retain the original Phase 1 design checkpoint, not current feature status.

## Implemented Phase 1 (historical checkpoint)

```text
explicit normalized annotation JSON
              |
         evidence.inspect_evidence
   (schema / IDs / coordinates / provenance QC)
              |
  immutable source hash + errors/warnings + HOLD
              |
          CLI JSON report + text summary
```

`src/resistarch/evidence.py` contains format contracts; `cli.py` handles explicit
paths, exclusive output and exit codes. There are no runtime third-party packages,
subprocess detectors, external databases or network clients. Archive code is not
part of the wheel or production imports. Synthetic tests and installed-wheel CI
exercise supported behavior; they do not validate IS detection or resistance.

## Proposed v0.1.0 modules (not implemented)

- `adapters/`: version-specific parsers for existing annotation outputs, retaining
  original fields/source hashes and rejecting ambiguous columns/units.
- `qc/`: exact IDs, coordinate-system checks, contig lengths, incomplete/ambiguous
  evidence and schema migrations. No biological absence from missing records.
- `provenance/`: tool/database/command/reference manifests, source-to-report links,
  rights declarations and inherited scientific review gates.
- `reporting/`: deterministic JSON/TSV and later vector-editable descriptive panels;
  layers distinguish observations from owner-reviewed interpretations.
- `schemas/`: versioned normalized annotations, manifests and validation receipts.

Candidate reusable ideas from historical code: explicit source hashes, immutable
run receipts, exact source/output joins, failure-state reporting, strand-aware
coordinate conventions, unresolved fragment/QC categories and deterministic figure
provenance. These are design patterns, not transferred implementations. Per-file
licensing, cohort assumptions and independent regression oracles precede reuse.

Do not move the historical internal-marker detector, BLAST retention rules,
terminal-boundary inference, fixed-cohort consolidation, phenotype grouping or
manuscript figure scripts into a generic package wholesale. Context proximity is
not promoter activity; a homology alignment count is not IS abundance. Other
software may already support similar reporting; comparative value is unproven.

Testing layers: format unit tests -> native-adapter synthetic fixtures -> independent
format/coordinate oracle -> rights-cleared empirical agreement assessment -> owner
scientific acceptance. A later visual regression test cannot substitute for the
independent evidence/coordinate gate. No empirical benchmark is run in Phase 1.
