"""Headless feedback payload, explicit consent and private transport contracts."""

import copy
import http.client
import json
from pathlib import Path
from types import SimpleNamespace
import tempfile
import unittest
from unittest.mock import Mock, patch

import feedback as f
import feedback_ui as ui
from voicing import CHORD_INTERVALS, CHORD_SUFFIX


def general():
    return f.make_report("general", {"operation": "분석 완료 후 믹서 열기", "symptom": "응답이 멈췄습니다."}, "0.1.17")


def chord_result():
    return {"app_version": "0.1.16", "source": {"file_name": "PRIVATE.wav", "path": r"C:\PRIVATE"},
            "chord_corrections": {"0": "Cmaj7/E"},
            "chord_voicing": {"analysis_source": "original_mix", "method_id": "all_three", "priority": "root",
                              "events": [{"symbol": "C", "start_seconds": 144.5, "end_seconds": 146.,
                                          "evidence": {"engine_labels": {"fft": "C", "chordino": "Cmaj7/E",
                                                                         "madmom": "C", "private": "PRIVATE"},
                                                       "observed_pitch_classes": [0, 4, 7, 11],
                                                       "debug_audio": "PRIVATE"}}]}}


class FeedbackContractTests(unittest.TestCase):
    def test_chordformer_provenance_without_private_fields(self):
        result = chord_result()
        analysis = result['chord_voicing']
        analysis['method_id'] = 'chordformer_combo'
        analysis['events'][0]['evidence']['engine_labels']['chordformer'] = 'C7'
        details = f.chord_details(result, 0, 'recording', 'Cmaj7/E')
        data = f.serialize_payload(f.make_report('chord', details, '0.1.18'))
        self.assertIn(b'chordformer_combo', data)
        self.assertEqual(details['engine_labels']['chordformer'], 'C7')
        self.assertNotIn(b'PRIVATE', data)

    def test_preserve_original_and_correction_without_source_or_song_time(self):
        details = f.chord_details(chord_result(), 0, "recording", "Cmaj7/E")
        report = f.make_report("chord", details, "0.1.17")
        self.assertEqual((details["original_chord"], details["user_chord"], details["duration_ms"]),
                         ("C", "Cmaj7/E", 1500))
        self.assertEqual(details["analysis_version"], "0.1.16")
        self.assertEqual(details["observed_pitch_classes"], [0, 4, 7, 11])
        self.assertEqual(set(details["engine_labels"]), {"fft", "madmom", "chordino"})
        data = f.serialize_payload(report)
        for excluded in (b"PRIVATE", b"file_name", b"start_seconds", b"144.5", b"debug_audio"):
            self.assertNotIn(excluded, data)
        self.assertEqual(json.loads(data), report)

    def test_legacy_missing_observation_and_uncertain_labels(self):
        source = {"chord_voicing": {"events": [{"symbol": "?", "start_seconds": 0., "end_seconds": .5}]}}
        detail = f.chord_details(source, 0, "uncertain", "?")
        report = f.make_report("chord", detail, "0.1.17")
        self.assertIsNone(detail["observed_pitch_classes"])
        self.assertEqual((detail["input_source"], detail["method"]), ("unknown", "legacy"))
        for judgment in f.JUDGMENTS:
            user = "Bb" if judgment in ("arrangement", "recording") else "?"
            f.validate_payload({**report, "details": {**detail, "judgment": judgment, "user_chord": user}})
        for mutation in ({"original_chord": "C", "user_chord": "D", "judgment": "confirmed"},
                         {"judgment": "recording"}, {"extra_log": "PRIVATE"}, {"observed_pitch_classes": [True]},
                         {"engine_labels": {"website": "A"}}, {"duration_ms": -1}, {"method": "untrusted"}):
            with self.subTest(mutation=mutation), self.assertRaises(ValueError):
                f.validate_payload({**report, "details": {**detail, **mutation}})

    def test_wire_symbols_cover_every_supported_desktop_chord(self):
        normalized_suffixes = {CHORD_SUFFIX[key].replace("♯", "#").replace("♭", "b") for key in CHORD_INTERVALS}
        self.assertEqual(f._SUFFIXES, normalized_suffixes)
        for suffix in normalized_suffixes:
            self.assertEqual(f._symbol("Bb" + suffix + "/D"), "Bb" + suffix + "/D")

    def test_unknown_keys_paths_and_bad_id_rejected(self):
        report = general()
        for candidate in (
            {**report, "path": r"C:\Music\secret.wav"},
            {**report, "submission_id": "device-serial"},
            {**report, "details": {"operation": "try", "symptom": "bad", "log": "PRIVATE"}},
            {**report, "details": {"operation": "open", "symptom": r"C:\Music\secret.wav"}},
            {**report, "details": {"operation": "open", "symptom": "too long"*300}},
        ):
            with self.subTest(candidate=candidate["submission_id"]), self.assertRaises(ValueError):
                f.serialize_payload(candidate)

    def test_draft_roundtrip_same_id_and_bytes_and_bounded_input(self):
        report = general()
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "draft.json"
            f.save_draft(path, report)
            self.assertEqual(path.read_bytes(), f.serialize_payload(report))
            self.assertEqual(f.load_draft(path), report)
            invalid = copy.deepcopy(report)
            invalid["details"]["operation"] = ""
            with self.assertRaises(ValueError):
                f.save_draft(path, invalid)
            self.assertEqual(f.load_draft(path), report)
            path.write_bytes(b" " * (f.MAX_BODY_BYTES+1))
            with self.assertRaises(ValueError):
                f.load_draft(path)

    def test_post_matches_preview_and_validates_receipt(self):
        report = general()
        endpoint = "https://feedback.example.org/v1/feedback"
        with patch("feedback.request.build_opener") as opener:
            opening = opener.return_value.open
            response = opening.return_value.__enter__.return_value
            response.geturl.return_value = endpoint
            for status, label in ((201, "accepted"), (200, "accepted"), (202, "pending")):
                response.status = status
                response.read.return_value = json.dumps({"status":label, "submission_id": report["submission_id"]}).encode()
                self.assertEqual(f.send_report(endpoint, report), label)
                request = opening.call_args.args[0]
                self.assertEqual((request.method, request.full_url, request.data), ("POST", endpoint, f.serialize_payload(report)))
            response.status = 201
            response.read.return_value = b'{"status":"accepted","submission_id":"other"}'
            with self.assertRaises(ValueError):
                f.send_report(endpoint, report)
            response.geturl.return_value = "https://elsewhere.example/v1/feedback"
            with self.assertRaises(ValueError):
                f.send_report(endpoint, report)
            self.assertIsNone(opener.call_args.args[0].redirect_request(None,None,302,"",{},endpoint))
            opening.reset_mock()
            for url in ("http://x/v1/feedback","https://user:pw@x/v1/feedback","https://x/new","https://x/v1/feedback?t=k"):
                with self.subTest(url=url), self.assertRaises(ValueError):
                    f.send_report(url, report)
            opening.assert_not_called()

    def test_interrupted_body_becomes_retriable_error(self):
        report = general()
        endpoint = "https://feedback.example.org/v1/feedback"
        with patch("feedback.request.build_opener") as opener:
            response = opener.return_value.open.return_value.__enter__.return_value
            response.geturl.return_value = endpoint
            response.read.side_effect = http.client.IncompleteRead(b"", 10)
            with self.assertRaises(OSError):
                f.send_report(endpoint, report)

    def test_machine_configuration_only_with_complete_private_endpoint_policy(self):
        key = Mock()
        key.__enter__ = Mock(return_value=object())
        key.__exit__ = Mock(return_value=False)
        fake = SimpleNamespace(HKEY_LOCAL_MACHINE="hklm",REG_SZ=1,OpenKey=Mock(return_value=key),QueryValueEx=Mock())
        with patch.dict("sys.modules", {"winreg":fake}):
            fake.QueryValueEx.side_effect = [(v,1) for v in ("https://intake.test/v1/feedback","Operator", "30 days")]
            self.assertEqual(f.operator_intake(), ("https://intake.test/v1/feedback","Operator","30 days"))
            self.assertEqual(fake.OpenKey.call_args.args[0], "hklm")
            fake.QueryValueEx.side_effect = FileNotFoundError("not configured")
            self.assertIsNone(f.operator_intake())


class FeedbackConsentTests(unittest.TestCase):
    def test_general_report_needs_no_result_and_only_previews(self):
        view=SimpleNamespace(last_report=None, tabs=Mock(),operation=Mock(),symptom=Mock(),_preview=Mock())
        view.tabs.index.return_value=0
        view.operation.get.return_value="Export PDF"
        view.symptom.get.return_value="Progress stopped."
        with patch.object(f,"send_report",side_effect=AssertionError("unexpected network")):
            ui.FeedbackDialog._compose(view)
            report=view._preview.call_args.args[0]
            ui.FeedbackDialog._compose(view)
            self.assertEqual(view._preview.call_args.args[0]["submission_id"], report["submission_id"])
            view.symptom.get.return_value = "Export cancelled."
            ui.FeedbackDialog._compose(view)
            self.assertNotEqual(view._preview.call_args.args[0]["submission_id"], report["submission_id"])
            self.assertEqual(report["details"],{"operation":"Export PDF","symptom":"Progress stopped."})

    def test_chord_preview_uses_manual_correction_and_original_evidence(self):
        view = SimpleNamespace(last_report=None, interval=Mock(), result=chord_result(), symbol=Mock(), judgment=Mock(), tabs=Mock(), _preview=Mock())
        view.tabs.index.return_value=1
        view.interval.current.return_value=0
        ui.FeedbackDialog._select_chord(view)
        view.symbol.set.assert_called_once_with("Cmaj7/E")
        view.judgment.current.assert_called_once_with(0)
        view.judgment.current.return_value=0
        view.symbol.get.return_value="Cmaj7/E"
        with patch.object(f,"send_report",side_effect=AssertionError("unexpected network")):
            ui.FeedbackDialog._compose(view)
        details=view._preview.call_args.args[0]["details"]
        self.assertEqual((details["judgment"],details["original_chord"], details["user_chord"]), ("recording","C","Cmaj7/E"))

    def test_inactive_or_enabled_preview_never_initiates_submission(self):
        from contextlib import ExitStack
        view = SimpleNamespace(t=lambda ko,en:en)
        report = general()
        for endpoint in (None, ("https://intake.example/v1/feedback","Operator","30 days")):
            with self.subTest(endpoint=endpoint), ExitStack() as stack:
                for name in ("tk.Toplevel","tk.StringVar","ttk.Label","ttk.Frame","ttk.Style"):
                    stack.enter_context(patch("feedback_ui."+name))
                buttons = stack.enter_context(patch("feedback_ui.ttk.Button"))
                display = stack.enter_context(patch("feedback_ui._editor"))
                stack.enter_context(patch("feedback_ui.feedback.operator_intake",return_value=endpoint))
                post = stack.enter_context(patch("feedback_ui.feedback.send_report"))
                ui.FeedbackDialog._preview(view, report)
                display.return_value.insert.assert_called_once_with("1.0", f.serialize_payload(report).decode("utf-8"))
                texts = [c.kwargs["text"] for c in buttons.call_args_list]
                self.assertEqual("Consent and submit privately" in texts, bool(endpoint))
                self.assertIn("Save JSON", texts)
                self.assertEqual("Copy report" in texts, not endpoint)
                post.assert_not_called()


if __name__ == "__main__":
    unittest.main()
