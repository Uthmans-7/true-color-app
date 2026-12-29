#!/usr/bin/env bash
# Download the research code and clothes photos used by the experiments.
# They are kept out of this repo because most have their own licenses.
set -euo pipefail

root="$(cd "$(dirname "$0")/.." && pwd)"
mkdir -p "$root/third_party" "$root/data"

fetch() {
  local url="$1" target="$2"
  if [ -d "$target" ]; then
    echo "Already there: $target"
  else
    git clone --depth 1 "$url" "$target"
  fi
}

fetch https://github.com/mahmoudnafifi/WB_sRGB "$root/third_party/WB_sRGB"
fetch https://github.com/mahmoudnafifi/Deep_White_Balance \
  "$root/third_party/Deep_White_Balance"
fetch https://github.com/mahmoudnafifi/WB_color_augmenter \
  "$root/third_party/WB_color_augmenter"
fetch https://github.com/alexeygrigorev/clothing-dataset-small \
  "$root/data/clothes"
