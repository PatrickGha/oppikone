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

    def test_optional_game_shortcuts_and_migration(self):
        with tempfile.TemporaryDirectory() as temporary:
            home = Path(temporary)
            config = home / ".config"
            desktop = home / "Desktop"
            packaged = home / "packaged"
            local = home / "local"
            for directory in (desktop, packaged, local):
                directory.mkdir()
            for name in desktop_defaults.GAME_SHORTCUTS:
                (packaged / name).write_text("[Desktop Entry]\nExec=original\n")
                (local / name).write_text("[Desktop Entry]\nExec=fixed\n")
            mines = desktop / "org.gnome.Mines.desktop"
            mines.write_bytes((packaged / mines.name).read_bytes())
            custom = desktop / "org.gnome.Mahjongg.desktop"
            custom.write_text("personal shortcut")
            desktop_defaults.install_shortcuts(desktop, (str(local / "optional-absent.desktop"),))
            with patch.object(desktop_defaults, "PACKAGED_APPLICATIONS", packaged),                     patch.object(desktop_defaults, "LOCAL_APPLICATIONS", local),                     patch.object(desktop_defaults, "desktop_directory", return_value=desktop),                     patch.object(desktop_defaults.subprocess, "run") as run:
                desktop_defaults.migrate_game_shortcuts(config, home)
                self.assertEqual(mines.read_bytes(), (local / mines.name).read_bytes())
                self.assertEqual(custom.read_text(), "personal shortcut")
                self.assertFalse((desktop / "sol.desktop").exists())
                run.assert_called_once()
                desktop_defaults.migrate_game_shortcuts(config, home)
                run.assert_called_once()

    def test_removal_preserves_unrelated_entry_with_same_name(self):
        with tempfile.TemporaryDirectory() as temporary:
            desktop = Path(temporary)
            shortcut = desktop / "nano.desktop"
            shortcut.write_text("[Desktop Entry]\nType=Application\nExec=custom-app\n")
            desktop_defaults.remove_obsolete_shortcuts(desktop)
            self.assertTrue(shortcut.exists())


if __name__ == "__main__":
    unittest.main()
