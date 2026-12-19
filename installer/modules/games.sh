# Persist the chosen collection so ordinary updates use the same selection.
games_config=/etc/oppikone/games.conf
games_directory=/usr/local/share/oppikone/games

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
    local -a manifests=() packages=() retired_packages=()
    # Remove XBlast and its dedicated data packages from previous installs.
    for package in xblast-tnt xblast-tnt-images xblast-tnt-levels xblast-tnt-models xblast-tnt-musics xblast-tnt-sounds; do
        if [[ $(dpkg-query -W -f='${db:Status-Status}' "$package" 2>/dev/null || true) == installed ]]; then
            retired_packages+=("$package")
        fi
    done
    if ((${#retired_packages[@]})); then
        run env DEBIAN_FRONTEND=noninteractive apt-get remove -y "${retired_packages[@]}"
    fi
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

    if [[ $games_profile == retro || $games_profile == full ]]; then
        if run bash "$repo/installer/modules/install-alex4.sh"; then
            packages+=(alex4)
        else
            printf '%s\n' 'Alex 4: pelidatan asennus ei onnistunut. Suorita asennus uudelleen.' >&2
        fi
    fi

    # The local desktop IDs override the Debian launchers in the LXQt menu.
    # Install translations also for games that were already installed before
    # this module was introduced. TryExec hides entries if a package is removed.
    run install -d -m 0755 /usr/local/share/applications "$games_directory"
    # Retire the local launchers from the previous terminal-game collection.
    run rm -f /usr/local/share/applications/pacman4console.desktop /usr/local/share/applications/vitetris.desktop
    run rm -f "$games_directory/pacman4console.desktop" "$games_directory/vitetris.desktop"
    for launcher in xblast-tnt.desktop xblast-tnt-mini.desktop xblast-tnt-smpf.desktop; do
        run rm -f "/usr/local/share/applications/$launcher" "$games_directory/$launcher"
    done
    for entry in \
        pacman.c:oppikone-pacman-c.desktop \
        quadrapassel:org.gnome.Quadrapassel.desktop \
        supertux:supertux2.desktop \
        trophy:trophy.desktop \
        frozen-bubble:frozen-bubble.desktop \
        lbreakouthd:lbreakouthd.desktop \
        aisleriot:sol.desktop \
        gnome-mines:org.gnome.Mines.desktop \
        gnome-mahjongg:org.gnome.Mahjongg.desktop \
        ri-li:io.github.petitlapin.Li-ri.desktop \
        bomberclone:bomberclone.desktop \
        pingus:pingus.desktop \
        xgalaga:xgalaga.desktop \
        xgalaga:xgalaga-hyperspace.desktop \
        xscavenger:xscavenger.desktop \
        xsok:xsok.desktop \
        xmoto:xmoto.desktop \
        amoebax:amoebax.desktop \
        alienblaster:alienblaster.desktop \
        alex4:alex4.desktop \
        xboard:xboard.desktop; do
        package=${entry%%:*}
        launcher=${entry#*:}
        if [[ $package == xboard && $(dpkg-query -W -f='${db:Status-Status}' gnuchess 2>/dev/null || true) != installed &&
              " ${packages[*]} " != *" gnuchess "* ]]; then
            run rm -f "$games_directory/$launcher"
            continue
        fi
        if [[ $package == alex4 && $(dpkg-query -W -f='${db:Status-Status}' alex4-data 2>/dev/null || true) != installed &&
              " ${packages[*]} " != *" alex4 "* ]]; then
            run rm -f "$games_directory/$launcher"
            continue
        fi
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
    run bash -c 'printf "profile=%s\nchess=%s\n" "$1" "$2" > "$3.new" && chmod 0644 "$3.new" && mv -f "$3.new" "$3"' _ \
        "$games_profile" "$games_chess" "$games_config"
}
