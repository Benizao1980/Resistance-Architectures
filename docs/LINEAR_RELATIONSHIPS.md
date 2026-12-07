# Linear annotation relationships

This linear contract is unchanged. [Declared circular coordinates](CIRCULAR_COORDINATES.md)
are an opt-in extension using the same CLI and assembly-context interface.

Implements a bounded subset of SPATIAL_RELATIONSHIPS_SPEC.md. One sample and one
explicit assembly FASTA per invocation; repeat independent invocations for a
cohort. No inference, caller execution, circular reconstruction or functional claim.

```sh
resistarch relationships --evidence examples/spatial/resistance.json \
  --evidence examples/spatial/mobile.json --roles examples/spatial/roles.json \
  --assembly-context examples/spatial/context.json \
  --assembly-fasta examples/spatial/assembly.fna \
  --config examples/spatial/config.json --output-dir synthetic-spatial --figure
```

## Explicit input schema v1

Evidence files reuse existing normalized schema 1 and its QC/parser. Each role
entry has `source_sha256` (hash of the normalized evidence file), `sample_id`,
`evidence_id`, `role`, `provenance`, `assembly_sha256`; root is
`{"schema_version":1,"roles":[...]}`. Roles: resistance_determinant,
mobile_element, other, unresolved. Missing/non-pair roles produce exclusions.
Duplicate/unmatched roles fail. Mobile roles on an AMRFinderPlus source are refused:
MGE evidence must be supplied separately; AMR labels alone are insufficient.

Context root: schema_version=1, exact sample_id, assembly_accession_version,
assembly_sha256, coordinate_system=1-based-inclusive and contigs array. Each contig
has exact contig_id, length, sequence_sha256, topology linear/circular/unknown,
boundary known_closed/assembly_break/unknown and nonblank topology_evidence.
Extra/missing keys fail. Exact FASTA/context IDs, assembly bytes/hash, sequence
hashes and lengths are verified. Sequence hash is SHA256 of concatenated uppercase
IUPAC nucleotides without whitespace. FASTA headers use their first token as ID;
those IDs must be unique and printable ASCII. The assembly version is a supplied
identifier, not an online accession lookup. Synthetic IDs are allowed for tests.

Role-to-assembly hash links, topology evidence and closure/completeness remain user
declarations: consistency is checked, not independently proven by hashing. An
annotation may still be biologically incorrect or linked to the wrong assembly
by a dishonest/incorrect declaration. No automatic remapping is performed.

Config has exactly `max_gap` (null for all candidate same-contig pairs, or integer
>=0) and `context_window` (integer >=0). No biologically meaningful distance
threshold is supplied by default. A gap equal to max_gap is retained. All ties and
candidate pairs retained; no nearest-only pruning or overlap deduplication.

## Outputs and interpretation

`relationships.tsv` uses stable source/evidence pair IDs and a fixed header,
including original intervals/strands/statuses, assembly/source digests, role
provenance, overlap/gap, genomic side, strand-relative position/orientation,
containment flags, boundary clearances and context-truncation flags.
`exclusions.tsv` explains unknown roles/locations/contigs, unknown topology, different-contig pairs (distance undefined), and window censoring.
Missing positions do not become zero-distance pairs. Unknown strand can retain a
valid distance while orientation/relative position remain unresolved.

Gap is number of intervening bases, overlap is inclusive shared bases. Adjacent
intervals have gap=0, overlap=0; overlapping intervals have gap=0, positive overlap.
Containment is geometric only. Partial/ambiguous/not-assessed statuses propagate;
fragment geometry never establishes whole-element boundaries. Boundary clearance
is s-1 and L-e. Requested context is flagged truncated when clearance < window
at an assembly-break/unknown boundary; known closed ends still limit coordinates.

`receipt.json` records input/output hashes, QC, configuration, HOLD and independent
verification limits. Failed validation produces a receipt without relationship
outputs. I/O failure may leave an incomplete directory; use a new output path.
Existing directories are refused. No inputs changed. Full-file reads are bounded
at 20 MB/file, 100 MB aggregate; max 10,000 candidate AMR/MGE pairs. Fixed limit
failures require explicit input restriction, never silent downsampling.

Optional `context.svg` is editable vector output at 180 mm width, with exact
inclusive coordinate bars on the full contig axis, separate tracks, explicit
strand/status text and boundary/context warnings. Scale varies between panels;
no independent feature repositioning. No cross-contig panels or connectors.
Limit 50 pair panels per figure; tables can contain more. Very short intervals
may be hard to see at full-contig scale; no minimum-width distortion is applied.
PDF/PNG export and broad-cohort pagination are not implemented/validated here.

## Validation and scope

Synthetic examples retain HOLD and invent no biological truth. Tests include
frozen worked intervals, an independently expressed brute-force set oracle,
strand reversal, translation invariance, both genomic orders, adjacency, overlap,
containment, unknown strand/location/role, circular exclusions, assembly/hash/bound
failures, explicit MGE source refusal, different-contig exclusion and deterministic
installed CLI/SVG. The synthetic SVG was locally rasterized and visually inspected.
No empirical relationship accuracy, insertion event, promoter activity, resistance
mechanism, physical copy number or phenotype is established by this increment.
