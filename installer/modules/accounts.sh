# These generic names are stable across reinstalls. The installer only adopts
# accounts already marked with the matching Oppikone role group.
family_accounts=(oppilapsi1 oppilapsi2)
family_roles=(oppikone-child oppikone-child)
retired_parents=(oppivanhempi1 oppivanhempi2)

check_accounts() {
    local index username group
    for index in "${!family_accounts[@]}"; do
        username=${family_accounts[index]}
        group=${family_roles[index]}
        if getent passwd "$username" >/dev/null &&
            ! id -nG "$username" | tr ' ' '\n' | grep -Fxq "$group"; then
            if "$dry_run"; then
                printf 'Käyttäjätunnus on jo käytössä: %s\n' "$username"
            else
                die "Käyttäjätunnus $username ei kuulu odotettuun ryhmään $group."
            fi
        fi
    done
}

configure_accounts() {
    local index username group
    if ! getent group oppikone-child >/dev/null; then
        run groupadd --system oppikone-child
    fi
    for index in "${!family_accounts[@]}"; do
        username=${family_accounts[index]}
        group=${family_roles[index]}
        if ! getent passwd "$username" >/dev/null; then
            run useradd --create-home --user-group --shell /bin/bash --groups "$group" "$username"
        else
            # Child accounts are standard users even if a previous local
            # configuration accidentally granted administrative privileges.
            for group in sudo admin wheel root disk docker lxd incus-admin libvirt netdev; do
                if id -nG "$username" | tr ' ' '\n' | grep -Fxq "$group"; then
                    run gpasswd -d "$username" "$group"
                fi
            done
        fi
    done
    retire_parent_accounts
}

retire_parent_accounts() {
    local username home archive
    for username in "${retired_parents[@]}"; do
        getent passwd "$username" >/dev/null || continue
        if ! id -nG "$username" | tr ' ' '\n' | grep -Fxq oppikone-parent; then
            die "Käyttäjätunnus $username ei ole Oppikoneen vanhempaintunnus."
        fi
        home=$(getent passwd "$username" | cut -d: -f6)
        run usermod --lock --expiredate 1970-01-02 "$username"
        if loginctl show-user "$username" >/dev/null 2>&1; then
            run loginctl terminate-user "$username"
        fi
        # Preserve the old account's files under a root-only directory. The
        # archive remains inaccessible even if the numeric UID is later reused.
        if [[ $home == "/home/$username" && -d $home && ! -L $home ]]; then
            archive="/var/backups/oppikone-retired-users/$username-$(date -u +%Y%m%dT%H%M%SZ)"
            run install -d -m 0700 /var/backups/oppikone-retired-users "$archive"
            run mv -T -- "$home" "$archive/home"
        fi
        run userdel "$username"
    done
}
