"""Headless regression cases for the beat display, concert pitch and tempo."""
import unittest
from unittest.mock import Mock, patch

import numpy as np

from chord_chart import build_chord_chart, initial_chart_settings
from chart_reading import beat_cells, shape_label, playing_shift, ChartReader, roman_degree
from engine import estimate_grid_tempo
from test_chart_reading import event


class GridTests(unittest.TestCase):
    def test_auto_bpm_from_stereo_onsets(self):
        rate = 22050
        for bpm in (72, 90, 100, 120, 145, 168):
            audio = np.zeros((rate * 15, 2), np.float32)
            for onset in np.arange(.22, 14.99, 60 / bpm):
                start = round(rate * onset)
                audio[start:start+110] = [.8, -.8]
            estimate = estimate_grid_tempo(audio, rate)
            self.assertAlmostEqual(estimate, bpm, delta=1)
            self.assertEqual(initial_chart_settings({'chord_voicing': {'grid_bpm': estimate}})['bpm'], estimate)
        self.assertIsNone(estimate_grid_tempo(audio * 0, rate))

    def test_display_modes_and_sustain(self):
        source = dict(events=[event(0, .5, 'Bm7'), event(.5, 1.5, 'GM7'), event(1.5, 8, 'Em7')])
        chart = build_chord_chart(source, bpm=120, beats_per_bar=4)
        bars = chart['pages'][0]['bars']
        self.assertEqual(len(bars), 4)
        self.assertEqual([len(c) for c in beat_cells(bars[0], 4, 1)], [1, 1, 0, 1])
        self.assertEqual(sum(len(beat_cells(bar, 4, 1)) for bar in bars), 16)
        self.assertEqual(beat_cells(bars[1], 4, 1)[0], [0])
        self.assertEqual([i for i,c in enumerate(beat_cells(bars[0], 4, 4)) if c], [0,4,12])
        self.assertEqual(ChartReader(chart).at(1.75).current['label'], 'Em7')
        self.assertEqual(roman_degree('Bm7', 'Bm'), 'i')
        self.assertEqual(roman_degree('GM7', 'Bm'), 'VI')
        self.assertEqual(roman_degree('Em7', 'Bm'), 'iv')

    def test_collision_gap_partial_and_manual_meter(self):
        events = [event(0, .125, 'C'), event(.125, .5, 'G7/B'), event(.75, 2, 'Dm')]
        bar = build_chord_chart(dict(events=events), bpm=120, beats_per_bar=3)['pages'][0]['bars'][0]
        self.assertEqual(beat_cells(bar, 3, 1), [[0,1], [2,3], []])
        self.assertEqual(len(beat_cells(bar, 3, 4)), 12)
        self.assertEqual(beat_cells(bar, 3, 4)[1], [1])
        self.assertTrue(bar['segments'][2]['unknown'])

    def test_transpose_display_only(self):
        for shift,capo,expected in ((-1,0,'C#maj7/G#'),(-2,0,'Dmaj7/A'),(0,2,'Bbmaj7/F'),
                                    (-2,2,'Cmaj7/G'),(0,12,'Cmaj7/G')):
            self.assertEqual(shape_label('Cmaj7/G', playing_shift(shift, capo)), expected)
        self.assertEqual(shape_label('F#m7b5/C#', 2), 'G#m7b5/D#')
        self.assertEqual(shape_label('C6/9', 2), 'D6/9')
        self.assertEqual(shape_label('?', 3), '?')
        self.assertEqual(shape_label('N.C.', 3), 'N.C.')
        with self.assertRaises(ValueError):
            playing_shift(0, -1)
        chart = build_chord_chart(dict(events=[event(0, 2, 'Cmaj7/G')]), bpm=120)
        cue = ChartReader(chart).at(1)
        self.assertIn('Bbmaj7/F', cue.caption('chord', 'ko', -2))
        self.assertEqual(cue.current['label'], 'Cmaj7/G')

    def test_pdf_includes_both_names(self):
        import chart_pdf
        chart_pdf._font()
        chart = build_chord_chart(dict(events=[event(0, 2, 'Cmaj7/G')]), bpm=120)
        chart['playing_shift'] = -2
        with patch('chart_pdf._draw_text') as draw:
            chart_pdf._draw_chart_page(Mock(), chart, chart['pages'][0], '', '', 'ko')
        labels = {call.args[3]:call.args[4] for call in draw.call_args_list if len(call.args) == 5}
        self.assertGreater(labels['Bbmaj7/F'], labels['실음 Cmaj7/G'])

    def test_canvas_slots_and_seek_use_original_event_clock(self):
        from app import ToneMatchApp
        view = ToneMatchApp.__new__(ToneMatchApp)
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
        view.playback_controls = Mock()
        view.chart_analysis = dict(events=[event(0, .625, 'C/E'), event(.625, 8, 'Dm7')],
                                   grid_bpm=None, source_start_seconds=30)
        view.chart_data = build_chord_chart(view.chart_analysis, bpm=120)
        view.chart_tuning, view.chart_capo, view.chart_tonic = -1, 3, 'C'
        view._reset_chart_reader()
        self.assertIn('기본값', view._grid_notice())
        for mode, count in [('beats', 16), ('group', 16), ('fine', 64), ('overview', 4)]:
            view.chart_canvas.reset_mock()
            view.chart_view_mode = mode
            with patch('app.tkfont.Font') as font:
                font.return_value.measure.return_value = 48
                view._draw_chart_page(340)
            self.assertEqual(view.chart_canvas.create_rectangle.call_count, count)
            texts = [c.kwargs for c in view.chart_canvas.create_text.call_args_list
                     if isinstance(c.kwargs.get('text'), str)]
            self.assertTrue(any('Bb/D' in x['text'] for x in texts))
            self.assertTrue(any('실음 C/E' in x['text'] for x in texts))
            self.assertEqual(len(view.chart_labels), 5)
            self.assertEqual(sum('bar_group' in x['tags'] for x in texts if 'tags' in x), int(mode == 'group'))
            if mode == 'fine':
                target = next(x for x in texts if x['text'] == 'Cm7')
                view.chart_canvas.gettags.return_value = target['tags']
                view._chart_pointer(None)
                view.playback.seek.assert_called_once_with(.625)
                self.assertIn('Cm7', view.chart_cue.configure.call_args.kwargs['text'])
        self.assertEqual(view.chart_analysis['events'][1]['symbol'], 'Dm7')

    def test_weak_pulse_does_not_inherit_guitar_tempo(self):
        self.assertIsNone(estimate_grid_tempo(np.zeros((100000, 2)), 22050))
        self.assertEqual(initial_chart_settings({'features': {'bpm': 94},
                         'chord_voicing': {'grid_bpm': None}})['bpm'], 120)
        self.assertEqual(initial_chart_settings({'features': {'bpm': 94}})['bpm'], 94)
