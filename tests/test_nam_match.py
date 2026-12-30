"""Offline-only tests for the optional authenticated guitar search."""
import io
import json
import os
from pathlib import Path
import tempfile
import threading
import time
import unittest
from unittest.mock import Mock, call, patch
import wave

import numpy as np
import soundfile as sf

import nam_match as nam
import nam_ui as ui


def sample():
    stream = io.BytesIO()
    with wave.open(stream, "wb") as audio:
        audio.setparams((1, 3, 48000, 0, "NONE", "not compressed"))
        audio.writeframes(b"\x00\x05\x01" * 96000)
    return stream.getvalue()


def response(value, status=200):
    return status, json.dumps(value).encode()


class ExcerptTests(unittest.TestCase):
    def test_manual_web_export_never_overwrites_recording(self):
        dialog = Mock(t=lambda ko, en: en)
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "original.wav"
            path.write_bytes(b"keep")
            target = path.with_name("new.wav")
            with patch.object(ui.filedialog, "asksaveasfilename", side_effect=[str(path), str(target)]):
                ui._Dialog._save(dialog, sample())
                self.assertEqual(path.read_bytes(), b"keep")
                ui._Dialog._save(dialog, sample())
                self.assertEqual(target.read_bytes(), sample())

    def test_region_downmix_resample_and_strip_tags(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "private.wav"
            data = np.full((4 * 44100, 2), .5, dtype="float32")
            data[44100:-44100, 0] = 0
            with sf.SoundFile(path, "w", 44100, 2) as source:
                source.title = "personal recording"
                source.write(data)
            raw = nam.excerpt(path, 1, 3)
        self.assertNotIn(b"personal", raw)
        self.assertNotIn(b"private", raw)
        self.assertEqual(len(raw), 44 + 3 * 96000)
        with sf.SoundFile(io.BytesIO(raw)) as file:
            self.assertEqual((file.subtype, file.channels, file.samplerate), ("PCM_24", 1, 48000))
            self.assertAlmostEqual(file.read().mean(), .25, places=4)

    def test_silence_unsupported_time_and_invalid_source(self):
        for start, end in [(1, 0), (-2, 4), (0, 1.99), (1, 31.1), ("nan", "4"), (1, "inf")]:
            with self.subTest(start=start, end=end), self.assertRaisesRegex(nam.MatchError, "range"):
                nam.bounds(start, end)
        with self.assertRaisesRegex(nam.MatchError, "audio"):
            nam.excerpt("private.zip", 0, 4)
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "test.wav"
            sf.write(path, np.zeros(3 * 48000), 48000)
            with self.assertRaisesRegex(nam.MatchError, "audio"):
                nam.excerpt(path, 0, 3)
            with self.assertRaisesRegex(nam.MatchError, "range"):
                nam.excerpt(path, 2, 5)


class ClientTests(unittest.TestCase):
    def setUp(self):
        self.cancel = threading.Event()
        self.account = nam.Account("player", "transient-token", time.monotonic() + 40)
        self.clip = sample()
        self.device = {"verification_uri": nam.ACTIVATE, "expires_in": 600, "interval": 5,
                       "user_code": "ABCD-1234", "device_code": "private-device-code"}
        self.upload = {"upload_id": "temporary-id", "url": "https://example.r2.cloudflarestorage.com/a.wav?test=1",
                       "headers": {"content-type": "audio/wav"}, "method": "PUT"}
        self.vector = {"embedding": [1.0] + [0.0] * 127}
        self.item = {"tone": {"title": "Example rig", "user": {"username": "creator"}, "license": "cc-by",
                              "gear": "amp", "url": nam.SITE + "/tones/example-123?token=private"},
                     "model": {"name": "Clean"}}

    def find(self):
        return nam.search(self.account, self.clip, consent=True, cancel=self.cancel)

    @patch.object(nam, "_request")
    def test_no_implicit_auth_or_connection(self, transport):
        for key in ("", "t3k_cs_private", "sk_private"):
            with patch.dict(os.environ, {"TONEMATCH_TONE3000_CLIENT_ID": key}):
                with self.assertRaisesRegex(nam.MatchError, "configuration"):
                    nam.login(Mock(), self.cancel)
        for permission in (False, "yes", 1):
            with self.assertRaisesRegex(nam.MatchError, "permission"):
                nam.search(self.account, self.clip, consent=permission, cancel=self.cancel)
        with self.assertRaisesRegex(nam.MatchError, "expired"):
            nam.search(nam.Account("player", "fake", 0), self.clip, consent=True, cancel=self.cancel)
        with self.assertRaisesRegex(nam.MatchError, "audio"):
            nam.search(self.account, self.clip + b"tag", consent=True, cancel=self.cancel)
        self.cancel.set()
        with self.assertRaisesRegex(nam.MatchError, "cancelled"):
            self.find()
        transport.assert_not_called()

    @patch.object(nam, "_request")
    @patch.dict(os.environ, {"TONEMATCH_TONE3000_CLIENT_ID": "public-key"})
    def test_device_auth_slowdown_and_access_token_only(self, transport):
        transport.side_effect = [
            response(self.device), response({"error": "authorization_pending"}, 400),
            response({"error": "slow_down"}, 400),
            response({"access_token": "transient-token", "refresh_token": "discard", "expires_in": 3600}),
            response({"username": "player"})]
        show = Mock()
        with patch.object(self.cancel, "wait", return_value=False) as wait:
            account = nam.login(show, self.cancel)
        show.assert_called_once_with("ABCD-1234")
        self.assertEqual(wait.call_args_list, [call(5), call(5), call(10)])
        self.assertEqual(account.name, "player")
        self.assertNotIn("transient-token", repr(account))
        self.assertNotIn("discard", repr(vars(account)))
        self.assertEqual(transport.call_args.args[2], "/api/v1/user")
        self.assertEqual(transport.call_args.args[3]["Authorization"], "Bearer transient-token")

    @patch.object(nam, "_request")
    @patch.dict(os.environ, {"TONEMATCH_TONE3000_CLIENT_ID": "public-key"})
    def test_login_cancel_during_wait(self, transport):
        transport.return_value = response(self.device)
        with self.assertRaisesRegex(nam.MatchError, "cancelled"):
            nam.login(lambda _: self.cancel.set(), self.cancel)
        self.assertEqual(transport.call_count, 1)

    @patch.object(nam, "_request")
    def test_authorized_upload_and_attributed_matches(self, transport):
        transport.side_effect = [response(self.upload), (200, b""), response(self.vector),
                                 response({"data": [self.item]})]
        found, = self.find()
        self.assertEqual((found.creator, found.model, found.license), ("creator", "Clean", "cc-by"))
        self.assertEqual(found.url, nam.SITE + "/tones/example-123")
        create, put, embed, similar = [c.args for c in transport.call_args_list]
        self.assertEqual([c[2] for c in (create, embed, similar)],
                         ["/api/v1/uploads", "/api/v1/embeddings", "/api/v1/models/similar"])
        self.assertEqual(json.loads(create[4]),
                         {"kind": "audio", "filename": "guitar.wav", "size_bytes": len(self.clip)})
        self.assertEqual(put, ("PUT", "example.r2.cloudflarestorage.com", "/a.wav?test=1",
                               {"content-type": "audio/wav"}, self.clip))
        self.assertEqual(json.loads(embed[4]), {"audio": {"upload_id": "temporary-id"}})
        self.assertEqual(json.loads(similar[4])["embedding"], self.vector["embedding"])

    @patch.object(nam, "_request")
    def test_never_send_to_untrusted_location(self, transport):
        for changes in ({"url": "http://a.tone3000.com/storage"}, {"url": "https://localhost/storage"},
                        {"url": "https://example.com@a.tone3000.com/upload"}, {"method": "POST"},
                        {"headers": {"Authorization": "should-not-use"}}, {"headers": {"Host": "evil"}},
                        {"headers": {"content-type": "audio/wav\r\nBad: value"}}):
            transport.reset_mock()
            transport.return_value = response({**self.upload, **changes})
            with self.subTest(changes=changes), self.assertRaises(nam.MatchError):
                self.find()
            self.assertEqual(transport.call_count, 1)

    @patch.object(nam, "_request")
    def test_no_automatic_retry_or_redirect(self, transport):
        transport.side_effect = [response(self.upload), (307, b"private remote details")]
        with self.assertRaisesRegex(nam.MatchError, "^network$"):
            self.find()
        self.assertEqual(transport.call_count, 2)

    @patch.object(nam, "_request")
    def test_refuse_non_provider_result_links(self, transport):
        for dest in ["https://malformed.test/tones/example", "https://www.tone3000.com/redirect?u=example"]:
            item = {**self.item, "tone": {**self.item["tone"], "url": dest}}
            transport.side_effect = [response(self.upload), (201, b""), response(self.vector),
                                     response({"data": [item]})]
            with self.assertRaisesRegex(nam.MatchError, "response"):
                self.find()

    @patch.object(nam.http.client, "HTTPSConnection")
    def test_http_problems_hide_provider_details_and_close_transport(self, connection):
        handle = connection.return_value
        handle.request.side_effect = TimeoutError("secret-bearing request")
        with self.assertRaisesRegex(nam.MatchError, "^network$"):
            self.find()
        handle.close.assert_called_once_with()
        connection.assert_called_once_with("www.tone3000.com", timeout=25)

    @patch.object(nam, "_request")
    def test_no_queries_with_invalid_vectors(self, transport):
        for vector in ([0.0] * 127, [float("nan")] * 128, [True] * 128):
            transport.reset_mock()
            transport.side_effect = [response(self.upload), (201, b""), response({"embedding": vector})]
            with self.assertRaisesRegex(nam.MatchError, "response"):
                self.find()
            self.assertEqual(transport.call_count, 3)

    @patch.object(nam, "_request")
    def test_close_before_upload_aborts(self, transport):
        def close(*_):
            self.cancel.set()
            return response(self.upload)
        transport.side_effect = close
        with self.assertRaisesRegex(nam.MatchError, "cancelled"):
            self.find()
        self.assertEqual(transport.call_count, 1)

    @patch.object(ui.messagebox, "askyesno", side_effect=[False, True, False])
    def test_each_search_requires_a_new_confirmation(self, prompt):
        dialog = Mock(account=self.account, cancel=self.cancel, t=lambda ko, en: en)
        dialog.path.get.return_value = "solo.wav"
        dialog.start.get.return_value = "3"
        self.assertFalse(ui._Dialog._confirm(dialog, self.clip))
        dialog._run.assert_not_called()
        self.assertTrue(ui._Dialog._confirm(dialog, self.clip))
        self.assertFalse(ui._Dialog._confirm(dialog, self.clip))
        self.assertEqual(dialog._run.call_count, 1)
        self.assertEqual(prompt.call_count, 3)
        self.assertIn("3.000 – 5.000", prompt.call_args.args[1])
        self.assertIn("stores", prompt.call_args.args[1])
        self.assertEqual(prompt.call_args.kwargs["default"], "no")
