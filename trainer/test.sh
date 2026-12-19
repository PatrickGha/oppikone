#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
work=$(mktemp -d)
trap 'rm -rf -- "$work"' EXIT
export XDG_STATE_HOME="$work/state"
./build.sh "$work/app"
app="$work/app/koodipaja"
[[ -f "$work/app/theme.tcl" ]]
[[ $("$app" lessons | wc -l) == 926 ]]
[[ $("$app" lessons | sed -n '1p') == 101001 ]]
[[ $(sqlite3 "$work/app/curriculum.sqlite3" 'SELECT count(*) FROM sections') == 64 ]]
[[ $(sqlite3 "$work/app/curriculum.sqlite3" "SELECT count(*) FROM typing_books WHERE language='fi'") == 37 ]]
[[ $(sqlite3 "$work/app/curriculum.sqlite3" "SELECT count(*) FROM typing_books WHERE language='us'") == 44 ]]
[[ $(sqlite3 "$work/app/curriculum.sqlite3" 'SELECT count(*) FROM typing_passages') -gt 150000 ]]
book_before=$(sqlite3 "$work/app/curriculum.sqlite3" 'SELECT text FROM typing_passages WHERE book_id=15643 AND position=0')
[[ $(echo 'print("Hei!")' | "$app" check 101001) == $'pass\n\nHei!' ]]
[[ $(printf 'sana = input()\nprint(sana)\n' | "$app" check 102001) == $'pass\n\nAada' ]]
[[ $(printf 'with open("tieto.txt", encoding="utf-8") as tiedosto:\n    print(tiedosto.read().strip())\n' | "$app" check 601001) == $'pass\n\nHei' ]]
[[ $(printf 'with open("tulos.txt", "w", encoding="utf-8") as tiedosto:\n    tiedosto.write("Hei\\n")\nprint("Valmis")\n' | "$app" check 602001) == $'pass\n\nValmis' ]]
[[ $(printf 'import laskut\nprint(laskut.tuplaa(3))\n' | "$app" check 705001) == $'pass\n\n6' ]]
[[ $(echo 'print(7+8)' | "$app" run 5) == $'ok\n15' ]]
[[ $("$app" completed) == "" ]]
[[ $(echo 'print(7+8)' | "$app" check 5) == $'pass\n\n15' ]]
[[ $("$app" completed) == "" ]]
[[ $("$app" reviews) == "" ]]
[[ $(echo 'print(15)' | "$app" check 5) == $'retry\nPuuttuu: +.\n15' ]]
[[ $(echo 'print(1)' | "$app" check 5) == retry* ]]
[[ $(echo 'print(' | "$app" run 5) == *SyntaxError* ]]
[[ $(echo 'while True: pass' | "$app" run 5) == *'Suoritusaika loppui.'* ]]
[[ $(echo 'print("x"*100000)' | "$app" run 5) == *'Tuloste on liian pitkä.'* ]]
[[ $(printf 'def kertolasku(a, b):\n    return a*b\nprint(kertolasku(5, 10))\n' | "$app" check 6) == $'pass\n\n50' ]]
[[ $(echo 'print(50)' | "$app" check 6) == retry* ]]
[[ $(printf 'for luku in range(1, 4):\n    print(luku)\n' | "$app" check 7) == $'pass\n\n1\n2\n3' ]]
[[ $("$app" intervals 5) == "1200|86400" ]]
"$app" rate 5 hard
"$app" rate 6 easy
[[ $("$app" completed | sort) == $'5\n6' ]]
state="$XDG_STATE_HOME/oppikone/trainer.sqlite3"
[[ $(sqlite3 "$state" 'SELECT interval_seconds FROM reviews ORDER BY id') == $'1200\n86400' ]]
[[ $(sqlite3 "$state" 'SELECT count(*) FROM reviews WHERE due > unixepoch()') == 2 ]]
"$app" rate 6 easy
[[ $(sqlite3 "$state" 'SELECT interval_seconds FROM reviews WHERE id=6') == 86400 ]]
# Easy → hard → easy → easy: verify the preview and each recorded delay.
for row in 'hard 7200 172800' 'easy 3600 86400' 'easy 7200 172800'; do
    read -r rating hard easy <<< "$row"
    sqlite3 "$state" 'UPDATE reviews SET due=unixepoch()-1 WHERE id=6'
    [[ $("$app" intervals 6) == "$hard|$easy" ]]
    "$app" rate 6 "$rating"
    expected=$easy
    [[ $rating != hard ]] || expected=$hard
    [[ $(sqlite3 "$state" 'SELECT interval_seconds FROM reviews WHERE id=6') == "$expected" ]]
done
[[ $(XDG_STATE_HOME="$work/other" "$app" reviews) == "" ]]
[[ $("$app" assisted 7) == 0 ]]
[[ $("$app" assist 7) == 1 ]]
[[ $("$app" assisted 7) == 1 ]]
"$app" rate 7 easy
[[ $(sqlite3 "$state" 'SELECT interval_seconds FROM reviews WHERE id=7') == 1200 ]]
[[ $("$app" assisted 7) == 0 ]]
"$app" setting mode hard
"$app" setting theme light
"$app" setting warning today
[[ $("$app" settings | sort) == $'mode|hard\ntheme|light\nwarning|today' ]]
sqlite3 "$state" "UPDATE settings SET value='today:2000-01-01' WHERE key='warning'"
[[ $("$app" settings | sort) == $'mode|hard\ntheme|light\nwarning|always' ]]
"$app" setting warning never
[[ $("$app" settings | sort) == $'mode|hard\ntheme|light\nwarning|never' ]]
[[ $(XDG_STATE_HOME="$work/other" "$app" settings) == "" ]]
# Updating the installed curriculum from the checkout preserves learner state.
reviews_before=$("$app" reviews)
settings_before=$("$app" settings)
./build.sh "$work/app"
[[ $("$app" lessons | wc -l) == 926 ]]
[[ $("$app" reviews) == "$reviews_before" ]]
[[ $(sqlite3 "$work/app/curriculum.sqlite3" 'SELECT text FROM typing_passages WHERE book_id=15643 AND position=0') == "$book_before" ]]
[[ $("$app" settings) == "$settings_before" ]]
[[ $("$app" completed | sort) == $'5\n6\n7' ]]
echo "Trainer smoke and update tests passed."
