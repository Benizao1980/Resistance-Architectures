"""Pinned public annotation demonstration; independent human review stays explicit."""
from pathlib import Path
import csv,hashlib,json,subprocess,sys,time
from resistarch.annotations import write_annotations
from resistarch.workflow import write_bundle_comparison
from resistarch.figure_export import export_figure


def run(inputs,output):
    config=json.loads(Path(__file__).with_name('inputs.json').read_text())
    for member in config['members']:
        path=inputs/Path(member['member']).name
        if hashlib.sha256(path.read_bytes()).hexdigest()!=member['sha256']:raise ValueError('pinned input hash mismatch')
    output.mkdir();bundles=output/'bundles';bundles.mkdir();views=output/'cds-views';views.mkdir();start=time.monotonic();stage=[]
    for assembly in config['assemblies']:
        r=write_annotations(bundles/assembly,report=True,input_path=inputs/(assembly+'.gbff'),format_name='genbank',sample_id=assembly,assembly_id=assembly,source_tool='Bakta',source_version='1.6.1',database_version='4.0',scientific_hold='HOLD')
        if not r['valid']:raise ValueError(r['errors'])
        stage.append(dict(assembly=assembly,source_features=r['feature_records'],normalized_records=r['normalized_records'],unresolved_locations=r['unresolved_locations']))
        inventory=json.loads((bundles/assembly/'inventory.json').read_text())
        selected=[f['evidence_id'] for f in inventory['features'] if f['type']=='CDS']
        selected_receipt=write_annotations(views/assembly,input_path=inputs/(assembly+'.gbff'),format_name='genbank',sample_id=assembly,assembly_id=assembly,source_tool='Bakta',source_version='1.6.1',database_version='4.0',scientific_hold='HOLD',feature_ids=selected)
        if not selected_receipt['valid']:raise ValueError(selected_receipt['errors'])
        stage[-1]['explicit_cds_view_records']=selected_receipt['normalized_records']
    before=time.monotonic()
    r=write_bundle_comparison([views/a for a in config['assemblies']],[[a,config['anchors'][a]['evidence_id']] for a in config['assemblies']],output/'neighbourhoods',config['flank_bp'],dict(palette='muted',labels='all',label_size_pt=8,show_legend=False,show_footnotes=False),anchor_mode='annotation')
    if not r['valid']:raise ValueError(r['errors'])
    comparison_seconds=time.monotonic()-before
    exported=export_figure(output/'neighbourhoods/comparison/neighbourhoods.svg',output/'exports',dpi=300)
    if not exported['valid']:raise ValueError(exported['errors'])
    subprocess.run([sys.executable,str(Path(__file__).with_name('audit_coordinates.py')),str(inputs),str(bundles),str(output/'coordinate-review')],check=True)
    audit=json.loads((output/'coordinate-review/coordinate-review-summary.json').read_text())
    if any(row['discrepancies'] or row['unmatched'] or row['sequence_discrepancies'] for row in audit['summary']):raise ValueError('source-coordinate/sequence discrepancy; review artifacts, never edit expectations to force agreement')
    summary=dict(scope=config['scope'],inputs_manifest_sha256=hashlib.sha256(Path(__file__).with_name('inputs.json').read_bytes()).hexdigest(),assemblies=stage,table_records=r['supplied_feature_records'],visible_records=r['visible_records'],excluded_from_view=r['excluded_records'],comparison_seconds=comparison_seconds,total_seconds=time.monotonic()-start,independent_human_review='PENDING',anchor_choice='exact supplied rpoB-labelled CDS records, explicitly pinned; not asserted orthologues or validated functions; no biological roles assigned')
    (output/'demonstration.json').write_text(json.dumps(summary,indent=2,sort_keys=True)+'\n');print(json.dumps(summary,indent=2))

if __name__=='__main__':run(Path(sys.argv[1]),Path(sys.argv[2]))
