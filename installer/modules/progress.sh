install_progress() {
    local index file username gid sudo_gid sudo_members
    local -a profiles=()
    for index in "${!family_accounts[@]}"; do
        profiles+=("${family_accounts[index]}=${family_roles[index]#oppikone-}")
    done

    # Existing maintenance administrators may use the writing trainer too.
    # Their app-level parent role does not change any Linux account or group.
    IFS=: read -r _ _ sudo_gid sudo_members <<< "$(getent group sudo || true)"
    if [[ -n $sudo_gid ]]; then
        while IFS=: read -r username _ _ gid _; do
            if [[ $username != root && ( $gid == "$sudo_gid" || ,$sudo_members, == *",$username,"* ) ]]; then
                if [[ " ${family_accounts[*]} " != *" $username "* ]]; then
                    profiles+=("$username=parent")
                fi
            fi
        done < <(getent passwd)
    fi

    if ! getent passwd oppikone-service >/dev/null; then
        run useradd --system --user-group --home-dir "$installed_state" \
            --no-create-home --shell /usr/sbin/nologin oppikone-service
    elif [[ $(getent passwd oppikone-service | cut -d: -f6-7) != "$installed_state:/usr/sbin/nologin" ||
            $(id -gn oppikone-service) != oppikone-service ]]; then
        die 'Olemassa olevan oppikone-service-tunnuksen asetukset poikkeavat odotetusta.'
    fi

    run install -d -m 0755 /usr/local/lib/oppikone
    run install -d -m 0700 -o oppikone-service -g oppikone-service "$installed_state"
    for file in "$installed_state"/progress.sqlite3{,-journal,-wal,-shm}; do
        if [[ -f $file ]]; then
            run chown --no-dereference oppikone-service:oppikone-service "$file"
        fi
    done
    run install -m 0644 "$repo/src/oppikone/progress.py" "$installed_program"
    run runuser -u oppikone-service -- python3 "$installed_program" "$installed_state" init "${profiles[@]}"
    run install -m 0644 "$repo"/src/oppikone/{lessons,service,app,typing_keyboard,typing_corpus,typing_settings,typing_dialog,learning}.py /usr/local/lib/oppikone

    run install -d -m 0755 /usr/local/share/applications /etc/xdg/autostart
    run install -m 0644 "$repo/installer/desktop/kisakirjoittaja.desktop" /usr/local/share/applications/
    run install -m 0644 "$repo/installer/desktop/kisakirjoittaja-autostart.desktop" /etc/xdg/autostart/
    run rm -f /usr/local/share/applications/oppikone.desktop /etc/xdg/autostart/oppikone-autostart.desktop
    run install -m 0644 "$repo/installer/systemd/oppikone.service" /etc/systemd/system/
    run systemctl daemon-reload
    run systemctl enable oppikone.service
    run systemctl restart oppikone.service
}
