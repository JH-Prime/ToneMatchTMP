"""ToneMatch TMP Windows title-bar and taskbar icon selection."""
import os
from pathlib import Path
from tkinter import TclError


BUNDLED_ICON = Path(__file__).resolve().parent / 'resources' / 'tonematch.ico'


def apply_window_icon(root, program_dirs=None):
    """설치된 Pro Control 아이콘을 사용하고, 다른 PC에서는 번들 아이콘을 선택한다."""
    if program_dirs is None:
        if os.name != 'nt':
            return
        program_dirs = [Path(path) for key in ('ProgramW6432', 'ProgramFiles', 'ProgramFiles(x86)')
                        if (path := os.environ.get(key)) and Path(path).is_absolute()]
    candidates = [folder / 'Pro Control' / 'Pro Control.exe' for folder in program_dirs]
    for candidate in dict.fromkeys([*candidates, BUNDLED_ICON]):
        try:
            if candidate.is_file():
                root.iconbitmap(default=str(candidate))
                return
        except (OSError, TclError):
            continue
