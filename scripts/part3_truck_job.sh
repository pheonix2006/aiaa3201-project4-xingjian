#!/usr/bin/env bash
set -euo pipefail
project=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
snapshot="$project/runs/deps/part3_code/truck_v1"
(
    cd "$snapshot/scripts"
    sha256sum -c "$snapshot/SHA256SUMS"
)
exec bash "$snapshot/scripts/part3_truck_job.sh" "$snapshot/runs/${1##*/}" "$snapshot/runs/${2##*/}"
