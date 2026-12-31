"""Apple Silicon input and chord routing without a window, model fetch or audio device."""

import importlib
import sys
from unittest import TestCase
from unittest.mock import Mock, patch

import stem_mixer
import youtube_input


class MacMethodTests(TestCase):
    def setUp(self):
        self.enterContext(patch.dict(sys.modules))
        self.enterContext(patch.object(sys, "platform", "darwin"))
        for name in ("chord_methods", "i18n", "help_ui", "stem_mixer"):
            sys.modules.pop(name, None)
        self.methods = importlib.import_module("chord_methods")
        self.tr = importlib.import_module("i18n").tr
        self.help = importlib.import_module("help_ui").HELP
        self.mixer = importlib.import_module("stem_mixer")

    def test_supported_selection_and_historical_labels(self):
        self.assertEqual(self.methods.ACTIVE_METHODS, ("chordformer", "madmom"))
        self.assertEqual(self.methods.DEFAULT_METHOD, "chordformer")
        self.assertEqual(self.methods.method_label("madmom_chordino"), "madmom + Chordino")
        for i, lang in enumerate(("ko", "en")):
            for topic in ("method", "guitar", "remove", "mixer", "ui.input_method"):
                body = self.help[topic][i][1]
                self.assertNotRegex(body, r"Chordino|YouTube|링크|permitted link")
            for key in ("input.local", "ui.stem_source", "ui.stem_copy_help", "status.analysis_copy_empty",
                        "status.analysis_copied", "ui.record_notice", "error.stem_choose_source"):
                self.assertNotRegex(self.tr(key, lang), r"loopback|YouTube|링크|permitted link")
            for key in ("analyze_guitar", "analyzing_guitar", "show_guitar", "guitar_chord"):
                self.assertIn("ChordFormer", self.tr("mixer." + key, lang))

    def test_guitar_stem_uses_default_and_preserves_position(self):
        bank = Mock(start_seconds=12.5)
        bank.guitar_pcm.return_value = (object(), 22050)
        with patch.object(self.mixer, "analyze_song_chords", return_value={"events": []}) as analyze:
            result = self.mixer.StemBank.analyze_guitar(bank)
        self.assertEqual(analyze.call_args.kwargs["method"], "chordformer")
        self.assertEqual(result["analysis_source"], "guitar_stem")
        self.assertEqual(result["source_start_seconds"], 12.5)

    def test_unsupported_link_rejected_before_any_download_or_new_worker(self):
        session = self.mixer.MixerSession()
        self.addCleanup(session.clear)
        link = "https://youtu.be/abcdefghi12"
        self.assertTrue(youtube_input.is_link(link))
        with patch.object(youtube_input, "urlopen") as network:
            for lang, hint in (("ko", "파일"), ("en", "file")):
                self.assertIn(hint, self.tr("link.bad", lang))
                with self.assertRaisesRegex(youtube_input.LinkError, hint):
                    youtube_input.fetch_audio(link, None, True, None, None, lang)
                with self.assertRaisesRegex(youtube_input.LinkError, hint):
                    youtube_input.prepare_tools(None, True, None, lang)
                with self.assertRaisesRegex(youtube_input.LinkError, hint):
                    session.prepare(link, language=lang, link_approved=True)
                self.assertFalse(session.busy)
            network.assert_not_called()
        self.assertFalse(youtube_input.is_link("/Users/example/Music/demo.wav"))
