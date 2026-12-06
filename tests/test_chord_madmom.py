"""Headless contracts for the madmom numeric model adapter."""
import hashlib
from math import gcd
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np
from scipy.signal import resample_poly

import chord_madmom as mm


def flat_network():
    # A constant observation isolates framing, interval duration and CRF mapping.
    return (np.zeros(12, dtype=np.float32), np.zeros((1575, 12), dtype=np.float32))


def crf_parameters():
    return (np.zeros((25, 25), dtype=np.float32), np.zeros(25, dtype=np.float32),
            np.zeros(25, dtype=np.float32), np.zeros(25, dtype=np.float32),
            np.zeros((12, 25), dtype=np.float32))


class MadmomAdapterTests(unittest.TestCase):
    def test_numeric_resource_requires_exact_bytes_and_ignores_container_instructions(self):
        prefix = b"not a deserializable model"
        data = prefix + np.arange(4, dtype="<f4").tobytes()
        digest = hashlib.sha256(data).hexdigest()
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "pinned.pkl"
            path.write_bytes(data)
            with patch("chord_assets.cached_download", return_value=path) as download:
                matrices = mm._read_model(("folder/pinned.pkl", digest, len(data)), ((len(prefix), (2, 2)),), None)
                np.testing.assert_array_equal(matrices[0], [[0., 1.], [2., 3.]])
                download.assert_called_once_with("pinned.pkl", mm._MODEL_URL + "folder/pinned.pkl", digest,
                                                 len(data), cancel_requested=None)
                path.write_bytes(bytes(len(data)))
                with self.assertRaisesRegex(ValueError, "Unexpected madmom model contents"):
                    mm._read_model(("folder/pinned.pkl", digest, len(data)), (), None)

    def test_audio_blocks_match_full_resampling_at_interior_and_edges(self):
        rng = np.random.default_rng(31)
        for rate in (22050, 44100, 48000, 96000):
            signal = rng.normal(0., .08, (rate + 17, 2)).astype("f")
            divisor = gcd(rate, mm._RATE)
            whole = resample_poly(signal.mean(axis=1), mm._RATE // divisor, rate // divisor)
            for start, stop in ((-4096, 8192), (12345, 24680), (len(whole)-500, len(whole)+3000)):
                with self.subTest(rate=rate, start=start):
                    expected = np.zeros(stop-start, dtype=np.float32)
                    left, right = max(0, start), min(len(whole), stop)
                    expected[left-start:right-start] = whole[left:right]
                    np.testing.assert_allclose(mm._audio_block(signal, rate, start, stop), expected, atol=1e-7, rtol=0)

    def test_terminal_duration_and_25_class_mapping(self):
        observations = np.eye(12, dtype=np.float32)[:3]
        parameters = crf_parameters()
        for frame, state in enumerate((0, 15, 24)):
            parameters[-1][frame, state] = 2.
        self.assertEqual(mm._decode(observations, parameters, .255, None),
                         [(0., .1, "A"), (.1, .2, "Cm"), (.2, .255, "?")])

    def test_frontend_preserves_batch_boundary_and_clips_tail_to_input_duration(self):
        # More than 128 observations crosses independent feature and DNN batches.
        rate = 8000
        pcm = np.zeros((rate*13 + 17, 2), dtype=np.float32)
        params = crf_parameters()
        params[2][24] = 2.
        with patch.object(mm, "_read_model", side_effect=(flat_network(), params)):
            self.assertEqual(mm.run_madmom(pcm, rate), [(0., len(pcm)/rate, "?")])

    def test_cancellation_and_invalid_pcm(self):
        with patch.object(mm, "_read_model", side_effect=AssertionError("unexpected model access")):
            with self.assertRaises(InterruptedError):
                mm.run_madmom(np.zeros((80, 1)), 8000, lambda: True)
            for invalid in (np.zeros((0, 2)), np.zeros(55), np.zeros((55, 3)), np.zeros((55, 2), dtype=object)):
                with self.assertRaises(ValueError):
                    mm.run_madmom(invalid, 22050)
        with patch.object(mm, "_read_model", side_effect=(flat_network(), crf_parameters())):
            with self.assertRaisesRegex(ValueError, "finite"):
                mm.run_madmom(np.array([[np.nan]]), 22050)
        with self.assertRaises(InterruptedError):
            mm._chroma(np.zeros((200, 1)), 22050, (), lambda: True)
