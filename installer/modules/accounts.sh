# The selected login names are stored outside the source tree. Existing
# Oppikone child accounts are adopted when an older installation is updated.
children_config=/etc/oppikone/children.conf
family_accounts=()
family_roles=(oppikone-child oppikone-child)
retired_parents=(oppivanhempi1 oppivanhempi2)

valid_child_username() {
    local username=$1
    [[ $username =~ ^[a-z][a-z0-9_-]{0,30}$ ]] || return 1
    case $username in root|ville|oppikone-service|oppivanhempi1|oppivanhempi2) return 1 ;; esac
    if getent passwd "$username" >/dev/null; then
        id -nG "$username" | tr ' ' '\n' | grep -Fxq oppikone-child
    else
        ! getent group "$username" >/dev/null
    fi
}

resolve_child_accounts() {
    local members username
    if [[ -f $children_config ]]; then
        mapfile -t family_accounts < "$children_config"
    else
        # Older installations have the child names in the existing role group.
        members=$(getent group oppikone-child | cut -d: -f4 || true)
        if [[ -n $members ]]; then
            IFS=',' read -r -a family_accounts <<< "$members"
        fi
        if "$dry_run"; then
            # Preview a fresh install without asking for names or writing them.
            for username in oppilapsi1 oppilapsi2; do
                if ((${#family_accounts[@]} < 2)) && [[ " ${family_accounts[*]} " != *" $username "* ]]; then
                    family_accounts+=("$username")
                fi
            done
        else
            while ((${#family_accounts[@]} < 2)); do
                [[ -t 0 ]] || die 'Anna lasten käyttäjätunnukset suorittamalla sudo ./install päätteessä.'
                read -r -p "Lapsen $((${#family_accounts[@]} + 1)) käyttäjätunnus: " username || die 'Käyttäjätunnuksen syöttö keskeytettiin.'
                if valid_child_username "$username" && [[ " ${family_accounts[*]} " != *" $username "* ]]; then
                    family_accounts+=("$username")
                else
                    printf '%s\n' 'Valitse vapaa, yksilöllinen käyttäjätunnus, jossa on pienet aakkoset, numerot, _ tai -.' >&2
                fi
            done
        fi
    fi
    [[ ${#family_accounts[@]} == 2 && ${family_accounts[0]} != "${family_accounts[1]}" ]] ||
        die 'Oppikone tarvitsee kaksi eri lasten käyttäjätunnusta.'
    for username in "${family_accounts[@]}"; do
        valid_child_username "$username" || die "Virheellinen tai varattu käyttäjätunnus: $username"
    done
}

save_child_accounts() {
    if [[ ! -f $children_config ]]; then
        run install -d -m 0755 "$(dirname "$children_config")"
        run bash -c 'printf "%s\n" "$2" "$3" > "$1.new" && chmod 0644 "$1.new" && mv -fT "$1.new" "$1"' _ \
            "$children_config" "${family_accounts[@]}"
    fi
}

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
