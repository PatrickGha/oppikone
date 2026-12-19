#!/bin/bash
# Build the pinned Rust games with an isolated toolchain. The final installer
# cleanup removes build files after all applications are installed.
set -euo pipefail

profile=${1:?Supply the games profile}
need_rustc=${2:?Supply the system rustup flag}
repo=$(cd -- "$(dirname -- "$0")/../.." && pwd)
revision=4c6cdffd43af0bd7c83022321c96f6bec9eebd8b
rust_version=1.100.1
cache=/var/cache/oppikone/retro-games
state=/var/lib/oppikone-retro-games
work=$cache/build
bin=/usr/local/lib/oppikone/retro-games/bin
games=(adventure battleship breakout frogger hangman hunt-the-wumpus pacman pong robots rogue snake sokoban space-invaders star-trek tetris worm)

install -d -m 0755 "$state"

installed_packages() {
    dpkg-query -W -f='${db:Status-Status}\t${binary:Package}\t${Installed-Size}\n' |
        awk -F '\t' '$1 == "installed" {print $2 "\t" $3}' | LC_ALL=C sort
}

# Keep a cumulative record of the packages added solely to prepare this build.
# Runtime dependencies are installed before this snapshot.
install_build_packages() {
    local result=0
    installed_packages > "$state/packages-before.tsv"
    env DEBIAN_FRONTEND=noninteractive apt-get install -y --no-remove --no-install-recommends \
        libasound2-dev pkg-config gcc libc6-dev libcurl4t64 ca-certificates || result=$?
    installed_packages > "$state/packages-after.tsv"
    touch "$state/added-packages.tsv"
    awk -F '\t' 'FILENAME == ARGV[1] {previous[$1]=1; next} !($1 in previous)' \
        "$state/packages-before.tsv" "$state/packages-after.tsv" >> "$state/added-packages.tsv"
    LC_ALL=C sort -t $'\t' -k1,1 -u -o "$state/added-packages.tsv" "$state/added-packages.tsv"
    return "$result"
}

prepare_toolchain() {
    local rustup rustc
    if [[ -x $cache/rustc && -x $cache/cargo && -f $cache/rust-version && $(cat "$cache/rust-version") == "$rust_version" ]]; then
        return
    fi
    # Debian's rustup package conflicts with cargo and rustc. Extract its APT
    # authenticated archive into this cache and install a pinned minimal toolchain.
    install -d -m 0755 "$cache/rustup-deb" "$cache/rustup-package" "$cache/rustup" "$cache/rustup-cargo"
    if [[ ! -x $cache/rustup-package/usr/bin/rustup ]]; then
        (cd "$cache/rustup-deb" && apt-get download rustup)
        dpkg-deb -x "$cache"/rustup-deb/rustup_*.deb "$cache/rustup-package"
    fi
    rustup=$cache/rustup-package/usr/bin/rustup
    export RUSTUP_HOME=$cache/rustup CARGO_HOME=$cache/rustup-cargo
    "$rustup" toolchain install "$rust_version" --profile minimal --no-self-update
    rustc=$("$rustup" which --toolchain "$rust_version" rustc)
    ln -sfn "$rustc" "$cache/rustc"
    ln -sfn "$(dirname "$rustc")/cargo" "$cache/cargo"
    printf '%s\n' "$rust_version" > "$cache/rust-version"
}

build_as_user() {
    (cd "$work" && runuser -u nobody -- env HOME="$work/home" CARGO_HOME="$work/cargo" \
        CARGO_TARGET_DIR="$work/target" RUSTC="$cache/rustc" \
        PATH="$(dirname "$(readlink -f "$cache/rustc")"):/usr/bin:/bin" "$@")
}

record_storage() {
    # Keep the last actual build measurement even after final cleanup.
    [[ -d $cache ]] || return 0
    { printf 'bytes\tpath\n'; du -B1 -a -d 1 "$cache"; du -B1 -s "$bin" 2>/dev/null || true; } > "$state/storage.tsv"
}
trap record_storage EXIT

build_needed=false
if [[ $profile == light ]]; then
    env DEBIAN_FRONTEND=noninteractive apt-get install -y --no-remove --no-install-recommends libasound2t64
    for game in "${games[@]}"; do
        command_path=/usr/local/bin/$game
        if [[ -e $command_path || -L $command_path ]]; then
            if [[ ! -L $command_path || $(readlink "$command_path") != "$bin/$game" ]]; then
                printf 'Päätepelit: komento %s on jo käytössä.\n' "$command_path" >&2
                exit 1
            fi
        fi
        [[ -x $bin/$game ]] || build_needed=true
    done
    [[ -f $state/revision && $(cat "$state/revision") == "$revision" ]] || build_needed=true
fi

if "$build_needed" || "$need_rustc"; then
    install_build_packages
    prepare_toolchain
fi

if "$build_needed"; then
    install -d -m 0700 -o nobody -g nogroup "$work" "$work/home" "$work/cargo" "$work/target" "$work/source"
    if [[ ! -d $work/source/.git ]]; then
        build_as_user git init "$work/source"
        build_as_user git -C "$work/source" remote add origin https://github.com/iGentAI/retro-games.git
    fi
    build_as_user git -C "$work/source" fetch --depth 1 origin "$revision"
    build_as_user git -C "$work/source" checkout --detach --force "$revision"
    build_as_user "$cache/cargo" build --manifest-path "$work/source/Cargo.toml" --locked --release
    for game in "${games[@]}"; do
        [[ -x $work/target/release/$game ]]
    done
    install -d -m 0755 "$bin"
    for game in "${games[@]}"; do
        install -m 0755 "$work/target/release/$game" "$bin/$game.new"
        mv -fT "$bin/$game.new" "$bin/$game"
    done
    printf '%s\n' "$revision" > "$state/revision"
fi

if [[ $profile == light ]]; then
    install -d -m 0755 /usr/local/bin /usr/local/share/oppikone
    for game in "${games[@]}"; do
        ln -sfn "$bin/$game" "/usr/local/bin/$game"
    done
    install -m 0644 "$repo/installer/desktop/PäätePelit" /usr/local/share/oppikone/
fi
