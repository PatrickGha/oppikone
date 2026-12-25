# Oppikone

Oppikone is a Finnish-language learning environment for the HP Stream 14.
The target is Debian 13 with a minimal LXQt desktop, 2 GB RAM and 32 GB storage.

## Install on Debian 13

Install minimal Debian with a working package mirror and an administrative
account with sudo access. Copy the complete source tree from this repository
to the target machine and run the installer in that directory.

```sh
sudo ./install
```

On a new installation, the installer prompts for both children's Linux login
names. It saves the selected names in `/etc/oppikone/children.conf`; later
updates reuse them, including for the internet restrictions. Existing Oppikone
child accounts are adopted on upgrade. Set each local password interactively
with `sudo passwd USER`. The installer creates new accounts locked, with
separate home directories. Reboot to load the Finnish keyboard layout and the
LXQt/LightDM session.

| Account | Oppikone role |
| --- | --- |
| First chosen username | Child |
| Second chosen username | Child |
| `ville` | Administrator and parent |

Ville is the existing administrative account for both parents and maintenance.
Updates retire the former two parent accounts and archive their home directories
under `/var/backups/oppikone-retired-users`, accessible only to root. Existing non-root
members of Debian's `sudo` group also receive a Kisakirjoittaja profile and
can manage the app's child autostart setting. The installer leaves
SSH configuration, authorized keys, and existing administrator memberships
alone. Child accounts use standard user privileges. It refuses to adopt a conflicting username without its expected role
group or to replace a different selected display manager.

## Update or reset

```sh
sudo ./install
```

The same command installs or updates Oppikone from the source tree staged on
the target machine. The development machine can transfer a fresh GitHub
revision as an archive or via SSH before each update. The target needs access
to Debian's package mirror; GitHub credentials are unnecessary for this workflow.

For direct GitHub downloads, `sudo ./install --download` (or running the
standalone `install` file without a source tree) downloads the published
version into a temporary directory. If existing GitHub credentials are
rejected, that workflow supports one-time registration of a read-only deploy
key under the repository's [Deploy keys settings](https://github.com/PatrickGha/oppikone/settings/keys).
The private key stays in `/etc/oppikone/github` on the target machine.

Both installation and update build Koodipaja system-wide from the repository,
including the complete curriculum database generated from the tracked lesson
sources. Each user's Koodipaja progress and preferences persist in that user's
state directory. To preview the staged installation, use `./install --dry-run`.
The original `sudo ./install.sh` command also installs from the local tree.

Reset makes a private SQLite backup and clears the named profile's learning
progress. SQLite state and backups live in `/var/lib/oppikone`.

```sh
sudo ./install.sh --reset-progress CHILD_USERNAME
```

Keep state, real household data, credentials and keys outside Git.

## Desktop defaults

After an install or update, sign out of LXQt and sign back in (or reboot).
The installer synchronizes the reference Debian 13 VM desktop for every regular
local account, including existing profiles with earlier setup markers. It
applies the same preferences again just before the next LXQt login, so a running
session saving its old settings on logout cannot undo the update. Future users
receive the reference profile at their first LXQt login.

The managed profile includes the Finnish keyboard layout and locale, Helsinki
time zone, Leech theme and palette, Breeze Dark icons, fonts, bottom panel with
the **Valikko** button, Openbox bindings, LXQt keyboard shortcuts, terminal
appearance and shortcuts, FeatherPad settings and the Bliss background.
Examples include Ctrl+Alt+T for QTerminal, Ctrl+Alt+E for the file manager,
Alt+F1 for the menu, Alt+F2 for the runner and Ctrl+Alt+D for the desktop.
Brightness keys and monitor controls use the available hardware.

The installer places all seven VM desktop items in each user's own desktop
directory, including accounts that have never logged in. These are **Pelit**,
**Kisakirjoittaja**, **Koodipaja**, **PäätePelit**, **QTerminal**, **Roskakori**
and the user's home folder, labelled with their own name. PCManFM-Qt updates
the Trash icon and its label as the contents change. The **Pelit** folder contains executable, individually
trusted shortcuts to the installed graphical game collection. The folder is
synchronized at every LXQt login, and previous default game shortcuts are
moved into it. FeatherPad and Nano are available from the application menu. An
update removes the retired Koodipolku and Tux Paint applications and their default
shortcuts at the next LXQt login. Older default FeatherPad, Nano, Computer and
Network shortcuts are also migrated.

Personal files, exercise progress and browser data are separate from the
managed profile. A first backup of replaced preferences is stored in each
account's `~/.config/oppikone/before-vm-profile/`. Personal changes made after
the initial login persist until the next installer run.
The installer downloads Microsoft's official high-resolution Bliss version for
the default background. BlueFeathers and DarkStreaks remain available under
`/usr/local/share/oppikone/wallpapers/` in desktop preferences.

## Offline games

The games module installs Pasianssi (Aisleriot), Miinaharava (GNOME Mines),
Mahjong (GNOME Mahjongg), Holotz's Castle, Trigger Rally and
C-evo: Distant Horizon with `--no-install-recommends`. Finnish launchers
appear under **Pelit** in LXQt and together in the **Pelit** folder on each
user's desktop after login. The installer marks each supplied shortcut executable
and trusted through GVFS.

Running `sudo ./install` on an existing installation removes the other game
packages and their launcher overrides. The Pelit folder is synchronized at the
next login. Use `sudo ./install --games=none` to skip installing games. The
selected preference is saved in `/etc/oppikone/games.conf` and respected by
updates. Older retro and full selections now use the same collection.

The installer explicitly includes the Debian SVG loader `librsvg2-common`
(0.4 MiB) to repair Mines and Mahjong graphics. Their launchers use Cairo for
static game boards, matching the dark GTK appearance to the default Breeze Dark
icons. The games run locally after installation.

The default installation also builds all 16 terminal games from the
[retro-games repository](https://github.com/iGentAI/retro-games) at revision
`4c6cdffd43af0bd7c83022321c96f6bec9eebd8b`, using Rust 1.100.1 and the locked
Cargo dependencies. Enter a game name such as `pacman`, `tetris`, `snake` or
`battleship` from QTerminal. Each user receives a **PäätePelit** text file on
their desktop listing every command. The executable files are installed in
`/usr/local/lib/oppikone/retro-games/bin` and linked from `/usr/local/bin`.

The installer uses `/var/cache/oppikone/retro-games` for the isolated compiler,
downloaded dependency sources and build outputs. It records newly installed
build packages and their installed sizes in
`/var/lib/oppikone-retro-games/added-packages.tsv`, and allocated disk usage in
`/var/lib/oppikone-retro-games/storage.tsv`. See the
[build storage inventory](docs/retro-games-storage.md) for the measured build sizes.
After all programs and services are installed, the final cleanup removes Tux
Paint, retired packages, unused build dependencies, the retro-games build cache
and downloaded APT archives and indexes. The executable games and learning
applications and their data remain installed. Subsequent updates reinstall
the required compiler temporarily and reuse the previously built terminal games
when their pinned revision is already installed.

## Kisakirjoittaja

Open Kisakirjoittaja from the LXQt menu or desktop shortcut. It opens
automatically for child profiles when enabled by a parent in settings.
The settings cog offers four practice modes:

- **Ohjattu:** starts with six common letters and measures the time and accuracy
  of individual keystrokes. New letters become available when the learner
  achieves the target. Exercises use real words where possible and otherwise
  language-specific letter combinations, with an emphasis on the weakest key.
  The colored letter row shows progress. Hover over a letter for its speed and
  accuracy. The method is inspired by the documented Keybr guided learning
  algorithm (https://github.com/aradzie/keybr.com).
- **Sanat:** random words from all Shakespeare books in the chosen language.
- **Lauseet:** random sentences from the same collection, with source titles.
  The word target selects the nearest combined length.
- **Kirja:** choose a work and type its passages in original order. Each user's
  place in each book is stored automatically, including any partially written
  sentence. Complete sentences are preferred, and commas or semicolons may
  serve as boundaries if the closest total differs by more than four words.
  A completed book can be restarted
  explicitly from settings.

The shared offline curriculum database contains all 44 works of the English
Project Gutenberg complete works edition, 36 Finnish plays translated by Paavo
Cajander, and thirty of his sonnet translations. See `trainer/books/README.md`
for the editions, source links and normalization. The compressed source archive
is bundled in the repository and imported by the installer.

Correct characters turn green, errors appear in yellow, and Backspace restores
the expected character. Reaching the final character records accuracy and speed
and opens the next exercise. Timing begins on the first keystroke. The scalable
keyboard displays pressed keys, finger colors and a next-key hint after 3.5
seconds by default. Choose standard Finnish or US QWERTY to match the operating
system keyboard and select the corresponding exercise language.

Settings include target speed, daily practice time, lesson length, word repeats,
letter unlocking and order, natural words, capitalization and punctuation,
inactivity reset (15 seconds by default), error assists, keyboard visibility,
finger colors, key hints, font size, cursor, whitespace markers, sounds and
light/dark appearance. Settings, per-key statistics and reading positions are
stored per profile. Kisakirjoittaja and Koodipaja use shared Keybr-inspired
palettes, Open Sans for the interface, and Ubuntu Mono for typing and code.
The installer installs the bundled fonts system-wide. See
`installer/fonts/README.md` for font sources and licenses.

Koodipaja provides offline Finnish Python programming lessons from beginner
to advanced topics, including spaced repetition.

The installer enables an nftables firewall rule for both child UIDs covering
IPv4 and IPv6, including IP traffic over loopback. Local Unix sockets used by
the learning apps remain available. The rule is restored at boot and on updates.
NetworkManager configuration changes from a child account require administrator
authentication. Ville can temporarily allow access for both children, restore
the block or check its status from a terminal.

```sh
sudo oppikone-internet allow
sudo oppikone-internet block
sudo oppikone-internet status
```

From a child's LXQt session, `pkexec /usr/local/sbin/oppikone-internet allow`
uses the administrator authentication dialog. A reboot restores the block.
The firewall applies independently of application progress and leaves Ville's
network and maintenance SSH access available.

Run the developer tests on CachyOS with:

```sh
PYTHONPATH=src/oppikone python3 -m unittest discover -s tests -v
```

See the [implementation plan](docs/implementation-plan.md) for the full
curriculum, Debian testing and HP Stream verification.

## Python trainer

Koodipaja opens from Education or its desktop shortcut. Drag either divider
to resize the editor, output and exercise panes. The trainer selects exercises
that are due for review, followed by new exercises. The Finnish Python
curriculum contains 926 short exercises in 64 sections,
following the topic order of the University of Helsinki 2026 programming MOOC
(parts 1–14). Each includes a hidden hint and related learning material with
explained examples. Opening either locks the current exercise rating to **Vaikea** until the
exercise is completed and scheduled. The warning can be dismissed for the
current day or permanently, with the preference available in **Asetukset**.
Settings also provide light/dark themes and normal/hard exercise modes. Hard
mode starts the exercise with an empty editor; normal mode provides starter
code. Starter code uses tabs for indentation, displayed four characters wide. Changing the mode updates an untouched editor immediately and applies
to the next exercise if the learner has already edited the current one.
**Lisäasetukset** asks the desktop's PolicyKit authentication agent for an
administrator password (a member of Debian's `sudo` group). An authenticated
administrator can jump to any section and set the starting point for new
exercises. Existing due reviews continue to take priority after the jump.
Revisiting a fully completed section makes its first exercise due. The app
uses `pkexec` and the LXQt authentication agent, and performs learning-related
writes as the learner. Inline code and code examples use distinct formatting
in tasks, hints and material.

**Suorita** (F5) runs the program and displays its output or errors. **Tarkista**
(F6) checks the expected output and required Python constructs. A correct
answer opens a popup where the learner selects **Vaikea** or **Helppo** before
continuing. The scheduler initially repeats hard exercises after 20 minutes and
easy exercises after one day. Subsequent easy ratings double the interval up
to one year. Hard ratings halve it within a 20-minute-to-two-hour range. For example, Helppo → Vaikea → Helppo → Helppo schedules reviews after
one day, two hours, one day and two days respectively. The rating popup
shows the interval before the learner chooses. When nothing is due, the
trainer displays the next review time and waits for it.
Each Linux user keeps their own review schedule and completion history in
`~/.local/state/oppikone/trainer.sqlite3` (or under `XDG_STATE_HOME`).

Install and update build the native Rust executable locally with Debian's
rustc. Tk provides the window and SQLite stores the curriculum. Building
uses no Cargo registry packages. For a development build, run
`trainer/build.sh /tmp/koodipaja` and launch `/tmp/koodipaja/koodipaja`.
The installer installs the required Debian packages and builds the complete
curriculum automatically. The development machine needs rustc, sqlite3,
Tk (wish), Python 3, GNU
coreutils and util-linux. The game sections additionally use Pygame
(`python3-pygame` on Debian).

Edit the `trainer/curriculum_*.py` content files to add exercises. The build
expands reusable series into SQLite, keeping stable numeric IDs and shared
section material. Each exercise specifies a task, starter code, required Python
constructs, expected output and optional practice input/files. All Pygame
exercises run with an offscreen display and test observable game state.

Curriculum content is licensed CC BY-NC-SA 4.0 and adapts topics from the
[University of Helsinki 2026 Python MOOC](https://ohjelmointi-26.mooc.fi/),
whose authors are Erkki Kaila, Antti Laaksonen, Matti Luukkainen and Arto Hellas
(formerly Vihavainen). Every exercise provides the relevant original section
and credits. [Course credits](https://programming-26.mooc.fi/credits/) ·
[CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).

Add interpreters in `trainer/src/runner.rs`. Python requirements are checked
with the standard library AST parser in `trainer/src/check.py`. Programs run
as the learner in a temporary working directory with a four-second timeout
and bounded output. They have the learner's ordinary filesystem and network
permissions. Scripts read the supplied input and may use exercise-specific files.
The trainer grades output, required syntax and any specified file contents.
Run `python3 trainer/validate_curriculum.py /tmp/koodipaja/koodipaja` to validate
all reference solutions, including the Pygame exercises.
