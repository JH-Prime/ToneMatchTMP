"""macOS app startup and input behavior without a real desktop or device."""

import os
from pathlib import Path
import sys
import tempfile
from unittest import TestCase
from unittest.mock import Mock, patch

import app
import chord_assets
import package_runtime
import update_startup


class MacAppTests(TestCase):
    def test_frozen_ca_fallback_preserves_configured_trust(self):
        with patch.object(sys, "platform", "darwin"), patch.object(sys, "frozen", True, create=True), \
                patch.dict(os.environ), patch("ssl.get_default_verify_paths", return_value=Mock(cafile=None)):
            os.environ.pop("SSL_CERT_DIR", None)
            os.environ.pop("SSL_CERT_FILE", None)
            package_runtime.configure_runtime_cache()
            self.assertTrue(Path(os.environ["SSL_CERT_FILE"]).is_file())
            os.environ["SSL_CERT_FILE"] = "explicit.pem"
            package_runtime.configure_runtime_cache()
            self.assertEqual(os.environ["SSL_CERT_FILE"], "explicit.pem")

    def test_state_and_model_cache_stay_outside_bundle(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(sys, "platform", "darwin"), \
                patch.object(sys, "frozen", True, create=True), patch.object(Path, "home", return_value=Path(tmp)), \
                patch.dict(os.environ, {"LOCALAPPDATA": str(Path(tmp) / "unused")}), \
                patch.object(app, "_portable_root", side_effect=AssertionError("Bundle is read-only")):
            expected = Path(tmp) / "Library" / "Application Support" / "ToneMatchTMP"
            package_runtime.configure_runtime_cache()
            self.assertEqual(app._runtime_data_root(), expected)
            self.assertTrue(expected.is_dir())
            self.assertEqual(chord_assets.cache_dir(), expected / "cache" / "chord-engines")
            self.assertEqual(Path(os.environ["NUMBA_CACHE_DIR"]), expected / "cache" / "numba")
            self.assertFalse(update_startup.should_show_startup([]))
            self.assertFalse(update_startup.should_check_for_updates([]))

    def test_mac_link_controls_and_consent_are_unavailable(self):
        view = app.ToneMatchApp.__new__(app.ToneMatchApp)
        view.language, view.root = "ko", Mock()
        with patch.object(sys, "platform", "darwin"), patch.object(app.ttk, "Frame") as frame, \
                patch.object(app.messagebox, "showwarning") as warning, \
                patch.object(app.youtube_input, "consent_recorded") as consent:
            for stem in (True, False):
                self.assertIsNone(view._link_controls(Mock(), stem=stem))
            frame.assert_not_called()
            self.assertIsNone(view._confirm_link_tools())
            warning.assert_called_once()
            consent.assert_not_called()

    def test_mac_document_viewer_gets_one_absolute_path(self):
        with patch.object(sys, "platform", "darwin"), patch.object(app.subprocess, "run") as launch:
            target = Path("한글 & chords 1.pdf")
            app._open_saved_pdf(str(target))
            launch.assert_called_once_with(["/usr/bin/open", str(target.resolve())], check=True, timeout=5)

    def test_mac_local_files_fonts_and_trackpad(self):
        view = app.ToneMatchApp.__new__(app.ToneMatchApp)
        view.left_canvas = Mock()
        with patch.object(sys, "platform", "darwin"):
            for language, font in (("ko", "Apple SD Gothic Neo"), ("en", "Helvetica Neue")):
                view.language = language
                self.assertEqual(view.ui_font, font)
                audio, everything = app._audio_filetypes(language)
                self.assertIn("*.flac", audio[1])
                self.assertEqual(everything[1], "*")
            view._scroll_left_panel(Mock(delta=1))
            view.left_canvas.yview_scroll.assert_called_once_with(-1, "units")
            self.assertEqual(app._wheel_steps(-1), 1)
            self.assertEqual(app._wheel_steps(0), 0)

    def test_windows_shell_and_wheel_are_preserved(self):
        with patch.object(sys, "platform", "win32"), patch.object(os, "startfile", create=True) as launch:
            app._open_saved_pdf("test.pdf")
            launch.assert_called_once_with("test.pdf")
            self.assertEqual(app._wheel_steps(-240), 2)
            self.assertEqual(app._audio_filetypes("ko")[1][1], "*.*")
