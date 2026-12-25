check_desktop() {
    if [[ -s /etc/X11/default-display-manager ]] &&
        [[ $(cat /etc/X11/default-display-manager) != /usr/sbin/lightdm ]]; then
        if "$dry_run"; then
            printf '%s\n' 'Asennus keskeytyy, jos käytössä on muu kirjautumisohjelma kuin LightDM.'
        else
            die 'Käytössä on toinen kirjautumisohjelma. Aloita Debianin perusasennuksesta tai valitse ensin LightDM.'
        fi
    fi
}

configure_desktop() {
    local locale_line='fi_FI.UTF-8 UTF-8'
    if ! grep -Fxq "$locale_line" /etc/locale.gen 2>/dev/null; then
        run bash -c 'printf "\\n%s\\n" "$1" >> /etc/locale.gen' _ "$locale_line"
    fi
    if "$dry_run" || ! locale -a | grep -Fxq fi_FI.utf8; then
        run locale-gen
    fi
    run update-locale --reset LANG=fi_FI.UTF-8
    run timedatectl set-timezone Europe/Helsinki
    run install -m 0644 "$repo/installer/keyboard" /etc/default/keyboard
    run setupcon --save-only
    run install -d -m 0755 /etc/lightdm/lightdm.conf.d
    run install -m 0644 "$repo/installer/lightdm.conf" /etc/lightdm/lightdm.conf.d/60-oppikone.conf
    run update-alternatives --set x-session-manager /usr/bin/startlxqt
    run update-alternatives --set x-window-manager /usr/bin/openbox
    run update-alternatives --set x-terminal-emulator /usr/bin/qterminal
    run update-alternatives --set x-www-browser /usr/bin/firefox-esr
    run systemctl enable lightdm.service
    run systemctl set-default graphical.target
}

install_learning_desktop() {
    local font_destination=/usr/local/share/fonts/oppikone
    run install -d -m 0755 "$font_destination"
    run install -m 0644 "$repo"/installer/fonts/{*.ttf,*.txt,README.md} "$font_destination/"
    run fc-cache -f "$font_destination"
    if "$system_rustup"; then
        run env RUSTC=/var/cache/oppikone/retro-games/rustc bash "$repo/trainer/build.sh" /usr/local/lib/oppikone/trainer
    else
        run bash "$repo/trainer/build.sh" /usr/local/lib/oppikone/trainer
    fi
    run install -m 0644 "$repo/installer/desktop/koodipaja.desktop" /usr/local/share/applications/
    local destination=/usr/local/share/oppikone/wallpapers
    run install -d -m 0755 "$destination"
    run install -m 0644 "$repo"/installer/wallpapers/{BlueFeathers,DarkStreaks}.png "$destination/"
    run install -m 0644 "$repo"/installer/wallpapers/{README.md,COPYING} "$destination/"
    if ! command -v wget >/dev/null; then
        run env DEBIAN_FRONTEND=noninteractive apt-get install -y --no-remove --no-install-recommends wget
        run apt-mark auto wget
    fi
    run python3 -B "$repo/installer/wallpapers/install-bliss.py" "$destination/Bliss.jpg" ||
        die 'Bliss-taustakuvan lataus epäonnistui. Tarkista internetyhteys ja suorita sudo ./install uudelleen.'
    local template profile="$repo/installer/desktop/profile"
    for template in "$profile"/{lxqt/*.conf,openbox/rc.xml,pcmanfm-qt/lxqt/settings.conf,qterminal.org/qterminal.ini,featherpad/fp.conf}; do
        run install -D -m 0644 "$template" "/usr/local/share/oppikone/desktop-profile/${template#"$profile/"}"
    done
    run install -D -m 0644 "$repo/installer/desktop/lxqt-globalkeyshortcuts.conf" \
        /etc/xdg/lxqt/globalkeyshortcuts.conf/globalkeyshortcuts.conf
    run install -d -m 0755 /usr/local/share/doc/oppikone
    run install -m 0644 "$repo"/installer/desktop/{openbox-copyright,openbox-COPYING,lxqt-globalkeys-copyright,lxqt-globalkeys-COPYING} \
        /usr/local/share/doc/oppikone/
    run install -m 0644 "$repo/installer/desktop/nano.desktop" /usr/local/share/applications/
    # Retire the visual coding application from previous installations.
    run rm -f /usr/local/lib/oppikone/coding.py /usr/local/share/applications/koodipolku.desktop
    run install -m 0644 "$repo/installer/desktop/desktop_defaults.py" /usr/local/lib/oppikone/
    run install -m 0644 "$repo/installer/desktop/55oppikone-desktop" /etc/X11/Xsession.d/
}
