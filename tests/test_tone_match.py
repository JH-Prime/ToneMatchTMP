"""Headless tests with short synthetic impulses and diagnostic noise only."""
import io
from pathlib import Path
import queue
import stat
import tempfile
import threading
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch
import zipfile

import numpy as np
import soundfile as sf

import tone_match as tone
import tone_match_ui as ui


def impulse(taps, rate=44100, *, container="WAV", subtype="PCM_24"):
    data = np.zeros(2048)
    data[:len(taps)] = taps
    output = io.BytesIO()
    sf.write(output, data, rate, format=container, subtype=subtype)
    return output.getvalue()


class CaptureTests(unittest.TestCase):
    def test_neutral_and_unavailable(self):
        neutral = tone.capture_adjustments(None)
        self.assertEqual(list(neutral), ["Gain", "Bass", "Mid", "Treble", "Volume"])
        self.assertEqual(set(neutral.values()), {0.0})
        self.assertEqual(tone.capture_adjustments(dict(saturation=np.nan, brightness="bad")), neutral)

    def test_direction_limits_and_unity_volume(self):
        features = dict(saturation=1, compression=1, body=0, brightness=1, peak_dbfs=-43)
        result = tone.capture_adjustments(features)
        self.assertEqual(result, dict(Gain=3, Bass=-2, Mid=0, Treble=2, Volume=0))
        self.assertEqual(tone.capture_adjustments(SimpleNamespace(**features)), result)
        tips = tone.capture_adjustments(dict(saturation=-9, compression=-6, body=1, brightness=1))
        self.assertEqual(tips["Gain"], -3)
        self.assertLess(tips["Mid"], 0)
        self.assertTrue(all(abs(value) <= tone.MAX_TRIM for value in tips.values()))

    def test_invalid_times(self):
        for start, end in ((-2, 0), (1, 1), (3, 2), (float('inf'), 0), (0, 'NaN')):
            with self.assertRaises(ValueError):
                ui._times(start, end)
        self.assertEqual(ui._times('2.25', '0'), (2.25, 0.0))

    def test_failed_job_releases_run_and_source_controls(self):
        dialog = ui._ToneDialog.__new__(ui._ToneDialog)
        dialog.language = "ko"
        dialog.run, dialog.status = Mock(), Mock()
        dialog.controls = [Mock(), Mock()]
        dialog.tree, dialog.export = Mock(), Mock()
        dialog.tree.selection.return_value = ()
        dialog.cancel = threading.Event()
        dialog.thread = Mock()
        dialog.thread.is_alive.return_value = False
        dialog.messages = queue.SimpleQueue()
        with patch.object(tone, "read_guitar", side_effect=Exception("private path")):
            ui._analyze("unused", 0, 0, None, "ko", dialog.cancel, dialog.messages)
        dialog._poll()
        self.assertIsNone(dialog.thread)
        self.assertEqual(dialog.run.configure.call_args.kwargs["state"], "normal")
        self.assertNotIn("private path", dialog.status.set.call_args.args[0])
        for control in dialog.controls:
            control.configure.assert_called_once_with(state="normal")


class LocalMatchTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        self.zip = self.folder / "responses.zip"
        self.audio = self.folder / "test.wav"
        self.target = self._noise()
        self.reference = impulse([.38, -.32])

    @staticmethod
    def _noise():
        noise = np.random.default_rng(17).normal(0, .02, 44100 * 3)
        mono = np.convolve(noise, [.38, -.32], mode='same')
        return np.column_stack((mono, -mono)).astype("float32")

    def test_rank_archive_and_folder_without_extraction(self):
        items = {
            "amps/flat.wav": impulse([.75], 48000),
            "amps/rolloff.wav": impulse([.38, 0., 0., 0., 0., .32], 96000),
            "amps/bright.wav": self.reference,
            "amps/bright-copy.WAV": impulse([.19, -.16]),
        }
        with zipfile.ZipFile(self.zip, "w", zipfile.ZIP_DEFLATED) as archive:
            for name, content in items.items():
                archive.writestr(name, content)
        profile = tone.guitar_profile(self.target, 44100)
        results = tone.compare_library(self.zip, profile)
        self.assertFalse((self.folder / "amps").exists())
        self.assertEqual((results.analyzed, results.skipped, len(results.matches)), (4, 0, 3))
        self.assertIn("bright", results.matches[0].name)
        self.assertLess(results.matches[0].distance_db, .5)
        self.assertGreater(results.matches[-1].distance_db, results.matches[0].distance_db)
        (self.folder / "amps").mkdir()
        for name, content in items.items():
            (self.folder / name).write_bytes(content)
        self.assertEqual(tone.compare_library(self.folder, profile), results)

    def test_polarity_gain_and_sample_rate(self):
        target = tone.guitar_profile(self.target, 44100)
        quieter = tone.guitar_profile(self.target * -.1, 44100)
        np.testing.assert_allclose(target, quieter, atol=1e-4)
        a, _ = tone._ir_profile(impulse([.3]))
        b, rate = tone._ir_profile(impulse([-.6], 96000, container="AIFF", subtype="PCM_16"))
        self.assertEqual(rate, 96000)
        np.testing.assert_allclose(a, b, atol=1e-4)

    def test_skip_bad_entries_and_unsafe_paths(self):
        with zipfile.ZipFile(self.zip, "w") as archive:
            archive.writestr("good.wav", impulse([.5], container="AIFF"))
            archive.writestr("../escape.wav", self.reference)
            archive.writestr("C:/absolute.wav", self.reference)
            archive.writestr("empty.wav", impulse([0.]))
            archive.writestr("wrong.wav", b"not a WAV")
            archive.writestr("bad.wav", impulse([np.nan], subtype="FLOAT"))
            archive.writestr("bad-rate.wav", impulse([.1], 8000))
            archive.writestr("unrelated.txt", b"ignore")
            link = zipfile.ZipInfo("link.wav")
            link.external_attr = stat.S_IFLNK << 16
            archive.writestr(link, self.reference)
        matches = tone.compare_library(self.zip, tone.guitar_profile(self.target, 44100))
        self.assertEqual((matches.analyzed, matches.skipped), (1, 7))
        self.assertEqual(matches.matches[0].name, "good.wav")

    def test_bounds_and_cancellation(self):
        self.audio.write_bytes(self.reference)
        profile = tone.guitar_profile(self.target, 44100)
        with self.assertRaises(tone.ScanCancelled):
            tone.compare_library(self.folder, profile, cancelled=lambda: True)
        with patch.object(tone, "MAX_ENTRIES", 0), self.assertRaises(ValueError):
            tone.compare_library(self.folder, profile)
        with patch.object(tone, "MAX_LIBRARY_BYTES", 1), self.assertRaises(ValueError):
            tone.compare_library(self.folder, profile)
        with patch.object(tone, "MAX_IR_BYTES", 1):
            self.assertEqual(tone.compare_library(self.folder, profile).skipped, 1)

    def test_read_clip_rejects_silence_truncation_and_bad_start(self):
        sf.write(self.audio, np.zeros(44100 * 3), 44100)
        with self.assertRaises(ValueError):
            tone.read_guitar(self.audio)
        sf.write(self.audio, self.target, 44100)
        for start, end in ((3, 0), (1.5, 9), (0, 1)):
            with self.assertRaises(ValueError):
                tone.read_guitar(self.audio, start, end)
        samples, rate = tone.read_guitar(self.audio, .5, 2.5)
        self.assertEqual(samples.shape, (rate * 2, 2))
        self.assertGreater(np.max(np.abs(samples)), 0)

    def test_worker_reports_local_results_and_handles_failures(self):
        def work(library):
            messages = queue.SimpleQueue()
            ui._analyze(self.audio, 0, 0, library, "en", threading.Event(), messages)
            return dict(messages.get_nowait() for _ in range(messages.qsize()))
        self.assertIn("audio_error", work(None))
        sf.write(self.audio, self.target[:, 0], 44100)
        self.assertIn("library_error", work(self.zip))
        with zipfile.ZipFile(self.zip, "w") as archive:
            archive.writestr("mic.wav", self.reference)
        with patch("socket.socket.connect", side_effect=AssertionError("No network allowed")):
            result = work(self.zip)
        self.assertEqual(len(result["knobs"]), 5)
        self.assertEqual(result["done"].analyzed, 1)

    def test_ir_save_keeps_stereo_rate_tail_and_refuses_collision(self):
        from stem_removal import StemRemovalError
        sf.write(self.audio, self.target, 44100, subtype="PCM_24")
        dest = self.folder / "result.wav"
        with zipfile.ZipFile(self.zip, "w", zipfile.ZIP_DEFLATED) as archive:
            archive.writestr("dir/ir.wav", impulse([.5]))
        match = tone.compare_library(self.zip, tone.guitar_profile(self.target, 44100)).matches[0]
        args = self.audio, .5, 2.5, tone.clip_identity(self.audio), self.zip, match, dest
        with self.assertRaises(tone.ScanCancelled):
            tone.apply_ir(*args, cancelled=lambda: True)
        self.assertFalse(dest.exists())
        tone.apply_ir(*args)
        result, rate = sf.read(dest, always_2d=True)
        self.assertEqual((rate, result.shape, sf.info(dest).subtype), (44100, (2 * 44100 + 2047, 2), "PCM_24"))
        np.testing.assert_allclose(result[:88200], self.target[22050:110250] * .5, atol=5e-7)
        previous = dest.read_bytes()
        with self.assertRaises(StemRemovalError):
            tone.apply_ir(*args)
        self.assertEqual(previous, dest.read_bytes())
        self.assertFalse((self.folder / "dir").exists())

    def test_stereo_ir_mono_clip_resampled_and_stale_entries_rejected(self):
        source = self.target[:, 0]
        sf.write(self.audio, source, 44100)
        ir = np.zeros((1024, 2))
        ir[17, 0], ir[17, 1] = 2, -1
        library = self.folder / "ir"
        library.mkdir()
        cabinet = library / "test.wav"
        sf.write(cabinet, ir, 48000, subtype="FLOAT")
        match = tone.compare_library(library, tone.guitar_profile(self.target, 44100)).matches[0]
        args = self.audio, 0, 0, tone.clip_identity(self.audio), library, match
        dest = self.folder / "result.wav"
        tone.apply_ir(*args, dest)
        result, rate = sf.read(dest, always_2d=True)
        self.assertEqual((rate, result.shape[1]), (44100, 2))
        self.assertGreater(float(np.max(np.abs(result))), .01)
        self.assertLessEqual(float(np.max(np.abs(result))), np.max(np.abs(source)) + 4e-5)
        np.testing.assert_allclose(result[:, 0], -2 * result[:, 1], atol=5e-7)
        cabinet.write_bytes(self.reference)
        with self.assertRaises(ValueError):
            tone.apply_ir(*args, self.folder / "changed.wav")
        sf.write(self.audio, source[:2*44100], 44100)
        with self.assertRaises(ValueError):
            tone.apply_ir(*args, self.folder / "stale.wav")

    def test_edited_range_invalidates_export(self):
        dialog = ui._ToneDialog.__new__(ui._ToneDialog)
        dialog.language = "ko"
        dialog.tree, dialog.export, dialog.status = Mock(), Mock(), Mock()
        dialog.matches, dialog.identity, dialog.dials = {"row": object()}, (1, 2), {}
        dialog.tree.get_children.return_value = ("row",)
        dialog._new_excerpt()
        dialog.export.configure.assert_called_once_with(state="disabled")
        self.assertFalse(dialog.matches)
        self.assertIsNone(dialog.identity)
