#!/bin/bash
# Apply the managed settings as the owner of each interactive local account.
# Xsession repeats the write before the next LXQt login so live processes
# saving their previous configuration at logout cannot undo the update.
set -euo pipefail
cd /
uid_min=$(awk '$1 == "UID_MIN" {print $2; exit}' /etc/login.defs)
uid_max=$(awk '$1 == "UID_MAX" {print $2; exit}' /etc/login.defs)
while IFS=: read -r username _ uid _ _ home shell; do
    ((uid >= ${uid_min:-1000} && uid <= ${uid_max:-60000})) || continue
    [[ -d $home && $home != / && $shell != */nologin && $shell != */false ]] || continue
    printf 'Oppikone: työpöydän asetukset käyttäjälle %s\n' "$username"
    environment=(env -i HOME="$home" USER="$username" LOGNAME="$username"
        LANG=fi_FI.UTF-8 PATH=/usr/local/bin:/usr/bin:/bin:/usr/games)
    program=(/usr/bin/python3 -I -B /usr/local/lib/oppikone/desktop_defaults.py --prepare)
    if [[ -S /run/user/$uid/bus ]]; then
        runuser -u "$username" -- "${environment[@]}" XDG_RUNTIME_DIR="/run/user/$uid" \
            DBUS_SESSION_BUS_ADDRESS="unix:path=/run/user/$uid/bus" "${program[@]}" </dev/null
    else
        runuser -u "$username" -- "${environment[@]}" dbus-run-session -- "${program[@]}" </dev/null
    fi
done < /etc/passwd
