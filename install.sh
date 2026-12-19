#!/bin/bash
set -euo pipefail

cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
repo=$PWD
dry_run=false
mode=install
reset_user=
games_profile=
games_chess=

usage() {
    cat <<'HELP'
Käyttö: ./install.sh [--dry-run] [--local] [--update | --reset-progress USER]
       ./install.sh [--games=none|light|retro|full] [--chess|--no-chess]
       ./install.sh --help

Asenna tai päivitä Oppikone Debian 13:ssa.
--dry-run              Näytä suunnitellut komennot suorittamatta niitä.
--update               Päivitä olemassa oleva asennus tästä lähdekoodista.
--local                Käytä tämän hakemiston lähdekoodia ilman GitHub-yhteyttä.
--reset-progress USER  Varmuuskopioi tietokanta ja nollaa vain käyttäjän USER edistyminen.
--games=none|light|retro|full  Valitse pelipaketti (oletus light, valinta säilyy).
--chess / --no-chess    Valitse valinnainen shakki.
HELP
}

while (($#)); do
    case "$1" in
        --dry-run) dry_run=true ;;
        --local) ;;
        --games=none|--games=light|--games=retro|--games=full) games_profile=${1#*=} ;;
        --no-games) games_profile=none ;;
        --chess) games_chess=true ;;
        --no-chess) games_chess=false ;;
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
source installer/modules/games.sh

check_accounts
check_desktop
resolve_games
install_packages
install_games
configure_desktop
configure_accounts
install_learning_desktop
install_progress
