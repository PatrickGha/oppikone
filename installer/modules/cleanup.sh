# The final stage runs only after every application, game and service has
# been installed successfully. APT retains dependencies of installed apps.
cleanup_installation() {
    local status package
    local -a retired=() build_packages=()

    remove_retired_games
    while IFS=$'\t' read -r status package; do
        [[ $status == installed ]] || continue
        retired+=("$package")
    done < <(dpkg-query -W -f='${db:Status-Status}\t${Package}\n' 'tuxpaint*' kturtle 2>/dev/null || true)
    if ((${#retired[@]})); then
        run env DEBIAN_FRONTEND=noninteractive apt-get purge -y --no-auto-remove "${retired[@]}"
    fi

    # These are build prerequisites, including those explicitly installed by
    # the earlier manual retro-games procedure. Marking them automatic leaves
    # any package still required by other installed software in place.
    for package in rustc rustup cargo gcc libc6-dev libasound2-dev pkg-config libcurl4t64; do
        if "$dry_run" || [[ $(dpkg-query -W -f='${db:Status-Status}' "$package" 2>/dev/null || true) == installed ]]; then
            build_packages+=("$package")
        fi
    done
    if ((${#build_packages[@]})); then
        run apt-mark auto "${build_packages[@]}"
    fi
    run env DEBIAN_FRONTEND=noninteractive apt-get autoremove -y --purge
    run rm -rf -- /var/cache/oppikone/retro-games
    cleanup_legacy_retro_build
    # Debian 13 distclean also removes downloaded archives and regenerable
    # package indexes, while preserving signed release metadata.
    run apt-get distclean
}

# The development VM had a separate, manually created Rust installation before
# Oppikone managed the games. This explicitly selected one-time migration is
# only for that known installation, never a search through family home dirs.
cleanup_legacy_retro_build() {
    local home=${OPPIKONE_LEGACY_RETRO_HOME:-} owner checkout ignored
    [[ -n $home ]] || return 0
    [[ $home == /* && -d $home && ! -L $home ]] || die 'Virheellinen vanhan päätepeliasennuksen kotihakemisto.'
    owner=$(stat -c %U "$home")
    [[ $owner != root && $(getent passwd "$owner" | cut -d: -f6) == "$home" ]] ||
        die 'Vanhan päätepeliasennuksen kotihakemisto ei vastaa käyttäjää.'
    checkout=$home/retro-games
    if [[ ! -e $checkout && ! -e $home/.cargo && ! -e $home/.rustup ]]; then
        return
    fi
    [[ -d $checkout/.git && $(runuser -u "$owner" -- git -C "$checkout" remote get-url origin) == https://github.com/iGentAI/retro-games.git &&
        $(runuser -u "$owner" -- git -C "$checkout" rev-parse HEAD) == 4c6cdffd43af0bd7c83022321c96f6bec9eebd8b ]] ||
        die 'Vanhan päätepeliasennuksen lähdekoodi poikkeaa tunnetusta versiosta.'
    ignored=$(runuser -u "$owner" -- git -C "$checkout" status --short --ignored --untracked-files=normal)
    [[ -z $ignored || $ignored == '!! target/' ]] ||
        die 'Vanhan päätepeliasennuksen työhakemistossa on muita tiedostoja.'
    # Delete the verified checkout and known generated Rust directories as
    # their owner. Keep custom Cargo configuration and other Rust toolchains.
    run runuser -u "$owner" -- rm -rf -- "$checkout" \
        "$home/.cargo/registry" "$home/.cargo/.global-cache" "$home/.cargo/.package-cache" "$home/.cargo/.package-cache-mutate" \
        "$home/.rustup/toolchains/stable-x86_64-unknown-linux-gnu" "$home/.rustup/downloads" "$home/.rustup/tmp" \
        "$home/.rustup/update-hashes/stable-x86_64-unknown-linux-gnu"
    # The known manual setup has no other toolchains. Remove its settings only
    # if the toolchain directory is now empty, leaving unrelated setups intact.
    if ! "$dry_run" && [[ -d $home/.rustup/toolchains && -z $(find "$home/.rustup/toolchains" -mindepth 1 -maxdepth 1 -print -quit) ]]; then
        run runuser -u "$owner" -- rm -f -- "$home/.rustup/settings.toml"
        local directory
        for directory in "$home/.rustup/toolchains" "$home/.rustup/update-hashes" "$home/.rustup"; do
            [[ ! -d $directory ]] || run runuser -u "$owner" -- rmdir --ignore-fail-on-non-empty "$directory"
        done
    fi
    if [[ -d $home/.cargo ]]; then
        run runuser -u "$owner" -- rmdir --ignore-fail-on-non-empty "$home/.cargo"
    fi
}
