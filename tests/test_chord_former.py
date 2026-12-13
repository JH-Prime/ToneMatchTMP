"""Headless, offline behavior for the optional ChordFormer path."""
import unittest
from unittest.mock import patch

import numpy as np

import chord_former as cf
from chord_edits import parse_symbol
from chord_methods import combine_predictions, method_label
from song_chords import analyze_song_chords


class FormerTests(unittest.TestCase):
    def test_vocabulary_and_boundaries(self):
        symbols, columns = cf._vocabulary()
        self.assertEqual(len(set(symbols)), 301)
        for symbol, head in zip(symbols[1:], columns[1:]):
            chord = parse_symbol(symbol)
            self.assertEqual((head[0]-1) % 12, chord['root_pc'])
            self.assertEqual(head[1]-1, chord['bass_pc'] if '/' in symbol else chord['root_pc'])
        self.assertTrue(np.all((columns >= 0) & (columns < cf._HEADS)))
        # Sustained inversions and extensions straddle the likelihood block boundary.
        prob = np.full((1080, 100), 1.e-6, dtype=np.float32)
        for a, b, symbol in [(0, 40, '?'), (40, 1000, 'D/F#'), (1000, 1080, 'Gm7b5')]:
            prob[a:b, columns[symbols.index(symbol)] + np.cumsum((0, *cf._HEADS[:-1]))] = 1.
        end = (len(prob)-.5)*cf._HOP/cf._RATE
        rows = cf._decode(prob, end)
        self.assertEqual([row[2] for row in rows], ['?', 'D/F#', 'Gm7b5'])
        self.assertEqual(rows[1][:2], (40*cf._HOP/cf._RATE, 1000*cf._HOP/cf._RATE))
        self.assertEqual(rows[-1][1], end)
        with self.assertRaises(InterruptedError):
            cf._decode(prob, end, lambda: True)

    def test_initial_frame_and_stereo_cancellation(self):
        symbols, columns = cf._vocabulary()
        prob = np.full((10, 100), 1.e-6, dtype=np.float32)
        prob[:, columns[symbols.index('C')] + np.cumsum((0, *cf._HEADS[:-1]))] = 1.
        self.assertEqual(cf._decode(prob, .22), [(0., .22, 'C')])
        tone = np.sin(np.arange(4000)).astype(np.float32)
        np.testing.assert_array_equal(cf._downmix(np.column_stack((tone, -tone))), tone)
        np.testing.assert_array_equal(cf._downmix(np.column_stack((tone, .5*tone))), .75*tone)

    def test_no_download_for_silence_invalid_or_cancelled(self):
        with patch.object(cf, 'cached_download', side_effect=AssertionError('unexpected download')):
            self.assertEqual(cf.run_chordformer(np.zeros((22050, 2)), 22050), [(0., 1., '?')])
            for samples in (np.empty(0), np.empty((4, 0)), [np.nan], [np.inf], np.ones((3, 1, 2))):
                with self.assertRaises(ValueError):
                    cf.run_chordformer(samples, 22050)
            with self.assertRaises(InterruptedError):
                cf.run_chordformer(np.ones(8000), 8000, cancel_requested=lambda: True)

    def test_cached_model_failure_is_not_relabelled_as_another_method(self):
        with patch.object(cf, 'cached_download', side_effect=OSError('model missing')):
            with self.assertRaisesRegex(OSError, 'model missing'):
                analyze_song_chords(np.ones((22050, 2)), 22050, method='chordformer')

    def test_standalone_does_not_call_other_detectors(self):
        with patch.object(cf, 'run_chordformer', return_value=[(.25, 1., 'Dm9')]) as model:
            progress = []
            chart = analyze_song_chords(np.ones((22050, 2)), 22050, method='chordformer',
                                        priority='root', progress=progress.append)
            model.assert_called_once()
        self.assertEqual(chart['method_id'], 'chordformer')
        self.assertEqual([e['symbol'] for e in chart['events']], ['?', 'Dm9'])
        self.assertEqual(chart['events'][1]['evidence']['label_source'], 'chordformer')
        self.assertEqual(chart['tonal_coverage'], .75)
        self.assertEqual(progress[-1], 1.)

    def test_priority_is_not_a_license_to_splice_chords(self):
        streams = {
            'chordino': [(0, 5, 'Cmaj7/E')],
            'madmom': [(0, 1, 'C'), (1, 3, 'G'), (3, 5, 'C')],
            'fft': [(0, 5, 'C/E')],
            'chordformer': [(0, 2, 'G7'), (2, 3, 'Dm7'), (3, 4, 'C')],
        }
        roots, _ = combine_predictions(streams, 5, 'root')
        chords, _ = combine_predictions(streams, 5, 'chord')
        self.assertEqual([r['symbol'] for r in roots], ['Cmaj7/E', 'G7', 'Dm7', 'Cmaj7/E', 'Cmaj7/E'])
        self.assertEqual([r['symbol'] for r in chords], ['Cmaj7/E', 'G7', 'Cmaj7/E', 'Cmaj7/E', 'Cmaj7/E'])
        for row in roots + chords:
            evidence = row['evidence']
            self.assertEqual(row['symbol'], evidence['engine_labels'][evidence['label_source']])
            self.assertEqual(set(evidence['engine_labels']), set(streams))
        self.assertNotEqual(method_label('chordformer_combo'), method_label('chordformer_combo', 'en'))

    def test_partial_predictions_and_consistent_enharmonics(self):
        streams = {'chordformer': [(0, 1, 'A'), (1, 3, 'D7')],
                   'chordino': [(1, 3, 'Bbmaj7')], 'madmom': [(1, 3, 'A#')], 'fft': [(1, 2, 'Bb')]}
        roots, _ = combine_predictions(streams, 4, 'root')
        self.assertEqual([r['symbol'] for r in roots], ['A', 'Bbmaj7', 'D7', '?'])
        self.assertEqual(roots[-1]['evidence']['uncertainty_reason'], 'insufficient_tonal_evidence')
