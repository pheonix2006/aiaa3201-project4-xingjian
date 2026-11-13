"""Reuse the saved i3dgs driver with personal paths and reconstruction diagnostics."""
import json
from pathlib import Path
import sys
from collections import Counter

root = Path(__file__).resolve().parents[1]
run = Path(sys.argv[sys.argv.index("-m") + 1])
source = (root / "baseline/teammate/smoke_driver.py").read_text()
source = source.replace("root = Path('/hpc/home/aiaa3201_001/aiaa3201_phase2')", f"root = Path({str(root)!r})")
source = source.replace("os.chdir(root / 'src/i3dgs')", "os.chdir(out_dir)")
source = source.replace("start = time.perf_counter()", "install_diagnostics(ReconstructionTask)\nstart = time.perf_counter()")
source = source.replace("'gpu': torch.cuda.get_device_name(0)", "'torch_peak_reserved_gib':torch.cuda.max_memory_reserved()/1024**3,\n          'gpu': torch.cuda.get_device_name(0)")
events = {"bootstrap": [], "incremental_outcomes": {}, "status": "failed"}
counts = Counter()


def install_diagnostics(task):
    original_bootstrap = task._process_bootstrap_frame
    original_incremental = task.incremental_recons

    def bootstrap(self, image, info, desc_kpts, vpr_feature, frameID, pbar):
        pending = self._recon_bootstrap_keyframe_dicts is not None
        result = original_bootstrap(self, image, info, desc_kpts, vpr_feature, frameID, pbar)
        if pending and self._recon_bootstrap_keyframe_dicts is None:
            events["bootstrap"].append({"input_index": frameID, "image": info["name"],
                                        "keyframes": len(self.scene_model.keyframes)})
        return result

    def incremental(self, *args, **kwargs):
        result = original_incremental(self, *args, **kwargs)
        counts["accepted" if result[0] else str(result[1])] += 1
        return result

    task._process_bootstrap_frame = bootstrap
    task.incremental_recons = incremental


try:
    exec(compile(source, "personal_smoke_driver.py", "exec"),
         {"__name__": "__main__", "out_dir": run, "install_diagnostics": install_diagnostics})
    events["status"] = "completed"
except BaseException as exc:
    events["error"] = f"{type(exc).__name__}: {exc}"
    raise
finally:
    events["incremental_outcomes"] = dict(counts)
    (run / "reconstruction_diagnostics.json").write_text(json.dumps(events, indent=2) + "\n")
