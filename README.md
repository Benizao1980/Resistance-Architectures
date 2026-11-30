# Resistance Architectures

## ResistArch — Resistance Architecture Characterisation

*Beyond resistance genes: understanding resistance architectures.*

Evidence-aware genomic annotation for insertion sequences and antimicrobial resistance in *Acinetobacter*, initially focused on *A. baumannii*. Intended for retrospective genomic epidemiology, surveillance and reproducible research.

**Status: development foundation, not a validated software release.** There is no installable application or general-purpose detector yet.

### Why?

Existing IS and AMR annotation tools already cover much of the detection problem. This project investigates whether species-specific reporting, careful provenance and explicit handling of ambiguous assembly evidence can make retrospective annotation more reproducible. It is not a replacement for experimental susceptibility testing or a predictor of promoter function.

### Repository

- `archive/study/`: preserved study-specific code; not a supported CLI.
- `docs/ROADMAP.md`: release scope, validation and development gates.
- Existing repository license is unchanged.

The original study's frozen analyses, data, unpublished results and reference files remain separate. A read-only aggregation script has been imported as a starting point; other historical components require provenance and release review.

### Related tools and research

- ISfinder: https://isfinder.biotoul.fr/
- ISMapper: https://doi.org/10.1186/s12864-015-1860-2
- ISEScan: https://github.com/xiezhq/ISEScan
- ISseeker: https://github.com/JCVI-VIRIFX/ISseeker
- MobileElementFinder: https://pypi.org/project/MobileElementFinder/
- BacAnt: https://pmc.ncbi.nlm.nih.gov/articles/PMC8343408/
- AMRFinderPlus: https://github.com/ncbi/amr
- Recent related study: https://doi.org/10.1128/mbio.02852-24

No claim of novelty or comparative performance has been established.
