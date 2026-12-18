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
./install.sh --local --dry-run --update > "$work/local-plan"
! grep -q 'Lataa GitHubin master-haara' "$work/local-plan"
./install --dry-run --reset-progress oppilapsi1 > "$work/reset-plan"
grep -q 'reset oppilapsi1' "$work/reset-plan"
! grep -q 'Lataa GitHubin master-haara' "$work/reset-plan"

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
