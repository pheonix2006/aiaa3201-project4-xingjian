"""Build two project figures from hash-verified teammate records."""
import csv
import json
import statistics
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Rectangle
from PIL import Image

HERE = Path(__file__).resolve().parent
PEER = HERE.parent / "evidence" / "peer"
TEAL, BLUE, INK, MUTED = "#008276", "#305589", "#173145", "#4c6172"
plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 8, "pdf.fonttype": 42,
    "axes.labelcolor": INK, "text.color": INK, "axes.edgecolor": "#a5b5bf",
    "xtick.color": MUTED, "ytick.color": MUTED, "axes.unicode_minus": True,
})


def rows(path):
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def finish(fig, name):
    for ext in ("pdf", "png"):
        fig.savefig(HERE / f"{name}.{ext}", dpi=350, facecolor="white",
                    bbox_inches="tight", pad_inches=0.035)
    plt.close(fig)


def geometry_figure():
    fig = plt.figure(figsize=(7.05, 4.68))
    grid = fig.add_gridspec(3, 4, height_ratios=[1, 0.46, 0.67], wspace=.035,
                            hspace=.065, left=.035, right=.995, top=.915, bottom=.045)
    labels = ("Real photograph", "Depth", "Depth + new points", "Points + generated views")
    stages = ("reference", "depth2", "seeded2", "generated2")
    xyxy = (17, 65, 151, 125)
    for col, (label, stage) in enumerate(zip(labels, stages)):
        a = np.asarray(Image.open(PEER / "fixed_views" / "Dl3dv-2" / stage / "frame_00153.png").convert("RGB"))
        b = np.asarray(Image.open(PEER / "fixed_views" / "Waymo-405841" / stage / "000192.png").convert("RGB"))
        assert a.shape == (256, 256, 3) and b.shape == (256, 384, 3)
        x0, y0, x1, y1 = xyxy
        for row, data in enumerate((a, a[y0:y1, x0:x1], b)):
            ax = fig.add_subplot(grid[row, col])
            ax.imshow(data, interpolation="nearest")
            ax.set_axis_off()
            if row == 0:
                ax.set_title(label, size=8.1, weight="bold", pad=3)
                ax.add_patch(Rectangle((x0-.5, y0-.5), x1-x0, y1-y0, lw=1.1,
                                       ec="#ffe657", fc="none"))
            if col == 0:
                text = ("DL3DV-2", "Inset", "Waymo")[row]
                ax.text(-.035, .5, text, rotation=90, va="center", ha="right",
                        transform=ax.transAxes, weight="bold", fontsize=8)
    finish(fig, "geometry")


def verify():
    stats = rows(PEER/"recheck"/"per_view.csv")
    score_rows = rows(PEER/"recheck"/"scores.csv")
    paired = rows(PEER/"recheck"/"paired.csv")
    aggregate = rows(PEER/"recheck"/"aggregate.csv")
    assert len(stats) == 1008
    checked = {}
    for key, count in (("old",39), ("development",24)):
        results = []
        view_list = None
        for base in (2000,3000,4000,5000):
            groups = {}
            for branch in ("depth","seeded"):
                matches = [r for r in stats if r["view_set"]==key and r["round"]=="2"
                           and r["seed_base"]==str(base) and r["branch"]==branch]
                groups[branch] = {r["name"]:float(r["lpips_vgg"]) for r in matches}
                assert len(groups[branch])==count
            assert set(groups["depth"]) == set(groups["seeded"])
            current = sorted(groups["depth"])
            if view_list is not None:
                assert current == view_list
            view_list = current
            delta = [groups["seeded"][n]-groups["depth"][n] for n in current]
            assert np.isfinite(delta).all()
            pair = next(r for r in paired if (r["round"],r["view_set"],r["seed_base"])==("2",key,str(base)))
            assert abs(float(pair["delta_lpips_vgg"])-statistics.mean(delta)) < 1e-9
            results.append(delta)
        means = np.mean(results,axis=1)
        summary = next(r for r in aggregate if (r["round"],r["view_set"],r["cohort"],r["metric"])==
                       ("2",key,"all_seeds","lpips_vgg"))
        assert abs(means.mean()-float(summary["mean_delta"])) < 1e-9
        assert abs(means.std(ddof=1)-float(summary["sample_sd"])) < 1e-9
        checked[key] = np.asarray(results)
    return checked


def multiseed_figure(checked):
    fig, (left,right) = plt.subplots(1,2,figsize=(7.05,2.22), gridspec_kw={"width_ratios":[1,1.15]})
    fig.subplots_adjust(left=.105,right=.982,bottom=.23,top=.79,wspace=.37)
    left.set_title("A   Mean change by seed pair",loc="left",fontsize=9,weight="bold",pad=8)
    right.set_title("B   Change for individual views",loc="left",fontsize=9,weight="bold",pad=8)
    for i,(key,label,color,marker) in enumerate((("old","Held-out · 39 views",TEAL,"o"),
                                                ("development","Development · 24 views",BLUE,"s"))):
        deltas = checked[key]
        y = np.arange(4) + (i-.5)*.23
        left.scatter(deltas.mean(axis=1)*1000,y,color=color,marker=marker,s=28,edgecolor="white",linewidth=.4,zorder=3,label=label)
        d=np.sort(deltas.flatten()*1000)
        # Empirical CDF includes 4 correlated measurements per physical view.
        right.step(d, np.arange(1,len(d)+1)/len(d)*100, where="post",lw=1.5,color=color)
    left.set_yticks(np.arange(4),["2001/02","3001/02","4001/02","5001/02"])
    left.set_ylim(3.5,-.5);left.set_xlim(-16.6,.5)
    left.set_xticks([-16,-12,-8,-4,0])
    left.set_xlabel("Mean ΔLPIPS  (×10⁻³)")
    left.legend(loc="upper left",bbox_to_anchor=(.40,1.04),fontsize=6.5,frameon=False,handletextpad=.15)
    right.set_xlabel("Per-view ΔLPIPS  (×10⁻³)")
    right.set_ylabel("Cumulative share (%)")
    right.set_yticks([0,25,50,75,100]);right.set_ylim(0,103)
    right.text(.045,.91, "Lower LPIPS in\n156/156 held-out pairs\n95/96 development pairs",
               va="top",transform=right.transAxes,fontsize=7,color=INK)
    for ax in (left,right):
        ax.grid(axis="x", alpha=.30, linewidth=.5)
        ax.axvline(0, color="#596a78",lw=.8,ls="--")
        ax.spines[["top","right"]].set_visible(False)
        ax.tick_params(length=2.5,labelsize=7)
    finish(fig,"multiseed")


if __name__ == "__main__":
    paired_sets = verify()
    counts = {k:dict(pairs=v.size, improved=int((v<0).sum()),
                    mean=float(v.mean(axis=1).mean()), seed_sd=float(v.mean(axis=1).std(ddof=1)))
              for k,v in paired_sets.items()}
    assert [counts[k]["improved"] for k in ("old","development")] == [156,95]
    (PEER/"recheck_independent_validation.json").write_text(json.dumps(counts,indent=2))
    geometry_figure()
    multiseed_figure(paired_sets)

