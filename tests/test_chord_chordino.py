"""Headless contract checks for on-demand Chordino staging and execution."""
import hashlib
import io
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import Mock, patch
import zipfile

import numpy as np
import soundfile as sf

import chord_assets
import chord_chordino as chordino


class ChordinoTests(unittest.TestCase):
    def test_precise_intervals_with_initial_gap_terminal_n_and_duplicate_timestamp(self):
        csv = io.StringIO('"input.wav",0.100000123,C/E\n,0.75,G\n,0.75,C/E\n,1.5,N\n,2.1,D\n')
        self.assertEqual(chordino._read_events(csv, 2), [
            (0., .100000123, "?"), (.100000123, 1.5, "C/E"), (1.5, 2, "?"),
        ])

    def test_malformed_stream_is_not_reported_as_a_successful_empty_chart(self):
        for csv in ("", "bad\n", "0,C\n-1,G", "0,C\nnan,G", "0,"):
            with self.subTest(csv=csv), self.assertRaises(RuntimeError):
                chordino._read_events(io.StringIO(csv), 1.)

    def _seed(self, root, extra_member=None):
        host = root / chordino._HOST[0]
        with zipfile.ZipFile(host, "w") as archive:
            for name in chordino._HOST_FILES:
                archive.writestr("sonic-annotator-win64/" + name, name.encode("utf-8"))
            if extra_member:
                archive.writestr(extra_member, "unexpected")
        plugin = root / chordino._PLUGIN[0]
        plugin.write_bytes(b"fake plugin for subprocess-isolation test")
        for name, path in (("_HOST", host), ("_PLUGIN", plugin)):
            original = getattr(chordino, name)
            asset = (*original[:2], hashlib.sha256(path.read_bytes()).hexdigest(), path.stat().st_size)
            self.enterContext(patch.object(chordino, name, asset))
        self.enterContext(patch.object(chord_assets, "cache_dir", return_value=root))
        self.enterContext(patch("urllib.request.urlopen", side_effect=AssertionError("offline fixture")))

    @unittest.skipUnless(os.name == "nt", "The portable host is Windows-only")
    def test_cached_offline_components_feed_exact_stereo_samples_to_hidden_host(self):
        samples = np.array([[.1, -.1], [.25, .3], [-.75, .6], [.4, -.2]], dtype=np.float32)
        jobs = []
        def launch(command, **options):
            directory = options["cwd"]
            jobs.append(directory)
            runtime = directory / "runtime"
            self.assertEqual(Path(command[0]), runtime / "sonic-annotator.exe")
            self.assertEqual(Path(options["env"]["VAMP_PATH"]), runtime / "plugins")
            self.assertEqual(set(chordino._HOST_FILES), {p.name for p in runtime.iterdir() if p.is_file()})
            self.assertEqual(options["creationflags"], subprocess.CREATE_NO_WINDOW)
            self.assertNotIn("QT_PLUGIN_PATH", options["env"])
            self.assertTrue((runtime / "plugins/nnls-chroma.dll").is_file())
            pcm, rate = sf.read(directory / "input.wav", dtype="float32")
            self.assertTrue(np.array_equal(pcm, samples))
            self.assertEqual(rate, 8000)
            options["stdout"].write(b'0,C\n0.00025,N\n')
            return Mock(returncode=0, **{"poll.return_value": 0})
        with tempfile.TemporaryDirectory() as tmp:
            self._seed(Path(tmp))
            with patch.dict(os.environ, {"QT_PLUGIN_PATH":"unused", "VAMP_PATH":"unused"}), patch(
                    "subprocess.Popen", side_effect=launch):
                result = chordino.run_chordino(samples, 8000)
        self.assertEqual(result, [(0., .00025, "C"), (.00025, .0005, "?")])
        self.assertFalse(jobs[0].exists())

    def test_staged_host_refuses_unlisted_members_even_in_a_pinned_archive(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            job = base / "job"
            job.mkdir()
            self._seed(base, extra_member="../intrusion.dll")
            with self.assertRaisesRegex(RuntimeError, "Unexpected contents"):
                chordino._stage_runtime(job, None)
            self.assertFalse((job / "runtime").exists())
            self.assertFalse((base / "intrusion.dll").exists())

    def test_substitution_after_cache_verification_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._seed(root)
            job = root / "job"
            job.mkdir()
            with patch.object(chord_assets, "cached_download", side_effect=lambda filename,*a,**kw:root/filename):
                (root/chordino._PLUGIN[0]).write_bytes(b"x"*chordino._PLUGIN[3])
                with self.assertRaisesRegex(RuntimeError, "failed verification"):
                    chordino._stage_runtime(job, None)
                self.assertFalse((job/"runtime").exists())

    def test_cancel_and_timeout_reap_worker(self):
        for cancel in (False, True):
            with self.subTest(cancel=cancel), tempfile.TemporaryDirectory() as tmp:
                base = Path(tmp)
                child = Mock(returncode=None, **{"poll.return_value": None})
                callback = Mock(side_effect=[False,True]) if cancel else None
                with patch.dict(os.environ, {"SystemRoot":tmp}), patch("subprocess.Popen", return_value=child), patch(
                        "chord_chordino.time.monotonic", side_effect=[1., 125.]):
                    with self.assertRaises(InterruptedError if cancel else TimeoutError):
                        chordino._run_host(base, base, 1., callback)
                child.kill.assert_called_once_with()
                child.wait.assert_called_once_with()

    @unittest.skipUnless(os.name == "nt", "The portable host is Windows-only")
    def test_bad_pcm_and_early_cancel_skip_assets(self):
        with patch("chord_assets.cached_download", side_effect=AssertionError("no download")):
            with self.assertRaises(ValueError):
                chordino.run_chordino(np.zeros((2,3)), 22050)
            with self.assertRaises(ValueError):
                chordino.run_chordino(np.array([float("inf")]), 22050)
            with self.assertRaises(InterruptedError):
                chordino.run_chordino(np.zeros(3), 22050, lambda:True)
