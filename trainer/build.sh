#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
destination=${1:?Supply an absolute installation directory}
[[ $destination = /* ]]
build=$(mktemp -d)
trap 'rm -rf -- "$build"' EXIT
rustc --edition=2021 -C opt-level=s -C strip=symbols src/main.rs -o "$build/koodipaja"
sqlite3 -batch -bail "$build/curriculum.sqlite3" < curriculum.sql
install -d -m 0755 "$destination"
install -m 0644 "$build/curriculum.sqlite3" trainer.tcl "$destination/"
install -m 0755 "$build/koodipaja" "$destination/"
