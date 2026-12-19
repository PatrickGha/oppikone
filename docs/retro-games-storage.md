# Retro-games build storage inventory

The installer builds the 16 playable games from `iGentAI/retro-games` at
revision `4c6cdffd43af0bd7c83022321c96f6bec9eebd8b` with Rust 1.100.1, the
minimal Rust profile and the repository's locked Cargo dependencies. It keeps
build files and records the installation footprint for future cleanup.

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
isolated compiler for subsequent updates.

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

The manual VM build and the new managed build cache are separate installations.
Account for both when evaluating future cleanup, and preserve the compiler needed
by Koodipaja and the runtime libraries needed by the games.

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
| **Total retained build cache** | **858.8 MiB** |
| **Installed playable executables** | **20.9 MiB** |

No additional APT packages were required on this VM because the earlier manual
installation already supplied the dependencies. Based on its previous APT
transactions, the new installer would add about 2 MiB of direct build-package
files to the earlier Debian baseline (`libasound2-dev`, `pkg-config`, `pkgconf`,
`pkgconf-bin`, `libpkgconf3` and `libcurl4t64`), plus any additional dependencies
needed on a different system. The per-installation ledger records the actual
packages and sizes. The existing manual Rust installation and build directory
were retained.
