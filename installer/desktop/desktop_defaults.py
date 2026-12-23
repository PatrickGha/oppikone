"""Apply the Oppikone desktop defaults once, before an LXQt session starts."""

import configparser
import os
from pathlib import Path
import shutil
import subprocess
import tempfile


WALLPAPERS = Path("/usr/local/share/oppikone/wallpapers")
APPLICATIONS = (
    "/usr/local/share/applications/kisakirjoittaja.desktop",
    "/usr/local/share/applications/koodipaja.desktop",
    "/usr/share/applications/qterminal.desktop",
)
GAME_APPLICATIONS = Path("/usr/local/share/oppikone/games")
TERMINAL_GAMES_LIST = Path("/usr/local/share/oppikone/PäätePelit")
PACKAGED_APPLICATIONS = Path("/usr/share/applications")
GAME_MARKER = b"X-Oppikone-Game=true\n"
TRAINER = ("/usr/local/share/applications/koodipaja.desktop",)
WRITING_APP = ("/usr/local/share/applications/kisakirjoittaja.desktop",)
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


def configure_file(path, template, sections):
    path.parent.mkdir(parents=True, exist_ok=True)
    text = (path if path.exists() else template).read_text(encoding="utf-8")
    for section, values in sections.items():
        text = update_section(text, section, values)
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


def trust_shortcuts(desktop, applications=None):
    for application in map(Path, APPLICATIONS if applications is None else applications):
        shortcut = desktop / application.name
        if (application.is_file() and shortcut.is_file() and not shortcut.is_symlink() and
                shortcut.read_bytes() == application.read_bytes()):
            mark_trusted(shortcut)


def apply_defaults(config, home):
    initial_marker = config / "oppikone/desktop-defaults-v1"
    migration_marker = config / "oppikone/desktop-defaults-v2"
    if migration_marker.exists():
        return
    desktop = desktop_directory(home)
    desktop_settings = {"DesktopShortcuts": "Home, Trash"}
    if not initial_marker.exists():
        configure_file(config / "lxqt/lxqt.conf", Path("/usr/share/lxqt/lxqt.conf"), {
            "General": {"theme": "Leech", "icon_theme": "breeze-dark",
                        "wallpaper_override": "false"},
        })
        configure_file(config / "lxqt/panel.conf", Path("/usr/share/lxqt/panel.conf"), {
            "fancymenu": {"ownIcon": "true", "icon": "/usr/share/lxqt/themes/Leech/mainmenu.svg",
                          "showText": "true", "text": "Valikko"},
        })
        wallpaper = WALLPAPERS / "Bliss.jpg"
        if not wallpaper.is_file():
            wallpaper = WALLPAPERS / "BlueFeathers.png"
        desktop_settings.update({
            "Wallpaper": str(wallpaper),
            "WallpaperMode": "zoom", "PerScreenWallpaper": "false",
            "SlideShowInterval": "0",
        })
        install_shortcuts(desktop)
    configure_file(config / "pcmanfm-qt/lxqt/settings.conf",
                   Path("/usr/share/pcmanfm-qt/lxqt/settings.conf"), {
        "Desktop": desktop_settings,
    })
    initial_marker.parent.mkdir(parents=True, exist_ok=True)
    initial_marker.touch(exist_ok=True)
    remove_obsolete_shortcuts(desktop)
    trust_shortcuts(desktop)
    migration_marker.touch()


def migrate_default_wallpaper(config):
    marker = config / "oppikone/bliss-wallpaper-v1"
    bliss = WALLPAPERS / "Bliss.jpg"
    settings = config / "pcmanfm-qt/lxqt/settings.conf"
    if marker.exists() or not bliss.is_file() or not settings.is_file():
        return
    entry = configparser.ConfigParser(interpolation=None, strict=False, delimiters=("=",))
    try:
        entry.read(settings, encoding="utf-8")
    except configparser.Error:
        return
    # Migrate the former bundled default while respecting manually selected
    # wallpapers. A failed download is retried at the next installation.
    if entry.get("Desktop", "Wallpaper", fallback="") == str(WALLPAPERS / "BlueFeathers.png"):
        configure_file(settings, settings, {"Desktop": {"Wallpaper": str(bliss)}})
    marker.parent.mkdir(parents=True, exist_ok=True)
    marker.touch()


def migrate_trainer_shortcuts(config, home):
    marker = config / "oppikone/koodipaja-shortcut-v2"
    if marker.exists():
        return
    desktop = desktop_directory(home)
    remove_obsolete_shortcuts(desktop, RETIRED_CODING_SHORTCUTS)
    # Older installs could have received the Koodipaja shortcut independently.
    # Respect a user's subsequent decision to remove that shortcut.
    if not (config / "oppikone/koodipaja-shortcut-v1").exists():
        install_shortcuts(desktop, TRAINER)
        trust_shortcuts(desktop, TRAINER)
    marker.parent.mkdir(parents=True, exist_ok=True)
    marker.touch()


def migrate_writing_shortcut(config, home):
    marker = config / "oppikone/kisakirjoittaja-shortcut-v1"
    if marker.exists():
        return
    desktop = desktop_directory(home)
    remove_obsolete_shortcuts(desktop, {
        "oppikone.desktop": "/usr/bin/python3 -B /usr/local/lib/oppikone/app.py",
    })
    install_shortcuts(desktop, WRITING_APP)
    trust_shortcuts(desktop, WRITING_APP)
    marker.parent.mkdir(parents=True, exist_ok=True)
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
    apply_defaults(config, home)
    migrate_default_wallpaper(config)
    migrate_trainer_shortcuts(config, home)
    migrate_writing_shortcut(config, home)
    remove_obsolete_shortcuts(desktop_directory(home), RETIRED_TUX_PAINT)
    sync_game_shortcuts(home)
    sync_terminal_games_list(home)
