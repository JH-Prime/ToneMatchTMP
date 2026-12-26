"""Headless guitar retrieval tests. A model download is never required here."""
import hashlib
from io import BytesIO
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np

import chord_assets
import engine
import tone_afx as afx


class ToneRetrievalTests(unittest.TestCase):
    def setUp(self):
        self.x = np.sin(np.arange(4 * afx.RATE) * .07).astype('float32')
        self.audio = np.column_stack((self.x, self.x))

    def test_bank_known_samples(self):
        bank = afx.read_bank()
        for label, row in zip(afx.EFFECTS, bank):
            self.assertEqual(afx.rank(row[:1], bank)['candidates'][0], label)

    def test_corrupt_bank_falls_back_before_network(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(afx, 'BANK', Path(tmp)/'bad.npz'), \
                patch.object(afx, 'cached_download') as request:
            afx.BANK.write_bytes(b'bad')
            self.assertEqual(afx.analyze(self.audio, afx.RATE)['reason'], 'unavailable')
            request.assert_not_called()

    def test_disagreement_and_near_ties_do_not_force_a_family(self):
        bank = np.eye(13, 512, dtype='float32')[:, None]
        for q in (bank[:2, 0], bank[:2, 0].mean(axis=0, keepdims=True)):
            match = afx.rank(q, bank)
            self.assertTrue(match['uncertain'])
            self.assertEqual(engine._confirmed_family(match), '')
            self.assertIn('미확정', afx.summary(match, 'ko'))
            self.assertIn('Uncertain', afx.summary(match, 'en'))

    def test_phase_cancellation_bounded_windows_and_silence(self):
        anti = np.column_stack((self.x, -self.x))
        x = afx.windows_for(np.tile(anti, (8, 1)), afx.RATE)
        self.assertEqual(x.shape, (5, 44100))
        self.assertGreater(np.abs(x).max(), .9)
        self.assertTrue(np.isfinite(list(afx.texture(x).values())).all())
        with patch.object(afx, 'cached_download') as fetch:
            self.assertEqual(afx.analyze(self.audio*0, afx.RATE)['reason'], 'weak')
            fetch.assert_not_called()

    def test_cancellation_is_not_a_fallback(self):
        with self.assertRaises(InterruptedError):
            afx.analyze(self.audio, afx.RATE, lambda: True)
        with patch.object(afx, 'cached_download', side_effect=InterruptedError), self.assertRaises(InterruptedError):
            afx.analyze(self.audio, afx.RATE)

    def test_verified_cache_and_cancelled_transfers(self):
        class Remote(BytesIO):
            def geturl(self):
                return 'https://example.org/file'
        with tempfile.TemporaryDirectory() as tmp, patch.object(chord_assets, 'cache_dir', return_value=Path(tmp)/'chords'):
            args = ('model.ckpt', 'https://example.org/file', hashlib.sha256(b'good').hexdigest(), 4)
            with patch('urllib.request.urlopen', return_value=Remote(b'bad!')), self.assertRaises(ValueError):
                chord_assets.cached_download(*args, resource='tone')
            flags = []
            with patch('urllib.request.urlopen', return_value=Remote(b'good')), self.assertRaises(InterruptedError):
                chord_assets.cached_download(*args, lambda: bool(flags), progress=flags.append, resource='tone')
            self.assertEqual(list((Path(tmp)/'tone-engines').iterdir()), [])
            with patch('urllib.request.urlopen', return_value=Remote(b'good')):
                cache = chord_assets.cached_download(*args, resource='tone')
            with patch('urllib.request.urlopen', side_effect=OSError('offline')):
                self.assertEqual(chord_assets.cached_download(*args, resource='tone'), cache)
                cache.write_bytes(b'evil')
                with self.assertRaises(OSError):
                    chord_assets.cached_download(*args, resource='tone')

    def analyze(self, method='afx'):
        with patch.object(engine, 'decode_segment', return_value=(self.audio, afx.RATE, 4)), \
                patch.object(engine, '_analyze_chords', return_value={'events': []}):
            return engine.analyze_file('local.wav', 0, 4, 'unknown', 'isolated', 'frfr', tone_method=method)

    def test_unavailable_model_never_reverts_to_classic(self):
        with patch.object(afx, 'cached_download', side_effect=OSError('offline secret path')) as fetch:
            with self.assertRaisesRegex(engine.AnalysisError, 'AFx-Rep') as error:
                self.analyze()
            self.assertNotIn('secret', str(error.exception))
            with self.assertRaises(ValueError):
                self.analyze('tmp')
            fetch.assert_called_once()

    def test_previous_setup_weights_are_verified_and_reused(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(chord_assets, 'cache_dir', return_value=Path(tmp)/'chord-engines'):
            folder = Path(tmp)/'chord-engines'
            folder.mkdir()
            path = folder/'model'
            path.write_bytes(b'good')
            args = (path.name, 'https://example.org/file', hashlib.sha256(b'good').hexdigest(), 4)
            with patch('urllib.request.urlopen', side_effect=OSError('offline')) as fetch:
                self.assertEqual(chord_assets.cached_download(*args, resource='tone'), path)
                fetch.assert_not_called()
                path.write_bytes(b'fail')
                with self.assertRaises(OSError):
                    chord_assets.cached_download(*args, resource='tone')

    def test_afx_request_is_local_and_language_safe(self):
        with patch.object(afx, 'cached_download', return_value='model'), patch.object(afx, 'load_encoder'), \
                patch.object(afx, 'encode', return_value=afx.read_bank()[1, :2]):
            result = self.analyze('afx')
        self.assertEqual(result['tone_match']['family'], 'drive')
        translated = engine.relocalize_result(result, 'en')
        self.assertIn('Drive', translated['warnings'][0])
        self.assertEqual(translated['tone_match'], result['tone_match'])
        self.assertEqual([r['template_id'] for r in result['recipes']],
                         [r['template_id'] for r in translated['recipes']])

    def test_chord_only_never_fetches_tone_model(self):
        with patch.object(engine, '_chords_only', return_value={}), patch.object(afx, 'analyze') as detect:
            engine.analyze_file('test.wav', 0, 4, 'unknown', 'isolated', 'frfr',
                                analysis_kind='chords', tone_method='afx')
            detect.assert_not_called()

    def test_invalid_mode(self):
        with self.assertRaisesRegex(ValueError, 'tone method'):
            self.analyze('foo')
