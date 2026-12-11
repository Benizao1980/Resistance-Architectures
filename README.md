# ResistArch

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25016210.svg)](https://doi.org/10.5281/zenodo.25016210)

**Resistance Architecture Characterisation**

Finding a resistance gene is often only part of the story. Where is it in the genome? Which mobile genetic elements are nearby? How much of that neighbourhood can we actually resolve from a draft assembly?

ResistArch is an open-source Python project for exploring these questions. It grew out of our work on carbapenem resistance in *Acinetobacter baumannii*, but is designed for bacterial genomes more generally.

![Conceptual diagrams of resistance genes and insertion sequences on the same contig, including a partially resolved contig boundary](docs/images/genomic-context.svg)

*Illustrative genomic configurations. Concept illustration only; these are not observed biological results.*

## What does it do?

- Imports existing AMRFinderPlus tables, GenBank and GFF3 annotations.
- Checks input hashes, contig identifiers and coordinate bounds.
- Aligns neighbourhoods across isolates at explicitly selected anchors, with one genomic scale.
- Keeps partial, ambiguous and unresolved evidence visible rather than treating it as absence.
- Produces reproducible QC reports and record-, isolate- and cohort-level inventories (TSV and editable SVG).

The implemented linear/declared-circular workflow describes distance, orientation, adjacency and overlap between supplied resistance and mobile-element annotations, while retaining boundary uncertainty. It requires separate mobile-element evidence; AMRFinderPlus annotations alone are not mobile-element calls.

![Conceptual diagram showing an origin-spanning annotation on a closed circular replicon and two fragments on its native coordinate axis](docs/images/circular-coordinate-concept.svg)

*Circular coordinate representation. The reference origin is not an assembly break; two display fragments represent one annotation. Conceptual illustration, not empirical data or software output.*

![Synthetic reporting example showing observed, partial, ambiguous and not-assessed annotation records](docs/images/synthetic-inventory.svg)

*Synthetic reporting example, not real isolate data.*

![Actual synthetic spatial output with exact annotation coordinates and boundary uncertainty](examples/spatial/output/context.svg)

*Actual software output from invented annotations: a 10 bp separation, opposite strands and truncated requested context. This demonstrates geometry, not a resistance mechanism or a biological insertion event.*

![Software-generated comparative neighbourhoods for five synthetic isolates](examples/comparative/output/neighbourhoods.svg)

*Five invented isolates aligned at selected anchor starts. Native strands are retained;
hatching marks unavailable assembly context, dashed features uncertain evidence and
slashes display clipping. These are annotation comparisons, not inferred homology or mechanisms.*

Standard annotation files can be imported offline with the optional
`annotations` dependencies. Native coordinates, strands and source qualifiers
are retained; biological roles require explicit evidence.
[Import guide and working synthetic viewer comparison](docs/ANNOTATION_INTEROPERABILITY.md).

![Four synthetic annotation views compared side by side](examples/annotations/figures/side-by-side.svg)

*Invented annotations shown in ResistArch, GenomeDiagram and pyGenomeViz.
[Full-size figures and interpretation](examples/annotations/README.md).*

Comparative figures support muted palettes, label density and optional PDF/PNG
exports. [Working examples and simple commands](examples/figures/README.md).

## What has been checked?

A controlled evaluation used existing AMRFinderPlus 4.2.7 annotations from two
public reference assemblies: *A. baumannii* AYE and *K. pneumoniae* HS11286.
Both runs agreed on **73/73 mapped rows**, **73/73 coordinate/identifier checks**,
**56/56 cohort count entries** and **2/2 isolate inventories**, with no discrepancies.
All **9/9 output files** were byte-identical between runs.

These checks test import and reporting preservation, not spatial accuracy or
biological detection. Two examples do not establish general performance.
[Exact scope, denominators and limitations](docs/evaluation/TWO_REFERENCE_MILESTONE.md).

[Scientific applicability and limits](docs/SCIENTIFIC_SCOPE.md) explain how these
capabilities relate to saved manuscript evidence. Independent empirical spatial
validation remains outstanding.

[Single-command annotation inventories and bundle comparisons](examples/workflow/README.md)
reduce manual JSON preparation. [Manuscript applicability and evidence requirements](docs/MANUSCRIPT_APPLICABILITY.md)
separate supported reporting from missing inputs and biological interpretation.

## Getting started

Requires Python 3.10 or later.

```bash
git clone https://github.com/Benizao1980/Resistance-Architectures.git
cd Resistance-Architectures
python -m venv .venv
source .venv/bin/activate
python -m pip install -e .
resistarch --help
```

Try importing the included synthetic AMRFinderPlus example:

```bash
resistarch import-amrfinder \
  --input examples/amrfinder/annotations.tsv \
  --metadata examples/amrfinder/metadata.json \
  --contigs examples/amrfinder/contigs.tsv \
  --output-dir example-import
```

Use a new output path for each run. No external caller or reference database is needed for this offline example.

To try the reporting example:

```bash
resistarch report \
  --input examples/reporting/evidence.json \
  --samples examples/reporting/samples.tsv \
  --output-dir example-report --figure
```

Try the spatial example (no external database needed):

```bash
resistarch relationships \
  --evidence examples/spatial/resistance.json \
  --evidence examples/spatial/mobile.json \
  --roles examples/spatial/roles.json \
  --assembly-context examples/spatial/context.json \
  --assembly-fasta examples/spatial/assembly.fna \
  --config examples/spatial/config.json \
  --output-dir example-spatial --figure
```

Outputs include relationship/exclusion TSV, a hashed receipt and editable SVG.
Each relationships invocation handles one sample/assembly. Declared closed
circular contigs and explicit origin-spanning annotations are supported on this
development branch; cross-contig distances remain undefined.
[Working circular examples and coordinate conventions](docs/CIRCULAR_COORDINATES.md).

Try comparing five synthetic neighbourhoods:

```bash
resistarch compare --manifest examples/comparative/cohort.json --output-dir example-comparison
```

This produces comparative and panel tables, explicit exclusions, a hashed receipt
and an editable SVG. Each isolate has an explicit anchor; the default view is
750 bp either side of its native start. [Input format and output interpretation](docs/COMPARATIVE.md).

## Documentation

- [AMRFinderPlus import and example](docs/AMRFINDER_IMPORT.md)
- [Evidence format](docs/EVIDENCE_SCHEMA.md)
- [Annotation reports](docs/REPORTING.md)
- [Spatial workflow and limitations](docs/LINEAR_RELATIONSHIPS.md)
- [Circular coordinates and illustrated synthetic examples](docs/CIRCULAR_COORDINATES.md)
- [Comparative neighbourhoods and working example](docs/COMPARATIVE.md)
- [Independent spatial evaluation plan](docs/SPATIAL_EMPIRICAL_EVALUATION_PLAN.md)
- [Research-preview requirements](docs/V010_RESEARCH_PREVIEW.md)
- [Development roadmap](docs/ROADMAP.md)
- [Tests and contributing](CONTRIBUTING.md)
- [Licensing and provenance](docs/PROVENANCE_AND_LICENSING.md)

## Development status

ResistArch is in early development. Automated synthetic tests run through [GitHub Actions](https://github.com/Benizao1980/Resistance-Architectures/actions). Import/reporting checks on two real reference annotation tables are complete; independent spatial evaluation remains pending.

ResistArch does not yet detect insertion sequences, infer functional resistance mechanisms or predict antimicrobial susceptibility. A reported annotation or nearby feature is not proof of biological activity, and missing records do not establish absence.

Contributions and suggestions are welcome via [GitHub issues](https://github.com/Benizao1980/Resistance-Architectures/issues). See the [licence](LICENSE) for reuse terms.

### Worked public annotation example

[Two saved public Bakta annotation files](examples/public_workflow/README.md)
illustrate complete inventories, explicit CDS selection, native-coordinate checks
and neighbourhood figures without running a caller. Paired-format computational
agreement is documented; independent human coordinate review is pending.

![Real saved public Bakta annotations compared at explicitly selected anchors](examples/public_workflow/neighbourhoods.svg)

Two public *Ruminococcus gnavus* assembly annotations, aligned at explicitly
selected source-labelled `rpoB` CDS starts; native strands and a shared bp scale
are retained. Display lanes are not separate contigs. Grey/dashed features retain
unresolved biological roles; no resistance or homology is inferred.
Data: [Nooij and Ducarmon, CC BY 4.0](https://doi.org/10.5281/zenodo.17920699).
Ben has approved the general figure readability; independent human coordinate review is **pending**;
this illustration does not establish AMR/MGE spatial or biological detection accuracy.

**Figure key:** grey dashed glyphs indicate an unresolved biological role (or,
where recorded, uncertain evidence/unknown strand); they do not by themselves
indicate imprecise coordinates. A heavier dark outline identifies the explicitly
selected visual anchor without changing its biological role or evidence status.
Ben has approved the general figure appearance/readability. This approval is
separate from coordinate verification; independent human coordinate review remains
pending. The focused presentation refinements retain the same scientific tables.

[Researcher guide: approved saved annotations to tables and figures](docs/RESEARCHER_HANDOVER.md).


## Research-preview citation

Version **0.1.0a1** (`v0.1.0-alpha.1`) was published on 9 December 2026.
[Download the release](https://github.com/Benizao1980/Resistance-Architectures/releases/tag/v0.1.0-alpha.1)
(source distribution, wheel and checksums) ·
[Archived software](https://doi.org/10.5281/zenodo.25016211) ·
[Machine-readable citation](CITATION.cff).

**Software citation:** Pascoe, B. (2026). *ResistArch — Resistance Architecture
Characterisation* (0.1.0a1) [Software]. Zenodo.
[https://doi.org/10.5281/zenodo.25016211](https://doi.org/10.5281/zenodo.25016211).
Cite this version DOI and record the exact software version/commit used.

Creator: **Dr Ben Pascoe**, Ineos Oxford Institute for Antimicrobial Research,
University of Oxford, UK; [ORCID](https://orcid.org/0000-0001-6376-5121).
Code licence: **GPL-3.0-or-later**. 
Public-example
illustrations retain their CC-BY-4.0 attribution. 
