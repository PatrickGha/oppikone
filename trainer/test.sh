#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
work=$(mktemp -d)
trap 'rm -rf -- "$work"' EXIT
export XDG_STATE_HOME="$work/state"
./build.sh "$work/app"
app="$work/app/koodipaja"
[[ $("$app" lessons | wc -l) == 4 ]]
[[ $(echo 'print(1+2)' | "$app" run 2) == $'pass\n3' ]]
[[ $("$app" completed) == 2 ]]
[[ $(echo 'print(1)' | "$app" run 2) == $'retry\n1' ]]
[[ $(echo 'print(' | "$app" run 2) == *SyntaxError* ]]
[[ $(echo 'while True: pass' | "$app" run 2) == *'Suoritusaika loppui.'* ]]
[[ $(echo 'print("x"*100000)' | "$app" run 2) == *'Tuloste on liian pitkä.'* ]]
[[ $(XDG_STATE_HOME="$work/other" "$app" completed) == "" ]]
echo "Trainer smoke tests passed."
