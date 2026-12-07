# Normalized annotation evidence — schemas 1 and 2

Schema 1 remains unchanged. Opt-in **schema 2** adds a required boolean
`wraps_origin` to every observation. A located interval with `start > end` is
accepted only with `wraps_origin: true`; `start <= end` requires false. Unlocated
records require false. Standalone QC cannot establish assembly topology/closure
or endpoint bounds. Spatial/comparative workflows additionally require matching,
hash-verified assembly context, bounded endpoints and explicitly declared
`circular` / `known_closed` topology for wrapped records. Neither endpoint nor
strand is swapped. No adapter silently creates wraps from reversed endpoints.
The existing AMRFinderPlus importer continues to produce schema 1 only.

[Working circular example and coordinate conventions](CIRCULAR_COORDINATES.md).

## Schema 1 — backwards-compatible contract


`resistarch inspect` accepts one explicitly named local UTF-8 JSON file. This is a
normalized format, **not** direct ISMapper/ISEScan/ISseeker/MobileElementFinder/
BacAnt/AMRFinderPlus support. Native adapters are future, independently tested work.

Required root fields only:

- `schema_version`: integer 1, not a boolean.
- `scientific_hold`: `HOLD` or `NOT_ASSESSED`. This command cannot clear a HOLD.
- `provenance`: required nonblank string fields `source_tool`, `source_version`,
  `database_version`, `source_sha256` and `coordinate_system`. Extra fields fail.
  `source_sha256` is a 64-character hex declaration; no other files are read to
  verify it. `unknown` is accepted with a warning for tool/version/database values.
- `observations`: array of observation objects. An empty array produces a warning
  and is not interpreted as a negative screen or biological absence.

Every observation requires exactly these fields:

| Field | Contract |
|---|---|
| `evidence_id` | Unique nonblank string, not a deduplication key to merge overlaps |
| `sample_id` | Nonblank supplied ID; no alias guessing or study metadata lookup |
| `contig_id` | Nonblank string when located, otherwise null allowed |
| `start`, `end` | Both null for unlocated unresolved evidence, or integers 1 <= start <= end |
| `strand` | `+`, `-` or `unknown`; never inferred from proximity |
| `feature_kind` | Supplied annotation category `IS`, `AMR` or `other` |
| `label` | Nonblank supplied annotation label, not validated biological identity |
| `evidence_status` | `observed`, `partial`, `ambiguous`, `not_assessed` |

Coordinates are explicitly **1-based-inclusive**. Do not automatically swap minus-
strand endpoints or convert undocumented conventions. Observed located records
require coordinates. Unresolved records may lack them; assembly lengths, actual
sequence matches, junction support and functional state are not checked here.
Coordinates exceeding an unprovided contig length cannot be detected in schema 1.
No thresholds, allele/proximity interpretation or complete/functional-copy rule
is inferred. Duplicate evidence IDs fail without dropping records.

Reports record the hash of input bytes, declared source provenance, format errors,
software/schema versions, supplied status counts and unchanged HOLD. Reports always
state `biological_validation=NOT_ASSESSED` and `phenotype_prediction=NOT_PERFORMED`.
A format-valid document can still be scientifically wrong; labels/coordinates are
supplied observations, not independently verified biology. Unknown fields and JSON
duplicate keys/nonfinite constants fail instead of hiding conflicting declarations.

`--out` uses exclusive creation. Inputs and previous reports are never replaced;
missing or malformed inputs produce a failure report when the output is writable.
No parent directories, output locations, URLs or other paths in input are followed.
Real reports may contain identifiers/provenance; retain them in a private ignored
folder and do not upload them merely because the package is public.
