#!/bin/bash
# Exercise the updater without a root installation or GitHub credentials.
set -euo pipefail
cd "$(dirname "$0")/.."
source ./install
work=$(mktemp -d)
trap 'rm -rf -- "$work"' EXIT

./install --dry-run > "$work/plan"
! grep -q 'Lataa GitHubin master-haara' "$work/plan"
./install --download --dry-run > "$work/download-plan"
grep -q 'Lataa GitHubin master-haara' "$work/download-plan"
grep -q 'trainer/build.sh' "$work/plan"
grep -q 'typing_corpus.py' "$work/plan"
grep -q 'learning.py' "$work/plan"
grep -q 'typing_dialog.py' "$work/plan"
grep -q 'UbuntuMono-Regular.ttf' "$work/plan"
grep -q 'OpenSans-Regular.ttf' "$work/plan"
grep -q 'fc-cache -f /usr/local/share/fonts/oppikone' "$work/plan"
grep -q 'install-bliss.py.*Bliss.jpg' "$work/plan"
grep -q 'desktop-profile/lxqt/globalkeyshortcuts.conf' "$work/plan"
grep -q 'desktop-profile/lxqt/panel.conf' "$work/plan"
grep -q 'desktop-profile/openbox/rc.xml' "$work/plan"
grep -q 'desktop-profile/qterminal.org/qterminal.ini' "$work/plan"
grep -q 'update-alternatives --set x-session-manager /usr/bin/startlxqt' "$work/plan"
grep -q 'timedatectl set-timezone Europe/Helsinki' "$work/plan"
awk '/systemctl restart oppikone.service/ {installed=1} /desktop\/sync-users.sh/ {if (!installed) exit 1; synced=1} /apt-get autoremove/ {if (!synced) exit 1} END {if (!synced) exit 1}' "$work/plan"
grep -q 'systemctl enable oppikone-network.service' "$work/plan"
grep -q 'systemctl restart oppikone-network.service' "$work/plan"
if grep -Eq 'useradd .*oppivanhempi[12]' "$work/plan"; then
    exit 1
fi
if grep -Eq 'apt-get install.*(^| )tuxpaint( |$)' "$work/plan"; then
    exit 1
fi
grep -q 'apt-get autoremove -y --purge' "$work/plan"
grep -q 'rm -rf -- /var/cache/oppikone/retro-games' "$work/plan"
[[ $(tail -n 1 "$work/plan") == *'apt-get distclean '* ]]
awk '/systemctl restart oppikone.service/ {installed=1} /apt-get autoremove/ {if (!installed) exit 1; cleaned=1} END {if (!cleaned) exit 1}' "$work/plan"
./install --dry-run --games=light > "$work/games-light"
./install --dry-run --games=none > "$work/games-none"
./install --dry-run --games=retro > "$work/games-retro"
./install --dry-run --games=full --chess > "$work/games-full"
grep -q 'apt-get install.*librsvg2-common' "$work/games-light"
for plan in "$work/games-light" "$work/games-retro" "$work/games-full"; do
    grep -q 'apt-get install.*aisleriot gnome-mines gnome-mahjongg holotz-castle trigger-rally c-evo-dh-gtk2 $' "$plan"
    grep -q 'install-retro-games.sh light' "$plan"
    if grep -Eq 'apt-get install.*(pacman|vitetris|quadrapassel|supertux|gnuchess|xboard|xblast|xgalaga|alex4)' "$plan"; then
        exit 1
    fi
done
if grep -Eq 'apt-get install.*(gnome-mines|gnome-mahjongg|aisleriot)' "$work/games-none"; then
    exit 1
fi
if grep -q 'install-retro-games.sh light' "$work/games-none"; then
    exit 1
fi
for game in adventure battleship breakout frogger hangman hunt-the-wumpus pacman pong robots rogue snake sokoban space-invaders star-trek tetris worm; do
    grep -Fxq "$game" installer/desktop/PäätePelit
done
grep -q 'rm -f.*xblast-tnt.desktop.*oppikone/games/xblast-tnt.desktop' "$work/games-light"
grep -q 'rm -f.*xgalaga-hyperspace.desktop.*oppikone/games/xgalaga-hyperspace.desktop' "$work/games-light"
grep -q 'launch-gtk-game' "$work/games-light"
grep -q 'org.gnome.Mines.desktop' "$work/games-light"
(
    source installer/modules/games.sh
    games_config="$work/games.conf"
    printf 'profile=full\nchess=true\n' > "$games_config"
    games_profile=
    resolve_games
    [[ $games_profile == light ]]
    games_profile=none
    resolve_games
    [[ $games_profile == none ]]
)
(
    source installer/modules/games.sh
    repo=$PWD
    games_config="$work/games.conf"
    games_profile=light
    dry_run=true
    dpkg-query() {
        if [[ $# == 2 ]]; then
            printf '%s\n' \
                $'installed\taisleriot\tgames' \
                $'installed\tgnome-mines\tgames' \
                $'installed\tgnome-mahjongg\tgames' \
                $'installed\tgnome-mahjongg-data\tgames' \
                $'installed\tholotz-castle\tgames' \
                $'installed\tholotz-castle-data\tgames' \
                $'installed\ttrigger-rally\tgames' \
                $'installed\ttrigger-rally-data\tgames' \
                $'installed\tfreecol\tgames' \
                $'installed\tc-evo-dh-gtk2\tgames' \
                $'installed\tc-evo-dh-data\tgames' \
                $'installed\tc-evo-dh-stdai\tgames' \
                $'installed\txblast-tnt\tgames' \
                $'installed\txblast-tnt-images\tgames' \
                $'installed\talex4-data\tnon-free/misc' \
                $'installed\tother-game\tcontrib/games' \
                $'config-files\tvitetris\tgames' \
                $'installed\ttuxpaint\tgraphics' \
                $'installed\tpython3-pygame\tpython'
        else
            printf 'installed'
        fi
    }
    run() { printf '%s ' "$@"; printf '\n'; }
    remove_retired_games
) > "$work/games-removal"
grep -q 'apt-get remove -y --no-auto-remove freecol xblast-tnt xblast-tnt-images alex4-data other-game $' "$work/games-removal"

(
    source installer/modules/cleanup.sh
    dry_run=true
    remove_retired_games() { :; }
    dpkg-query() {
        printf '%s\n' $'installed\ttuxpaint' $'installed\ttuxpaint-data' $'installed\ttuxpaint-stamps-default' $'not-installed\tkturtle'
    }
    run() { printf '%s ' "$@"; printf '\n'; }
    cleanup_installation
) > "$work/cleanup"
grep -q 'apt-get purge -y --no-auto-remove tuxpaint tuxpaint-data tuxpaint-stamps-default $' "$work/cleanup"
grep -q 'apt-mark auto rustc rustup cargo gcc libc6-dev libasound2-dev pkg-config libcurl4t64 $' "$work/cleanup"

./install.sh --local --dry-run --update > "$work/local-plan"
! grep -q 'Lataa GitHubin master-haara' "$work/local-plan"
./install --dry-run --reset-progress oppilapsi1 > "$work/reset-plan"
grep -q 'reset oppilapsi1' "$work/reset-plan"
! grep -q 'Lataa GitHubin master-haara' "$work/reset-plan"

# Existing sudo administrators receive app profiles while family roles stay intact.
(
    source installer/modules/accounts.sh
    source installer/modules/progress.sh
    family_accounts=(aino eero)
    repo=$PWD
    installed_state="$work/state"
    installed_program="$work/progress.py"
    getent() {
        case "$*" in
            'group sudo') printf '%s\n' 'sudo:x:27:ville,aino' ;;
            passwd) printf '%s\n' 'root:x:0:0:root:/root:/bin/bash' \
                'ville:x:1000:1000:Ville:/home/ville:/bin/bash' \
                'aino:x:1001:1001:Child:/home/aino:/bin/bash' \
                'someone:x:1002:1002:Other:/home/someone:/bin/bash' ;;
            *) return 1 ;;
        esac
    }
    run() { printf '%s ' "$@"; printf '\n'; }
    install_progress
) > "$work/profile-plan"
grep -q 'ville=parent' "$work/profile-plan"
grep -q 'aino=child' "$work/profile-plan"
grep -q 'eero=child' "$work/profile-plan"
! grep -Eq 'root=parent|someone=parent|aino=parent' "$work/profile-plan"

# The selected username file is reused by later non-interactive installs.
(
    source installer/modules/accounts.sh
    children_config="$work/children.conf"
    printf 'aino\neero\n' > "$children_config"
    dry_run=false
    getent() { return 1; }
    resolve_child_accounts
    [[ ${family_accounts[*]} == 'aino eero' ]]
)

# A fresh master snapshot is independent of the existing working tree.
git init --quiet --initial-branch=master "$work/repository"
printf 'published\n' > "$work/repository/version.txt"
git -C "$work/repository" add version.txt
git -C "$work/repository" -c user.name=Test -c user.email=test@example.invalid commit --quiet -m initial
printf 'local changes\n' > "$work/repository/version.txt"
remote="file://$work/repository"
clone_latest "$work/checkout" env GIT_TERMINAL_PROMPT=0
[[ $(cat "$work/checkout/version.txt") == published ]]
[[ $(cat "$work/repository/version.txt") == 'local changes' ]]

# The credential is created outside the checkout, kept private, and reused.
key_directory="$work/keys"
key=$key_directory/deploy-key
known_hosts=$key_directory/known_hosts
register_deploy_key
[[ $(stat -c %a "$key_directory") == 700 ]]
[[ $(stat -c %a "$key") == 600 ]]
public=$(cat "$key.pub")
register_deploy_key
[[ $(cat "$key.pub") == "$public" ]]
ssh-keygen -l -f "$known_hosts" | grep -q 'SHA256:+DiY3wvvV6TuJJhbpZisF/zLDA0zPMSvHdkr4UvCOqU'
printf '%s\n' 'Installer bootstrap, local-install plans and deploy-key tests passed.'
