"""Input routing is exercised without a live platform, screen or audio device."""
from pathlib import Path
import tempfile
from unittest import TestCase
from unittest.mock import Mock, patch

from app import ToneMatchApp
from stem_mixer import MixerSession
from stem_mixer_ui import MixerWindow
from test_stem_mixer import fake_decode, fake_separate
from youtube_input import LinkError

LINK = "https://youtu.be/abcdefghijk?t=9"
CANONICAL = "https://www.youtube.com/watch?v=abcdefghijk"


def var(value):
    return Mock(get=Mock(return_value=value))


class SourceRoutingTests(TestCase):
    def setUp(self):
        view = self.view = ToneMatchApp.__new__(ToneMatchApp)
        view.language = "ko"
        view.stem_start_var = var("0")
        view.stem_end_var = var("17")
        view.stem_source_var = var(LINK)
        view._stem_is_running = Mock(return_value=False)
        view._set_stem_status = Mock()
        view._set_stem_source = Mock()
        view._confirm_link_tools = Mock()
        view.file_var = var("")
        view.start_var, view.end_var = var("2"), var("8")

    def test_copy_empty_analysis_keeps_mr_and_does_not_show_file_error(self):
        with patch("app.messagebox.showwarning") as alert:
            self.view._use_analysis_source_for_stem()
            alert.assert_not_called()
        self.view._set_stem_source.assert_not_called()
        self.view._set_stem_status.assert_called_once_with("status.analysis_copy_empty")
        self.assertEqual(self.view._mixer_request(), (CANONICAL, 9, 17, 'auto'))

    def test_copy_file_includes_range_and_does_not_start_mixer(self):
        with tempfile.TemporaryDirectory() as d:
            file = Path(d) / "take.wav"
            file.touch()
            self.view.file_var = var(str(file))
            self.view._use_analysis_source_for_stem()
            self.view._set_stem_source.assert_called_once_with(str(file), start="2", end="8")
        self.view._confirm_link_tools.assert_not_called()

    def test_copy_normalizes_link_and_clicking_open_makes_no_network_request(self):
        v = self.view
        v.file_var, v.start_var, v.end_var = var(LINK), var("0"), var("17")
        v._use_analysis_source_for_stem()
        v._set_stem_source.assert_called_once_with(CANONICAL, start="9", end="17")
        v._can_play_audio, v.root, v.mixer = Mock(return_value=True), Mock(), Mock()
        with patch("app.MixerWindow") as window:
            v._open_mixer()
            self.assertEqual(window.call_args.args[2], (CANONICAL, 9, 17, 'auto'))
            v._confirm_link_tools.assert_not_called()
        v.stem_source_var = var("https://invalid.example/abcdefghijk")
        with self.assertRaises(LinkError):
            v._mixer_request()

    def test_denied_consent_prevents_mixer_work(self):
        v = Mock(request=(CANONICAL, 0, 0, 'auto'))
        v.link_options.return_value = None
        MixerWindow.prepare(v)
        v.session.prepare.assert_not_called()


class MixerLinkTests(TestCase):
    def prepare(self, root, media, *, cached=False, fail=False):
        session = MixerSession()
        self.addCleanup(session.clear)
        options = dict(cached_media=media) if cached else dict(link_tools=root, link_approved=True)
        with patch("stem_mixer.youtube_input.fetch_audio", return_value=media) as fetch, \
             patch("stem_mixer._decode_input", side_effect=ValueError("decoder") if fail else fake_decode), \
             patch("stem_mixer.separate_stem_chunks", side_effect=fake_separate):
            session.prepare(LINK, **options)
            session._workers[0].join(timeout=5)
            session.poll()
            self.assertEqual(fetch.call_count, 0 if cached else 1)
            if not cached:
                self.assertEqual(fetch.call_args.args[:3], (CANONICAL, root, True))
        return session

    def test_owned_link_retained_for_reuse_then_cleaned(self):
        with tempfile.TemporaryDirectory() as d:
            media = Path(d)/"fixture"
            media.touch()
            session = self.prepare(d, media)
            self.assertTrue(session.bank.matches(CANONICAL, 9, 0, "auto"))
            self.assertTrue(session.bank.matches(media, 9, 0, "auto"))
            self.assertFalse(session.bank.matches(CANONICAL, 0, 0, "auto"))
            session.clear()
            self.assertFalse(media.exists())

    def test_borrowed_clip_survives_and_failed_downloaded_clip_is_removed(self):
        with tempfile.TemporaryDirectory() as d:
            media = Path(d)/"fixture"
            media.touch()
            session = self.prepare(d, media, cached=True)
            self.assertIsNotNone(session.bank)
            session.clear()
            self.assertTrue(media.exists())
            session = self.prepare(d, media, fail=True)
            self.assertIsNone(session.bank)
            self.assertTrue(session.error)
            self.assertFalse(media.exists())
