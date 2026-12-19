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

Reboot to load the Finnish keyboard layout and the LXQt/LightDM session.
Set each family's local password interactively with `sudo passwd USER`. The
installer creates the accounts locked, with separate home directories.

| Account | Oppikone role |
| --- | --- |
| `oppilapsi1` | Child |
| `oppilapsi2` | Child |
| `oppivanhempi1` | Parent |
| `oppivanhempi2` | Parent |

Parent accounts are standard Linux users with a separate Oppikone role.
Use the existing administrative account for maintenance. Existing non-root
members of Debian's `sudo` group also receive a Kisakirjoittaja profile and
can manage the app's child autostart setting. The installer leaves
SSH configuration, authorized keys, and existing administrative memberships
alone. It refuses to adopt a conflicting username without its expected role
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
sudo ./install.sh --reset-progress oppilapsi1
```

Keep state, real household data, credentials and keys outside Git.

## Desktop defaults

After an install or update, sign out of LXQt and sign back in (or reboot).
Each account gets the Leech theme, a visible **Valikko** launcher, and the
BlueFeathers wallpaper the first time it enters LXQt with these defaults.
Desktop shortcuts include Kisakirjoittaja, Koodipaja, Tux Paint and QTerminal,
alongside Home and Trash. The **Pelit** folder contains executable, individually
trusted shortcuts to the installed graphical game collection. The folder is
synchronized at every LXQt login, and previous default game shortcuts are
moved into it. FeatherPad and Nano are available from the application menu. An
update removes the retired Koodipolku application and removes its default
shortcut at the next LXQt login. Older default FeatherPad, Nano, Computer and
Network shortcuts are also migrated.
The defaults also apply to new users. Later logins and installer reruns preserve
personal desktop customization.
To choose the DarkStreaks wallpaper, open desktop preferences and select
`/usr/local/share/oppikone/wallpapers/DarkStreaks.png`.

## Offline retro games

The optional games module installs Debian packages with `--no-install-recommends`.
Finnish launchers appear under **Pelit** in LXQt and together in the **Pelit**
folder on each user's desktop after login. The installer marks each supplied
shortcut executable and trusted through GVFS. The selected collection and chess
preference are saved in `/etc/oppikone/games.conf` and respected by updates.

| Installer choice | Included games |
| --- | --- |
| `sudo ./install` (light, on a fresh install) | Pasianssi, Miinaharava, Mahjong, XGalaga, XScavenger, XBlast-TNT, XSok, Bomberclone, Amoebax and AlienBlaster |
| `sudo ./install --games=retro` | Light collection plus pacman.c, Quadrapassel, Frozen Bubble, LBreakoutHD, Pingus and Alex4 |
| `sudo ./install --games=full` | Retro collection plus SuperTux, Trophy, Ri-li and X-Moto |
| `sudo ./install --games=none` | Skip installing game packages |
| `sudo ./install --chess` | Enable optional GNU Chess with XBoard |
| `sudo ./install --no-chess` | Skip installing the optional chess packages |

The collections contain graphical games. Older terminal-game packages already
installed by Debian remain available separately. The optional profiles contain
the graphics-sensitive and larger games pending performance verification on the
physical HP Stream.

On the existing Debian 13 development VM, APT estimated additional installed
space, including shared dependencies, of approximately 53 MiB for light,
135 MiB for retro and 681 MiB for full. Adding chess to full brings the
estimate to 685 MiB. These estimates include the SVG repair and the Alex4 data
packaging dependencies where applicable.

Alex4 is supplied by the official Debian `contrib` archive. The retro and full
install profiles retrieve its upstream freeware data archive during installation,
verify its SHA-256 checksum and produce the local `alex4-data` package using
Debian's game-data-packager. The temporary APT source configuration preserves
the system's existing repository configuration. The other games install
directly from Debian main. See https://packages.debian.org/trixie/alex4 and
https://wiki.debian.org/Games/GameDataPackager.

The installer explicitly includes the Debian SVG loader `librsvg2-common`
(0.4 MiB) to repair Mines and Mahjong graphics. Their launchers use Cairo for
static game boards, matching the dark GTK appearance to the default Breeze Dark
icons. The games run locally after installation.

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

The target network policy is no internet access for children and normal
internet access for parents and the maintenance administrator. The installer
currently leaves Debian's network policy in effect. Use the current build for
development and VM testing. Child internet isolation needs separate VM
validation before family deployment.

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
