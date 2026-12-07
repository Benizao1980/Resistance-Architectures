# Independent empirical spatial evaluation — execution-gated protocol

**No empirical case is approved or executed.** Circular support in PR22 removes a
software restriction; it does not extend prior dataset approval. The accepted
two-reference import/reporting assessment remains frozen and is not repeated.
Release/Zenodo/DOI work remains suspended. This protocol authorises no acquisition,
screening, annotation calling or use of historical manuscript inputs.

## First practical milestone

Start with **one explicitly approved existing replicon, one resistance anchor and
2–4 preselected resistance/MGE pairs**. Use already saved resistance annotations
and independently sourced native MGE intervals; do not run a caller to fill gaps.
A short, documented circular replicon may make a more readable first native-axis
figure than a whole chromosome, but no case is selected or assumed available.
Preselect records and exclusions from original evidence before inspecting
ResistArch results. Do not search a cohort to force an origin-spanning example.
If no natural origin-spanning interval is supplied, report that coverage missing
and keep the synthetic origin tests separate.

Record the assembly, source records, selection rule, expected intervals, topology,
permissions and review decisions in a frozen case manifest. Preserve the original
FASTA and annotation artifacts byte-for-byte. Any derived normalized subset is a
new file with an exact original-record map/hash; it never replaces the originals
or reruns the accepted import/reporting evaluation. Use the existing normalized
resistance output read-only only if its new spatial use is explicitly approved.
Retain the exact assembly coordinate frame; no pruning under an original hash.

Initial execution cap: one case, at most4intended pairs, <=10minutes and <=1GB RAM,
local software only. The wider protocol ceiling remains <=3assemblies/12pairs,
but any expansion needs separate approval. Existing file/pair/figure limits stay.

## Assembly, topology and source evidence

Per file: exact accession/version, source/release or retrieval record, SHA256 and
permission evidence. Per replicon: native contig accession/version, sequence hash,
length and saved source evidence for topology. Circular evaluation requires a
versioned replicon-level circular declaration plus matching original sequence
identity, represented as circular/known_closed with topology_evidence. An assembly
label such as complete genome, filename, taxonomy or an inferred repeat is not
sufficient. Linear controls retain their documented assembly-break/unknown ends.
Contradictory topology fails; missing topology is excluded, never guessed.

Verify original annotation source-to-assembly linkage, coordinate convention and
origin for both roles. Same sample name does not establish identity. Do not treat
GenBank/RefSeq aliases, older accession versions, rotated/reverse-complemented
records or a study's reference-coordinate calls as automatically interchangeable.
Exclude incompatible frames rather than realign, rotate or remap them silently.
The earlier AYE/HS11286 inputs are not newly approved by this protocol.

Separate MGE evidence must identify its native interval and annotation type/method.
AMRFinderPlus AMR calls, transposase product names, element-family references and
published counts alone cannot establish whole-element boundaries. Keep CDS,
partial hits, full-element annotations and unresolved assignments distinct. A
curated ICE interval may be evidence for that ICE, not an IS annotation or a new
functional claim. Two file exports copied from one ResistArch result are not
independent evidence. Independence concerns evidence origin and expected-coordinate
review; it does not establish biological detection accuracy.

The INSDC format can represent mobile_element features and joined/complemented
locations, but availability of a format does not prove a usable feature exists
in a particular record. Admit an origin join only when its original parts form
one continuous circular arc; retain the raw location string and explicit wrap
flag in schema2. Do not flatten other compound/discontinuous locations or turn
fuzzy endpoints into exact boundaries. See [resource gaps](../evaluation/SPATIAL_REFERENCE_EVIDENCE.md).

## Rights and independent oracle — unchanged gates

Public access is not project approval or blanket redistribution permission.
Review exact annotation/database/assembly terms and submitter rights; retain raw
material privately unless separately cleared for redistribution. No private study
file, confidential metadata or frozen manuscript result is eligible by default.

The primary reviewer and an independent second reviewer must approve the **same
hash-bound package before execution**: originals, selected/normalized records,
roles, assembly context, configuration/anchor selection and expected-coordinate
oracle. Record actual names, dates, scope, permission references, disagreements
and resolution; do not invent approval IDs. Previous import/count approvals do
not cover spatial intervals, MGE roles, topology or figure acceptance. A separately
labelled computational check may assist but cannot replace required human sign-off.

Use evaluation/spatial_pair_oracle_template.tsv. Its normalized-source hash fields
match the file digests used by ResistArch role/pair tables; added original-artifact
hash fields bind the underlying annotations. Independently record raw locations,
wrap flags, endpoints/strands, overlap/containment, both directional circular gaps,
the minimum, tie direction, orientation/position, boundary clearances/truncation,
and every expected exclusion. Expectations must not come from ResistArch outputs.

For circular disjoint arcs, count intervening bases in both directions; equal
minimum arcs leave direction ambiguous, not the numerical gap. Overlap counts
shared bases once, even in two pieces. Closed-circle end clearances are null and
truncation flags false; the reference origin is not a break. An unknown strand
may retain distance with unresolved orientation. Different contigs have undefined
distance, never zero. Native endpoints/strand stay unchanged for wrapped features.

## Software comparison and figure acceptance

After approvals and immediate hash verification, run only the existing
relationships command on the approved bundle into a new directory, with --figure.
Pin exact software commit/configuration. Compare **all** intended pairs and
exclusions to the frozen oracle; report numerator/denominator separately for
membership, native coordinates/roles, wrap flags, gap/overlap/containment, both
arcs/tie, position/orientation and boundary handling. Record missing/unexpected or
duplicate pairs and every discrepant field. Never revise an oracle to fit output.

The primary display is the actual native-coordinate SVG plus its TSV. Inspect at
180mm and the intended journal size: feature visibility, editable labels/strands,
scale, clipping, origin-vs-boundary distinction and whether split glyphs are clearly
one annotation. An attractive schematic is not an empirical result. Verify SVG
intervals against the original records and its coordinate transform independently
of appearance. Record readable/unreadable findings and reviewer acceptance. If a
full-replicon axis makes features invisible, report that failure; do not declare
a useful figure or invent a local comparison. The current compare CLI requires
two distinct approved sample panels; never duplicate/rename one isolate to evade
that constraint. Use it only if a second existing bundle is separately approved,
with the same bp scale, explicit anchors and at most one circular revolution.
Let observed real-data friction motivate any later small software fix.

Repeat only this new spatial run into a second new directory and compare its
TSV/JSON/SVG hashes. Record runtime/peak memory and input preservation. No caller,
import/reporting reevaluation, HPC work or new genomic screening is needed.

## Current disposition

Cases admitted: **0**. No full bundle, native MGE source and two-reviewer-approved
oracle is currently available. Coordinates/figure usability on real evidence:
**not assessed**, not zero accuracy and not a successful empirical milestone.
The bounded [resource assessment](../evaluation/SPATIAL_REFERENCE_EVIDENCE.md)
records capabilities, access failures and missing artifacts. Keep issue18 OPEN.
Once one case passes the gates, the deliverable is a concise discrepancy report
with exact denominators and a useful, independently reviewed software-generated
figure. No biological detection, function, phenotype or prevalence claim follows.
