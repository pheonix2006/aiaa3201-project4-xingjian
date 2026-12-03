"""Freeze score-independent development views directly from the course archive."""
import argparse
import json
from pathlib import Path
from zipfile import ZipFile

from prepare_split import choose_views, frame_index, rgb_hash


parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("archive", type=Path, help="Course Project4.zip")
parser.add_argument("old_results", type=Path, help="Directory containing depth2_heldout.json and prior.json")
parser.add_argument("output", type=Path, help="Path for a new frozen-view manifest")
args = parser.parse_args()
old_results = args.old_results
scores = json.loads((old_results / 'depth2_heldout.json').read_text())
old = [row['name'] for row in scores['views']]
sparse = json.loads((old_results / 'prior.json').read_text())['registered_training_only']
assert (len(old), len(sparse)) == (39, 11)
with ZipFile(args.archive) as archive:
    calibrated = {row['image_name'] for row in json.loads(archive.read('DL3DV-2/cameras.json'))}
    hashes = {}
    for member in archive.namelist():
        if member.startswith('DL3DV-2/rgb/') and member.endswith('.png') and member.count('/') == 2:
            with archive.open(member) as image:
                hashes[Path(member).name] = rgb_hash(image, (256, 256))
assert set(old + sparse) <= calibrated & hashes.keys()
assert set(old).isdisjoint(sparse)
assert {hashes[x] for x in old}.isdisjoint({hashes[x] for x in sparse})
chosen, count = choose_views(calibrated & hashes.keys(), hashes, sparse, old)
record = {
    'archive': 'Project4.zip', 'scene': 'DL3DV-2', 'image_size': [256, 256],
    'archive_images': len(hashes), 'candidates': count,
    'old_rgb_sha256': {name: hashes[name] for name in old},
    'sparse_rgb_sha256': {name: hashes[name] for name in sparse},
    'development_rgb_sha256': dict(chosen),
    'nearest_sparse_frame_distance': {name: min(abs(frame_index(name) - frame_index(x)) for x in sparse) for name, _ in chosen},
}
with args.output.open("x", encoding="utf-8") as handle:
    json.dump(record, handle, indent=2)
print(f'{len(chosen)} frozen development views from {count} calibrated unique candidates among {len(hashes)} images')
print('Frame distance to nearest sparse input:', list(record['nearest_sparse_frame_distance'].values()))
