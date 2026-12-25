# Oppikone implementation plan

## Debian baseline

Use Ville's Debian 13 VM desktop as the shared LXQt reference for the HP Stream.
Keep development and Git history on CachyOS. The bootstrap path is minimal
Debian, a checkout, and `sudo ./install.sh`. Local passwords are assigned with
`passwd`. Keep credentials, account-specific settings, and SQLite data outside
Git. Preserve administrative memberships and SSH settings.

The tracked manifests install LXQt core with Openbox, LightDM and its GTK
greeter, Breeze icons, LXQt power management, UPower and brightnessctl. The
desktop has Firefox ESR with its Finnish language pack. The offline selection
includes FeatherPad, QTerminal, nano and the Finnish offline Python
trainer Koodipaja. The games module installs Aisleriot, GNOME Mines, GNOME
Mahjongg, Holotz's Castle, Trigger Rally and C-evo: Distant Horizon by
default. Updates remove the retired game packages and their shortcuts.
The 16 Rust terminal games are compiled from the pinned retro-games source and
installed system-wide, with a Finnish PäätePelit command list on each desktop.
Record build packages and cache sizes, then remove build-only dependencies and
cache files after the complete installation.

Install the captured LXQt palette, panel, Leech theme, Microsoft Bliss wallpaper,
Openbox, terminal and global keybindings and desktop launchers for all regular
accounts. Synchronize existing profiles as their owners during installation and
once before the next LXQt login. New accounts receive the same template on
first login. Preserve personal files and keep a copy of the prior managed settings.
BlueFeathers and DarkStreaks are alternate wallpapers. Koodipaja provides structured Python
practice and a locally generated curriculum database on fresh installs and updates.
Trust the installed copies of application shortcuts individually through GVFS.
Keep Home and Trash on the desktop with Kisakirjoittaja, Koodipaja, QTerminal
and a Pelit folder containing trusted shortcuts to the installed graphical games. Game launchers also appear under Pelit in LXQt.

The portable desktop settings are tracked in `installer/desktop/profile`.
Keep monitor-specific settings, hardware identifiers and user data outside
the profile. Compare the HP's real display, backlight and lid behavior against
the reference during hardware rollout. Live APT mirrors supply security updates. Use a
dated APT snapshot to reproduce a historical package set.

## Accounts, progress and internet

Prompt for two child usernames on a new installation, save them in the
root-owned account configuration and reuse them on later updates. Older
installations adopt their existing child accounts. The two children and Ville
each have an independent profile. Children use
a normal Debian LXQt session. They can close or skip Kisakirjoittaja at any point and
open the terminal, files, applications and games directly from the desktop.
Both parents share Ville's existing administrative account. Retire the older
parent accounts and archive their home directories privately for the administrator.

The installer enables an nftables inet output rule using the two child UIDs.
The systemd service restores it at boot. The administrator can temporarily allow
or block access using `oppikone-internet`; NetworkManager changes from the child
accounts require administrator authentication through polkit. Verify the policy
with IPv4, IPv6, DNS and terminal clients, plus continued administrator SSH and
local app access. Keep the network policy independent of learning progress.

A systemd-managed unprivileged Python service owns SQLite. The kernel supplies
the UID of each Unix socket peer, which the service maps to the Linux account.
The LXQt login entry checks the child's autostart setting through this service.
Ville can disable or re-enable autostart for both children in Kisakirjoittaja.
All three accounts can launch the app manually from the menu. Start with one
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
3. Exercise all three LXQt sessions. Confirm child-only autostart and parent
   controls, role isolation, independent progress, typing metrics and recovery
   after service restart. With the app closed or its service stopped, verify
   the desktop, terminal, files and games remain usable. Play each game
   offline and verify the writing and programming exercises.
4. Verify Finnish input, app translations, brightness keys, suspend, Wi-Fi,
   sound, touchpad, available disk space and responsiveness with Firefox open
   on the physical HP Stream.
