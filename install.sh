#!/bin/bash
set -euo pipefail

cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
repo=$PWD
dry_run=false
mode=install
reset_user=
local_only=false
original_args=("$@")

usage() {
    cat <<'HELP'
Käyttö: ./install.sh [--dry-run] [--local] [--update | --reset-progress USER]
       ./install.sh --help

Asenna tai päivitä Oppikone Debian 13:ssa.
--dry-run              Näytä suunnitellut komennot suorittamatta niitä.
--update               Päivitä olemassa oleva asennus GitHubista.
--local                Käytä tämän hakemiston lähdekoodia ilman GitHub-yhteyttä.
--reset-progress USER  Varmuuskopioi tietokanta ja nollaa vain käyttäjän USER edistyminen.
HELP
}

while (($#)); do
    case "$1" in
        --dry-run) dry_run=true ;;
        --local) local_only=true ;;
        --update)
            [[ $mode == install ]] || { usage >&2; exit 2; }
            mode=update
            ;;
        --reset-progress)
            [[ $mode == install && ${2:-} =~ ^[a-z][a-z0-9_-]*$ ]] ||
                { usage >&2; exit 2; }
            mode=reset
            reset_user=$2
            shift
            ;;
        --help) usage; exit 0 ;;
        *) usage >&2; exit 2 ;;
    esac
    shift
done

die() { printf '%s\n' "$*" >&2; exit 1; }

run() {
    if "$dry_run"; then
        printf '  '
        printf '%q ' "$@"
        printf '\n'
    else
        "$@"
    fi
}

# The standalone launcher downloads the latest revision. Its fresh checkout
# invokes this script with --local, so the installation runs exactly once.
if ! "$local_only" && [[ $mode != reset && -x $repo/install ]]; then
    exec "$repo/install" "${original_args[@]}"
fi

installed_state=/var/lib/oppikone
installed_program=/usr/local/lib/oppikone/progress.py

if ! "$dry_run"; then
    [[ $EUID == 0 ]] || die 'Suorita sudo-komennolla Debian 13:ssa.'
    . /etc/os-release
    [[ $ID == debian && $VERSION_ID == 13 ]] || die 'Asennus vaatii Debian 13:n.'
    [[ -d /run/systemd/system ]] || die 'Käynnistä kohdejärjestelmä systemd:llä ennen asennusta.'
    exec 9>/run/lock/oppikone-install.lock
    flock -n 9 || die 'Oppikoneen asennus on jo käynnissä.'
    if [[ $mode != install && ! -f $installed_state/progress.sqlite3 ]]; then
        die 'Asenna Oppikone ennen tämän toiminnon käyttöä.'
    fi
fi

if [[ $mode == reset ]]; then
    run runuser -u oppikone-service -- python3 "$installed_program" "$installed_state" reset "$reset_user"
    exit
fi

source installer/modules/packages.sh
source installer/modules/desktop.sh
source installer/modules/accounts.sh
source installer/modules/progress.sh

check_accounts
check_desktop
install_packages
configure_desktop
configure_accounts
install_progress
install_learning_desktop
