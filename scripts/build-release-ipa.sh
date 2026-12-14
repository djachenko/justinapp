#!/usr/bin/env bash
set -euo pipefail

output_dir=${1:?Missing output directory}
version=${2:?Missing release version}

VERSION="$version" scripts/build-ipa.sh "$output_dir"
python3 scripts/validate_ipa.py "$output_dir/JustinApp.ipa" "$version"
python3 scripts/altstore_metadata.py "$output_dir/JustinApp.ipa" "$output_dir/altstore.json" --entitlements scripts/altstore-entitlements.json
