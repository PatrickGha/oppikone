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
trainer Koodipaja, plus Debian's
Aisleriot Solitaire, GNOME Mines and GNOME Mahjongg. Use the individual game
packages and check their desktop translations and resource use. Evaluate GNOME
Chess with a packaged engine limited to one thread and a small hash after
measuring the base system. [Debian game packages](https://packages.debian.org/trixie/games/)

Apply the Leech LXQt theme, visible menu button, BlueFeathers wallpaper and
desktop application shortcuts before each account's first LXQt session after
installation or update. Provide DarkStreaks as an alternate wallpaper and
preserve subsequent user customizations. Koodipaja provides structured Python
practice and a locally generated curriculum database on fresh installs and updates.
Trust the installed copies of application shortcuts individually through GVFS.
Keep Home and Trash on the desktop with Oppikone, Koodipaja, Tux Paint,
QTerminal and the three games.

Capture the working laptop's package selection, icon and LXQt defaults,
display manager, suspend and lid behavior, backlight provider, function keys,
firmware and disk layout with a read-only inventory. Record reusable settings
with household details removed, along with the Debian installer checksum and
resolved package versions. Live APT mirrors supply security updates. Use a
dated APT snapshot to reproduce a historical package set.

## Accounts, progress and internet

Four standard family accounts each have an independent profile. Children use
a normal Debian LXQt session. They can close or skip Oppikone at any point and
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
Either parent can disable or re-enable autostart for both children in Oppikone.
All four accounts can launch the app manually from the menu. Start with one
lightweight Tkinter process per open window and keep the service local and
offline. Measure actual memory and disk usage on Debian before expanding the
package list.

Keep exercise and UI content Finnish and source code and developer docs English.
Record results and letter statistics per profile. Award offline achievements
for milestones and offer extra in-app story prompts after five successful
exercises. The standard lessons and all installed games stay available.
Future additions can include app appearance options, offline educational
extras, and game-themed activities. Store creative-writing completion without
storing the writing itself. Install and update preserve progress and autostart
preferences. Back up schema v1 or v2 before migrating. Migration removes the
obsolete simulated network reward field. Targeted resets back up the state and
clear one profile's recorded learning progress.

## Typing curriculum

1. **Current slice.** Start with `a i s t`. Introduce letter groups as the
   learner accumulates accurate attempts and favor letters with more errors or
   sparse practice. Blend in Finnish words using known letters. Offer separate
   word, sentence and creative-writing modes. Copied exercises record
   positional accuracy and five-character words per minute measured from prompt
   display. Creative prompts check a minimum word count.
2. **Next iteration.** Expand the original Finnish word and sentence sets.
   Track actual keystrokes to account for corrections and time from the first
   keystroke. Add review scheduling for weak letters, shift and punctuation
   practice, a progression view, and optional parent feedback on open writing.

## Terminal curriculum

| Module | Material and checks |
| --- | --- |
| 1. Orientation | Repeat `pwd`, `ls`, `cd` and `cat`. Vary names and ask learners to predict and inspect results. The current slice gives simulated feedback for these basic commands and a review every fifth success. |
| 2. First edits | Introduce nano, opening, saving and exiting, and editing one setting at a time. The current slice opens nano in QTerminal on a temporary practice configuration and checks the saved value. Expand to comments, multiple keys and undo. |
| 3. Files | Practice absolute and relative paths, `mkdir`, `touch`, `cp`, `mv` and careful deletion. Generate fresh practice trees and verify their resulting state. |
| 4. Processes and resources | Use `ps`, `top`, `free`, `df` and `du`. Read output and compare resource consumption. Practice managing only exercise processes. |
| 5. Permissions | Read `ls -l`, apply modes with `chmod`, and distinguish owner, group and other using practice files. |
| 6. Text and scripting | Use `grep`, `sort`, `wc`, pipes and redirection. Build small shell scripts with arguments, variables, conditions and exit status. |

Expand each module with worked examples, randomized variations, repeated
practice, a mixed review every fifth exercise, and later review sessions
weighted toward prior mistakes. Run practical work in an account-owned practice
directory. Use observable results for exercise checks where possible.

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
   offline and complete a nano exercise through QTerminal.
4. Verify Finnish input, app translations, brightness keys, suspend, Wi-Fi,
   sound, touchpad, available disk space and responsiveness with Firefox open
   on the physical HP Stream.
