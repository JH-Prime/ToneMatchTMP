"""CQT pitch evidence across registers in open guitar voicings."""
import unittest

import numpy as np

from song_chords import analyze_song_chords


class CqtPitchEvidenceTests(unittest.TestCase):
    def test_quiet_open_voiced_seventh_is_not_lost_above_a_louder_triad(self):
        rate = 22050
        time = np.arange(3 * rate) / rate
        for root, seventh, symbol in [(48, 23, 'Cmaj7'), (50, 22, 'D7')]:
            with self.subTest(symbol=symbol):
                signal = sum(level * np.sin(2 * np.pi * 440 * 2 ** ((root + interval - 69) / 12) * time)
                             for interval, level in [(0, .16), (4, .08), (7, .08), (seventh, .036)])
                audio = np.column_stack((signal, -signal)).astype(np.float32)
                events = analyze_song_chords(audio, rate)['events']
                matched = sum(e['end_seconds'] - e['start_seconds'] for e in events if e['symbol'] == symbol)
                self.assertGreater(matched, 2.5, [(e['symbol'], e['start_seconds']) for e in events])

    def test_slightly_sharper_seventh_tracks_the_recordings_reference_tuning(self):
        rate = 22050
        time = np.arange(3 * rate) / rate
        # The recording is tuned sharp. B4 crosses the A440 midpoint but
        # remains within a tenth of a semitone of the other strings' tuning.
        notes = [(48, .16, 43), (52, .08, 43), (55, .08, 43), (71, .10, 52)]
        signal = sum(level * np.sin(2 * np.pi * 440 * 2 ** ((note - 69 + cents / 100) / 12) * time)
                     for note, level, cents in notes)
        analysis = analyze_song_chords(np.column_stack((signal, -signal)).astype(np.float32), rate)
        self.assertGreater(analysis['diagnostics']['tuning_cents'], 40)
        matched = sum(e['end_seconds'] - e['start_seconds'] for e in analysis['events'] if e['symbol'] == 'Cmaj7')
        self.assertGreater(matched, 2.5, analysis['events'])
