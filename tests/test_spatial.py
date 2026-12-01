"""Independent interval oracle and synthetic assembly/role contracts."""
import hashlib
import json
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
import pytest
from resistarch.spatial import geometry,characterise,write_relationships

E=Path(__file__).resolve().parents[1]/'examples/spatial'

def interval(s,e,strand='+'):return dict(start=s,end=e,strand=strand)

@pytest.mark.parametrize('b,overlap,gap,relation',[(interval(211,250),0,10,'separated'),(interval(201,250),0,0,'adjacent'),(interval(200,250),1,0,'overlap'),(interval(150,250),51,0,'overlap'),(interval(101,200),100,0,'overlap'),(interval(120,180),61,0,'overlap'),(interval(1,50),0,50,'separated')])
def test_frozen_coordinate_oracle(b,overlap,gap,relation):
    g=geometry(interval(101,200),b,300,100)
    assert (g['overlap_bp'],g['gap_bp'],g['relationship'])==(overlap,gap,relation)

@pytest.mark.parametrize('strand,left,expected',[('+',True,'upstream_by_coordinates'),('+',False,'downstream_by_coordinates'),('-',True,'downstream_by_coordinates'),('-',False,'upstream_by_coordinates')])
def test_orientation_oracle(strand,left,expected):
    a=interval(101,200,strand);b=interval(1,50,'-') if left else interval(211,250,'-')
    g=geometry(a,b,300,10);assert g['relative_position']==expected
    assert g['orientation']==('same_strand' if strand=='-' else 'opposite_strand')

def test_bruteforce_closed_interval_oracle():
    for a1 in range(1,6):
      for a2 in range(a1,7):
       for b1 in range(1,6):
        for b2 in range(b1,7):
         a,b=interval(a1,a2),interval(b1,b2)
         g=geometry(a,b,20,0);aset=set(range(a1,a2+1));bset=set(range(b1,b2+1))
         assert g['overlap_bp']==len(aset&bset)
         assert g['gap_bp']==max(0,min(abs(x-y) for x in aset for y in bset)-1)
         rev=geometry(b,a,20,0);assert (g['gap_bp'],g['overlap_bp'])==(rev['gap_bp'],rev['overlap_bp'])
         shifted=geometry(interval(a1+3,a2+3),interval(b1+3,b2+3),23,0)
         assert (g['gap_bp'],g['overlap_bp'])==(shifted['gap_bp'],shifted['overlap_bp'])

@pytest.fixture
def bundle(tmp_path):
    for f in E.iterdir():
        if f.is_file():(tmp_path/f.name).write_bytes(f.read_bytes())
    return tmp_path

def run(b):return characterise([b/'resistance.json',b/'mobile.json'],b/'roles.json',b/'context.json',b/'assembly.fna',b/'config.json')

def edit(b,name,fn):
    f=b/name;d=json.loads(f.read_text());fn(d);f.write_text(json.dumps(d))
    if name in ('resistance.json','mobile.json'):
        roles=json.loads((b/'roles.json').read_text());i=0 if name=='resistance.json' else 1;roles['roles'][i]['source_sha256']=hashlib.sha256(f.read_bytes()).hexdigest();(b/'roles.json').write_text(json.dumps(roles))

def test_integrity_bounds_partial_and_truncation(bundle):
    pairs,excluded,r=run(bundle);assert r['valid'] and r['scientific_hold']=='HOLD' and not excluded
    p=pairs[0];assert p['gap_bp']==10 and p['relative_position']=='upstream_by_coordinates'
    assert p['orientation']=='opposite_strand' and p['mobile_evidence_status']=='partial'
    assert p['mobile_right_clearance']==50 and p['mobile_right_context_truncated']
    assert not p['resistance_left_context_truncated']

@pytest.mark.parametrize('name,change',[('context.json',lambda d:d.update(assembly_sha256='0'*64)),('context.json',lambda d:d['contigs'][0].update(length=299)),('roles.json',lambda d:d['roles'].append(d['roles'][0])),('roles.json',lambda d:d['roles'][1].update(assembly_sha256='0'*64)),('config.json',lambda d:d.update(max_gap=-1)),('resistance.json',lambda d:d['observations'][0].update(sample_id='OTHER')),('mobile.json',lambda d:d['observations'][0].update(end=301)),('mobile.json',lambda d:d['provenance'].update(source_tool='AMRFinderPlus'))])
def test_invalid_inputs_fail(bundle,name,change):
    edit(bundle,name,change);assert not run(bundle)[2]['valid']

@pytest.mark.parametrize('topology',['circular','unknown'])
def test_unsupported_geometry_excluded(bundle,topology):
    edit(bundle,'context.json',lambda d:d['contigs'][0].update(topology=topology));p,x,r=run(bundle);assert r['valid'] and not p and len(x)==2

def test_unknown_strand_location_role(bundle):
    edit(bundle,'resistance.json',lambda d:d['observations'][0].update(strand='unknown'));p,x,r=run(bundle);assert r['valid'] and p[0]['orientation']=='unknown' and p[0]['relative_position']=='unresolved'
    edit(bundle,'mobile.json',lambda d:d['observations'][0].update(start=None,end=None,contig_id=None));p,x,r=run(bundle);assert r['valid'] and not p and x[0]['reason']=='unresolved_location'
    edit(bundle,'roles.json',lambda d:d['roles'].pop());p,x,r=run(bundle);assert r['valid'] and any(a['reason']=='missing_or_non_pair_role' for a in x)

def test_threshold_equal_and_closed_boundary(bundle):
    edit(bundle,'config.json',lambda d:d.update(max_gap=10));assert len(run(bundle)[0])==1
    edit(bundle,'config.json',lambda d:d.update(max_gap=9));p,x,r=run(bundle);assert r['valid'] and not p and x[0]['reason']=='outside_declared_window'
    edit(bundle,'config.json',lambda d:d.update(max_gap=None));edit(bundle,'context.json',lambda d:d['contigs'][0].update(boundary='known_closed'));assert not run(bundle)[0][0]['mobile_right_context_truncated']

def test_deterministic_svg_and_cli(bundle):
    args=['relationships','--evidence',str(bundle/'resistance.json'),'--evidence',str(bundle/'mobile.json'),'--roles',str(bundle/'roles.json'),'--assembly-context',str(bundle/'context.json'),'--assembly-fasta',str(bundle/'assembly.fna'),'--config',str(bundle/'config.json'),'--output-dir',str(bundle/'out'),'--figure']
    completed=subprocess.run([sys.executable,'-m','resistarch',*args],cwd=bundle,text=True,capture_output=True);assert completed.returncode==0,completed.stderr
    write_relationships([bundle/'resistance.json',bundle/'mobile.json'],bundle/'roles.json',bundle/'context.json',bundle/'assembly.fna',bundle/'config.json',bundle/'second',True)
    for f in (bundle/'out').iterdir():assert f.read_bytes()==(bundle/'second'/f.name).read_bytes()
    svg=(bundle/'out/context.svg').read_text();ET.fromstring(svg);assert '<image' not in svg
    assert subprocess.run([sys.executable,'-m','resistarch',*args],cwd=bundle,capture_output=True).returncode==2


def test_distinct_contig_exclusion_and_integrity(bundle):
    raw=(bundle/'assembly.fna').read_bytes()+b'>SYN_C2\n'+b'C'*300+b'\n'
    (bundle/'assembly.fna').write_bytes(raw);sha=hashlib.sha256(raw).hexdigest()
    edit(bundle,'context.json',lambda d:d.update(assembly_sha256=sha))
    edit(bundle,'context.json',lambda d:d['contigs'].append(dict(contig_id='SYN_C2',length=300,sequence_sha256=hashlib.sha256(b'C'*300).hexdigest(),topology='linear',boundary='unknown',topology_evidence='Synthetic')))
    edit(bundle,'roles.json',lambda d:[r.update(assembly_sha256=sha) for r in d['roles']])
    edit(bundle,'mobile.json',lambda d:d['observations'][0].update(contig_id='SYN_C2'))
    p,x,r=run(bundle);assert r['valid'] and not p and x[0]['reason']=='different_contig_distance_undefined'
    (bundle/'assembly.fna').write_bytes(raw+b'\n');assert not run(bundle)[2]['valid']
