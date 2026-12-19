#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
destination=${1:?Supply an absolute installation directory}
[[ $destination = /* ]]
build=$(mktemp -d)
trap 'rm -rf -- "$build"' EXIT
"${RUSTC:-rustc}" --edition=2021 -C opt-level=s -C strip=symbols src/main.rs -o "$build/koodipaja"
python3 -B build_curriculum.py "$build/curriculum.sqlite3"
install -d -m 0755 "$destination"
install -m 0644 trainer.tcl theme.tcl "$destination/"
# Replace the database atomically so concurrent read-only sessions see a complete copy.
install -m 0644 "$build/curriculum.sqlite3" "$destination/curriculum.sqlite3.new"
mv -f "$destination/curriculum.sqlite3.new" "$destination/curriculum.sqlite3"
install -m 0755 "$build/koodipaja" "$destination/"
