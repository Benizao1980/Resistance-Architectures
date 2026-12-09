"""Prepare explicit bundle comparisons; no annotation, role or anchor inference."""
import hashlib
import json
from pathlib import Path
from . import __version__
from .comparative import _text,write_comparison
from .spatial import _json


def write_bundle_comparison(bundles,anchors,output,flank=750,style=None,anchor_mode="resistance"):
    directory=Path(output);directory.mkdir()
    receipt=dict(valid=False,software_version=__version__,errors=[],warnings=[],scientific_hold='NOT_ASSESSED',scope='explicit_bundle_preparation',biological_validation='NOT_ASSESSED')
    try:
        choices={}
        for pair in anchors or []:
            if len(pair)!=2:raise ValueError('each anchor requires sample ID and evidence ID')
            sample,eid=map(_text,pair)
            if sample in choices:raise ValueError('duplicate anchor declaration for a sample')
            choices[sample]=eid
        panels=[];seen=set();paths=set()
        for bundle in bundles:
            folder=Path(bundle).resolve()
            if folder in paths:raise ValueError('duplicate bundle path')
            paths.add(folder)
            names={name:folder/name for name in ('context.json','evidence.json','roles.json','assembly.fna')}
            if not all(path.is_file() for path in names.values()):raise ValueError('bundle requires context.json, evidence.json, roles.json and assembly.fna')
            if names['context.json'].stat().st_size>1000000:raise ValueError('context exceeds 1 MB')
            context=_json(names['context.json'].read_bytes());sample=_text(context['sample_id'])
            if sample in seen:raise ValueError('duplicate exact sample ID across bundles')
            seen.add(sample)
            if sample not in choices:raise ValueError('declare one explicit --anchor SAMPLE EVIDENCE_ID for every bundle')
            panels.append(dict(sample_id=sample,evidence=[str(names['evidence.json'])],roles=str(names['roles.json']),
                assembly_context=str(names['context.json']),assembly_fasta=str(names['assembly.fna']),
                anchor=dict(evidence=str(names['evidence.json']),evidence_id=choices[sample])))
        if set(choices)!=seen:raise ValueError('anchor sample IDs must exactly match supplied bundle sample IDs')
        manifest=dict(schema_version=1,title='Comparative supplied-annotation neighbourhoods',panels=sorted(panels,key=lambda p:p['sample_id']))
        path=directory/'manifest.json';path.write_text(json.dumps(manifest,indent=2,sort_keys=True)+'\n')
        receipt=write_comparison(path,directory/'comparison',flank,style,anchor_mode)
        receipt['prepared_manifest']='manifest.json'
        receipt['output_sha256']={p.relative_to(directory).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(directory.rglob('*')) if p.is_file()}
    except (OSError,ValueError,KeyError,TypeError) as exc:
        receipt['valid']=False;receipt['errors'].append(str(exc))
    (directory/'receipt.json').write_text(json.dumps(receipt,indent=2,sort_keys=True)+'\n')
    return receipt
