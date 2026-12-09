"""Installed-package synthetic CLI smoke and repeatability check; no biological inputs."""
import argparse
import hashlib
import importlib.metadata
import json
from pathlib import Path
import platform
import subprocess
import sys


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--examples',type=Path,required=True,help='Bundled synthetic examples directory')
    parser.add_argument('--output-dir',type=Path,required=True,help='New directory outside checkout')
    args=parser.parse_args()
    examples=args.examples.resolve()
    output=args.output_dir.resolve()
    output.mkdir()
    from resistarch import __version__
    receipt={'valid':False,'scope':'bundled synthetic CLI smoke only','software_version':__version__,
             'python':platform.python_version(),'platform':platform.system(),
             'empirical_spatial_validation':'NOT_PERFORMED','runs':[]}
    try:
        assert importlib.metadata.version('resistarch')==__version__,'installed/runtime version mismatch'
        installed=importlib.metadata.metadata('resistarch')
        zenodo=json.loads((examples.parent/'.zenodo.json').read_text())
        creator=zenodo['creators'][0]
        family,given=creator['name'].split(', ',1)
        assert installed['Author']==given+' '+family,'creator metadata mismatch'
        assert installed['License-Expression']==zenodo['license'],'licence metadata mismatch'
        assert zenodo['version']==__version__,'deposit/runtime version mismatch'
        assert not {'doi','publication_date'} & set(zenodo),'candidate must not invent publication identifiers/dates'
        receipt.update(creator=installed['Author'],license_expression=installed['License-Expression'])
        def snapshots(root):
            return {str(p.relative_to(root)):hashlib.sha256(p.read_bytes()).hexdigest()
                    for p in sorted(root.rglob('*')) if p.is_file()}
        before=snapshots(examples)
        e=lambda name:str(examples/name)
        for run in ('run1','run2'):
            target=output/run;target.mkdir()
            commands=[
                ['inspect','--input',e('synthetic_evidence.json'),'--out','qc.json'],
                ['import-amrfinder','--input',e('amrfinder/annotations.tsv'),'--metadata',e('amrfinder/metadata.json'),'--contigs',e('amrfinder/contigs.tsv'),'--output-dir','imported'],
                ['report','--input',e('reporting/evidence.json'),'--samples',e('reporting/samples.tsv'),'--output-dir','reported','--figure'],
                ['relationships','--evidence',e('spatial/resistance.json'),'--evidence',e('spatial/mobile.json'),'--roles',e('spatial/roles.json'),'--assembly-context',e('spatial/context.json'),'--assembly-fasta',e('spatial/assembly.fna'),'--config',e('spatial/config.json'),'--output-dir','spatial','--figure'],
                ['compare','--manifest',e('comparative/cohort.json'),'--output-dir','compared']]
            for command in commands:
                subprocess.run([sys.executable,'-m','resistarch',*command],cwd=target,check=True,capture_output=True,timeout=30)
            receipt['runs'].append({'name':run,'commands_passed':len(commands),'output_sha256':snapshots(target)})
        one,two=(r['output_sha256'] for r in receipt['runs'])
        assert one==two,'outputs differ between repeated synthetic runs'
        assert snapshots(examples)==before,'example inputs changed'
        receipt.update(valid=True,identical_products=len(one),input_files_unchanged=len(before))
    except (AssertionError,OSError,subprocess.SubprocessError,ValueError) as exc:
        receipt['error']=str(exc)
    (output/'preview-check.json').write_text(json.dumps(receipt,indent=2,sort_keys=True)+'\n')
    print(json.dumps({k:v for k,v in receipt.items() if k!='runs'},sort_keys=True))
    return 0 if receipt['valid'] else 1


if __name__=='__main__':raise SystemExit(main())
