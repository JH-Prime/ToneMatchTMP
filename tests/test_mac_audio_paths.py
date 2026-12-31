"""Bundle resource and CoreAudio checks using fake files and input devices."""

import importlib
import sys
import tempfile
import threading
import unittest
import wave
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock, Mock, patch

import numpy as np

import engine
import practice_audio
import recorder
import stem_removal


class MacBundleTests(unittest.TestCase):
    def test_frozen_audio_resources_follow_target_platform(self):
        for platform, decoder, dsp in (
            ("darwin", "ffmpeg", "tonematch_dsp.dylib"),
            ("win32", "ffmpeg.exe", "tonematch_dsp.dll"),
        ):
            with self.subTest(platform=platform), tempfile.TemporaryDirectory() as folder:
                resources = Path(folder).resolve() / "resources"
                resources.mkdir()
                (resources / decoder).touch()
                with patch.object(sys, "_MEIPASS", str(resources.parent), create=True), \
                        patch.object(sys, "platform", platform), patch.dict(sys.modules):
                    sys.modules.pop("native_dsp", None)
                    native = importlib.import_module("native_dsp")
                    self.assertIn(resources / dsp, native._library_candidates())
                    self.assertEqual(engine.ffmpeg_path(), resources / decoder)
                    self.assertEqual(stem_removal._ffmpeg_path(), resources / decoder)
                    self.assertEqual(practice_audio._ffmpeg_path(), resources / decoder)


class CoreAudioTests(unittest.TestCase):
    def setUp(self):
        self.mic = SimpleNamespace(id=12, name="Input", channels=1, recorder=MagicMock())
        self.stream = self.mic.recorder.return_value.__enter__.return_value
        self.stream.record.side_effect = lambda numframes: np.full((numframes, 1), 0.25, dtype=np.float32)
        self.enumerate = Mock(return_value=[self.mic])
        soundcard = SimpleNamespace(all_microphones=self.enumerate)
        self.enterContext(patch.dict(sys.modules, soundcard=soundcard))
        self.enterContext(patch.object(sys, "platform", "darwin"))

    def test_numeric_device_exact_match_and_mono_monitor(self):
        self.assertEqual(recorder.list_capture_devices(), [recorder.CaptureDevice("12", "Input", False)])
        self.enumerate.assert_called_once_with(include_loopback=False)
        self.mic.recorder.assert_not_called()
        self.mic.name = "Input 123"
        with self.assertRaisesRegex(recorder.RecordingError, "no longer available"):
            recorder.monitor_capture_device("123", threading.Event(), Mock(), "en")
        self.mic.recorder.assert_not_called()

        stop = threading.Event()
        blocks = []

        def receive(block, rate):
            blocks.append(block)
            stop.set()

        recorder.monitor_capture_device("12", stop, receive, sample_rate=48000, block_frames=8)
        self.enumerate.assert_called_with(include_loopback=False)
        self.mic.recorder.assert_called_once_with(samplerate=48000, channels=1)
        np.testing.assert_array_equal(blocks[0], np.full((8, 2), 0.25))

    def test_mono_wav_is_stereo_with_identical_channels(self):
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / "capture.wav"
            self.assertEqual(recorder.record_device_to_wav("12", target, 3, threading.Event()), 3)
            self.mic.recorder.assert_called_once_with(samplerate=recorder.RECORD_SAMPLE_RATE, channels=1)
            with wave.open(str(target), "rb") as stream:
                self.assertEqual(stream.getnchannels(), 2)
                self.assertEqual(stream.getnframes(), recorder.RECORD_SAMPLE_RATE * 3)
                np.testing.assert_array_equal(np.frombuffer(stream.readframes(1), "<i2"), [8192, 8192])

    def test_multichannel_input_opens_two_channels(self):
        self.mic.channels = 6
        stop = threading.Event()
        recorder.monitor_capture_device("12", stop, lambda *_: stop.set(), block_frames=8)
        self.mic.recorder.assert_called_once_with(samplerate=recorder.RECORD_SAMPLE_RATE, channels=2)
