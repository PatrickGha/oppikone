import importlib.util
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import coding


spec = importlib.util.spec_from_file_location(
    "desktop_defaults", Path(__file__).resolve().parents[1] /
    "installer/desktop/desktop_defaults.py")
desktop_defaults = importlib.util.module_from_spec(spec)
spec.loader.exec_module(desktop_defaults)


class CodingTest(unittest.TestCase):
    def test_every_level_has_a_solution(self):
        solutions = ("→→→", "→→→↓↓", "↑↑→→→→↓↓", "↑↑↑↑→→→→", "↑↑↑↑←←←←")
        for level, solution in zip(coding.LEVELS, solutions, strict=True):
            position = level.start
            for command in solution:
                position = coding.move(level, position, command)
                self.assertIsNotNone(position)
            self.assertEqual(position, level.goal)

    def test_obstacles_and_board_edges(self):
        level = coding.LEVELS[2]
        self.assertIsNone(coding.move(level, level.start, "←"))
        self.assertIsNone(coding.move(level, (1, 2), "→"))
        self.assertEqual(coding.move(level, level.start, "→"), (1, 2))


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
                    patch.object(desktop_defaults, "desktop_directory", return_value=desktop):
                desktop_defaults.apply_defaults(config, home)
                shortcut = desktop / source.name
                self.assertEqual(shortcut.read_text(), "default")
                self.assertTrue(shortcut.stat().st_mode & 0o100)
                shortcut.write_text("personal shortcut", encoding="utf-8")
                desktop_defaults.apply_defaults(config, home)
                self.assertEqual(configure.call_count, 3)
                self.assertEqual(shortcut.read_text(), "personal shortcut")


if __name__ == "__main__":
    unittest.main()
