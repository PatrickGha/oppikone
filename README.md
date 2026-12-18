# Oppikone

Oppikone is a Finnish-language learning environment for the HP Stream 14.
The target is Debian 13 with a minimal LXQt desktop, 2 GB RAM and 32 GB storage.

## Install on Debian 13

Install minimal Debian with a working package mirror, Git, and an administrative account with sudo access. Clone this repository and run the following from the checkout.

```sh
./install.sh --dry-run
sudo ./install.sh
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
Use the existing administrative account for maintenance. The installer leaves
SSH configuration, authorized keys, and existing administrative memberships
alone. It refuses to adopt a conflicting username without its expected role
group or to replace a different selected display manager.

## Update or reset

```sh
./install.sh --dry-run --update
sudo ./install.sh --update
./install.sh --dry-run --reset-progress oppilapsi1
sudo ./install.sh --reset-progress oppilapsi1
```

Update applies the current checkout and refreshes the packages in its manifests.
From the maintenance account, use `git pull --ff-only` before updating to a new
GitHub revision. The checkout needs read access to the private repository.
Install and update preserve existing challenge progress. Reset makes a private
SQLite backup and clears the named profile's learning progress. SQLite state
and backups live in `/var/lib/oppikone`. Keep that directory, real household data,
credentials and keys outside Git. Dry-run prints commands and uses the current
host for read-only account and desktop checks. Run it on the target for a
host-specific preview.

## Desktop defaults

After an install or update, sign out of LXQt and sign back in (or reboot).
Each account gets the Leech theme, a visible **Valikko** launcher, and the
BlueFeathers wallpaper the first time it enters LXQt with these defaults.
Desktop shortcuts include Oppikone, Koodipolku, Tux Paint, QTerminal,
Aisleriot, Mines and Mahjongg, alongside Home and Trash. The installed shortcut
copies are trusted individually so they open directly. FeatherPad and Nano are
available from the application menu. An update removes the previous default
FeatherPad, Nano, Computer and Network shortcuts at the next LXQt login.
The defaults also apply to new users. Later logins and installer reruns preserve
personal desktop customization.
To choose the DarkStreaks wallpaper, open desktop preferences and select
`/usr/local/share/oppikone/wallpapers/DarkStreaks.png`.

## Learning application

Open Oppikone from the LXQt menu. It opens automatically for child profiles.
Close it with **Sulje** or the window controls. A parent can toggle **Avaa
Oppikone lasten kirjautuessa** from the app. Challenges are optional. The
desktop, terminal, files, educational applications and installed games work
regardless of activity in Oppikone.

All four family accounts can practice adaptive letters, Finnish words and
sentences, creative writing and introductory terminal exercises offline.
Successful exercises earn achievements and extra in-app story prompts.

Koodipolku introduces coding to younger children with visual arrow commands.
Children build and run a sequence of instructions to guide a robot to a star
in five progressively harder puzzles. It works offline and replaces KTurtle
on new and updated installations.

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
to resize the editor, output and exercise panes. Choose a lesson, edit its
starter code and press **Suorita** or F5. The four Finnish exercises check
standard output and remember completed exercise IDs for each Linux user in
`~/.local/state/oppikone/trainer.sqlite3` (or under `XDG_STATE_HOME`).

Install and update build the native Rust executable locally with Debian's
rustc. Tk provides the window and SQLite stores the curriculum. Building
uses no Cargo registry packages. For a development build, run
`trainer/build.sh /tmp/koodipaja` and launch `/tmp/koodipaja/koodipaja`.
The development machine needs rustc, sqlite3, Tk (wish), Python 3, GNU
coreutils and util-linux.

Edit `trainer/curriculum.sql` to add exercises with stable numeric IDs.
Each row selects its language. Add interpreters in `trainer/src/runner.rs`.
Programs run as the learner in a temporary working directory with a four-second
timeout and bounded output. They have the learner's ordinary filesystem and
network permissions. This version supports non-interactive scripts and grades
their output. It does not evaluate which coding technique produced the answer.
