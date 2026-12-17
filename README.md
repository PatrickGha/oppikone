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
Install and update preserve existing challenge progress. Reset makes a private
SQLite backup and clears the named profile's learning progress. SQLite state
and backups live in `/var/lib/oppikone`. Keep that directory, real household data,
credentials and keys outside Git. Dry-run prints commands and uses the current
host for read-only account and desktop checks. Run it on the target for a
host-specific preview.

## Learning application

Open Oppikone from the LXQt menu. It opens automatically for child profiles.
Close it with **Sulje** or the window controls. A parent can toggle **Avaa
Oppikone lasten kirjautuessa** from the app. Challenges are optional. The
desktop, terminal, files, educational applications and installed games work
regardless of activity in Oppikone.

All four family accounts can practice adaptive letters, Finnish words and
sentences, creative writing and introductory terminal exercises offline.
Successful exercises earn achievements and extra in-app story prompts.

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
