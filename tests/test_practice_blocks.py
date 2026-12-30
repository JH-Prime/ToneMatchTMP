"""Exercise both click and drop editing with no Tk root or playback."""
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import Mock

from chord_edits import parse_symbol
from practice_blocks import GROUPS, BlockEditor, Grid, Row, beat_at, chord_block
from practice_chart import CADENCE_TONICS, PracticeProject, load_project, save_project
from practice_ui import PracticeWindow, _PracticeSession
from voicing import CHORD_INTERVALS


class EditorTests(unittest.TestCase):
    def test_distinct_chord_blocks(self):
        qualities = [q for _, _, group in GROUPS for q in group]
        self.assertCountEqual(qualities, CHORD_INTERVALS)
        self.assertEqual([chord_block("C", q) for q in qualities[:4]], ["C", "Cm", "Cdim", "Caug"])
        for root in CADENCE_TONICS:
            symbols = {chord_block(root, q, "E") for q in qualities}
            self.assertEqual(len(symbols), len(qualities))
            for symbol in symbols:
                self.assertEqual(parse_symbol(symbol)["symbol"], symbol)

    def test_drag_drop_click_and_erase_without_text(self):
        ed = BlockEditor.__new__(BlockEditor)
        ed.grid_data, ed.history = Grid.blank("6/8"), []
        ed.owner, ed.board, ed._refresh = Mock(), Mock(), Mock()
        ed.board.winfo_width.return_value = 660
        ed.board.winfo_height.return_value = 180
        ed.board.winfo_rootx.return_value = 100
        ed.board.winfo_rooty.return_value = 200
        ed.board.canvasy.side_effect = lambda y: y + 50
        ed.gutter, ed.line, ed.slots = 60, 50, 6
        ed._drag = "F#dim7"
        event = SimpleNamespace(x_root=520, y_root=207)
        ed._drop(event)
        self.assertEqual(ed.grid_data.rows[1].slots[3], "F#dim7")
        ed.symbol = "Bbmaj7/F"
        ed._click(event)
        self.assertEqual(ed.grid_data.rows[1].slots[3], "Bbmaj7/F")
        ed._click(event, erase=True)
        self.assertIsNone(ed.grid_data.rows[1].slots[3])
        ed.undo()
        self.assertEqual(ed.grid_data.rows[1].slots[3], "Bbmaj7/F")
        unchanged = ed.grid_data
        ed._drag = "F"
        ed._drop(SimpleNamespace(x_root=99, y_root=217))
        self.assertIs(ed.grid_data, unchanged)

    def test_grid_drives_play_and_export_ignoring_paste_box(self):
        window = PracticeWindow.__new__(PracticeWindow)
        window.language, window.project = 'ko', None
        window._session, window.chart = Mock(), Mock()
        for field, value in dict(title='', key='', bpm='116', count_in='1', loop=False, style='Pop').items():
            setattr(window, field, Mock(get=Mock(return_value=value)))
        window.blocks = SimpleNamespace(grid_data=Grid.blank())
        with self.assertRaises(ValueError):
            window._commit(require_resolved=True)
        window.blocks.grid_data = Grid.blank().place(0, 1, "Eaug").place(0, 3, "Gdim").place(1, 2, "-")
        p = window._commit(require_resolved=True)
        window.chart.get.assert_not_called()
        self.assertEqual((p.bars[0].chords, p.bars[0].beats), (("-", "Eaug", "Gdim"), (1, 2, 1)))
        self.assertEqual(p.bars[1].chords, ("Gdim", "-"))
        self.assertEqual(p.bars[2].chords, ("-",))
        self.assertEqual(p.held_bars, (1, 2, 3, 4))

    def test_save_preserves_implicit_holds_and_explicit_repeats(self):
        with TemporaryDirectory() as directory:
            for meter in ("3/4", "4/4", "6/8"):
                data = Grid.blank(meter).place(0, 0, "Am7").place(0, 2, "Am7").place(2, 1, "-")
                bars, held = data.timed()
                p = PracticeProject(bars, held_bars=held, meter=meter)
                path = Path(directory) / "blocks.json"
                save_project(p, path)
                reopened = Grid.from_project(load_project(path))
                self.assertEqual(data, reopened)
                self.assertEqual(reopened.place(0, 2, "G/B").timed()[0][1].chords, ("G/B",))
                self.assertEqual(reopened.append().remove(4), data)
                self.assertEqual(reopened.remove(0).timed()[0][0].chords, ("-",))

    def test_meter_preserves_order_or_rejects_overflow(self):
        a = Grid("4/4", (Row("A", ("Dm", None, "Edim", None)),))
        b = a.with_meter("6/8")
        self.assertEqual(b.rows[0].slots, ("Dm", None, None, "Edim", None, None))
        self.assertEqual(b.with_meter("4/4"), a)
        with self.assertRaises(ValueError):
            Grid("4/4", (Row(None, (None, "C", "-", "G")),)).with_meter("3/4")
        with self.assertRaises(ValueError):
            Grid("6/8", (Row(None, ("C", "D", "E", "F", "G", "-")),)).with_meter("4/4")
        def key(grid):
            bars, held = grid.timed()
            return _PracticeSession._render_key(PracticeProject(bars, meter=grid.meter, held_bars=held))
        self.assertNotEqual(key(a), key(b))
        self.assertEqual([beat_at(f, 100, 700, 6) for f in (100, 200, 400, 699, 700)], [0, 1, 3, 5, 5])
