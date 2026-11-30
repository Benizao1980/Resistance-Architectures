# AbaScope development roadmap (working name)

## Purpose and boundaries

Retrospective annotation of existing Acinetobacter genome data for AMR surveillance and genomic epidemiology. Report observed evidence, distinguish missing from indeterminate observations, and preserve the limitations of draft assemblies. No inference of expression, functional resistance, clinical treatment, or transmission from sequence proximity alone.

## Milestones

- [ ] Review the historical study scripts and record their original versions and checksums; keep study-specific inputs, internal identifiers and frozen results outside the public repository.
- [ ] Establish release permissions for source code and external reference resources. Preserve the existing license and document third-party terms.
- [ ] Compare existing IS annotation tools and published Acinetobacter studies; identify genuinely unmet reporting needs.
- [ ] Define a documented, tool-independent evidence schema with sample/contig identifiers, annotation provenance, uncertainty and assembly QC flags.
- [ ] Implement portable read-only import and reporting modules for existing annotation outputs, with versioned schemas and reproducible receipts.
- [ ] Test import and reporting on synthetic non-biological fixtures, including malformed files, duplicate IDs, missing annotations and ambiguous coordinates.
- [ ] Evaluate on independently annotated public data, reporting disagreements and limitations rather than treating any single detector as ground truth.
- [ ] Document installation, supported input formats, tests, limitations, citations and release criteria before tagging a version.

## Historical archive

`archive/study/aggregate_isaba1_scan.py` is a text copy of the study's read-only consolidation script. It consumes existing run receipts and saved annotation outputs; it is not a detection program. It retains fixed cohort assumptions deliberately and must not be represented as a general-purpose tool.

The original scan and historical context workflows are not imported at this stage. Their provenance, exact dependencies, release suitability and study-specific metadata require review. The archive is not an independent validation of results; no scientific HOLD has been lifted.

## Release criteria

Documented input validation, deterministic output, independently reviewed tests, transparent failure states, versioned dependencies, appropriate attribution, and a clear separation between observed annotation and biological interpretation.
