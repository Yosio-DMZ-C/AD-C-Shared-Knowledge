"""Rebuild example STL, validate geometry, and check sampled assembled positions.
Requires OpenSCAD CLI, Python 3 and trimesh/numpy. Run from any cwd.
"""
import concurrent.futures as cf
import json, pathlib, subprocess, tempfile, hashlib, shutil
import trimesh
import numpy as np
ROOT=pathlib.Path(__file__).resolve().parent
PARTS=['spring','snap_male','snap_receiver','hinge_a','hinge_b','hinge_pin','fit_pin','fit_socket','rib','fin','support_demo','texture']
EXPECTED=[[38,12,5],[36,14,4],[32,13.7,5.2],[32,27.25,9],[32,27.25,9],[7,7,35],[24,8,7.2],[20,14.70710678,14.70710678],[40,26,30],[24,7,24.2],[34,14,27],[42,30,3.2]]
EXPECTED_V1=[[46,12,5],[42,14,4],[38,14.5,5.2],[38,27.25,9],[38,27.25,9],[7,7,41],[24,10,9.2],[20,16.70710678,16.70710678],[40,26,30],[34,7,24.2],None,[42,30,2.4]]
EXE=shutil.which('openscad')
if not EXE: raise SystemExit('OpenSCAD CLI not found')
def scad(out,source,defs):
    out.unlink(missing_ok=True)
    cmd=[EXE,'-o',str(out)]
    for k,v in defs.items(): cmd+=['-D',f'{k}={json.dumps(v)}']
    return subprocess.run(cmd+[str(source)],capture_output=True,text=True,timeout=90)
def mesh_test(job):
    name,v,out=job
    p=scad(out,ROOT/'parts.scad',{'part':name,'variant':v})
    assert p.returncode==0 and 'ERROR:' not in p.stderr and 'WARNING:' not in p.stderr,(name,v,p.stderr)
    m=trimesh.load(out,force='mesh')
    target=(EXPECTED_V1 if v else EXPECTED)[PARTS.index(name)]
    assert m.is_watertight and m.is_winding_consistent and m.is_volume and len(m.split())==1,(name,v)
    assert np.allclose(m.extents,target,atol=0.02) and abs(m.bounds[0,2])<0.001,(name,v,m.extents,target)
    assert np.all(m.extents<=[180,180,180]),(name,v)
    return dict(part=name,variant=v,extents_mm=m.extents.round(3).tolist(),volume_mm3=round(m.volume,3),faces=len(m.faces),components=1,watertight=True,sha256=hashlib.sha256(out.read_bytes()).hexdigest())
def assembly_test(job):
    check,v,angle,out=job
    p=scad(out,ROOT/'tests'/'assembly.scad',{'check':check,'variant':v,'angle':angle})
    assert 'ERROR:' not in p.stderr,(job,p.stderr)
    if 'Current top level object is empty' in p.stderr and not out.exists(): vol=0.
    elif out.exists():
        m=trimesh.load(out,force='mesh');vol=abs(float(m.volume))
        assert np.isfinite(vol) and vol<1e-6,(check,v,angle,vol)
    else: raise RuntimeError(p.stderr)
    return dict(check=check,variant=v,angle_deg=angle if check=='hinge' else None,intersection_volume_mm3=vol,pass_no_positive_volume=True)
def main():
    (ROOT/'stl').mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp, cf.ThreadPoolExecutor(max_workers=4) as pool:
        tmp=pathlib.Path(tmp)
        jobs=[(p,v,(ROOT/'stl' if v==0 else tmp)/f'{p}.stl') for v in (0,1) for p in PARTS if not(v and p=='support_demo')]
        meshes=list(pool.map(mesh_test,jobs))
        jobs=[(c,v,a,tmp/f'check_{c}_{v}_{a}.stl') for v in (0,1) for c in ('snap','pin','shaft','hinge') for a in (range(0,-181,-15) if c=='hinge' else [0])]
        assembly=list(pool.map(assembly_test,jobs))
        bad=scad(tmp/'invalid.stl',ROOT/'parts.scad',{'part':'not_a_part'})
        assert 'ERROR: Assertion' in bad.stderr and not (tmp/'invalid.stl').exists()
    result=dict(version='1.0.0',openscad=subprocess.run([EXE,'--version'],capture_output=True,text=True).stderr.strip(),source_sha256=hashlib.sha256((ROOT/'parts.scad').read_bytes()).hexdigest(),mesh_checks=meshes,assembly_checks=assembly,invalid_part_rejected=True,limitations=['Nominal rigid final snap position only; insertion/flex/retention not simulated','Hinge angles sampled at 15 deg; not continuous collision proof; negative direction only','Pin insertion tested final position only','No slicer or physical print, load/fatigue/fit not verified'])
    (ROOT/'verification.json').write_text(json.dumps(result,indent=2)+'\n')
    print(f'PASS: {len(meshes)} mesh cases, {len(assembly)} assembly cases, 1 invalid dispatch')
if __name__=='__main__':main()
