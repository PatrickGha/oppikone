#!/bin/bash
# Debian 13 provides the Alex4 engine in contrib. Construct its separately
# licensed game data locally with Debian's data packager and the official zip.
set -euo pipefail
work=$(mktemp -d /tmp/oppikone-alex4.XXXXXXXX)
trap 'rm -rf -- "$work"' EXIT
apt_options=()
if ! LC_ALL=C apt-cache policy alex4 | grep -Eq 'Candidate: [0-9]'; then
    # Use Debian's signed contrib archive for this transaction only, keeping
    # the administrator's existing APT configuration intact.
    mkdir -p "$work/empty-sources"
    cat > "$work/sources.list" <<'SOURCES'
deb [signed-by=/usr/share/keyrings/debian-archive-keyring.gpg] https://deb.debian.org/debian trixie main contrib
deb [signed-by=/usr/share/keyrings/debian-archive-keyring.gpg] https://deb.debian.org/debian trixie-updates main contrib
deb [signed-by=/usr/share/keyrings/debian-archive-keyring.gpg] https://security.debian.org/debian-security trixie-security main contrib
SOURCES
    apt_options=(-o "Dir::Etc::sourcelist=$work/sources.list" -o "Dir::Etc::sourceparts=$work/empty-sources" -o APT::Get::List-Cleanup=false)
    apt-get "${apt_options[@]}" update
fi
export DEBIAN_FRONTEND=noninteractive
if [[ $(dpkg-query -W -f='${db:Status-Status}' alex4-data 2>/dev/null || true) == installed ]]; then
    apt-get "${apt_options[@]}" install -y --no-remove --no-install-recommends alex4
    exit
fi
apt-get "${apt_options[@]}" install -y --no-remove --no-install-recommends game-data-packager unzip wget
builder=${SUDO_USER:-nobody}
if [[ $builder == root ]]; then builder=nobody; fi
chmod 0755 "$work"
data=$work/data
install -d -m 0700 -o "$builder" "$data"
archive=$data/alex4src_data.zip
runuser -u "$builder" -- wget --no-verbose --timeout=30 --tries=2 \
    'https://sourceforge.net/projects/allegator/files/Alex4/source%20and%20data/alex4src_data.zip/download' -O "$archive"
printf '%s  %s\n' 'd266d7fba64fbfedf13240d3d0eb21b8bacbedeaa5f22b26a27d472c8d23f103' "$archive" | sha256sum -c -
runuser -u "$builder" -- env HOME="$data" XDG_CACHE_HOME="$data/cache" \
    /usr/games/game-data-packager alex4 --no-download --no-install --no-search -d "$data" "$archive"
shopt -s nullglob
packages=("$data"/alex4-data_*.deb)
[[ ${#packages[@]} == 1 ]]
# APT's sandbox needs to be able to read the generated data package.
chmod 0755 "$data"
chmod 0644 "${packages[@]}"
apt-get "${apt_options[@]}" install -y --no-remove --no-install-recommends alex4 "${packages[@]}"
