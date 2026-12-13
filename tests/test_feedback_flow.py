"""Feedback interactions without native windows or a system clipboard."""
from types import SimpleNamespace
import tkinter as tk
import unittest
from unittest.mock import Mock, patch

import feedback
import feedback_ui as ui


class FeedbackFlowTests(unittest.TestCase):
    def test_user_copies_only_reviewed_bytes_and_never_sends(self):
        report = feedback.make_report('general', {'operation': '코드 분석', 'symptom': '화면 멈춤'}, '0.1.18')
        raw = feedback.serialize_payload(report)
        view = SimpleNamespace(t=lambda ko, en: ko)
        window, status = Mock(), Mock()
        with patch.object(feedback, 'send_report', side_effect=AssertionError('unexpected network')):
            ui.FeedbackDialog._copy(view, window, raw, status)
        window.clipboard_clear.assert_called_once_with()
        window.clipboard_append.assert_called_once_with(raw.decode('utf8'))
        self.assertIn('개인 대화', status.set.call_args.args[0])
        self.assertNotIn('접수 완료', status.set.call_args.args[0])

    def test_busy_clipboard_suggests_private_file_transfer(self):
        window, status = Mock(), Mock()
        window.clipboard_clear.side_effect = tk.TclError('busy')
        ui.FeedbackDialog._copy(SimpleNamespace(t=lambda ko, en: en), window, b'{}', status)
        window.clipboard_append.assert_not_called()
        self.assertIn('Save JSON', status.set.call_args.args[0])

    def test_editor_fills_space_and_uses_entry_colors(self):
        with patch.object(ui, 'ttk') as ttk, patch.object(ui.tk, 'Text') as text:
            ttk.Style.return_value.lookup.side_effect = lambda style, option: (style, option)
            field = ui._editor(Mock(), 50, 6)
        frame = ttk.Frame.return_value
        frame.rowconfigure.assert_called_once_with(0, weight=1)
        frame.columnconfigure.assert_called_once_with(0, weight=1)
        self.assertEqual(frame.grid.call_args.kwargs['sticky'], 'nsew')
        self.assertEqual(field.grid.call_args.kwargs['sticky'], 'nsew')
        self.assertEqual(text.call_args.kwargs['background'], ('TEntry', 'fieldbackground'))
        self.assertEqual(text.call_args.kwargs['font'], ('TLabel', 'font'))
        self.assertEqual(ttk.Scrollbar.call_args.kwargs['command'], field.yview)
