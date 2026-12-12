"""Window icon selection without creating a native window."""
from pathlib import Path
from tempfile import TemporaryDirectory
from tkinter import TclError
import unittest
from unittest.mock import Mock

from PIL import Image
from window_icon import BUNDLED_ICON, apply_window_icon


class WindowIconTests(unittest.TestCase):
    def test_selects_installed_icon_without_executing_pro_control(self):
        with TemporaryDirectory() as folder:
            target = Path(folder, 'Pro Control', 'Pro Control.exe')
            target.parent.mkdir()
            target.touch()
            root = Mock()
            apply_window_icon(root, [Path(folder)])
            root.iconbitmap.assert_called_once_with(default=str(target))

    def test_missing_or_unreadable_installed_icon_uses_pedalboard(self):
        with TemporaryDirectory() as folder:
            root = Mock()
            apply_window_icon(root, [Path(folder)])
            root.iconbitmap.assert_called_once_with(default=str(BUNDLED_ICON))
            target = Path(folder, 'Pro Control', 'Pro Control.exe')
            target.parent.mkdir()
            target.touch()
            root = Mock()
            root.iconbitmap.side_effect = [TclError('Unavailable'), None]
            apply_window_icon(root, [Path(folder)])
            self.assertEqual(root.iconbitmap.call_args.kwargs['default'], str(BUNDLED_ICON))

    def test_portable_art_has_titlebar_and_high_dpi_sizes(self):
        with Image.open(BUNDLED_ICON) as icon:
            self.assertTrue({(16,16), (24,24), (32,32), (48,48), (256,256)} <= icon.ico.sizes())
            self.assertLessEqual(icon.ico.getimage((16,16)).convert('RGBA').getpixel((0,0))[3], 1)
