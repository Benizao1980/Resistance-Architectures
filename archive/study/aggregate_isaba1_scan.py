#!/usr/bin/env python3
"""Read-only consolidation of completed ISAba1 exploratory 280-genome BLAST run.
Does not call BLAST, edit source files, count biological IS copies, or infer AMR linkage.
Requires original run_receipt.json and all individual BLAST/parsed output files.
"""
import argparse
import collections
import csv
import datetime
import hashlib
import json
from pathlib import Path
import sys


def sha256(path):
    digest = hashlib.sha256()
    with open(path, 'rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            digest.update(block)
    return digest.hexdigest()


def write_tsv(path, rows, columns):
    with path.open('w', newline='') as handle:
        writer = csv.DictWriter(handle, fieldnames=columns, delimiter='\t', extrasaction='ignore')
        writer.writeheader()
        writer.writerows(rows)


def check(condition, message):
    if not condition:
        raise ValueError(message)


def summarize(run, out):
    receipt_path = run / 'run_receipt.json'
    check(receipt_path.is_file(), f'No run_receipt.json: {receipt_path}')
    r = json.loads(receipt_path.read_text())
    checks, statuses, commands = r['input_checks'], r['statuses'], r['commands']
    check(r.get('label') == 'NEW_EXPLORATORY_ISABA1_ONLY', 'Wrong analysis label')
    check(r.get('execution_status') == 'COMPLETED_PENDING_SCIENTIFIC_ADJUDICATION', 'Scan did not complete')
    check(r.get('ISAba4_search') is False, 'ISAba4 was not excluded')
    check(len(checks) == len(statuses) == 280, 'Expected exactly 280 input checks and statuses')
    check(len(commands) == 560, 'Expected 280 BLAST and 280 parser commands')
    check(all(c.get('exit') == 0 for c in commands), 'One or more subprocesses failed')
    check(all(c.get('status') == 'PASS' for c in checks), 'One or more input integrity checks failed')
    check(all(s.get('status') == 'PARSED_PENDING_ADJUDICATION' for s in statuses), 'Incomplete genome result')
    check(len({s['study_isolate_id'] for s in statuses}) == 280, 'Duplicate study identifiers')
    check(len({s['assembly'] for s in statuses}) == 280, 'Duplicate assembly names')
    check(len({c['study_isolate_id'] for c in checks}) == 280, 'Duplicate input check identifiers')
    expected = {s['study_isolate_id'] for s in statuses}
    check(expected == {c['study_isolate_id'] for c in checks}, 'Input and output isolate IDs differ')
    check(len({(s['assembly'], s['study_isolate_id']) for s in statuses}) == 280, 'Nonunique isolate/assembly pair')
    check(not out.exists(), f'Refusing to overwrite output directory: {out}')
    check(out != run and run not in out.parents, 'New output must be outside original run')

    isolate_rows, locus_rows, raw_rows = [], [], []
    states = collections.Counter()
    number_raw = number_retained = number_below = number_duplicate_merged = 0
    overlap_contigs = set()
    for s in statuses:
        isolate_id = s['study_isolate_id']
        assembly = s['assembly']
        folder = run / Path(assembly).stem
        raw_path = folder / 'raw_BLAST_HSPs.tsv'
        parsed_path = folder / 'parser.stdout.txt'
        check(raw_path.is_file() and parsed_path.is_file(), f'Output missing for {assembly}')
        raw_hash, parsed_hash = sha256(raw_path), sha256(parsed_path)
        check(raw_hash == s.get('raw_HSP_SHA256'), f'Raw HSP checksum mismatch for {assembly}')
        check(parsed_hash == s.get('parser_output_SHA256'), f'Parsed JSON checksum mismatch for {assembly}')
        obj = json.loads(parsed_path.read_text())
        raw_records = obj['raw_HSP_records']
        calls = obj['calls']
        check(obj.get('raw_HSP_SHA256') == raw_hash, f'Parser source checksum mismatch for {assembly}')
        check(obj.get('raw_HSP_count') == s.get('raw_HSPs') == len(raw_records), f'HSP count mismatch for {assembly}')
        check(len(calls) == s.get('retained_HSP_calls'), f'Call count mismatch for {assembly}')
        check(all(x['raw_fields'].get('qseqid') == 'ISAba1' for x in raw_records), f'Non-ISAba1 raw record for {assembly}')
        check(all(x.get('reference') == 'ISAba1' for x in calls), f'Non-ISAba1 call for {assembly}')
        by_hsp = {x['HSP_id']: x for x in raw_records}
        check(len(by_hsp) == len(raw_records), f'Duplicate HSP IDs in {assembly}')
        counts = collections.Counter(c['state'] for c in calls)
        states.update(counts)
        below = 0
        for x in raw_records:
            if x['retention'] != 'RETAINED':
                below += 1
            f = x['raw_fields']
            raw_rows.append({
                'study_isolate_id': isolate_id, 'assembly': assembly,
                'HSP_id': x['HSP_id'], 'retention': x['retention'],
                'reference': f['qseqid'], 'contig': f['sseqid'],
                'qstart': f['qstart'], 'qend': f['qend'],
                'sstart': f['sstart'], 'send': f['send'],
                'length': f['length'], 'identity_pct': f['pident'],
                'evalue': f['evalue'], 'bitscore': f['bitscore']
            })
        intervals_by_contig = collections.defaultdict(list)
        for c in calls:
            check(c.get('supporting_HSP_ids'), f'Call without supporting HSP: {assembly}')
            check(all(i in by_hsp for i in c['supporting_HSP_ids']), f'Missing supporting HSP for {assembly}')
            source = by_hsp[c['supporting_HSP_ids'][0]]['raw_fields']
            check(source['sseqid'] == c['contig'], f'Contig/HSP identity mismatch: {assembly}')
            interval = c.get('inferred_IS_interval')
            bounds = c.get('terminal_evidence', {})
            left, right = bounds.get('reference_left', {}), bounds.get('reference_right', {})
            intervals_by_contig[c['contig']].append((int(c['start']), int(c['end'])))
            locus_rows.append({
                'study_isolate_id': isolate_id, 'assembly': assembly,
                'reference': c['reference'], 'contig': c['contig'], 'contig_length': source['slen'],
                'alignment_start': c['start'], 'alignment_end': c['end'],
                'strand': c['relative_strand'], 'identity_pct': c['identity_pct'],
                'reference_covered_bp': c['reference_covered_bp'],
                'reference_length': c['reference_length'],
                'reference_coverage_pct': c['reference_coverage_pct'],
                'state': c['state'], 'contig_edge': c['contig_edge'], 'N_count': c['N_count'],
                'left_terminal_exact': left.get('exact_reference_terminal_supported'),
                'right_terminal_exact': right.get('exact_reference_terminal_supported'),
                'boundary_status': c['boundary_status'],
                'inferred_candidate_start': interval['start'] if interval else '',
                'inferred_candidate_end': interval['end'] if interval else '',
                'supporting_HSP_ids': ','.join(map(str, c['supporting_HSP_ids'])),
                'biological_copy_number': 'UNKNOWN',
                'AMR_linkage': 'NOT_TESTED',
            })
        for contig, interval_list in intervals_by_contig.items():
            sorted_list = sorted(interval_list)
            for before, after in zip(sorted_list, sorted_list[1:]):
                if after[0] <= before[1]:
                    overlap_contigs.add((isolate_id, contig))
        retained_hsps = sum(x['retention'] == 'RETAINED' for x in raw_records)
        merged = retained_hsps - len(calls)
        check(merged >= 0, f'More parser calls than retained raw HSPs for {assembly}')
        number_raw += len(raw_records)
        number_retained += len(calls)
        number_below += below
        number_duplicate_merged += merged
        isolate_rows.append({
            'study_isolate_id': isolate_id, 'assembly': assembly,
            'reported_raw_HSPs': len(raw_records), 'retained_calls': len(calls),
            'below_retention_HSPs': below,
            'merged_duplicate_retained_HSPs': merged,
            'full_span_candidates': counts['FULL_SPAN'],
            'fragmented_boundary_calls': counts['FRAGMENTED_BOUNDARY'],
            'partial_internal_calls': counts['PARTIAL_INTERNAL'],
            'unresolved_state_calls': sum(v for k, v in counts.items() if k.startswith('UNRESOLVED')),
            'reported_homology': 'YES' if raw_records else 'NO_HITS_UNDER_THRESHOLDS',
            'biological_copy_number': 'UNKNOWN',
            'AMR_linkage': 'NOT_TESTED',
        })

    summary = {
        'analysis': 'NEW_EXPLORATORY_ISABA1_ONLY',
        'status': 'AGGREGATED_PENDING_INDEPENDENT_SCIENTIFIC_ADJUDICATION',
        'run_receipt_SHA256': sha256(receipt_path),
        'genomes_in_frozen_set': 280,
        'verified_genome_inputs': len(checks),
        'all_subprocesses_exit_zero': True,
        'raw_HSPs': number_raw,
        'retained_parser_calls': number_retained,
        'below_retention_HSPs': number_below,
        'merged_duplicate_retained_HSPs': number_duplicate_merged,
        'genomes_with_reported_homology': sum(bool(x['reported_raw_HSPs']) for x in isolate_rows),
        'genomes_without_reported_homology': sum(not x['reported_raw_HSPs'] for x in isolate_rows),
        'genomes_with_full_span_candidates': sum(x['full_span_candidates'] > 0 for x in isolate_rows),
        'full_span_candidate_calls': states['FULL_SPAN'],
        'calls_by_state': dict(sorted(states.items())),
        'overlapping_retained_call_contigs_for_review': [{'study_isolate_id': k[0], 'contig': k[1]} for k in sorted(overlap_contigs)],
        'limitations': [
            'HSPs/calls are not insertion sequence copy counts',
            'Full-reference-span is homology, not independently validated complete element',
            'Contig-edge fragments may reflect assembly breakpoints or repeats',
            'No reported homology does not establish biological absence',
            'ISAba4 not searched',
            'No OXA23 linkage, promoter activity, lineage or MIC inference'
        ]
    }
    check(number_raw == sum(s['raw_HSPs'] for s in statuses), 'Total raw HSP mismatch')
    check(number_retained == sum(s['retained_HSP_calls'] for s in statuses), 'Total parser calls mismatch')
    check(number_raw == number_retained + number_below + number_duplicate_merged, 'Raw HSP accounting mismatch')

    out.mkdir(parents=True)
    write_tsv(out / 'isolate_summary.tsv', isolate_rows, list(isolate_rows[0]))
    write_tsv(out / 'locus_evidence.tsv', locus_rows, list(locus_rows[0]) if locus_rows else ['study_isolate_id'])
    write_tsv(out / 'all_raw_HSP_evidence.tsv', raw_rows, list(raw_rows[0]) if raw_rows else ['study_isolate_id'])
    (out / 'summary.json').write_text(json.dumps(summary, indent=2) + '\n')
    with (out / 'SHA256SUMS.txt').open('w') as sink:
        for name in ['isolate_summary.tsv','locus_evidence.tsv','all_raw_HSP_evidence.tsv','summary.json']:
            sink.write(f'{sha256(out / name)}  {name}\n')
    print(json.dumps(summary, indent=2))
    print(f'NEW OUTPUT: {out}')


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--run-dir', type=Path, required=True)
    ap.add_argument('--out-dir', type=Path, required=True)
    args = ap.parse_args()
    summarize(args.run_dir.expanduser().resolve(), args.out_dir.expanduser().resolve())

if __name__ == '__main__':
    main()
