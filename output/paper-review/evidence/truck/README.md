# Truck geometric densification

The paired experiment used nine sparse images, eight registered cameras and the original 32 withheld views. Both branches started from the same 2,000-update, 58,090-Gaussian checkpoint. Both made 500 real primary and 150 real auxiliary draws per round with matched draws and seeds 2001 and 2002. The depth term was applied every five steps with coefficient 0.05. Only the Seeded branch inserted cross-view-supported points. Round 2 used its branch's own Round 1 model.

| Condition | PSNR (dB) | SSIM | LPIPS |
|---|---:|---:|---:|
| Start | 11.28022 | 0.252459 | 0.626011 |
| Depth, Round 1 | 11.18109 | 0.247982 | 0.623484 |
| Seeded, Round 1 | 11.15492 | 0.246767 | 0.621883 |
| Depth, Round 2 | 11.20815 | 0.244461 | 0.622409 |
| Seeded, Round 2 | 11.18982 | 0.242444 | 0.620231 |

Seeded minus Depth at Round 2 gave −0.01833 dB PSNR, −0.002017 SSIM and −0.002177 LPIPS. Ten, seven and twenty-two of the 32 views improved on those respective metrics. Counts grew by 4,096 in each round, from 58,090 to 62,186 and then 66,282. The small mean gain in perceptual similarity coexists with poorer pixel and structure scores. The preselected middle view still contains overlapping geometry obscuring the truck. The experiment uses one pair of optimization seeds.

## Runtime and provenance

The A30 queue had 20 waiting jobs and zero running when its only two hosts reported no schedulable GPU. Job 30896 was paused while queued, then cancelled after migration to avoid duplicate work. Its scheduler status is EXIT with zero execution CPU time. CPU-only job 30901 staged 3.44 GB of compressed runtime and input artifacts.

One NVIDIA GeForce RTX 4070 Laptop GPU under WSL Ubuntu 24.04 performed all branch training and scoring with the original PyTorch 2.7.1+cu118 Linux environment, geometry code, sparse checkpoint, frozen evaluation split and weights. Only resource paths in geometry_prior.py and eval_audited.py were relocated. The complete runner and original and relocated source are in protocol/. For the device preflight, independent evaluation used two training-side RGBs. It took 43.87 seconds and included depth prior generation. The formal 151.38-second run reused that unchanged prior, trained four checkpoints and scored all five states including the common start on the 4070. The historical A30 start had exactly the same mean PSNR and SSIM and a mean LPIPS 0.00000352 lower.

scores.csv, paired.csv and heldout_per_view.csv contain the full statistics. check_result.py validates the split, camera membership, fixed-budget sample counts and paired updates, and recomputes the scores and figures. The archived raw 32-view outputs per state were decoded and checked in WSL. The slim evidence includes per-view numeric scores and the first/middle/last display frames. The five scored models and all native outputs reside in the private WSL project under ~/cv-truck-20261125/project/runs/truck_geometry_20261125. See scheduler/ for wall times and allocation records.

truck_fixed.pdf compares the same three cameras in their original aspect ratio. In truck_points.pdf the two panels use the same projection onto the dominant plane of the registered training-camera trajectory and the same viewport. Orange is each round's actual Gaussian insertions before fitting, identified by exact XYZ differences against its immediate parent PLY, and gray is a deterministic sample of the common start. Points outside the viewport do not indicate missing surfaces. The per-round insertion coordinates are in point_positions.npz.

The compact artifact archive SHA-256 is 265f9f229d02c75e3b7d58384ad86e3da5539a26d73554f47860e1d939a031f9.
