"""Rebuild the Truck means, paired effects and fixed-view publication figure."""
import csv
import hashlib
import json
import math
from pathlib import Path
from statistics import mean

import matplotlib.pyplot as plt
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent
METRICS = ("psnr", "ssim", "lpips_vgg")


def load(relative):
    return json.loads((ROOT / relative).read_text(encoding="utf-8"))


def save_csv(name, rows):
    with (ROOT / name).open("w", newline="", encoding="utf-8") as fp:
        writer = csv.DictWriter(fp, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def plot_insertions(keyframes):
    archive=ROOT/"point_positions.npz"
    if not archive.exists():
        return
    pts=np.load(archive)
    if not all(k in pts.files for k in ("base_sample","round1_added","round2_added")):
        return
    cameras=np.stack([np.linalg.inv(f["Rt"])[:3,3] for f in sorted(keyframes,key=lambda f:f['info']['name'])])
    center=cameras.mean(axis=0)
    basis=np.linalg.svd(cameras-center,full_matrices=False)[2][:2].T
    project=lambda x:(x-center)@basis
    trajectory,base=project(cameras),project(pts["base_sample"])
    extent=np.ptp(trajectory,axis=0).max()*.55
    fig,axs=plt.subplots(1,2,figsize=(8.6,3.6),layout="constrained",sharex=True,sharey=True)
    for n,ax in enumerate(axs,1):
        new=project(pts[f"round{n}_added"])
        ax.scatter(*base.T,s=1,c="#879299",alpha=.26,linewidths=0,rasterized=True,label="Initial centres (sample)")
        ax.scatter(*new.T,s=2,c="#D37237",alpha=.46,linewidths=0,rasterized=True,label="Inserted centres")
        ax.plot(*trajectory.T,"o-",color="#1F556C",markersize=3,linewidth=.9,label="Training cameras")
        ax.set_xlim(trajectory[:,0].min()-extent,trajectory[:,0].max()+extent)
        ax.set_ylim(trajectory[:,1].min()-extent,trajectory[:,1].max()+extent)
        ax.set_aspect("equal")
        ax.set_title(f"Round {n}  ·  {len(new):,} insertions",loc="left",fontsize=10)
        ax.set(xticks=[],yticks=[])
        if n==1: ax.legend(loc="lower left",fontsize=7,frameon=True)
    fig.savefig(ROOT/"truck_points.pdf",bbox_inches="tight")
    fig.savefig(ROOT/"truck_points.png",dpi=210,bbox_inches="tight")


def main():
    split = load("protocol/split.json")
    names = split["test"]
    assert len(names) == len(set(names)) == 32
    assert len(split["sparse"]) == 9 and not set(split["sparse"]).intersection(names)
    keyframes = load("base/metadata.json")["keyframes"]
    assert len(keyframes) == 8 and {k["info"]["name"] for k in keyframes} <= set(split["sparse"])
    priors = load("priors/prior.json")
    assert set(priors["registered_training_only"]) == {k["info"]["name"] for k in keyframes}
    assert not priors["reference_cameras_used"]
    for line in (ROOT / "protocol/sources.sha256").read_text().splitlines():
        digest, relative = line.split()
        assert hashlib.sha256((ROOT / "protocol" / relative).read_bytes()).hexdigest() == digest, relative
    stages = ("base", "depth1", "seeded1", "depth2", "seeded2")
    by_stage = {}
    per_view, scores, paired = [], [], []
    for stage in stages:
        heldout = load(f"{stage}/heldout.json")
        rows = heldout["views"]
        assert [r["name"] for r in rows] == names
        assert all(math.isfinite(r[m]) for r in rows for m in METRICS)
        computed = {m: mean(r[m] for r in rows) for m in METRICS}
        assert all(abs(computed[m] - heldout["means"][m]) < 1e-8 for m in METRICS)
        by_stage[stage] = rows
        scores.append(dict(stage=stage, views=len(rows), **computed))
        per_view.extend(dict(stage=stage, name=r["name"], **{m: r[m] for m in METRICS}) for r in rows)
    for n in (1, 2):
        depth, seeded = (load(f"{branch}{n}/fit.json") for branch in ("depth","seeded"))
        assert depth["draws"] == seeded["draws"]
        for branch, fit in (("depth",depth),("seeded",seeded)):
            metadata = load(f"{branch}{n}/metadata.json")
            assert metadata["part3"]["seed"] == 2000 + n
            assert metadata["keyframes"] == keyframes
            assert fit["updates"] == 500 and fit["auxiliary_count"] == 150
            assert fit["arm"] == "replay" and fit["depth_weight"] == .05
        seeding = load(f"newpoints{n}/seeding.json")
        assert seeded["gaussian_nodes"] == seeding["after"] == seeding["before"] + seeding["added"]
        assert 0 <= seeding["added"] <= 4096
        if n == 1:
            assert depth["gaussian_nodes"] == seeding["before"]
        for a,b in ((f"seeded{n}",f"depth{n}"), (f"seeded{n}","base"), (f"depth{n}","base")):
            pair = dict(new=a, old=b, views=32)
            for m in METRICS:
                differences = [new[m]-old[m] for new,old in zip(by_stage[a],by_stage[b])]
                pair["delta_"+m] = mean(differences)
                pair["wins_"+m] = sum((d < 0 if m == "lpips_vgg" else d > 0) for d in differences)
            paired.append(pair)
    save_csv("heldout_per_view.csv", per_view)
    save_csv("scores.csv", scores)
    save_csv("paired.csv", paired)
    fig, axes = plt.subplots(3,4, figsize=(10.4,4.95),layout="constrained")
    for i, name in enumerate((names[0],names[len(names)//2],names[-1])):
        for j, (stage,label) in enumerate((("real","Observed"),("base","Sparse start"),("depth2","Depth"),("seeded2","Depth + new Gaussians"))):
            ax=axes[i,j]
            with Image.open(ROOT/"fixed"/stage/name) as im:
                im.load()
                assert list(im.size)==split["image_size"]
                ax.imshow(im)
            if i==0: ax.set_title(label,fontsize=11)
            if j==0: ax.set_ylabel(name[:6],fontsize=8)
            ax.set(xticks=[],yticks=[])
            for spine in ax.spines.values(): spine.set_visible(False)
    fig.savefig(ROOT/"truck_fixed.pdf",bbox_inches="tight",pad_inches=.02)
    fig.savefig(ROOT/"truck_fixed.png",dpi=200,bbox_inches="tight",pad_inches=.02)
    plot_insertions(keyframes)
    print(json.dumps(paired[3],indent=2))


if __name__ == "__main__":
    main()
