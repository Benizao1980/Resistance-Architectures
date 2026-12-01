"""Local, read-only evidence QC with exclusive new report files."""
import argparse
import json
from pathlib import Path
from . import __version__
from .evidence import inspect_evidence


def main(argv=None):
    parser = argparse.ArgumentParser(prog='resistarch', description='Resistance Architecture Characterisation — retrospective evidence QC')
    parser.add_argument('--version', action='version', version=__version__)
    commands = parser.add_subparsers(dest='command', required=True)
    inspect = commands.add_parser('inspect', help='QC a normalized evidence JSON; no detector or scientific adjudication')
    inspect.add_argument('--input', required=True)
    inspect.add_argument('--out', required=True, help='New JSON report; existing paths are never replaced')
    adapter = commands.add_parser('import-amrfinder', help='Offline AMRFinderPlus 4.2.7 import; no caller execution')
    for field in ('input','metadata','contigs','output-dir'):
        adapter.add_argument('--'+field, required=True)
    args = parser.parse_args(argv)
    if args.command == 'import-amrfinder':
        from .amrfinder import import_amrfinder
        try:
            directory = Path(args.output_dir)
            directory.mkdir()  # Exclusive new directory; never overwrite inputs or prior outputs.
        except OSError as exc:
            parser.exit(2, f'Choose a new output directory ({type(exc).__name__}).\n')
        evidence, report = import_amrfinder(args.input,args.metadata,args.contigs)
        try:
            if evidence is not None:
                (directory/'evidence.json').write_text(json.dumps(evidence, indent=2, sort_keys=True)+'\n')
            (directory/'receipt.json').write_text(json.dumps(report, indent=2, sort_keys=True)+'\n')
        except OSError as exc:
            parser.exit(2, f'Could not write complete outputs ({type(exc).__name__}).\n')
        print(('PASS' if report['valid'] else 'FAIL')+' — offline annotation import; biological validation NOT ASSESSED.')
        print('Scientific HOLD: '+report['scientific_hold'])
        for error in report['errors']: print(error)
        return 0 if report['valid'] else 1
    try:
        with Path(args.out).open('x', encoding='utf8') as handle:
            report = inspect_evidence(args.input)
            handle.write(json.dumps(report, indent=2, sort_keys=True)+'\n')
    except OSError as exc:
        parser.exit(2, f'Cannot create a new report ({type(exc).__name__}); choose a new path in an existing writable directory.\n')
    print(('PASS' if report['valid'] else 'FAIL') + ' — annotation-format QC only; biological validation NOT ASSESSED.')
    print('Scientific HOLD: '+report['scientific_hold'])
    for issue in report['errors']:
        print(issue['code']+' at '+issue['location']+': '+issue['action'])
    return 0 if report['valid'] else 1
