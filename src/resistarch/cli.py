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
    annotations = commands.add_parser('import-annotations', help='Offline GenBank/GFF3 normalization with optional maintained parsers; no annotation calling')
    for field in ('input','sample-id','assembly-id','output-dir'):
        annotations.add_argument('--'+field,required=True)
    annotations.add_argument('--format',dest='format_name',choices=('genbank','gff3'),required=True)
    annotations.add_argument('--assembly-fasta',dest='fasta_path')
    annotations.add_argument('--topology',choices=('linear','circular','unknown'),default='unknown',help='Explicit fallback only; cannot contradict source topology')
    annotations.add_argument('--feature-id',dest='feature_ids',action='append',help='Explicit source-bound inventory ID to include; repeat, never automatic downsampling')
    annotations.add_argument('--report',action='store_true',help='Also write source-record table, QC, unresolved issues and descriptive inventories; no manual roster')
    annotations.add_argument('--role-map',help='Optional JSON keyed by generated evidence IDs; no automatic biological roles')
    for field in ('source-tool','source-version','database-version'):
        annotations.add_argument('--'+field,default='unknown')
    annotations.add_argument('--scientific-hold',choices=('HOLD','NOT_ASSESSED'),default='NOT_ASSESSED')
    summary = commands.add_parser('report', help='Descriptive annotation inventories; no biological absence inference')
    summary.add_argument('--input', action='append', required=True, help='Explicit normalized evidence JSON; repeat for multiple files')
    summary.add_argument('--samples', required=True, help='Explicit sample_id TSV cohort roster')
    summary.add_argument('--output-dir', required=True, help='New output directory')
    summary.add_argument('--figure', action='store_true', help='Editable SVG annotation-count inventory')
    spatial = commands.add_parser('relationships', help='Declared same-contig linear/circular annotation relationships; no functional inference')
    spatial.add_argument('--evidence',action='append',required=True)
    for field in ('roles','assembly-context','assembly-fasta','config','output-dir'):
        spatial.add_argument('--'+field,required=True)
    spatial.add_argument('--figure',action='store_true')
    comparison = commands.add_parser('compare', help='Explicit-anchor comparative linear/circular neighbourhoods, tables and editable SVG')
    comparison_inputs=comparison.add_mutually_exclusive_group(required=True)
    comparison_inputs.add_argument('--manifest')
    comparison_inputs.add_argument('--bundle',dest='bundles',action='append',help='Imported bundle directory; repeat for 2-50 samples, with explicit anchors')
    comparison.add_argument('--anchor',nargs=2,action='append',metavar=('SAMPLE','EVIDENCE_ID'),help='Explicit anchor per bundle; never inferred')
    comparison.add_argument('--output-dir',required=True)
    comparison.add_argument('--anchor-mode',choices=('resistance','annotation'),default='resistance',help='annotation: explicit visual anchor without assigning biological roles or calculating resistance/mobile relationships')
    comparison.add_argument('--flank',type=int,default=750,help='Shared display flank in bp (default750); not a biological proximity threshold')
    comparison.add_argument('--palette',choices=('classic','muted','earth'))
    comparison.add_argument('--labels',choices=('all','anchors','none'),help='Label density only; feature glyphs/tables remain complete')
    comparison.add_argument('--width-mm',type=float)
    comparison.add_argument('--height-mm',type=float,help='Optional minimum page height; never compresses dense labels')
    comparison.add_argument('--label-size',type=float,help='Feature label size in points')
    comparison.add_argument('--label-wrap',type=int,help='Maximum characters per label line')
    comparison.add_argument('--font-family')
    for name in ('title','legend','footnotes'):
        comparison.add_argument('--no-'+name,dest='show_'+name,action='store_false',default=None)
    export=commands.add_parser('export-figure',help='Offline PDF/PNG export of a self-contained SVG; optional CairoSVG')
    export.add_argument('--input',required=True)
    export.add_argument('--output-dir',required=True)
    export.add_argument('--format',choices=('pdf','png'),action='append',dest='formats',help='Repeat; defaults to both')
    export.add_argument('--width-mm',type=float,help='Defaults to SVG width in mm, or 180 mm when unspecified')
    export.add_argument('--dpi',type=int,choices=(300,600),default=300)
    args = parser.parse_args(argv)
    if args.command == 'export-figure':
        from .figure_export import export_figure
        try:
            receipt=export_figure(args.input,args.output_dir,args.formats,args.width_mm,args.dpi)
        except OSError as exc:
            parser.exit(2,f'Choose a new writable export directory ({type(exc).__name__}).\n')
        print(('PASS' if receipt['valid'] else 'FAIL')+' — figure export only; scientific coordinates unchanged.')
        for error in receipt['errors']:print(error)
        return 0 if receipt['valid'] else 1
    if args.command == 'import-annotations':
        from .annotations import write_annotations
        options=vars(args).copy();options.pop('command');output=options.pop('output_dir');options['input_path']=options.pop('input')
        try:
            receipt=write_annotations(output,**options)
        except OSError as exc:
            parser.exit(2,f'Cannot create new annotation outputs ({type(exc).__name__}).\n')
        print(('PASS' if receipt['valid'] else 'FAIL')+' — standard annotation import only; no caller or biological interpretation.')
        for error in receipt['errors']:print(error)
        if receipt['valid']:
            print(f"Imported {receipt['feature_records']} feature records; {receipt['normalized_records']} spatial records; {receipt['unresolved_locations']} unresolved locations.")
            print(f"Inspect {Path(output)/'inventory.json'} and {Path(output)/'receipt.json'}.")
            for warning in receipt['warnings']:print('Warning: '+warning)
            if args.report:print('Source records: source_records.tsv; unresolved issues: unresolved.tsv; inventories: report/.')
            if args.role_map is None:
                print('For spatial analysis, review role-map-template.json, assign only evidence-supported roles, then reimport with --role-map into a new directory.')
        return 0 if receipt['valid'] else 1
    if args.command == 'compare':
        from .comparative import write_comparison
        try:
            style={k:getattr(args,k) for k in ('palette','labels','width_mm','height_mm','label_wrap','font_family','show_title','show_legend','show_footnotes') if getattr(args,k) is not None}
            if args.label_size is not None:style['label_size_pt']=args.label_size
            if args.bundles:
                from .workflow import write_bundle_comparison
                receipt=write_bundle_comparison(args.bundles,args.anchor,args.output_dir,args.flank,style,args.anchor_mode)
            else:
                if args.anchor:parser.error('--anchor belongs with --bundle; manifest anchors are already explicit')
                receipt=write_comparison(args.manifest,args.output_dir,args.flank,style,args.anchor_mode)
        except OSError as exc:
            parser.exit(2,f'Cannot create complete new comparison outputs ({type(exc).__name__}).\n')
        print(('PASS' if receipt['valid'] else 'FAIL')+' — supplied annotation neighbourhoods; no homology/function inferred.')
        print('Scientific HOLD: '+receipt['scientific_hold'])
        for error in receipt['errors']:print(error)
        return 0 if receipt['valid'] else 1
    if args.command == 'relationships':
        from .spatial import write_relationships
        try:
            receipt=write_relationships(args.evidence,args.roles,args.assembly_context,args.assembly_fasta,args.config,args.output_dir,args.figure)
        except OSError as exc:
            parser.exit(2,f'Cannot create complete new relationship outputs ({type(exc).__name__}).\n')
        print(('PASS' if receipt['valid'] else 'FAIL')+' — annotation geometry only; biological validation NOT ASSESSED.')
        print('Scientific HOLD: '+receipt['scientific_hold'])
        for error in receipt['errors']:print(error)
        return 0 if receipt['valid'] else 1
    if args.command == 'report':
        from .reporting import write_report
        try:
            receipt = write_report(args.input,args.samples,args.output_dir,args.figure)
        except OSError as exc:
            parser.exit(2, f'Cannot create complete new report outputs ({type(exc).__name__}); choose a new directory.\n')
        print(('PASS' if receipt['valid'] else 'FAIL')+' — descriptive annotation records only; biological validation NOT ASSESSED.')
        print('Scientific HOLD: '+receipt['scientific_hold'])
        for error in receipt['errors']: print(error)
        return 0 if receipt['valid'] else 1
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
