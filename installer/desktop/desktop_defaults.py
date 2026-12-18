"""Apply the Oppikone desktop defaults once, before an LXQt session starts."""

import os
from pathlib import Path
import shutil
import subprocess
import tempfile


WALLPAPERS = Path("/usr/local/share/oppikone/wallpapers")
APPLICATIONS = (
    "/usr/local/share/applications/oppikone.desktop",
    "/usr/local/share/applications/koodipolku.desktop",
    "/usr/local/share/applications/nano.desktop",
    "/usr/share/applications/tuxpaint.desktop",
    "/usr/share/applications/featherpad.desktop",
    "/usr/share/applications/qterminal.desktop",
    "/usr/share/applications/sol.desktop",
    "/usr/share/applications/org.gnome.Mines.desktop",
    "/usr/share/applications/org.gnome.Mahjongg.desktop",
)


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


def apply_defaults(config, home):
    marker = config / "oppikone/desktop-defaults-v1"
    if marker.exists():
        return
    configure_file(config / "lxqt/lxqt.conf", Path("/usr/share/lxqt/lxqt.conf"), {
        "General": {"theme": "Leech", "icon_theme": "breeze-dark",
                    "wallpaper_override": "false"},
    })
    configure_file(config / "lxqt/panel.conf", Path("/usr/share/lxqt/panel.conf"), {
        "fancymenu": {"ownIcon": "true", "icon": "/usr/share/lxqt/themes/Leech/mainmenu.svg",
                      "showText": "true", "text": "Valikko"},
    })
    configure_file(config / "pcmanfm-qt/lxqt/settings.conf",
                   Path("/usr/share/pcmanfm-qt/lxqt/settings.conf"), {
        "Desktop": {"Wallpaper": str(WALLPAPERS / "BlueFeathers.png"),
                    "WallpaperMode": "zoom", "PerScreenWallpaper": "false",
                    "SlideShowInterval": "0"},
    })
    desktop = desktop_directory(home)
    for application in map(Path, APPLICATIONS):
        destination = desktop / application.name
        if not destination.exists() and not destination.is_symlink():
            shutil.copyfile(application, destination)
            destination.chmod(0o755)
    marker.parent.mkdir(parents=True, exist_ok=True)
    marker.touch()


if __name__ == "__main__":
    home = Path.home()
    config = Path(os.environ.get("XDG_CONFIG_HOME") or home / ".config")
    apply_defaults(config, home)
