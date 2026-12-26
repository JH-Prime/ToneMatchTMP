"""Guarded feature contracts for the simplified chart and link input."""
import json
from pathlib import Path
from queue import Queue
import tempfile
import threading
from unittest import TestCase
from unittest.mock import Mock, patch

import app
from app import ToneMatchApp
from chart_notes import draw_example, example
from chord_edits import load_result, parse_symbol, validated_lyrics
from chord_methods import ACTIVE_METHODS, DEFAULT_METHOD, _COMPONENTS
from guitar_shapes import STANDARD_TUNING_MIDI
from engine import ANALYSIS_SCHEMA, analyze_file, save_json


class ExampleTests(TestCase):
    def test_concert_notes_and_tab_match(self):
        for tuning, capo in ((0, 0), (-1, 3), (-2, 2)):
            for name in ("C/E", "Em", "F#m7", "Dmaj7", "Gmaj9", "A7"):
                with self.subTest(name=name, tuning=tuning, capo=capo):
                    data = example(name, tuning, capo)
                    chord = parse_symbol(name)
                    self.assertIsNotNone(data)
                    notes = sorted(m+f+tuning+capo for m, f in zip(STANDARD_TUNING_MIDI, data["frets"]) if f >= 0)
                    self.assertEqual(notes, list(data["midi"]))
                    self.assertEqual({m % 12 for m in notes}, set(chord["pitch_classes"]))
                    if chord["bass_pc"] is not None:
                        self.assertEqual(notes[0] % 12, chord["bass_pc"])

    def test_tab_heading_is_aligned_with_frets_and_shows_concert_pitch(self):
        canvas = Mock()
        draw_example(canvas, example("D/F#", 0, 2), "Arial Narrow", True)
        heading, sound = canvas.create_text.call_args_list[:2]
        self.assertEqual(heading.kwargs["text"], "C/E")
        self.assertEqual(sound.kwargs["text"], "실음 D/F#")
        self.assertEqual(heading.args[0], canvas.create_text.call_args_list[-1].args[0])
        self.assertLess(heading.args[1], sound.args[1])

    def test_notation_reserves_separate_header_staff_and_tab(self):
        canvas = Mock()
        for symbol, tuning, capo in (("Db", -3, 0), ("E", -12, 0), ("Amaj7", 12, 12),
                                     ("C/E", 0, 2), ("?", 0, 0)):
            with self.subTest(symbol=symbol, tuning=tuning, capo=capo):
                canvas.reset_mock()
                data = example(symbol, tuning, capo)
                draw_example(canvas, data, "Malgun Gothic", True)
                if not data:
                    self.assertEqual(canvas.configure.call_args.kwargs["height"], 293)
                    self.assertFalse(canvas.create_oval.called)
                    continue
                tabs = [c.args[1] for c in canvas.create_rectangle.call_args_list]
                self.assertEqual(len(tabs), 6)
                edges = [c.args[3] + c.kwargs["width"]/2 for c in canvas.create_oval.call_args_list]
                self.assertLessEqual(max(edges) + 8, min(tabs))
                self.assertGreaterEqual(min(c.args[1] for c in canvas.create_oval.call_args_list), 56)
                self.assertGreaterEqual(canvas.configure.call_args.kwargs["height"], max(tabs)+24)
                for call in canvas.create_text.call_args_list:
                    if call.kwargs["text"] == "♯":
                        self.assertLessEqual(call.args[1]+14, min(tabs))

    def test_unknown_has_no_invented_fingering(self):
        self.assertIsNone(example("?"))
        self.assertIsNone(example("bad"))

    def test_single_shape_draws_matching_noteheads(self):
        canvas = Mock()
        data = example("Em")
        draw_example(canvas, data, "Arial Narrow", True)
        self.assertEqual(canvas.create_oval.call_count, len(set(data["midi"])))
        self.assertGreaterEqual(canvas.create_line.call_count, 11)

    def test_clear_lyrics_and_reject_malformed_input(self):
        self.assertEqual(validated_lyrics({"-1":"", "0": "  a ", "1":"한글"}), {"0":"a", "1":"한글"})
        for value in ([], {"1":4}, {"0":"x"*301}, {"01":"a"}, {"2":"a\nb"}):
            with self.assertRaises(ValueError):
                validated_lyrics(value)

    def test_chart_edit_save_reload_and_undo_preserve_original_and_lyrics(self):
        from test_uncertainty_display import uncertain_result
        from chord_edits import effective_voicing
        view = ToneMatchApp.__new__(ToneMatchApp)
        view.result = dict(uncertain_result(), schema=ANALYSIS_SCHEMA, bar_lyrics={"1":"memo"})
        view.chord_undo = []
        view.selected_chart_bar = {"segments": [{"event_index": 0}]}
        view._render_voicing = Mock()
        view._mark_export = Mock()
        view.language = "ko"
        view._apply_chord_edit(0, "Dm7/F")
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)/"edited.json"
            with patch("app.filedialog.asksaveasfilename", return_value=str(path)):
                view._export_json()
            saved = load_result(path, "ko")
        self.assertEqual(saved["bar_lyrics"], {"1":"memo"})
        self.assertEqual(saved["chord_voicing"]["events"][0]["symbol"], "?")
        self.assertEqual(effective_voicing(saved)["events"][0]["symbol"], "Dm7/F")
        self.assertEqual(view.selected_segment, 0)
        self.assertFalse(view._undo_chord_edit()["chord_corrections"])

    def test_lyrics_roundtrip_is_separate_from_feedback(self):
        from test_uncertainty_display import uncertain_result
        from feedback import chord_details
        data = dict(uncertain_result(), schema=ANALYSIS_SCHEMA, bar_lyrics={"1":"비공개 메모"})
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)/"test.json"
            save_json(data, path)
            saved = load_result(path, "en")
            self.assertEqual(saved["bar_lyrics"], data["bar_lyrics"])
            self.assertNotIn("비공개", str(chord_details(saved, 0, "recording", "Dm")))
            data["bar_lyrics"]["1"] = ["bad"]
            save_json(data, path)
            with self.assertRaises(ValueError):
                load_result(path, "ko")


class AnalysisChoices(TestCase):
    def test_only_external_methods_are_selectable(self):
        self.assertEqual(DEFAULT_METHOD, "chordino")
        self.assertEqual(set(ACTIVE_METHODS), {"chordino","madmom","chordformer","madmom_chordino"})
        for method in ACTIVE_METHODS:
            self.assertFalse({"fft","cqt"}.intersection(_COMPONENTS[method]))

    def test_retired_methods_cannot_start(self):
        for method in set(_COMPONENTS) - set(ACTIVE_METHODS):
            with self.assertRaises(ValueError):
                analyze_file("unused.wav",0,3,"unknown","isolated","frfr",chord_method=method)

    def test_legacy_preference_migrates(self):
        view = ToneMatchApp.__new__(ToneMatchApp)
        view.device_id, view.compute_backend_code = "tone_master_pro", "auto"
        view.chord_method_code = DEFAULT_METHOD
        view.language = "ko"
        with tempfile.TemporaryDirectory() as folder:
            view.data_root = Path(folder)
            for method in ("fft", "cqt", "all_three", "chordformer_combo"):
                (view.data_root/"settings.json").write_text(json.dumps(dict(chord_method=method,tone_method="tmp")))
                view._load_settings()
                self.assertEqual(view.chord_method_code, DEFAULT_METHOD)
                self.assertFalse(hasattr(view, "tone_method_code"))

    def test_user_report_is_available_before_analysis(self):
        view = ToneMatchApp.__new__(ToneMatchApp)
        view.root, view.language, view.result, view.selected_chart_bar = Mock(), "ko", None, None
        with patch("feedback_ui.FeedbackDialog") as dialog:
            view._open_feedback()
            dialog.assert_called_once_with(view.root, "ko", None, selected_bar=None)
        self.assertFalse(hasattr(view, "_toggle_developer_mode"))
        self.assertFalse(hasattr(view, "_export_debug_bundle"))


class StemLinkTests(TestCase):
    def setUp(self):
        self.view = view = ToneMatchApp.__new__(ToneMatchApp)
        view.events = Queue()
        view.stem_cancel_event = threading.Event()
        view.language = "ko"
        view.temporary_recordings = set()
        self.folder = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.request = dict(source="https://youtu.be/12345678901", link_tools=self.folder,
                            link_approved=True, language="ko", destination=str(self.folder/"out.wav"),
                            start_seconds=5, end_seconds=20, removed_stems=["guitar"])

    def test_link_success_and_failure_clean_up_private_media(self):
        for error in (None, app.StemRemovalError("bad input")):
            media = self.folder/"test.m4a"
            media.write_bytes(b"fixture")
            with patch("app.youtube_input.fetch_audio", return_value=media), patch(
                    "app.remove_stems_from_file", return_value={}, side_effect=error) as remove:
                self.view._stem_removal_worker(self.request)
            self.assertFalse(media.exists())
            self.assertEqual(remove.call_args.kwargs["source"], str(media))
            self.assertEqual(remove.call_args.kwargs["start_seconds"], 5)
            self.assertNotIn("link_tools", remove.call_args.kwargs)
            self.assertEqual(self.view.events.get_nowait()[0], "stem_error" if error else "stem_done")

    def test_link_cancel_releases_worker(self):
        self.view.stem_cancel_event.set()
        with patch("app.youtube_input.fetch_audio", side_effect=app.youtube_input.LinkError("cancel")), patch(
                "app.remove_stems_from_file") as remove:
            self.view._stem_removal_worker(self.request)
            remove.assert_not_called()
        self.assertIsInstance(self.view.events.get_nowait()[1], app.StemRemovalCancelled)

    def test_declining_link_approval_never_starts_worker(self):
        view = self.view
        view.root = Mock()
        with patch("app.youtube_input.consent_recorded", return_value=False), patch(
                "app.messagebox.askokcancel", return_value=False), patch.object(
                view, "_link_tools_root", return_value=self.folder):
            self.assertIsNone(view._confirm_link_tools())

    def test_invalid_source_never_becomes_a_file_or_download(self):
        self.view.stem_source_var = Mock()
        self.view.stem_source_var.get.return_value = "https://invalid.example/12345678901"
        with self.assertRaises(app.StemRemovalError):
            self.view._parse_stem_removal_inputs()
