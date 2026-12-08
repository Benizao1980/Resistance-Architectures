# Manuscript applicability and annotation compatibility

This assessment starts from main `0236715`. It uses the existing inventory and
accepted software receipts, not a repeat audit or manuscript reanalysis. Frozen
results and scientific HOLDs remain unchanged.

## Supported schemas and current compatibility

| Saved input | Implemented interface and tested schema | Remaining requirements/limits |
| --- | --- | --- |
| GenBank | Biopython-backed offline import; embedded nucleotide sequence, original qualifiers and typed locations retained; exact linear/supported origin joins normalized | Exact sequence IDs and provenance; fuzzy/remote/unsupported compounds stay unresolved. Synthetic tested; no newly approved empirical file supplied |
| GFF3 + FASTA | gffutils-backed version-3 import, exact seqid/FASTA matching, attributes/raw rows, declared circular topology | Unique supported IDs; repeated/multipart IDs rejected. No general certification for every producer's export |
| AMRFinderPlus 4.2.7 | Pinned coordinate-bearing 22-column profile, optional Hierarchy node; raw rows and links retained | Exact version/database/hash metadata and contig-length table still required. Existing two-reference import/report evaluation is frozen; no rerun |
| Historical marker/HSP/parser tables | No direct importer implemented | Need the actual approved schema, original categories, uncertainty and source-to-output hash linkage. Alignment intervals must not become complete element boundaries |

The new optional `import-annotations --report` combines existing import/QC and
reporting into a single command. `compare --bundle ... --anchor SAMPLE ID` prepares
the technical manifest automatically but retains scientific role/anchor review.
[Worked synthetic workflow](../examples/workflow/README.md).

## Reviewer-comment applicability table — exact mapping pending

**Approved outstanding comment text/IDs have not been supplied.** The two indexed temporary
tracker paths checked were unavailable. The rows below are the
project's recorded genomic-context questions, **not invented reviewer comments**
or assertions that a particular reviewer raised or resolved them. Exact comment
IDs, wording and current HOLD/status must be attached from the approved tracker
before this can serve as a completed reviewer-response mapping.

| Genomic-context question (comment ID pending) | Implemented capability | Additional saved evidence required | Unsupported conclusion |
| --- | --- | --- | --- |
| Where are supplied resistance and IS/MGE annotations? | Coordinate/provenance QC, native feature catalogue and descriptive inventories | Exact versioned assembly/contig identifiers, coordinates/strand, caller/database versions and source hashes | Detection accuracy or complete/functional IS identity from an annotation label |
| Is an IS/MGE near or upstream of a resistance determinant? | Same-contig distance, overlap/adjacency and strand-relative position | Separate justified resistance/MGE roles and native intervals on the same assembly; reviewed spatial oracle for empirical evaluation | Promoter activation, altered expression or causal resistance from proximity |
| Are matched records fragments, partial or unresolved? | Original source categories/parts retained; explicit partial/ambiguous/not-assessed and unresolved-location/role summaries | Saved marker/HSP/parser categories, row links and reviewed meaning of boundaries | Completing element termini from partial matches, or counting HSPs as physical copies |
| How do annotated neighbourhoods compare across isolates? | Explicit-anchor shared-scale tables and existing SVG/PDF/PNG figures, linear/circular context and boundary uncertainty | Reviewed per-isolate assembly/topology, roles, selected anchors and compatible versions | Orthology, transmission, evolutionary events or prevalence from aligned drawings |
| Are cohort inventories comparable and reproducible? | Deterministic descriptive tables and artifact/config hashes | Exact included-isolate roster and saved evidence coverage/missingness; preserved denominators | Biological absence from missing annotations or population prevalence from convenience sampling |

## Exact outstanding artifacts/schema requirements

1. Approved current reviewer tracker/response extract: comment ID, exact relevant
   wording, outstanding/resolved status, original evidence links and HOLD decisions.
   Keep unpublished text and metadata out of public commits; a redacted approved
   schema/text is sufficient for the software mapping.
2. For each proposed saved annotation input: exact approved location/version,
   SHA-256, format/header and coordinate convention, caller/parser/database/reference
   declarations, rights and sample/assembly identifier mapping. No new data search.
3. For historical records specifically: the archive overview identifies
   `run_receipt.json`, per-assembly `raw_BLAST_HSPs.tsv` and `parser.stdout.txt`.
   Supply only approved copies or redacted schemas, preserving original HSP IDs,
   retained/excluded states, parser-call categories and terminal-evidence fields.
   These names are recorded expectations, not confirmation of available/cleared
   artifacts. Do not execute the historical scripts or transfer their code/resources.
4. For spatial manuscript use: exact assembly FASTA/origin/topology evidence,
   separate resistance and MGE annotations, source-bound role decisions and an
   independently reviewed interval/relationship oracle. Issue #18 retains its
   permission and two-reviewer gates; annotation-evaluation approval is not extended.

No generic historical table parser is justified until its actual schema is supplied.
The minimum field/uncertainty contract is recorded in
[SCIENTIFIC_SCOPE.md](SCIENTIFIC_SCOPE.md). New mappings must be tested with invented
fixtures first. Annotation preservation, synthetic geometry, independent empirical
spatial correctness and biological interpretation remain distinct evidence levels.
