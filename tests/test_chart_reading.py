"""Musical reading and local guidance without creating Tk or opening audio."""
import unittest
from unittest.mock import Mock, patch

from chord_chart import build_chord_chart
from chart_reading import ChartReader, chart_columns, symbol_size
from help_ui import HELP, help_button


def event(start, end, name):
    return dict(start_seconds=start, end_seconds=end, symbol=name, chord_type='known')


class ReadingTests(unittest.TestCase):
    def test_measurement_preserves_readable_type_even_when_columns_collapse(self):
        self.assertEqual(chart_columns(920, 140), 4)
        self.assertEqual(chart_columns(480, 150), 2)
        self.assertEqual(chart_columns(280, 170), 1)
        self.assertEqual(chart_columns(480, 800), 1)
        self.assertEqual(symbol_size(104, {16: 138, 15: 121, 14: 100, 13: 90}), 14)
        self.assertEqual(symbol_size(80, {16: 280, 12: 180}), 12)

    def test_held_chord_gap_page_boundary_and_end(self):
        events = [event(0, 32.5, 'F#m7b5/C'), event(33, 34, 'E7')]
        reader = ChartReader(build_chord_chart(dict(events=events, source_start_seconds=30), bpm=120))
        self.assertIsNone(reader.at(-0.1))
        self.assertEqual(reader.at(0).following['label'], '?')
        self.assertEqual(reader.at(32).page, 1)
        self.assertEqual(reader.at(32).bar, 17)
        self.assertEqual(reader.at(32).current['label'], 'F#m7b5/C')
        self.assertEqual(reader.at(32.5).index, 1)
        self.assertEqual(reader.at(32.5).following['label'], 'E7')
        self.assertIsNone(reader.at(33).following)
        self.assertIsNone(reader.at(34))
        self.assertIsNone(ChartReader({'pages': []}).at(0))

    def test_priority_and_manual_edits_do_not_hide_slash_bass(self):
        chart = build_chord_chart(dict(events=[dict(event(0, 1, 'Bbmaj7/D'), manual_edit=True),
                                               event(1, 2, 'E7')]), bpm=120)
        cue = ChartReader(chart).at(0)
        self.assertIn('Bbmaj7/D *', cue.caption('chord', 'ko'))
        self.assertIn('Next', cue.caption('chord', 'en'))
        self.assertIn('Bb *', cue.caption('root', 'en'))
        self.assertNotIn('maj7', cue.caption('root', 'ko'))
        self.assertEqual(chart['pages'][0]['bars'][0]['segments'][0]['label'], 'Bbmaj7/D')

    def test_pickup_and_fractional_beat(self):
        reader = ChartReader(build_chord_chart(dict(events=[event(0, 1.25, 'C'), event(1.25, 2, 'G')]),
                                               bpm=120, first_downbeat_seconds=1))
        self.assertEqual(reader.at(0).bar, 0)
        self.assertEqual(reader.at(1).bar, 1)
        self.assertEqual(reader.at(1.25).current['start_beat'], 1.5)


class HelpTests(unittest.TestCase):
    def test_pick_icons_select_exact_pixels_and_reuse_both_states(self):
        import help_ui
        from types import SimpleNamespace
        with patch("help_ui.tk.PhotoImage") as factory:
            factory.side_effect = lambda **kw: SimpleNamespace(width=lambda: kw.get("width"))
            for dpi, expected in ((72, 18), (96, 21), (120, 26), (144, 32), (192, 42), (288, 63), (384, 64)):
                root = SimpleNamespace(winfo_fpixels=lambda unit: dpi, tk=Mock())
                icons = help_ui._pick_images(root)
                self.assertIs(help_ui._pick_images(root), icons)
                self.assertEqual([icon.width() for icon in icons], [expected, expected])
                y = 64 * (expected - 18)
                self.assertEqual([call.args[-4:] for call in root.tk.call.call_args_list],
                                 [(0, y, expected, y + expected), (64, y, 64 + expected, y + expected)])
        sheet = help_ui.Path(help_ui.__file__).with_name("resources") / "help_pick.png"
        import struct
        self.assertEqual(struct.unpack(">II", sheet.read_bytes()[16:24]), (128, 64 * 47))

    def test_pick_resource_failure_keeps_help_action(self):
        import help_ui
        root = Mock()
        with patch("help_ui._pick_images", side_effect=help_ui.tk.TclError("image")):
            help_ui.configure_help_style(root, Mock(), "Malgun Gothic")
        self.assertIsNone(root.help_image)

    def test_every_button_works_in_each_language(self):
        for key in ('priority', 'method', 'playback', 'chart', 'edit', 'mixer', 'practice',
                    'cadence', 'feedback', 'tone', 'ui.chart_downbeat', 'ui.input_method'):
            self.assertIn(key, HELP)
        for key, contents in HELP.items():
            self.assertEqual(len(contents), 2)
            self.assertNotEqual(*contents)
            for i, language in enumerate(('ko', 'en')):
                title, text = contents[i]
                self.assertTrue(title and len(text) > 24)
                with patch('help_ui.ttk.Button') as button, patch('help_ui.show_help') as show:
                    parent = Mock()
                    help_button(parent, key, language)
                    show.assert_not_called()
                    button.call_args.kwargs['command']()
                    show.assert_called_once_with(button.return_value, title, text, language)
                    self.assertTrue(button.call_args.kwargs['takefocus'])
        self.assertIn('32', HELP['ui.chart_downbeat'][0][1])
        self.assertNotIn('%', HELP['method'][0][1])


class ChartInteractionTests(unittest.TestCase):
    def setUp(self):
        from app import ToneMatchApp
        self.view = view = ToneMatchApp.__new__(ToneMatchApp)
        view.language, view.root = 'ko', Mock()
        view.chart_canvas = Mock()
        view.chart_canvas.find_withtag.return_value = ()
        view.chart_canvas.bbox.return_value = (0, 0, 40, 40)
        view.chart_previous, view.chart_next = Mock(), Mock()
        view.chart_page_var, view.chart_notice_var = Mock(), Mock()
        view.chart_cue, view.voicing_text = Mock(), Mock()
        view.chart_page_index = 0
        view.selected_chart_bar = view.playing_chart_bar = None
        view.playback = Mock(position=0.0, player=None)
        view.chart_analysis = dict(events=[event(0, .75, 'C/E'), event(.75, 32.25, 'Dm7'),
                                           event(32.25, 33, 'F#m7b5/C#')])
        view.chart_data = build_chord_chart(view.chart_analysis, bpm=120)
        view.chart_tonic = ""
        view.playback_controls = Mock()
        view._reset_chart_reader()

    def test_beat_advances_during_a_held_chord_and_rewinds(self):
        view = self.view
        view._scroll_to_bar = Mock()
        view._follow_playback(.8, True)
        self.assertEqual(view.active_cell, (1, 1))
        self.assertIn("Dm7", view.chart_cue.set.call_args.args[0])
        self.assertIn("F#m7b5/C#", view.chart_cue.set.call_args.args[0])
        view._follow_playback(1.0, True)
        self.assertEqual(view.active_cell, (1, 2))
        view._scroll_to_bar.assert_called_once_with(1)
        view.chart_canvas.itemconfigure.assert_called_with("beat_1_2", fill="#116a61", outline="#82ffdc", width=2)
        view._follow_playback(2.0, False)
        self.assertEqual(view.active_cell, (2, 0))
        view._follow_playback(.1, False)
        self.assertEqual(view.active_cell, (1, 0))
        view._follow_playback(33, False)
        self.assertIsNone(view.active_cell)
        view.chart_cue.set.assert_called_with("")
        view._scroll_to_bar.assert_called_once_with(1)

    def test_second_change_seeks_and_opens_editor(self):
        view = self.view
        view.chart_canvas.gettags.return_value = ('chart_bar_1', 'chart_bar_1_segment_1', 'seek_0.75')
        view._open_chord_editor = Mock()
        view._chart_pointer(None, details=True)
        view.playback.seek.assert_called_once_with(.75)
        view._open_chord_editor.assert_called_once()

    def test_edit_follows_selected_change_even_after_playback_and_redraw(self):
        view = self.view
        view.result = {"chord_voicing": view.chart_analysis}
        view._can_play_audio = view._suspend_playback = Mock(return_value=True)
        view.chart_canvas.gettags.return_value = ('chart_bar_1', 'chart_bar_1_segment_1', 'seek_0.75')
        view._chart_pointer(None)
        view._follow_playback(.25, False)
        view.chart_data = build_chord_chart(view.chart_analysis, bpm=120)
        view._reset_chart_reader()
        self.assertIs(view.selected_chart_bar, view.chart_bars[1])
        with patch('app.ChordEditor') as editor:
            view._open_chord_editor()
            self.assertEqual(editor.call_args.args[2], [0, 1])
            self.assertEqual(editor.call_args.kwargs['selected_event'], 1)

    def test_clicking_a_gap_never_edits_its_neighbour(self):
        view = self.view
        view.result = {"chord_voicing": view.chart_analysis}
        view._can_play_audio = view._suspend_playback = Mock(return_value=True)
        view.chart_bars[1]["segments"][1]["event_index"] = None
        view._select_chart_bar(view.chart_bars[1], .8)
        with patch('app.ChordEditor') as editor, patch('app.messagebox.showinfo') as notice:
            view._open_chord_editor()
            editor.assert_not_called()
            notice.assert_called_once()

    def test_seek_and_follow_across_pages_without_repainting_each_tick(self):
        view = self.view
        view._draw_chart_page = Mock()
        view._scroll_to_bar = Mock()
        view._follow_playback(.75, True)
        self.assertEqual(view.active_cue.current['label'], 'Dm7')
        view._follow_playback(.9, True)
        view._scroll_to_bar.assert_called_once_with(1)
        view._follow_playback(32.5, False)
        view._scroll_to_bar.assert_called_once()
        view._follow_playback(32.5, True)
        view._scroll_to_bar.assert_called_with(17)
        view._follow_playback(33, True)
        self.assertIsNone(view.active_cue)
        view._draw_chart_page.assert_not_called()
        view.playback.seek.assert_not_called()

    def test_small_and_wide_panes_keep_all_chords_without_a_tk_root(self):
        view = self.view
        def fake_font(**params):
            return Mock(measure=lambda name: len(name) * params['size'])
        with patch('app.tkfont.Font', side_effect=fake_font):
            for width in (280, 1080):
                view.chart_canvas.reset_mock()
                view._draw_chart_page(width)
                labels = [c.kwargs for c in view.chart_canvas.create_text.call_args_list
                          if 'chord_label' in c.kwargs.get('tags', ())]
                self.assertEqual(len(labels), 19)
                self.assertEqual([label['text'] for label in labels[:2]], ['C/E', 'Dm7'])
                self.assertTrue(all(label['font'][1] >= 10 for label in labels))
                self.assertEqual(view.chart_canvas.create_rectangle.call_count, 68)

    def test_pdf_shows_all_four_changes_and_marks_dense_overflow(self):
        import chart_pdf
        chart_pdf._font()
        for n in (4, 5):
            chart = build_chord_chart(dict(events=[event(i * 2/n, (i+1) * 2/n, symbol)
                                                   for i, symbol in enumerate(['C', 'Dm', 'E', 'F', 'G'][:n])]), bpm=120)
            with patch('chart_pdf._draw_text') as draw:
                chart_pdf._draw_chart_page(Mock(), chart, chart['pages'][0], 'Test', 'Test', 'en')
                texts = [c.args[3] for c in draw.call_args_list]
                self.assertIn('F' if n == 4 else '+2 continued', texts)
                lines = list(chart_pdf._overflow_lines(chart['pages'][0], 'en', 'chord', 0))
                self.assertEqual(len(lines), 0 if n == 4 else 2)
                if n == 5:
                    self.assertTrue(lines[-1].endswith('G'))

    def test_help_closes_without_grabbing_or_invoking_owner(self):
        from help_ui import show_help
        button = Mock()
        button.winfo_rootx.return_value = button.winfo_rooty.return_value = 100
        button.winfo_height.return_value = 20
        with patch('help_ui.tk.Toplevel') as create, patch('help_ui.tk.Label'), patch('help_ui.ttk.Button') as close:
            popup = create.return_value
            popup.winfo_reqheight.return_value = 210
            popup.winfo_reqwidth.return_value = 430
            popup.winfo_screenheight.return_value = 800
            popup.winfo_screenwidth.return_value = 1024
            show_help(button, 'Title', 'Text', 'en')
            popup.grab_set.assert_not_called()
            close.call_args.kwargs['command']()
            popup.destroy.assert_called_once()
            button.focus_set.assert_called_once()
            button.invoke.assert_not_called()
