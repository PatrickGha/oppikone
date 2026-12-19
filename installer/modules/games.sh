# Persist the chosen collection so ordinary updates use the same selection.
games_config=/etc/oppikone/games.conf

resolve_games() {
    local saved_profile=light saved_chess=false name value
    if [[ -r $games_config ]]; then
        while IFS='=' read -r name value; do
            case "$name:$value" in
                profile:none|profile:light|profile:retro|profile:full) saved_profile=$value ;;
                chess:true|chess:false) saved_chess=$value ;;
            esac
        done < "$games_config"
    fi
    games_profile=${games_profile:-$saved_profile}
    games_chess=${games_chess:-$saved_chess}
}

install_games() {
    local manifest package entry launcher gtk_games=false
    local -a manifests=() packages=()
    case $games_profile in
        light) manifests+=(games-light) ;;
        retro) manifests+=(games-light games-retro) ;;
        full) manifests+=(games-light games-retro games-extra) ;;
    esac
    if "$games_chess"; then
        manifests+=(games-chess)
    fi
    for manifest in "${manifests[@]}"; do
        while read -r package; do
            [[ -z $package || $package == \#* ]] && continue
            packages+=("$package")
        done < "$repo/installer/packages/$manifest.txt"
    done
    if ((${#packages[@]})); then
        run env DEBIAN_FRONTEND=noninteractive apt-get install -y --no-remove --no-install-recommends "${packages[@]}"
    fi

    # The local desktop IDs override the Debian launchers in the LXQt menu.
    # Install translations also for games that were already installed before
    # this module was introduced. TryExec hides entries if a package is removed.
    run install -d -m 0755 /usr/local/share/applications
    for entry in \
        pacman.c:oppikone-pacman-c.desktop \
        pacman4console:pacman4console.desktop \
        quadrapassel:org.gnome.Quadrapassel.desktop \
        vitetris:vitetris.desktop \
        supertux:supertux2.desktop \
        trophy:trophy.desktop \
        frozen-bubble:frozen-bubble.desktop \
        lbreakouthd:lbreakouthd.desktop \
        aisleriot:sol.desktop \
        gnome-mines:org.gnome.Mines.desktop \
        gnome-mahjongg:org.gnome.Mahjongg.desktop \
        ri-li:io.github.petitlapin.Li-ri.desktop \
        xboard:xboard.desktop; do
        package=${entry%%:*}
        launcher=${entry#*:}
        if [[ $package == xboard && $(dpkg-query -W -f='${db:Status-Status}' gnuchess 2>/dev/null || true) != installed &&
              " ${packages[*]} " != *" gnuchess "* ]]; then
            continue
        fi
        if [[ $(dpkg-query -W -f='${db:Status-Status}' "$package" 2>/dev/null || true) == installed ]] ||
            { "$dry_run" && [[ " ${packages[*]} " == *" $package "* ]]; }; then
            run install -m 0644 "$repo/installer/desktop/games/$launcher" /usr/local/share/applications/
            case $package in gnome-mines|gnome-mahjongg) gtk_games=true ;; esac
        fi
    done
    if "$gtk_games"; then
        run install -d -m 0755 /usr/local/lib/oppikone/games
        run install -m 0755 "$repo/installer/desktop/games/launch-gtk-game" /usr/local/lib/oppikone/games/
    fi
    if [[ ! -d $(dirname "$games_config") ]]; then
        run install -d -m 0755 "$(dirname "$games_config")"
    fi
    run bash -c 'printf "profile=%s\nchess=%s\n" "$1" "$2" > "$3.new" && chmod 0644 "$3.new" && mv -f "$3.new" "$3"' _ \
        "$games_profile" "$games_chess" "$games_config"
}
