import importlib.util
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

spec = importlib.util.spec_from_file_location(
    "desktop_defaults", Path(__file__).resolve().parents[1] /
    "installer/desktop/desktop_defaults.py")
desktop_defaults = importlib.util.module_from_spec(spec)
spec.loader.exec_module(desktop_defaults)


class DesktopDefaultsTest(unittest.TestCase):
    def test_config_preserves_unrelated_qt_settings(self):
        original = "[General]\ntheme=Clearlooks\n[Qt]\nfont=Sans\n[Palette]\nbase_color=#262626\n"
        result = desktop_defaults.update_section(original, "General", {"theme": "Leech"})
        self.assertEqual(result, original.replace("Clearlooks", "Leech"))
        panel = "panels=panel1\n[fancymenu]\ntype=fancymenu\n[panel1]\nposition=Bottom\n"
        result = desktop_defaults.update_section(panel, "fancymenu", {"showText": "true"})
        self.assertIn("type=fancymenu\nshowText=true\n[panel1]", result)

    def test_apply_once_preserves_personal_shortcuts(self):
        with tempfile.TemporaryDirectory() as temporary:
            home = Path(temporary)
            config = home / ".config"
            desktop = home / "Desktop"
            desktop.mkdir()
            source = home / "learning.desktop"
            source.write_text("default", encoding="utf-8")
            with patch.object(desktop_defaults, "APPLICATIONS", (str(source),)), \
                    patch.object(desktop_defaults, "configure_file") as configure, \
                    patch.object(desktop_defaults, "desktop_directory", return_value=desktop), \
                    patch.object(desktop_defaults.subprocess, "run") as run:
                desktop_defaults.apply_defaults(config, home)
                shortcut = desktop / source.name
                self.assertEqual(shortcut.read_text(), "default")
                self.assertTrue(shortcut.stat().st_mode & 0o100)
                run.assert_called_once_with(["gio", "set", "-t", "string", str(shortcut),
                                             "metadata::trust", "true"], check=True)
                shortcut.write_text("personal shortcut", encoding="utf-8")
                desktop_defaults.apply_defaults(config, home)
                self.assertEqual(configure.call_count, 3)
                self.assertEqual(shortcut.read_text(), "personal shortcut")

    def test_existing_profile_migrates_without_resetting_appearance(self):
        with tempfile.TemporaryDirectory() as temporary:
            home = Path(temporary)
            config = home / ".config"
            marker = config / "oppikone/desktop-defaults-v1"
            marker.parent.mkdir(parents=True)
            marker.touch()
            desktop = home / "Desktop"
            desktop.mkdir()
            for name, command in desktop_defaults.OBSOLETE_SHORTCUTS.items():
                (desktop / name).write_text(
                    f"[Desktop Entry]\nType=Application\nExec={command}\n", encoding="utf-8")
            source = home / "learning.desktop"
            source.write_text("default", encoding="utf-8")
            shortcut = desktop / source.name
            shortcut.write_text("default", encoding="utf-8")
            modified = home / "modified.desktop"
            modified.write_text("default", encoding="utf-8")
            (desktop / modified.name).write_text("personal shortcut", encoding="utf-8")
            with patch.object(desktop_defaults, "APPLICATIONS", (str(source), str(modified))), \
                    patch.object(desktop_defaults, "configure_file") as configure, \
                    patch.object(desktop_defaults, "desktop_directory", return_value=desktop), \
                    patch.object(desktop_defaults.subprocess, "run") as run:
                desktop_defaults.apply_defaults(config, home)
                configure.assert_called_once_with(
                    config / "pcmanfm-qt/lxqt/settings.conf",
                    Path("/usr/share/pcmanfm-qt/lxqt/settings.conf"),
                    {"Desktop": {"DesktopShortcuts": "Home, Trash"}})
                self.assertEqual(set(path.name for path in desktop.iterdir()),
                                 {"learning.desktop", "modified.desktop"})
                run.assert_called_once_with(["gio", "set", "-t", "string", str(shortcut),
                                             "metadata::trust", "true"], check=True)
                self.assertTrue((config / "oppikone/desktop-defaults-v2").exists())

    def test_trainer_migration_retires_koodipolku_and_keeps_customizations(self):
        with tempfile.TemporaryDirectory() as temporary:
            home = Path(temporary)
            config = home / ".config"
            marker = config / "oppikone/desktop-defaults-v2"
            marker.parent.mkdir(parents=True)
            marker.touch()
            desktop = home / "Desktop"
            desktop.mkdir()
            old = desktop / "koodipolku.desktop"
            old.write_text("[Desktop Entry]\nType=Application\nExec=/usr/bin/python3 -B /usr/local/lib/oppikone/coding.py\n")
            source = home / "koodipaja.desktop"
            source.write_text("[Desktop Entry]\nType=Application\nExec=/usr/local/lib/oppikone/trainer/koodipaja\n")
            with patch.object(desktop_defaults, "TRAINER", (str(source),)), \
                    patch.object(desktop_defaults, "desktop_directory", return_value=desktop), \
                    patch.object(desktop_defaults.subprocess, "run"):
                desktop_defaults.migrate_trainer_shortcuts(config, home)
                self.assertFalse(old.exists())
                shortcut = desktop / source.name
                self.assertEqual(shortcut.read_text(), source.read_text())
                shortcut.write_text("personal shortcut")
                desktop_defaults.migrate_trainer_shortcuts(config, home)
                self.assertEqual(shortcut.read_text(), "personal shortcut")

    def test_writing_app_shortcut_rename(self):
        with tempfile.TemporaryDirectory() as temporary:
            home = Path(temporary)
            config = home / ".config"
            desktop = home / "Desktop"
            desktop.mkdir()
            old = desktop / "oppikone.desktop"
            old.write_text("[Desktop Entry]\nType=Application\nExec=/usr/bin/python3 -B /usr/local/lib/oppikone/app.py\n")
            source = home / "kisakirjoittaja.desktop"
            source.write_text("[Desktop Entry]\nType=Application\nName=Kisakirjoittaja\n")
            with patch.object(desktop_defaults, "WRITING_APP", (str(source),)), \
                    patch.object(desktop_defaults, "desktop_directory", return_value=desktop), \
                    patch.object(desktop_defaults.subprocess, "run"):
                desktop_defaults.migrate_writing_shortcut(config, home)
                self.assertFalse(old.exists())
                self.assertEqual((desktop / source.name).read_text(), source.read_text())

    def test_graphical_games_folder_sync_and_trust(self):
        with tempfile.TemporaryDirectory() as temporary:
            home = Path(temporary)
            desktop = home / "Desktop"
            packaged = home / "packaged"
            games = home / "games"
            for directory in (desktop, packaged, games):
                directory.mkdir()
            def launcher(name, command="/bin/true", marked=True):
                return ("[Desktop Entry]\n" + ("X-Oppikone-Game=true\n" if marked else "")
                        + f"Type=Application\nName={name}\nExec={command}\nTryExec={command}\n")
            (games / "org.gnome.Mines.desktop").write_text(launcher("Miinaharava"))
            (packaged / "org.gnome.Mines.desktop").write_text(launcher("Mines", marked=False))
            (desktop / "org.gnome.Mines.desktop").write_bytes((packaged / "org.gnome.Mines.desktop").read_bytes())
            (games / "org.gnome.Mahjongg.desktop").write_text(launcher("Mahjong"))
            (games / "optional-absent.desktop").write_text(launcher("Missing game", "/nonexistent/oppikone-game"))
            custom = desktop / "org.gnome.Mahjongg.desktop"
            custom.write_text("personal shortcut")
            root_source = home / "learning.desktop"
            root_source.write_text(launcher("Learning", marked=False))
            root_shortcut = desktop / root_source.name
            root_shortcut.write_bytes(root_source.read_bytes())
            root_shortcut.chmod(0o644)
            folder = desktop / "Pelit"
            folder.mkdir()
            (folder / "old.desktop").write_text(launcher("Old installed game"))
            (folder / "custom.desktop").write_text("personal shortcut")
            (folder / "org.gnome.Mahjongg.desktop").write_text("another personal shortcut")
            with patch.object(desktop_defaults, "PACKAGED_APPLICATIONS", packaged),                     patch.object(desktop_defaults, "GAME_APPLICATIONS", games),                     patch.object(desktop_defaults, "APPLICATIONS", (str(root_source),)),                     patch.object(desktop_defaults, "desktop_directory", return_value=desktop),                     patch.object(desktop_defaults.subprocess, "run") as run:
                desktop_defaults.sync_game_shortcuts(home)
                mines = folder / "org.gnome.Mines.desktop"
                self.assertEqual(mines.read_bytes(), (games / mines.name).read_bytes())
                self.assertFalse((desktop / mines.name).exists())
                self.assertEqual(custom.read_text(), "personal shortcut")
                self.assertEqual((folder / custom.name).read_text(), "another personal shortcut")
                self.assertTrue((folder / "oppikone-1-org.gnome.Mahjongg.desktop").is_file())
                self.assertFalse((folder / "old.desktop").exists())
                self.assertFalse((folder / "optional-absent.desktop").exists())
                self.assertEqual((folder / "custom.desktop").read_text(), "personal shortcut")
                self.assertTrue(mines.stat().st_mode & 0o100)
                self.assertTrue(root_shortcut.stat().st_mode & 0o100)
                run.assert_any_call(["gio", "set", "-t", "string", str(mines), "metadata::trust", "true"], check=True)
                run.assert_any_call(["gio", "set", "-t", "string", str(root_shortcut), "metadata::trust", "true"], check=True)
                # Adding a game to an existing installation updates the folder on the next login.
                (games / "xgalaga.desktop").write_text(launcher("Galaga"))
                (games / "org.gnome.Mines.desktop").write_text(launcher("Miinaharava updated"))
                desktop_defaults.sync_game_shortcuts(home)
                self.assertIn("Miinaharava updated", mines.read_text())
                self.assertTrue((folder / "xgalaga.desktop").is_file())
                self.assertEqual(len(list(folder.glob("*org.gnome.Mahjongg.desktop"))), 2)
                # Retired games disappear from the folder and the desktop root.
                (desktop / "xgalaga.desktop").write_bytes((games / "xgalaga.desktop").read_bytes())
                (games / "xgalaga.desktop").unlink()
                desktop_defaults.sync_game_shortcuts(home)
                self.assertFalse((folder / "xgalaga.desktop").exists())
                self.assertFalse((desktop / "xgalaga.desktop").exists())

    def test_removal_preserves_unrelated_entry_with_same_name(self):
        with tempfile.TemporaryDirectory() as temporary:
            desktop = Path(temporary)
            shortcut = desktop / "nano.desktop"
            shortcut.write_text("[Desktop Entry]\nType=Application\nExec=custom-app\n")
            desktop_defaults.remove_obsolete_shortcuts(desktop)
            self.assertTrue(shortcut.exists())
            old_paint = desktop / "tuxpaint.desktop"
            old_paint.write_text("[Desktop Entry]\nType=Application\nExec=tuxpaint\n")
            desktop_defaults.remove_obsolete_shortcuts(desktop, desktop_defaults.RETIRED_TUX_PAINT)
            self.assertFalse(old_paint.exists())

    def test_terminal_game_list_on_existing_desktop(self):
        with tempfile.TemporaryDirectory() as temporary:
            home = Path(temporary)
            desktop = home / "Desktop"
            desktop.mkdir()
            source = home / "PäätePelit"
            source.write_text("PäätePelit – Oppikone\npacman\ntetris\n", encoding="utf-8")
            with patch.object(desktop_defaults, "TERMINAL_GAMES_LIST", source), \
                    patch.object(desktop_defaults, "desktop_directory", return_value=desktop):
                desktop_defaults.sync_terminal_games_list(home)
                destination = desktop / source.name
                self.assertEqual(destination.read_bytes(), source.read_bytes())
                source.write_text("PäätePelit – Oppikone\npacman\ntetris\nsnake\n", encoding="utf-8")
                desktop_defaults.sync_terminal_games_list(home)
                self.assertEqual(destination.read_bytes(), source.read_bytes())
                destination.write_text("personal notes", encoding="utf-8")
                desktop_defaults.sync_terminal_games_list(home)
                self.assertEqual(destination.read_text(), "personal notes")

    def test_bliss_replaces_previous_default_but_preserves_custom_wallpaper(self):
        with tempfile.TemporaryDirectory() as temporary:
            home = Path(temporary)
            wallpapers = home / "wallpapers"
            wallpapers.mkdir()
            bliss = wallpapers / "Bliss.jpg"
            bliss.touch()
            old = wallpapers / "BlueFeathers.png"
            with patch.object(desktop_defaults, "WALLPAPERS", wallpapers):
                for name, wallpaper, expected in (
                    ("default", old, bliss), ("personal", home / "custom.jpg", home / "custom.jpg")
                ):
                    config = home / name
                    settings = config / "pcmanfm-qt/lxqt/settings.conf"
                    settings.parent.mkdir(parents=True)
                    settings.write_text(f"[Desktop]\nWallpaper={wallpaper}\nWallpaperMode=zoom\n")
                    desktop_defaults.migrate_default_wallpaper(config)
                    self.assertIn(f"Wallpaper={expected}\n", settings.read_text())
                    self.assertIn("WallpaperMode=zoom\n", settings.read_text())


if __name__ == "__main__":
    unittest.main()
