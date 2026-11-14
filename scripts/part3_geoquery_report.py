"""Verify two complete rounds and summarize the predeclared holdout comparisons."""

import argparse
import csv
import hashlib
import json
from math import isfinite
from pathlib import Path
from statistics import mean

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image


STAGES = ("base", "control1", "control2", "direct1", "direct2", "weighted1", "weighted2")
METRICS = ("psnr", "ssim", "lpips_vgg")


def read(path):
    return json.loads(path.read_text())


def save_csv(path, rows):
    with path.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def verify_png(path, size):
    with Image.open(path) as image:
        image.load()
        assert image.size == size, path


def score_rows(path, manifest):
    summary = read(path / "heldout.json")
    names = manifest["test"]
    assert summary["test_count"] == len(names)
    assert [row["name"] for row in summary["views"]] == names
    assert {p.name for p in (path / "heldout").glob("*.png")} == set(names)
    for row in summary["views"]:
        assert all(isfinite(row[k]) for k in METRICS)
        verify_png(path / "heldout" / row["name"], tuple(manifest["image_size"]))
    return summary


def verify_generated(path, manifest):
    geometry = read(path / "views.json")
    results = read(path / "generation.json")
    assert geometry["input_sparse_names"] == manifest["sparse"]
    assert len(results["views"]) == len(geometry["views"]) > 0
    for v, measure in zip(geometry["views"], results["views"]):
        assert v["name"] == measure["name"] and measure["mean_abs_rgb_change"] > 0
        assert v["reference_name"] in geometry["registered_real_names"]
        assert all(name in manifest["sparse"] for name in v["pair_names"])
        assert 0 < measure["geoquery_correspondence_fraction"] <= 1
        verify_png(path / "generated" / (v["name"] + ".png"), tuple(manifest["image_size"]))
    return geometry, results


def plot_metrics(output, scenes, summaries):
    figure, axes = plt.subplots(len(scenes), 3, figsize=(10, 2.75 * len(scenes)), squeeze=False, constrained_layout=True)
    for row, scene in enumerate(scenes):
        scores = summaries[scene]["scores"]
        for col, (metric, label) in enumerate(zip(METRICS, ("PSNR (dB)", "SSIM", "LPIPS-VGG"))):
            ax = axes[row, col]
            for arm, name in (("control", "Real only"), ("direct", "Direct"), ("weighted", "Weighted")):
                label_set = ["base", arm + "1", arm + "2"]
                ax.plot(range(3), [scores[stage]["means"][metric] for stage in label_set], marker="o", label=name)
            ax.set_xticks(range(3))
            ax.set_xticklabels(["Sparse", "Round 1", "Round 2"])
            ax.set_title(scene + " · " + label)
            ax.grid(alpha=.2)
    axes[0, 0].legend(frameon=False)
    figure.savefig(output / "metrics_by_round.png", dpi=150)
    plt.close(figure)


def montage(output, scene, run, manifest):
    tests = manifest["test"]
    names = (tests[0], tests[len(tests) // 2], tests[-1])
    figure, axes = plt.subplots(3, 7, figsize=(13, 5.6), constrained_layout=True)
    for row, name in enumerate(names):
        for col, stage in enumerate(STAGES):
            ax = axes[row, col]
            with Image.open(run / stage / "heldout" / name) as im:
                ax.imshow(im)
            ax.set_xticks([])
            ax.set_yticks([])
            for spine in ax.spines.values():
                spine.set_visible(False)
            if row == 0:
                ax.set_title(stage)
            if col == 0:
                ax.set_ylabel(name, rotation=0, ha="right")
    figure.savefig(output / f"{scene}_heldout.jpg", dpi=135)
    plt.close(figure)


def generation_montage(output, scene, run):
    figure, axes = plt.subplots(2, 3, figsize=(6, 4), constrained_layout=True)
    for row, (generation, fit) in enumerate((("generation1", "weighted1"), ("weighted_generation2", "weighted2"))):
        batch = run / generation
        first = read(batch / "views.json")["views"][0]
        stem = first["name"]
        files = (batch / first["render"], batch / "generated" / (stem + ".png"), run / fit / (stem + "_confidence.png"))
        for col, (path, label) in enumerate(zip(files, ("3D render", "GeoQuery", "Confidence"))):
            ax = axes[row, col]
            with Image.open(path) as im:
                ax.imshow(im, cmap="gray", vmin=0, vmax=255)
            ax.set_xticks([])
            ax.set_yticks([])
            if row == 0:
                ax.set_title(label)
            if col == 0:
                ax.set_ylabel(f"Round {row + 1}")
    figure.savefig(output / f"{scene}_generation.jpg", dpi=135)
    plt.close(figure)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path)
    parser.add_argument("scene_runs", nargs="+", help="Map each scene to a frozen run as scene=directory")
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    cases = dict(arg.split("=", 1) for arg in args.scene_runs)
    args.output.mkdir()
    scores, per_view, comparisons, resources, details = [], [], [], [], {}
    for scene, folder in cases.items():
        run = Path(folder).resolve()
        split = root / f"runs/part2_{scene}_split_v1"
        manifest = read(split / "split.json")
        protocol = read(run / "protocol.json")
        budget = protocol["updates_per_round"]
        arms = {}
        generated = {}
        for key in ("generation1", "direct_generation2", "weighted_generation2"):
            geometry, record = verify_generated(run / key, manifest)
            generated[key] = {"geometry": geometry, "inference": record}
            resources.append({"scene": scene, "stage": key, "kind": "generation",
                              "seconds": record["process_seconds"], "forward_seconds": sum(x["forward_seconds"] for x in record["views"]),
                              "allocated_gib": record["allocated_gib"], "reserved_gib": record["reserved_gib"]})
        initial_views = generated["generation1"]["geometry"]["views"]
        for round2 in ("direct_generation2", "weighted_generation2"):
            fresh_views = generated[round2]["geometry"]["views"]
            assert [v["target_c2w"] for v in initial_views] == [v["target_c2w"] for v in fresh_views]
            changed = [new["name"] for orig, new in zip(initial_views, fresh_views)
                       if hashlib.sha256((run / "generation1" / orig["render"]).read_bytes()).digest()
                       != hashlib.sha256((run / round2 / new["render"]).read_bytes()).digest()]
            assert changed, f"{scene} {round2} did not re-render a changed 3D scene"
            generated[round2]["changed_render_names"] = changed
        base_poses = read(run / "base/metadata.json")["keyframes"]
        evaluations = {stage: score_rows(run / stage, manifest) for stage in STAGES}
        for stage in STAGES:
            summary = evaluations[stage]
            assert read(run / stage / "metadata.json")["keyframes"] == base_poses
            scores.append({"scene": scene, "stage": stage, "sparse_inputs": len(manifest["sparse"]),
                           "real_registered": len(base_poses), "holdout_views": len(manifest["test"]),
                           "gaussian_updates": 2000 + budget * (0 if stage == "base" else int(stage[-1])),
                           **{metric: summary["means"][metric] for metric in METRICS}})
            per_view.extend({"scene": scene, "stage": stage, "name": row["name"],
                             **{metric: row[metric] for metric in METRICS}} for row in summary["views"])
            if stage == "base":
                continue
            fit = read(run / stage / "fit.json")
            assert fit["updates"] == budget
            assert sum(sum(x.values()) for x in fit["draws"].values()) == budget
            assert (not fit["draws"]["pseudo"]) == stage.startswith("control")
            assert max(fit["mean_absolute_xyz_change"], fit["mean_absolute_dc_change"]) > 0
            arms[stage] = fit
            resources.append({"scene": scene, "stage": stage, "kind": "reconstruction",
                              "seconds": fit["seconds"], "forward_seconds": "",
                              "allocated_gib": fit["peak_allocated_gib"], "reserved_gib": fit["peak_reserved_gib"]})
        for left, right in (("control2", "base"), ("direct1", "control1"), ("weighted1", "control1"),
                            ("direct2", "control2"), ("weighted2", "control2"), ("weighted2", "direct2"),
                            ("direct2", "direct1"), ("weighted2", "weighted1")):
            row = {"scene": scene, "new": left, "old": right}
            for metric in METRICS:
                changes = [a[metric] - b[metric] for a, b in zip(evaluations[left]["views"], evaluations[right]["views"])]
                row[f"delta_{metric}"] = mean(changes)
                row[f"improved_{metric}"] = sum((x < 0 if metric == "lpips_vgg" else x > 0) for x in changes)
            comparisons.append(row)
        details[scene] = {"scores": evaluations, "fit": arms, "generated": generated}
        montage(args.output, scene, run, manifest)
        generation_montage(args.output, scene, run)
    save_csv(args.output / "scores.csv", scores)
    save_csv(args.output / "heldout_per_view.csv", per_view)
    save_csv(args.output / "paired_comparisons.csv", comparisons)
    save_csv(args.output / "resources.csv", resources)
    plot_metrics(args.output, list(cases), details)
    (args.output / "summary.json").write_text(json.dumps({"scenes": details, "verified_heldout_renders": len(per_view)},
                                                         indent=2, allow_nan=False) + "\n")


if __name__ == "__main__":
    main()
