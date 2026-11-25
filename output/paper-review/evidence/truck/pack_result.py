"""On the HPC, verify every render and collect compact replication evidence."""
import hashlib
import json
import os
import tarfile
from pathlib import Path

import numpy as np
from PIL import Image
from plyfile import PlyData

PROJECT = Path(os.environ.get("TRUCK_PROJECT","/hpc/home/aiaa3201_001/xingjian/project4"))
RUN = PROJECT / "runs/truck_geometry_20261125"
SPLIT = PROJECT / "runs/part2_TnT-truck_split_v1"
START = PROJECT / "runs/part3_TnT-truck_base_20261114/sparse/continued"
BASE_EVAL = RUN/"base" if (RUN/"base/heldout.json").exists() else PROJECT / "runs/part3_TnT-truck_final_20261114/base"


def xyz(path):
    values = PlyData.read(str(path))["vertex"].data
    return np.stack([values[k] for k in ("x","y","z")], axis=1).astype(np.float32)


def main():
    split = json.loads((SPLIT / "split.json").read_text())
    names = split["test"]
    examples = (names[0], names[len(names)//2], names[-1])
    entries = {}
    original=Path(os.environ.get("TRUCK_PROTOCOL",RUN))
    for filename in ["run.sh","sources.sha256"]:
        entries["protocol/"+filename] = original / filename
    for script in (original/"scripts").glob("*.py"):
        entries["protocol/scripts/"+script.name] = script
    if (RUN/"base/heldout.json").exists():
        for f in ("geometry_prior.py","eval_audited.py"):
            entries["protocol/relocated/"+f]=RUN/"scripts"/f
        for f in ("preflight.log","formal.log","runtime.json"):
            source=RUN/f
            if source.is_file(): entries["scheduler/"+f]=source
    entries["protocol/split.json"] = SPLIT/"split.json"
    entries["priors/prior.json"] = RUN/"priors/prior.json"
    for source in (RUN/"job.30896.out",RUN/"job.30896.err"):
        if source.is_file():
            entries["scheduler/"+source.name] = source
    stages = {"base": BASE_EVAL}
    for n in (1,2):
        name=f"newpoints{n}/seeding.json"
        entries[name]=RUN/name
        for branch in ("depth","seeded"):
            stage=f"{branch}{n}"
            stages[stage]=RUN/stage
    decoded={}
    for stage,folder in stages.items():
        for filename in ("metadata.json","heldout.json","projection_audit.json","pose.json","pose_conditioning.json","fit.json"):
            f=folder/filename
            if f.is_file(): entries[f"{stage}/{filename}"]=f
        decoded[stage]=0
        for name in names:
            f=folder/"heldout"/name
            with Image.open(f) as im:
                im.load()
                assert list(im.size)==split["image_size"]
                decoded[stage]+=1
            if stage in ("base","depth2","seeded2") and name in examples:
                entries[f"fixed/{stage}/{name}"]=f
    for name in examples:
        entries[f"fixed/real/{name}"]=SPLIT/"test"/name
    geometry={}
    for n,before in [(1,START),(2,RUN/"seeded1")]:
        new=RUN/f"newpoints{n}"
        a,b=(xyz(folder/"hierarchy.ply") for folder in (before,new))
        nadd=json.loads((new/"seeding.json").read_text())["added"]
        # Coordinate identity before fitting avoids depending on PLY vertex order.
        coord_dtype=np.dtype((np.void,a.dtype.itemsize*3))
        ak=np.ascontiguousarray(a).view(coord_dtype).ravel()
        bk=np.ascontiguousarray(b).view(coord_dtype).ravel()
        added=b[~np.isin(bk,ak)]
        if len(added)==nadd and len(b)==len(a)+nadd:
            geometry[f"round{n}_added"]=added
            if n==1:
                indices=np.linspace(0,len(a)-1,min(len(a),5000),dtype=int)
                geometry["base_sample"]=a[indices]
    if geometry:
        path=RUN/"point_positions.npz"
        np.savez_compressed(path,**geometry)
        entries[path.name]=path
    manifest = {k: hashlib.sha256(v.read_bytes()).hexdigest() for k,v in sorted(entries.items())}
    proof=RUN/"archive_validation.json"
    proof.write_text(json.dumps({"decoded":decoded,"sha256":manifest,
        "point_sets":{k:len(v) for k,v in geometry.items()}},indent=2))
    entries[proof.name]=proof
    outfile=RUN/"truck_paired_evidence.tar.gz"
    with tarfile.open(outfile, "w:gz",dereference=True) as tar:
        for name,source in sorted(entries.items()):
            tar.add(source,arcname=name,recursive=False)
    print(hashlib.sha256(outfile.read_bytes()).hexdigest(),outfile.name,decoded)


if __name__=="__main__":
    main()
