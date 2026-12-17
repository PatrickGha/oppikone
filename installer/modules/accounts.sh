# These generic names are stable across reinstalls. The installer only adopts
# accounts already marked with the matching Oppikone role group.
family_accounts=(oppilapsi1 oppilapsi2 oppivanhempi1 oppivanhempi2)
family_roles=(oppikone-child oppikone-child oppikone-parent oppikone-parent)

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
    for group in oppikone-child oppikone-parent; do
        if ! getent group "$group" >/dev/null; then
            run groupadd --system "$group"
        fi
    done
    for index in "${!family_accounts[@]}"; do
        username=${family_accounts[index]}
        group=${family_roles[index]}
        if ! getent passwd "$username" >/dev/null; then
            run useradd --create-home --user-group --shell /bin/bash --groups "$group" "$username"
        fi
    done
}
