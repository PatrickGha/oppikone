import importlib.util
import configparser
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
    def test_native_locations_present_before_pcmanfm_starts(self):
        with tempfile.TemporaryDirectory() as temporary:
            for username in ("ville", "aino", "eero"):
                home = Path(temporary) / username
                desktop = home / "Työpöytä"
                desktop.mkdir(parents=True)
                with patch.object(desktop_defaults.subprocess, "run") as run:
                    desktop_defaults.install_desktop_locations(desktop, home)
                    desktop_defaults.install_desktop_locations(desktop, home)
                    self.assertEqual({item.name for item in desktop.iterdir()},
                                     {"user-home.desktop", "trash-can.desktop"})
                    location = desktop / "user-home.desktop"
                    self.assertIn(f"Exec=pcmanfm-qt {home}\n", location.read_text())
                    self.assertIn(f"Name={username}\n", location.read_text())
                    trash = desktop / "trash-can.desktop"
                    self.assertIn("Exec=pcmanfm-qt trash:///\n", trash.read_text())
                    self.assertIn("Name=Roskakori (tyhjä)", trash.read_text())
                    for item in (location, trash):
                        self.assertTrue(item.stat().st_mode & 0o100)
                        run.assert_any_call(["gio", "set", "-t", "string", str(item),
                                             "metadata::trust", "true"], check=True)
                    # Preserve custom files and PCManFM's live trash label.
                    location.write_text("custom shortcut")
                    trash.write_text("Roskakori (1 tiedosto)")
                    run.reset_mock()
                    desktop_defaults.install_desktop_locations(desktop, home)
                    run.assert_not_called()
                    self.assertEqual(location.read_text(), "custom shortcut")
                    self.assertEqual(trash.read_text(), "Roskakori (1 tiedosto)")

    def test_existing_shortcut_profile_keeps_system_commands(self):
        source = Path(__file__).resolve().parents[1] / "installer/desktop"
        def commands(file):
            settings = configparser.ConfigParser(interpolation=None)
            settings.read(file, encoding="utf-8")
            return {section.rsplit(".", 1)[0]: settings[section]["Exec"]
                    for section in settings.sections() if "Exec" in settings[section]}

        per_user = source / "profile/lxqt/globalkeyshortcuts.conf"
        self.assertEqual(commands(per_user), commands(source / "lxqt-globalkeyshortcuts.conf"))
        self.assertEqual(commands(per_user)["Control%2BAlt%2BT"], "qterminal")
        self.assertEqual(commands(per_user)["Control%2BAlt%2BE"], "pcmanfm-qt")
        self.assertIn("path=/panel/fancymenu/show_hide", per_user.read_text())

    def test_config_preserves_unrelated_qt_settings(self):
        original = "[General]\ntheme=Clearlooks\n[Qt]\nfont=Sans\n[Palette]\nbase_color=#262626\n"
        result = desktop_defaults.update_section(original, "General", {"theme": "Leech"})
        self.assertEqual(result, original.replace("Clearlooks", "Leech"))
        panel = "panels=panel1\n[fancymenu]\ntype=fancymenu\n[panel1]\nposition=Bottom\n"
        result = desktop_defaults.update_section(panel, "fancymenu", {"showText": "true"})
        self.assertIn("type=fancymenu\nshowText=true\n[panel1]", result)

    def test_fresh_old_and_existing_accounts_get_the_reference_profile(self):
        with tempfile.TemporaryDirectory() as temporary:
            base = Path(temporary)
            reference = Path(__file__).resolve().parents[1] / "installer/desktop/profile"
            template = reference / "lxqt/lxqt.conf"
            self.assertIn("theme=Leech", template.read_text())
            self.assertIn("highlight_color=#3d427e", template.read_text())
            source = base / "koodipaja.desktop"
            source.write_text("[Desktop Entry]\nType=Application\nExec=koodipaja\n")
            for username in ("ville", "aino", "eero", "new-account"):
                home = base / username
                config = home / ".config"
                desktop = home / "Desktop"
                desktop.mkdir(parents=True)
                previous = config / "lxqt/lxqt.conf"
                if username != "new-account":
                    previous.parent.mkdir(parents=True)
                    previous.write_text("[General]\ntheme=Custom\n")
                    old_markers = config / "oppikone"
                    old_markers.mkdir()
                    (old_markers / "desktop-defaults-v2").touch()
                    (old_markers / "bliss-wallpaper-v1").touch()
                (desktop / "notes.txt").write_text("personal")
                (desktop / "koodipolku.desktop").write_text(
                    "[Desktop Entry]\nType=Application\nExec=/usr/bin/python3 -B /usr/local/lib/oppikone/coding.py\n")
                with patch.object(desktop_defaults, "PROFILE", reference), \
                        patch.object(desktop_defaults, "APPLICATIONS", (str(source),)), \
                        patch.object(desktop_defaults, "desktop_directory", return_value=desktop), \
                        patch.object(desktop_defaults.subprocess, "run") as run:
                    if username != "new-account":
                        desktop_defaults.apply_defaults(config, home, prepare=True)
                        self.assertEqual(previous.read_bytes(), template.read_bytes())
                        # A running LXQt session can write its previous settings at logout.
                        previous.write_text("[General]\ntheme=FromPreviousSession\n")
                    desktop_defaults.apply_defaults(config, home)
                    for item in reference.rglob("*"):
                        if item.is_file():
                            actual = (config / item.relative_to(reference)).read_text()
                            self.assertEqual(actual, item.read_text().replace("@CONFIG_HOME@", str(config)))
                            self.assertNotIn("/home/ville/", actual)
                    self.assertIn("Session=lxqt", (home / ".dmrc").read_text())
                    self.assertIn("Wallpaper=/usr/local/share/oppikone/wallpapers/Bliss.jpg",
                                  (config / "pcmanfm-qt/lxqt/settings.conf").read_text())
                    self.assertIn("Control%2BAlt%2BD", (config / "lxqt/globalkeyshortcuts.conf").read_text())
                    self.assertIn("Copy%20Selection=Ctrl+Shift+C", (config / "qterminal.org/qterminal.ini").read_text())
                    self.assertIn('key="A-Tab"', (config / "openbox/rc.xml").read_text())
                    self.assertEqual((desktop / "notes.txt").read_text(), "personal")
                    self.assertFalse((desktop / "koodipolku.desktop").exists())
                    self.assertEqual((desktop / source.name).read_bytes(), source.read_bytes())
                    run.assert_any_call(["gio", "set", "-t", "string", str(desktop / source.name),
                                         "metadata::trust", "true"], check=True)
                    # Normal logins preserve changes until the next install/update.
                    previous.write_text("changed after login")
                    desktop_defaults.apply_defaults(config, home)
                    self.assertEqual(previous.read_text(), "changed after login")
                    desktop_defaults.apply_defaults(config, home, prepare=True)
                    self.assertEqual(previous.read_bytes(), template.read_bytes())
                    if username != "new-account":
                        self.assertEqual((config / "oppikone/before-vm-profile/lxqt/lxqt.conf").read_text(),
                                         "[General]\ntheme=Custom\n")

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


if __name__ == "__main__":
    unittest.main()
