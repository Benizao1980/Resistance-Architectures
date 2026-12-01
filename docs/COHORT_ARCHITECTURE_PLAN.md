# Cohort comparison of supplied genomic annotation architectures

Proposed next increment, not implemented or a biological inference workflow.
Build on per-assembly relationships; do not concatenate contigs or reanalyse
frozen manuscript data. Synthetic validation first; empirical protocol separate.

1. **Cohort contract.** An explicit roster links sample, exact assembly hash/version,
   evidence/caller/database versions, independent MGE annotation source/role review,
   topology/boundary declarations and per-sample relationship receipts. Validate
   unique IDs, compatible coordinate conventions and the same pair/window policy.
   Reject silent mixing of caller/database/annotation versions; report incompatible
   strata separately. No clinical/source/group metadata becomes predictive input.
2. **Coverage states.** Distinguish evaluated pairs, unresolved location/role,
   unsupported circularity, cross-contig undefined distance, window censoring,
   missing submissions and completed empty source tables. Do not collapse them to
   absent/zero. Report raw record/pair denominators, eligible isolates and exclusions.
   Counts are annotations/pairs, not physical IS copies or population prevalence.
3. **Comparison units.** Anchor on an explicitly homologous resistance annotation
   identifier/family only when its naming/reference compatibility is established.
   An anchor-centred panel may use offset coordinates derived from original
   endpoints; retain contig/source IDs, native strand, axis transformation and
   original coordinates. Any display reversal is explicit and invertible, applied
   to every interval/strand in that panel, never to an individual feature.
4. **Descriptive architecture signatures.** A reviewed configuration may summarize
   supplied roles/labels, orientation, ordered intervals and exact gap/overlap
   classes. No automatic claim of shared insertion, transmission, functional
   cassette, promoter activity, evolutionary event or phenotype. Report alternative
   or partial signatures and unresolved boundaries rather than forcing a class.
5. **Visual outputs.** Editable small-multiple SVG neighbourhoods with shared bp
   scale where feasible, explicit boundary truncation, sample/assembly labels and
   uncertainty glyphs. Companion categorical matrix uses distinct colours for
   supplied evidence versus missing/unresolved/unsupported states; legend includes
   denominators and source versions. A count panel is descriptive only. Avoid
   prevalence percentages without a defined sampling design and reviewed aim.
6. **Validation.** Freeze synthetic multi-sample coordinate oracles with strand
   reversals, identical labels on distinct contigs, version mismatches, empty and
   missing inputs, partial/unknown roles and ties. Compare aggregation against an
   independent manual oracle. Test output invariance under input ordering and
   reversible display transforms; scientific coordinates remain byte-traceable.
7. **Performance and review.** Process per sample, then merge bounded summaries;
   retain candidate/figure limits and fail explicitly instead of downsampling.
   Benchmark small synthetic cohorts before widening limits. Implement cohort
   validation/TSV first, then a separate SVG PR, followed by independent empirical
   review. Do not infer clonal relationships or run phylogeny/large genomic screens.
