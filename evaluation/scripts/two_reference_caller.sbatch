#!/bin/bash
#SBATCH --job-name=ResistArch_two_refs
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=2
#SBATCH --mem=4G
#SBATCH --time=00:30:00
# Not submitted by the agent. Supply reviewed --account/--partition at submission.
set -euo pipefail
: "${SLURM_JOB_ID:?Run only in an approved compute allocation}"
: "${AMRFINDER_BIN:?Explicit isolated 4.2.7 binary required}"
: "${AMRFINDER_DB:?Explicit verified versioned database directory required}"
: "${REFERENCE_INPUT_DIR:?Explicit staged public input directory required}"
: "${RESISTARCH_RUN_DIR:?Explicit NEW output directory required}"
[[ $(hostname) != junonia* && $(hostname) != wentletrap* ]]
[[ $("$AMRFINDER_BIN" --version) == 4.2.7 ]]
# These are provenance gates, not automatic approval/verification substitutes.
[[ $(cat "$AMRFINDER_DB/version.txt") == 2026-03-24.1 ]]
mkdir "$RESISTARCH_RUN_DIR"
sha256sum "$AMRFINDER_BIN" > "$RESISTARCH_RUN_DIR/caller.sha256"
"$AMRFINDER_BIN" --version > "$RESISTARCH_RUN_DIR/caller.version"
"$AMRFINDER_BIN" --database "$AMRFINDER_DB" --database_version > "$RESISTARCH_RUN_DIR/database.version" 2>&1
sha256sum "$REFERENCE_INPUT_DIR/GCF_000069245.1.fna" "$REFERENCE_INPUT_DIR/GCF_000240185.1.fna" > "$RESISTARCH_RUN_DIR/inputs.sha256"
# Hard pins for exact acquired reference FASTA bytes; fail before any caller run.
[[ $(sha256sum "$REFERENCE_INPUT_DIR/GCF_000069245.1.fna" | cut -d ' ' -f1) == d01249bf63118e582c145265190987150eace07579712fa5231fe8e706d84acd ]]
[[ $(sha256sum "$REFERENCE_INPUT_DIR/GCF_000240185.1.fna" | cut -d ' ' -f1) == 9528cd6940c58fae4b812a4af1a4c57f0db66f00b5ba3d60e0bb14609f423b8f ]]
for item in GCF_000069245.1:Acinetobacter_baumannii GCF_000240185.1:Klebsiella_pneumoniae; do
  accession=${item%%:*}
  organism=${item#*:}
  /usr/bin/time -v -o "$RESISTARCH_RUN_DIR/$accession.resources.txt" \
    "$AMRFINDER_BIN" --nucleotide "$REFERENCE_INPUT_DIR/$accession.fna" \
    --organism "$organism" --database "$AMRFINDER_DB" --threads 2 --plus --print_node \
    --output "$RESISTARCH_RUN_DIR/$accession.amrfinder.tsv" \
    2> "$RESISTARCH_RUN_DIR/$accession.stderr.txt"
done
sha256sum "$RESISTARCH_RUN_DIR/"*.amrfinder.tsv > "$RESISTARCH_RUN_DIR/outputs.sha256"
# Stop here. Independent expected-result review must precede ResistArch import.
