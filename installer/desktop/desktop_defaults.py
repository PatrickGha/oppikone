"""Synchronize the VM desktop profile at installation and before LXQt starts."""

import configparser
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


PROFILE = Path("/usr/local/share/oppikone/desktop-profile")
APPLICATIONS = (
    "/usr/local/share/applications/kisakirjoittaja.desktop",
    "/usr/local/share/applications/koodipaja.desktop",
    "/usr/share/applications/qterminal.desktop",
)
GAME_APPLICATIONS = Path("/usr/local/share/oppikone/games")
TERMINAL_GAMES_LIST = Path("/usr/local/share/oppikone/PäätePelit")
PACKAGED_APPLICATIONS = Path("/usr/share/applications")
GAME_MARKER = b"X-Oppikone-Game=true\n"
RETIRED_CODING_SHORTCUTS = {
    "koodipolku.desktop": "/usr/bin/python3 -B /usr/local/lib/oppikone/coding.py",
}
RETIRED_TUX_PAINT = {"tuxpaint.desktop": "tuxpaint"}
OBSOLETE_SHORTCUTS = {
    "featherpad.desktop": "featherpad %U",
    "nano.desktop": "nano",
    "computer.desktop": "pcmanfm-qt computer:///",
    "network.desktop": "pcmanfm-qt network:///",
}


def update_section(text, section, values):
    """Keep other Qt settings and comments intact, including escaped values."""
    lines = text.splitlines()
    header = f"[{section}]"
    if header in lines:
        start = lines.index(header) + 1
    elif section == "General" and lines and not lines[0].startswith("["):
        start = 0  # QSettings accepts ungrouped keys as General.
    else:
        lines.extend(("", header))
        start = len(lines)
    end = next((index for index in range(start, len(lines))
                if lines[index].startswith("[")), len(lines))
    remaining = dict(values)
    updated = []
    for line in lines[start:end]:
        key = line.partition("=")[0].strip()
        if key in values:
            if key in remaining:
                updated.append(f"{key}={remaining.pop(key)}")
        else:
            updated.append(line)
    updated.extend(f"{key}={value}" for key, value in remaining.items())
    return "\n".join(lines[:start] + updated + lines[end:]) + "\n"


def write_settings(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.is_file() and not path.is_symlink() and path.read_bytes() == text.encode("utf-8"):
        return
    temporary_path = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent,
                                         delete=False) as temporary:
            temporary_path = Path(temporary.name)
            temporary.write(text)
        temporary_path.replace(path)
    finally:
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)


def desktop_directory(home):
    subprocess.run(["xdg-user-dirs-update"], check=True)
    directory = Path(subprocess.check_output(
        ["xdg-user-dir", "DESKTOP"], text=True).strip())
    if not directory.is_absolute() or directory == home:
        directory = home / "Desktop"
        subprocess.run(["xdg-user-dirs-update", "--set", "DESKTOP", str(directory)], check=True)
    directory.mkdir(parents=True, exist_ok=True)
    return directory


def remove_obsolete_shortcuts(desktop, commands=OBSOLETE_SHORTCUTS):
    # PCManFM-Qt does not delete built-in shortcuts when starting with new settings.
    for name, command in commands.items():
        shortcut = desktop / name
        if not shortcut.is_file():
            continue
        entry = configparser.ConfigParser(interpolation=None, strict=False, delimiters=("=",))
        try:
            entry.read_string(shortcut.read_text(encoding="utf-8"))
        except (configparser.Error, UnicodeError):
            continue
        if (entry.get("Desktop Entry", "Type", fallback="") == "Application" and
                entry.get("Desktop Entry", "Exec", fallback="") == command):
            shortcut.unlink()


def install_shortcuts(desktop, applications=None):
    for application in map(Path, APPLICATIONS if applications is None else applications):
        if not application.is_file():
            continue
        destination = desktop / application.name
        if not destination.exists() and not destination.is_symlink():
            shutil.copyfile(application, destination)
            destination.chmod(0o755)


def mark_trusted(shortcut):
    shortcut.chmod(0o755)
    # libfm-qt uses this GVFS string attribute for per-file trust.
    subprocess.run(["gio", "set", "-t", "string", str(shortcut),
                    "metadata::trust", "true"], check=True)


def install_desktop_locations(desktop, home):
    """Provide PCManFM-Qt's native Home and Trash entries before first login."""
    # Match the VM's filenames so PCManFM-Qt can update the trash state in
    # place. Resolve Home for this account, even on a localized desktop.
    location = str(home)
    if any(char not in "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789/_.-"
           for char in location):
        location = home.as_uri().replace("%", "%%")
    trash = home / ".local/share/Trash/files"
    full = trash.is_dir() and any(trash.iterdir())
    entries = (
        ("user-home.desktop", home.name, "user-home", location),
        ("trash-can.desktop", "Roskakori" if full else "Roskakori (tyhjä)",
         "user-trash-full" if full else "user-trash", "trash:///"),
    )
    for filename, name, icon, target in entries:
        shortcut = desktop / filename
        if shortcut.is_symlink():
            continue
        content = ("[Desktop Entry]\nType=Application\n"
                   f"Exec=pcmanfm-qt {target}\nIcon={icon}\nName={name}\n")
        if not shortcut.exists():
            write_settings(shortcut, content)
        if shortcut.is_file() and shortcut.read_bytes() == content.encode("utf-8"):
            mark_trusted(shortcut)


def trust_shortcuts(desktop, applications=None):
    for application in map(Path, APPLICATIONS if applications is None else applications):
        shortcut = desktop / application.name
        if (application.is_file() and shortcut.is_file() and not shortcut.is_symlink() and
                shortcut.read_bytes() == application.read_bytes()):
            mark_trusted(shortcut)


def apply_defaults(config, home, *, prepare=False):
    """Apply the reference to existing profiles and repeat once before LXQt loads.

    A running desktop may save its old settings again while signing out. Leave
    the login marker pending until Xsession applies the same profile at startup.
    """
    marker = config / "oppikone/vm-desktop-v1"
    if not prepare and marker.exists():
        return
    marker.parent.mkdir(parents=True, exist_ok=True)
    marker.unlink(missing_ok=True)
    if not (PROFILE / "lxqt/lxqt.conf").is_file():
        raise FileNotFoundError(f"Oppikone desktop profile missing: {PROFILE}")
    for template in sorted(PROFILE.rglob("*")):
        if not template.is_file():
            continue
        relative = template.relative_to(PROFILE)
        destination = config / relative
        text = template.read_text(encoding="utf-8").replace("@CONFIG_HOME@", str(config))
        # Keep a single pre-migration copy of existing managed preferences.
        backup = marker.parent / "before-vm-profile" / relative
        if (destination.is_file() and not destination.is_symlink() and
                not backup.exists() and not backup.is_symlink() and
                destination.read_bytes() != text.encode("utf-8")):
            backup.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(destination, backup)
            backup.chmod(0o600)
        write_settings(destination, text)

    # LightDM also remembers the previous login session in individual homes.
    session = home / ".dmrc"
    previous = session.read_text(encoding="utf-8") if session.is_file() else ""
    write_settings(session, update_section(previous, "Desktop", {"Session": "lxqt"}))
    desktop = desktop_directory(home)
    remove_obsolete_shortcuts(desktop)
    remove_obsolete_shortcuts(desktop, RETIRED_CODING_SHORTCUTS)
    remove_obsolete_shortcuts(desktop, {
        "oppikone.desktop": "/usr/bin/python3 -B /usr/local/lib/oppikone/app.py",
    })
    install_desktop_locations(desktop, home)
    install_shortcuts(desktop)
    trust_shortcuts(desktop)
    if not prepare:
        marker.touch()


def installed_game_sources():
    for source in sorted(GAME_APPLICATIONS.glob("*.desktop")):
        entry = configparser.ConfigParser(interpolation=None, strict=False, delimiters=("=",))
        entry.read(source, encoding="utf-8")
        executable = entry.get("Desktop Entry", "TryExec", fallback="")
        if executable and shutil.which(executable):
            yield source


def managed_game(shortcut):
    return (shortcut.is_file() and not shortcut.is_symlink() and
            GAME_MARKER in shortcut.read_bytes())


def game_destination(folder, source):
    destination = folder / source.name
    number = 1
    while destination.exists() or destination.is_symlink():
        if (not destination.is_symlink() and destination.is_file() and
                (managed_game(destination) or destination.read_bytes() == source.read_bytes())):
            break
        destination = folder / f"oppikone-{number}-{source.name}"
        number += 1
    return destination


def sync_game_shortcuts(home):
    """Keep the user's Pelit folder in sync with installed graphical games."""
    desktop = desktop_directory(home)
    folder = desktop / "Pelit"
    sources = list(installed_game_sources())
    if folder.is_symlink() or (folder.exists() and not folder.is_dir()):
        folder = desktop / "Pelit (Oppikone)"
    if (sources or folder.is_dir()) and not folder.is_symlink():
        folder.mkdir(exist_ok=True)
        expected = set()
        for source in sources:
            destination = game_destination(folder, source)
            if not destination.is_file() or destination.read_bytes() != source.read_bytes():
                shutil.copyfile(source, destination)
            mark_trusted(destination)
            expected.add(destination.name)

            # Remove former installer-provided desktop copies after their
            # replacement is trusted inside the folder. Preserve custom files.
            previous = desktop / source.name
            original = PACKAGED_APPLICATIONS / source.name
            if previous.is_file() and not previous.is_symlink():
                old = previous.read_bytes()
                if (old == source.read_bytes().replace(GAME_MARKER, b"") or
                        managed_game(previous) or
                        (original.is_file() and old == original.read_bytes())):
                    previous.unlink()
        # Package removal and profile changes must not leave broken managed links.
        for shortcut in folder.glob("*.desktop"):
            if shortcut.name not in expected and managed_game(shortcut):
                shortcut.unlink()
    # Older installs may also have managed shortcuts directly on the desktop.
    for shortcut in desktop.glob("*.desktop"):
        if managed_game(shortcut) and shortcut.name not in {source.name for source in sources}:
            shortcut.unlink()
    trust_shortcuts(desktop)


def sync_terminal_games_list(home):
    if not TERMINAL_GAMES_LIST.is_file():
        return
    destination = desktop_directory(home) / TERMINAL_GAMES_LIST.name
    if destination.is_symlink():
        return
    if not destination.exists() or (destination.is_file() and
            destination.read_bytes().startswith("PäätePelit – Oppikone\n".encode())):
        if not destination.is_file() or destination.read_bytes() != TERMINAL_GAMES_LIST.read_bytes():
            shutil.copyfile(TERMINAL_GAMES_LIST, destination)


if __name__ == "__main__":
    home = Path.home()
    config = Path(os.environ.get("XDG_CONFIG_HOME") or home / ".config")
    apply_defaults(config, home, prepare="--prepare" in sys.argv[1:])
    remove_obsolete_shortcuts(desktop_directory(home), RETIRED_TUX_PAINT)
    sync_game_shortcuts(home)
    sync_terminal_games_list(home)
