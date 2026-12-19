# Oppikone implementation plan

## Debian baseline

Use the working HP Stream's Debian 13 minimal LXQt desktop as the reference.
Keep development and Git history on CachyOS. The bootstrap path is minimal
Debian, a checkout, and `sudo ./install.sh`. Local passwords are assigned with
`passwd`. Keep credentials, account-specific settings, and SQLite data outside
Git. Preserve administrative memberships and SSH settings.

The tracked manifests install LXQt core with Openbox, LightDM and its GTK
greeter, Breeze icons, LXQt power management, UPower and brightnessctl. The
desktop has Firefox ESR with its Finnish language pack. The offline selection
includes FeatherPad, QTerminal, nano, Tux Paint and the Finnish offline Python
trainer Koodipaja. The optional games module installs the light Debian retro
graphical collection by default, including Aisleriot, GNOME Mines, GNOME Mahjongg,
XGalaga, XScavenger, XBlast-TNT, XSok, Bomberclone, Amoebax and AlienBlaster.
The optional retro and larger graphics-sensitive collections include the other
games, while offline GNU Chess with XBoard remains an explicit option. See the
README for package choices and measured disk size. [Debian game packages](https://packages.debian.org/trixie/games/)

Apply the Leech LXQt theme, visible menu button, BlueFeathers wallpaper and
desktop application shortcuts before each account's first LXQt session after
installation or update. Provide DarkStreaks as an alternate wallpaper and
preserve subsequent user customizations. Koodipaja provides structured Python
practice and a locally generated curriculum database on fresh installs and updates.
Trust the installed copies of application shortcuts individually through GVFS.
Keep Home and Trash on the desktop with Kisakirjoittaja, Koodipaja, Tux Paint,
QTerminal and a Pelit folder containing trusted shortcuts to the installed graphical games. Game launchers also appear under Pelit in LXQt.

Capture the working laptop's package selection, icon and LXQt defaults,
display manager, suspend and lid behavior, backlight provider, function keys,
firmware and disk layout with a read-only inventory. Record reusable settings
with household details removed, along with the Debian installer checksum and
resolved package versions. Live APT mirrors supply security updates. Use a
dated APT snapshot to reproduce a historical package set.

## Accounts, progress and internet

Four standard family accounts each have an independent profile. Children use
a normal Debian LXQt session. They can close or skip Kisakirjoittaja at any point and
open the terminal, files, applications and games directly from the desktop.
Parents have normal internet access without sudo, and the maintenance
administrator retains normal internet and administrative access.

The target policy is continuous internet denial for child accounts, regardless
of learning activity. The current installer leaves Debian networking in effect
while the policy is pending. Design and test account-level enforcement in a
disposable VM before adding it to the installer or enabling it on the HP Stream.
Verify child denial through browsers, terminal clients, IPv4 and IPv6, DNS and
shared services, including after relogin and reboot. Verify normal parent and
administrator access, including maintenance SSH, before and after each VM
test. Keep all networking policy independent of Oppikone progress and uptime.

A systemd-managed unprivileged Python service owns SQLite. The kernel supplies
the UID of each Unix socket peer, which the service maps to the Linux account.
The LXQt login entry checks the child's autostart setting through this service.
Either parent can disable or re-enable autostart for both children in Kisakirjoittaja.
All four accounts can launch the app manually from the menu. Start with one
lightweight Tkinter process per open window and keep the service local and
offline. Measure actual memory and disk usage on Debian before expanding the
package list.

Keep exercise and UI content Finnish and source code and developer docs English.
Record typing results and settings per profile. Installer updates preserve
existing progress and autostart preferences, and back up older schemas before
migration. Targeted resets back up and clear one profile's recorded progress.

## Typing curriculum

Kisakirjoittaja offers word and sentence practice. Copied exercises record
positional accuracy and five-character words per minute measured from the first
keystroke. The learner can set a target speed, an inactivity reset interval,
punctuation and capitalization preferences, and light/dark appearance. An
inactivity reset clears the entry while preserving the current prompt.
Future material expansion can build on these settings.

Koodipaja contains a separate Finnish programming curriculum and spaced
repetition schedule. Both apps use a shared Tk theme and install system-wide.

## Acceptance and rollout

1. Run automated tests on CachyOS with
   `PYTHONPATH=src/oppikone python3 -m unittest discover -s tests -v`.
2. Run the installer on a fresh minimal Debian VM or disposable snapshot with
   2 GB RAM and a 32 GB disk. Test dry-run, fresh install, rerun, update and
   targeted reset. Verify the administrative SSH path before and after.
3. Exercise all four LXQt sessions. Confirm child-only autostart and parent
   controls, role isolation, independent progress, typing metrics and recovery
   after service restart. With the app closed or its service stopped, verify
   the desktop, terminal, files and games remain usable. Play each game
   offline and verify the writing and programming exercises.
4. Verify Finnish input, app translations, brightness keys, suspend, Wi-Fi,
   sound, touchpad, available disk space and responsiveness with Firefox open
   on the physical HP Stream.
