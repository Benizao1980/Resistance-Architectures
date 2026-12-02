# Cohort comparison of supplied genomic annotation architectures

Implementation checkpoint: the focused synthetic workflow is documented in
[COMPARATIVE.md](COMPARATIVE.md). The original design below remains context;
empirical spatial validation is not completed.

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

## Highest-priority implementation contract

This is now the next software priority; it is still planned, not a shipped CLI.
Keep the existing per-assembly `relationships` contract and raw coordinates intact.

**Increment A — cohort validation/TSV.** An explicit manifest points to reviewed
per-sample relationship receipts and supplied annotation/assembly context. Require
one explicitly selected anchor evidence ID per panel plus a supplied compatible
anchor/family rationale; reject ambiguous anchors instead of choosing the first.
No sequence-homology inference or automatic grouping. Surface version/window
mismatches, invalid hashes and incompatible source assemblies. Carry native
coordinates, source hashes, original strand/status and pair/exclusion IDs into
comparative TSV. Label missing input, no eligible pair, unknown role/location,
window censoring and unsupported topology separately. No empty-to-absence imputation.

**Increment B — shared-scale SVG.** Use one explicit bp window and bp-to-pixel
scale for all panels, centred on anchor **start** in the first version. Transform
all intervals by the same `offset = native_coordinate - anchor_start`; native
strand is retained, and there is no automatic reversal. This is visual alignment
by a supplied annotation, not evidence of homology or ancestral architecture.
Show the transform/anchor and original coordinate ranges in the data export.
Clip visibly at the declared display window; distinguish that clipping from
assembly-break uncertainty. Hatch out unavailable contig context, label partial
annotations, use exact inclusive spans and preserve all candidate ties. Do not
widen short features for aesthetics. Use existing restrained teal/purple/grey,
white background and editable SVG text/paths; preserve current illustrations.

### Synthetic acceptance fixtures to freeze before coding

| Case | Supplied native intervals / state | Expected display/relationship |
|---|---|---|
| SYN_A | anchor101..200(+), MGE211..250(-), L300 | offsets0..99 and110..149; gap10; opposite strands |
| SYN_B | anchor401..500(-), MGE511..550(+), L700 | same offsets and gap10; upstream-by-coordinates; native minus strand retained |
| SYN_C | anchor101..200(+), MGE201..250(+) | adjacent; gap0, overlap0; same strand |
| SYN_D | anchor101..200(+), MGE200..250(-) | overlap1; no upstream/downstream label |
| SYN_E | anchor at contig boundary with declared assembly break | unavailable context hatched, not filled with inferred sequence |
| SYN_F | missing MGE coordinates / unknown strand / unsupported circular context | labelled unresolved or excluded state, no invented feature placement |
| SYN_G | absent or duplicate anchor selection / mixed version or window | actionable failure or explicit incompatible stratum, no automatic choice |

Freeze these as source JSON/TSV plus an independently checked oracle in the first
implementation PR. Check input-order invariance, preservation of native intervals,
translation invariance, exact shared scale, boundary clipping and label collisions.
One small overview should remain readable at180mm width; paginate explicitly for
larger synthetic cohorts instead of shrinking unreadably or silently downsampling.
Empirical spatial evaluation remains a separate approval/execution increment.
