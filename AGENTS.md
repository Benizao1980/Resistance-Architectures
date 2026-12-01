# ResistArch engineering instructions

ResistArch is retrospective annotation evidence QC/reporting, initially scoped to
A. baumannii. Preserve frozen study scripts, data, results and scientific HOLDs.
Do not run historical archive code, inference, detection, AMR calling, ML or HPC
without a separately approved scientific execution plan. Use synthetic fixtures.

The archive is a study snapshot, not the production package or scientific ground
truth. New code goes in src/resistarch; keep production dependencies minimal.
Never infer expression, promoter function, MIC, resistance activation, transmission
or physical IS copy number from annotation presence, proximity or HSP counts.
Missing, not assessed, partial, ambiguous and observed evidence are distinct.

No private paths, sample metadata, reference sequences, manuscripts, logs or study
outputs belong in public commits/issues/PRs. Historical code/resource transfer
requires per-file provenance, rights and privacy review. Preserve existing GPL file.
Work on focused codex/* branches and draft PRs; do not merge or release without
owner approval. Test installed wheels outside the source checkout and add meaningful
synthetic regression tests. Report limitations and actual validation scope.
