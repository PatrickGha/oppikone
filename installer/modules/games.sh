# Persist whether the offline games should be installed.
games_config=/etc/oppikone/games.conf
games_directory=/usr/local/share/oppikone/games

resolve_games() {
    local saved_profile=light name value
    if [[ -r $games_config ]]; then
        while IFS='=' read -r name value; do
            case "$name:$value" in
                profile:none) saved_profile=none ;;
                profile:light|profile:retro|profile:full) saved_profile=light ;;
            esac
        done < "$games_config"
    fi
    games_profile=${games_profile:-$saved_profile}
}

remove_retired_games() {
    local status package section
    local -a retired_packages=()
    # Remove installed games and their data from older collections. Preserve
    # the current collection, including separately packaged data and AI.
    while IFS=$'\t' read -r status package section; do
        [[ $status == installed ]] || continue
        case $package in
            aisleriot|aisleriot-*|gnome-mines|gnome-mines-*|gnome-mahjongg|gnome-mahjongg-*|holotz-castle|holotz-castle-data|trigger-rally|trigger-rally-data|freecol|c-evo-dh-gtk2|c-evo-dh-data|c-evo-dh-stdai|c-evo-map-gen) continue ;;
            alex4|alex4-data|alienblaster*|amoebax*|bomberclone*|frozen-bubble*|gnuchess*|lbreakouthd*|pacman.c|pacman4console|pingus*|quadrapassel|ri-li*|supertux*|trophy*|vitetris|xblast-tnt*|xboard|xgalaga|xmoto*|xscavenger|xsok)
                retired_packages+=("$package") ;;
            *)
                case $section in
                    games|*/games) retired_packages+=("$package") ;;
                esac ;;
        esac
    done < <(dpkg-query -W -f='${db:Status-Status}\t${Package}\t${Section}\n' 2>/dev/null || true)
    if ((${#retired_packages[@]})); then
        run env DEBIAN_FRONTEND=noninteractive apt-get remove -y --no-auto-remove "${retired_packages[@]}"
    fi
}

install_games() {
    local package entry launcher gtk_games=false
    local -a packages=()
    if [[ $games_profile == light ]]; then
        while read -r package; do
            [[ -z $package || $package == \#* ]] && continue
            packages+=("$package")
        done < "$repo/installer/packages/games-light.txt"
        run env DEBIAN_FRONTEND=noninteractive apt-get install -y --no-remove --no-install-recommends "${packages[@]}"
    fi

    # Retire the menu overrides and the desktop shortcut registry entries
    # from previous collections. The user's Pelit folder syncs at login.
    run install -d -m 0755 /usr/local/share/applications "$games_directory"
    for launcher in \
        alex4.desktop alienblaster.desktop amoebax.desktop bomberclone.desktop \
        frozen-bubble.desktop io.github.petitlapin.Li-ri.desktop lbreakouthd.desktop \
        oppikone-pacman-c.desktop org.gnome.Quadrapassel.desktop pacman4console.desktop \
        pingus.desktop supertux2.desktop trophy.desktop vitetris.desktop \
        xblast-tnt.desktop xblast-tnt-mini.desktop xblast-tnt-smpf.desktop \
        xboard.desktop xgalaga.desktop xgalaga-hyperspace.desktop xmoto.desktop \
        xscavenger.desktop xsok.desktop; do
        run rm -f "/usr/local/share/applications/$launcher" "$games_directory/$launcher"
    done
    for entry in \
        aisleriot:sol.desktop \
        gnome-mines:org.gnome.Mines.desktop \
        gnome-mahjongg:org.gnome.Mahjongg.desktop \
        holotz-castle:holotz-castle.desktop \
        trigger-rally:trigger-rally.desktop \
        freecol:freecol.desktop \
        c-evo-dh-gtk2:net.sourceforge.c-evo-dh-gtk2.desktop; do
        package=${entry%%:*}
        launcher=${entry#*:}
        if [[ $(dpkg-query -W -f='${db:Status-Status}' "$package" 2>/dev/null || true) == installed ]] ||
            { "$dry_run" && [[ " ${packages[*]} " == *" $package "* ]]; }; then
            run install -m 0644 "$repo/installer/desktop/games/$launcher" /usr/local/share/applications/
            run install -m 0644 "$repo/installer/desktop/games/$launcher" "$games_directory/"
            case $package in gnome-mines|gnome-mahjongg) gtk_games=true ;; esac
        else
            run rm -f "$games_directory/$launcher"
        fi
    done
    if "$gtk_games"; then
        run install -d -m 0755 /usr/local/lib/oppikone/games
        run install -m 0755 "$repo/installer/desktop/games/launch-gtk-game" /usr/local/lib/oppikone/games/
    fi
    if [[ ! -d $(dirname "$games_config") ]]; then
        run install -d -m 0755 "$(dirname "$games_config")"
    fi
    run bash -c 'printf "profile=%s\n" "$1" > "$2.new" && chmod 0644 "$2.new" && mv -f "$2.new" "$2"' _ \
        "$games_profile" "$games_config"
}
