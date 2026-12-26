"""Headless contract for sharing one real PCM segment across the three tools."""
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch
import wave

import numpy as np

from app import ToneMatchApp
import engine
import separator
from stem_mixer import StemBank, MixerSession
from stem_removal import remove_stems_from_file, StemRemovalCancelled
from test_separator import _fake_separation_modules, _FakeSixStemSeparator


class CombinedTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.source = Path(tmp.name) / 'input.wav'
        t = np.arange(5 * 44100) / 44100
        signal = (np.sin(t * 220 * 2 * np.pi) * 900).astype('<i2')
        with wave.open(str(self.source), 'wb') as f:
            f.setparams((2, 2, 44100, 0, 'NONE', ''))
            f.writeframes(np.column_stack((signal, signal)).tobytes())
        self.bank = StemBank(self.source)
        self.addCleanup(self.bank.close)

    def analyze(self):
        modules = _fake_separation_modules(_FakeSixStemSeparator)
        with (patch.dict(sys.modules, modules),
              patch('separator.separator_model_is_cached', return_value=True),
              patch('engine.tone_afx.analyze', return_value=dict(method='afx', family='clean', uncertain=False, detail_uncertain=True, candidates=['Clean'], windows=2, agreement=2, flux=0.1, sustain=0.5)),
              patch('chord_chordino.run_chordino', return_value=[(0,3,'C')]),
              patch('engine.extract_features', wraps=engine.extract_features) as tone,
              patch('engine._analyze_chords', wraps=engine._analyze_chords) as chords):
            result = engine.analyze_file(self.source, 1, 4, 'unknown', 'auto', 'frfr',
                                         compute_backend='cpu', stem_bank=self.bank, chord_method='chordino')
        self.assertEqual(modules['torch'].inference_mode_entries, 1)
        self.assertAlmostEqual(np.max(np.abs(tone.call_args.args[0])) /
                               np.max(np.abs(chords.call_args.args[0])), 4, delta=.05)
        self.assertEqual(result['chord_voicing']['analysis_source'], 'original_mix')
        self.assertEqual(result['source']['start_seconds'], 1)
        self.assertNotIn(str(self.bank.directory), json.dumps(result, ensure_ascii=False))

    def test_one_pass_mixer_and_removal(self):
        self.analyze()
        session = MixerSession()
        session.adopt(self.bank, ('bass', 'piano'))
        self.assertEqual(session.state.snapshot(), ((0, 0, 1, 0, 1, 0), False))
        self.assertIsNone(session.player)
        self.assertTrue(self.bank.matches(self.source, 1, 4, 'cpu'))
        self.assertFalse(self.bank.matches(self.source, 0, 4, 'cpu'))
        self.assertFalse(self.bank.matches(self.source, 1, 4, 'cuda'))
        out = self.source.with_name('out.wav')
        with (patch('stem_removal._decode_input', side_effect=AssertionError('decoded twice')),
              patch('stem_removal.separate_stem_chunks', side_effect=AssertionError('separated twice'))):
            info = remove_stems_from_file(self.source, out, ['vocals'], 1, 4, 'cpu', prepared_bank=self.bank)
        self.assertTrue(info['reused_stems'])
        self.assertEqual(info['start_seconds'], 1)
        self.assertEqual(info['removed_stems'], ['vocals'])
        with wave.open(str(out)) as wav:
            self.assertEqual(wav.getnframes(), 3 * 44100)
            self.assertAlmostEqual(max(np.frombuffer(wav.readframes(4096), '<i2')), 900 * 20, delta=30)
        self.source.write_bytes(b'changed')
        self.assertFalse(self.bank.matches(self.source, 1, 4, 'cpu'))
        session.clear()
        self.assertFalse(self.bank.directory.exists())

    def test_failure_and_cancellation_do_not_publish_partial_bank(self):
        app = ToneMatchApp.__new__(ToneMatchApp)
        app.analysis_cancel_event = Mock()
        app.analysis_cancel_event.is_set.return_value = False
        app.events = Mock()
        with patch('app.StemBank', return_value=self.bank), patch('app.analyze_file', side_effect=ValueError('fail')):
            app._analysis_worker(dict(source=self.source, selected_stems=('guitar',)))
        self.assertEqual(app.events.put.call_args.args[0][0], 'error')
        self.assertFalse(self.bank.directory.exists())

    def test_no_selection_never_allocates_multitrack_storage(self):
        app = ToneMatchApp.__new__(ToneMatchApp)
        app.events = Mock()
        app.analysis_cancel_event = Mock()
        app.analysis_cancel_event.is_set.return_value = False
        with patch('app.StemBank', side_effect=AssertionError('unexpected bank')), patch('app.analyze_file', return_value={}):
            app._analysis_worker(dict(source=self.source, selected_stems=()))
        self.assertEqual(app.events.put.call_args.args[0][0], 'done')

    def test_invalid_solo_cannot_clear_previous_session(self):
        session = MixerSession()
        session.bank = self.bank
        for selected in (('fake',), ('bass', 'bass'), ()):
            with self.assertRaises(ValueError):
                session.adopt(self.bank, selected)
        self.assertIs(session.bank, self.bank)
        self.assertTrue(self.bank.directory.exists())
