# Retro-games build storage inventory

The installer builds the 16 playable games from `iGentAI/retro-games` at
revision `4c6cdffd43af0bd7c83022321c96f6bec9eebd8b` with Rust 1.100.1, the
minimal Rust profile and the repository's locked Cargo dependencies. It records
the installation footprint before removing build files at the end of installation.

## Existing manual build on the Debian 13 VM (19 December 2026)

Measured allocated bytes before the automated installation:

| Item | Location | Size |
| --- | --- | ---: |
| Rust toolchain, standard profile | `/home/ville/.rustup` | 1,536 MiB |
| Cargo registry, sources and cache | `/home/ville/.cargo` | 81 MiB |
| Retro-games checkout with build output | `/home/ville/retro-games` | 172 MiB |
| Playable executables (included in checkout total) | `target/release/` inside checkout | 20.8 MiB |

APT history confirms the manual installation added `libasound2-dev`, `pkg-config`,
`pkgconf`, `pkgconf-bin`, `libpkgconf3`, `libcurl4t64`, `libgit2-1.9`,
`libhttp-parser2.9`, `libmbedtls21`, `libmbedx509-7` and `rustup`. These packages
have approximately 10.8 MiB of installed files. The temporary Debian `cargo`
package was removed by the installation of `rustup`, which also removed the
previously installed Debian `rustc`, `libstd-rust-1.85` and `libstd-rust-dev`.
The original Oppikone installer used Debian `rustc` to build Koodipaja.

## Automated installation inventory

The installer extracts the Debian rustup archive in its private cache and uses
it to install a pinned minimal Rust toolchain. This avoids replacing Debian's
Rust compiler. If Debian rustup is already installed, Koodipaja uses the
isolated compiler for that installation. Final cleanup makes the Debian compiler
available for temporary installation on the next update.

- `/var/cache/oppikone/retro-games/rustup-deb` and `rustup-package` hold the
  downloaded Debian archive and extracted files.
- `/var/cache/oppikone/retro-games/rustup` and `rustup-cargo` hold the isolated
  Rust toolchain and its configuration.
- `/var/cache/oppikone/retro-games/build` holds the source checkout, Cargo crate
  registry and compilation output. The build runs as an unprivileged user.
- `/var/lib/oppikone-retro-games` contains the pinned source revision,
  `packages-before.tsv`, `packages-after.tsv`, `added-packages.tsv` (package name
  and installed KiB) and `storage.tsv` (allocated bytes and paths). The installer
  accumulates only packages added during its own build-dependency transactions.
- `/usr/local/lib/oppikone/retro-games/bin` holds the playable executables.
  `/usr/local/bin` contains the command links to them. The games need the ALSA
  runtime library (`libasound2t64`), along with standard system libraries.
- `/usr/local/share/oppikone/PäätePelit` is the desktop command-list template.

The final stage removes the managed cache, marks build prerequisites automatic
and runs APT autoremove and distclean. It retains the game executables, learning
applications and runtime libraries. On subsequent updates the compiler is
installed temporarily again. A previously built game revision is reused.

## Measured managed installation on the Debian 13 VM (19 December 2026)

The full Oppikone install successfully built all 16 games and rebuilt Koodipaja.
The managed cache and executable files occupied the following allocated space.

| Item | Size |
| --- | ---: |
| Minimal Rust toolchain | 599.5 MiB |
| Cargo registry and downloaded crates | 81.0 MiB |
| Pinned source checkout | 1.4 MiB |
| Compilation output, including the built game copies | 168.0 MiB |
| Downloaded rustup archive and extracted package | 8.9 MiB |
| **Total build cache before cleanup** | **858.8 MiB** |
| **Installed playable executables** | **20.9 MiB** |

No additional APT packages were required on this VM because the earlier manual
installation already supplied the dependencies. Based on its previous APT
transactions, the new installer would add about 2 MiB of direct build-package
files to the earlier Debian baseline (`libasound2-dev`, `pkg-config`, `pkgconf`,
`pkgconf-bin`, `libpkgconf3` and `libcurl4t64`), plus any additional dependencies
needed on a different system. The per-installation ledger records the actual
packages and sizes. The manual VM build and managed cache were both initially
retained for measurement. The final cleanup now removes the managed cache on
every successful installation. The known manual VM build is migrated once by
explicitly selecting its home directory with `OPPIKONE_LEGACY_RETRO_HOME` during
installation; the migration verifies the pinned upstream checkout and removes
its build directory and known Rust cache files.

## Measured final cleanup on the Debian 13 VM (19 December 2026)

The VM used 7,113,924,608 bytes before cleanup and 2,774,040,576 bytes after
cleanup and a second successful update (6.63 GiB and 2.58 GiB respectively).
Approximately 4.04 GiB was freed. The old manual Rust build and managed build
cache were removed, Tux Paint and unused packages were uninstalled, and the APT
cache decreased to 60 KiB. The second update reused the existing game binaries,
installed Debian Rust temporarily to rebuild Koodipaja, and removed the compiler
again. The 16 terminal games, three graphical games and both learning apps were
verified after cleanup.
