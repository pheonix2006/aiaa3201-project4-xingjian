"""Fetch the four panels for the original, frozen held-out lists, with per-scene checkpoints."""
import csv, hashlib, io, json, subprocess, tarfile
from pathlib import Path
from PIL import Image
import numpy as np
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
DEST=ROOT/'tmp'/'paper-demo-full-views'
TABLE=ROOT/'results/part3_geoquery_all_20261114/heldout_per_view.csv'
REMOTE='xingjian/project4/runs'

def fetch():
    rows=list(csv.DictReader(TABLE.open()))
    for scene in ('Re10k-1','Waymo-405841','Dl3dv-2','TnT-truck'):
        out=DEST/scene
        if (out/'files.json').exists():continue
        names=[r['name'] for r in rows if r['stage']=='base' and r['scene']==scene]
        files={}
        for branch in ['reference','base','control2','weighted2']:
            loc=f'part2_{scene}_split_v1/test' if branch=='reference' else f'part3_{scene}_final_20261114/{branch}/heldout'
            for name in names: files[f'{loc}/{name}']=(branch,name)
        cmd=f"cd {REMOTE} && tar -chf - -T -"
        buf=subprocess.check_output(['ssh','-o','BatchMode=yes','-o','ConnectTimeout=8','-o','ServerAliveInterval=15','hpc001-mr-codex',cmd],input=('\n'.join(files)+'\n').encode())
        manifest={}
        with tarfile.open(fileobj=io.BytesIO(buf)) as tar:
            for obj in tar:
                br,name=files[obj.name]; data=tar.extractfile(obj).read()
                im=Image.open(io.BytesIO(data)); im.load()
                dest=out/br/name;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(data)
                manifest[obj.name]={'width':im.width,'height':im.height,'sha256':hashlib.sha256(data).hexdigest()}
        assert manifest.keys()==files.keys()
        (out/'files.json').write_text(json.dumps(manifest))
        print('Received',scene,len(names),'views x 4 panels', flush=True)

if __name__=='__main__':fetch()

