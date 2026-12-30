"""Synthetic PCM comparisons. No model, player, GUI or output device."""
from pathlib import Path
import tempfile
import unittest
import wave

import numpy as np

from stem_mixer import MixReader, MixState, StemBank


def samples(data):
    return np.frombuffer(data, "<i2").reshape(-1, 2).astype(np.float64)


class ComparisonTests(unittest.TestCase):
    def bank(self, source, guitar):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        path = Path(temp.name) / "input.wav"
        path.touch()
        bank = StemBank(path)
        self.addCleanup(bank.close)
        bank.frames = len(source)
        bank.headroom = .25
        with wave.open(str(bank.original_path), "wb") as stream:
            stream.setparams((2, 2, bank.sample_rate, 0, "NONE", "not compressed"))
            stream.writeframes(source.astype("<i2").tobytes())
        for name, stem in bank.paths.items():
            data = guitar if name == "guitar" else np.full_like(guitar, .03, dtype=float)
            stem.write_bytes(data.astype("<f4").tobytes())
        return bank

    def test_quiet_solo_never_jumps_to_full_original_and_mute_stays_silent(self):
        bank = self.bank(np.full((1024, 2), 30000), np.full((1024, 2), .08))
        state = MixState()
        state.update({"guitar": {"gain": .5, "solo": True}}, original=True)
        with MixReader(bank, state) as reader:
            block = samples(reader.readframes(512))
            self.assertLessEqual(np.max(block), 328)
            self.assertGreater(np.min(block), 326)
            state.update({"guitar": {"mute": True}})
            self.assertEqual(reader.readframes(1024), bytes(512 * 4))
            self.assertEqual(reader.readframes(10), b"")

    def test_peak_and_rms_limits_are_independent_and_never_amplify_original(self):
        impulse = np.zeros((128, 2))
        impulse[50] = (-32768, 16384)
        constant = np.full_like(impulse, 20000)
        quiet = np.full_like(impulse, 7)
        for source, guitar in ((impulse, constant), (constant, impulse), (quiet, constant)):
            bank = self.bank(source, guitar / 32768)
            state = MixState()
            state.update({"guitar": {"solo": True}})
            with MixReader(bank, state) as reader:
                mixed = samples(reader.readframes(128))
                state.update({}, original=True)
                reader.setpos(0)
                compared = samples(reader.readframes(128))
                self.assertTrue(compared.any())
                self.assertLessEqual(np.max(np.abs(compared)), np.max(np.abs(mixed)))
                self.assertLessEqual(np.sum(compared**2), np.sum(mixed**2))
                self.assertTrue(np.all(np.abs(compared) <= np.abs(source)))
                if source is quiet:
                    np.testing.assert_array_equal(compared, quiet)

    def test_toggle_fades_across_contiguous_short_reads(self):
        bank = self.bank(np.full((2048, 2), -30000), np.full((2048, 2), .2))
        state = MixState()
        state.update({"guitar": {"solo": True}})
        with MixReader(bank, state) as reader:
            first = samples(reader.readframes(16))[-1, 0]
            for compare, target in ((True, -first), (False, first)):
                state.update({}, original=compare)
                blocks = []
                for _ in range(8):
                    reader.setpos(reader.position)
                    blocks.append(samples(reader.readframes(64)))
                transition = np.concatenate(blocks)[:, 0]
                self.assertAlmostEqual(transition[-1], target, delta=1)
                self.assertLess(np.max(np.abs(np.diff(transition, prepend=-target))), 10)

    def test_comparison_never_overrides_exports(self):
        bank = self.bank(np.full((512, 2), -20000), np.full((512, 2), .06))
        state = MixState()
        state.update({"guitar": {"solo": True}})
        expected = bank.export(bank.source.with_name("mix.wav"), state).read_bytes()
        state.update({}, original=True)
        actual = bank.export(bank.source.with_name("comparison.wav"), state).read_bytes()
        self.assertEqual(expected, actual)
