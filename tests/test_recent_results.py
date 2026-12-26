"""Recent analysis lifecycle with synthetic results, local fixtures and no Tk windows."""
from contextlib import closing
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock, patch

from app import ToneMatchApp
from chord_edits import effective_voicing
from engine import save_json
from recent_results import RecentResults, RETENTION
from test_chord_chart_ui import chart_result
from test_uncertainty_display import uncertain_result


class HistoryTests(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.store = RecentResults(self.root)
        clock = patch('recent_results.time.time', return_value=1_800_000_000)
        self.clock = clock.start()
        self.addCleanup(clock.stop)

    def test_mixed_results_keep_four_and_do_not_refresh_on_open(self):
        self.assertEqual(self.store.entries(), [])
        first = self.store.remember(uncertain_result())
        tone = chart_result('original_mix')
        tone["tone_match"] = dict(method="afx", family="drive", uncertain=False, detail_uncertain=True,
                                  candidates=["BluesDriver"], windows=3, agreement=2, flux=.1, sustain=.7)
        second = self.store.remember(tone)
        for _ in range(2):
            self.store.remember(uncertain_result())
        self.store.reopen(first, "ko")
        last = self.store.remember(uncertain_result())
        rows = RecentResults(self.root).entries()
        self.assertEqual(len(rows), 4)
        self.assertEqual([rows[0][0], rows[-1][0]], [last, second])
        self.assertFalse(self.store.revise(first, uncertain_result()))
        restored = self.store.reopen(second, "en")
        self.assertEqual(restored['tone_match'], tone['tone_match'])
        self.assertEqual(restored['recipes'][0]['template_id'], tone['recipes'][0]['template_id'])

    def test_exact_expiry_and_manual_file_preservation(self):
        data = uncertain_result()
        export = self.root / 'keep.json'
        save_json(data, export)
        before = export.read_bytes()
        key = self.store.remember(data)
        self.clock.return_value += RETENTION - 1
        data['bar_lyrics'] = {'1': '수정'}
        data['chord_chart_settings'] = {'bpm': 96, 'beats_per_bar': 4, 'first_downbeat_seconds': 0}
        self.assertTrue(self.store.revise(key, data))
        self.assertEqual(self.store.reopen(key, 'ko')['chord_chart_settings']['bpm'], 96)
        self.clock.return_value += 1
        self.assertFalse(self.store.revise(key, data))
        with self.assertRaises(ValueError):
            self.store.reopen(key, "en")
        self.assertEqual(self.store.entries(), [])
        self.assertEqual(export.read_bytes(), before)
        self.assertNotIn('수정'.encode(), self.store.path.read_bytes())

    def test_correction_undo_lyrics_and_manual_import(self):
        view = ToneMatchApp.__new__(ToneMatchApp)
        view.recent, view.result = self.store, uncertain_result()
        view.selected_chart_bar = None
        view.chord_undo = []
        view._render_voicing = Mock()
        view._remember_analysis()
        key = view.recent_id
        view._apply_chord_edit(0, 'Dm7/F')
        view.result['bar_lyrics'] = {'1': '한 줄'}
        view._save_recent_edits()
        data = self.store.reopen(key, 'ko')
        self.assertEqual(effective_voicing(data)['events'][0]['symbol'], 'Dm7/F')
        self.assertEqual(data['bar_lyrics'], {'1': '한 줄'})
        view._undo_chord_edit()
        self.assertFalse(self.store.reopen(key, 'ko')['chord_corrections'])
        view.recent_id = None
        view._apply_chord_edit(0, 'A')
        self.assertFalse(self.store.reopen(key, 'ko')['chord_corrections'])

    def test_source_path_and_link_secrets_excluded(self):
        for raw in (r'C:\private-folder\song.wav', 'https://host.invalid/private-folder?id=1'):
            data = uncertain_result()
            data['source'].update(file_name=raw, path=raw, url=raw)
            self.store.remember(data)
        self.assertNotIn(b'private-folder', self.store.path.read_bytes())
        self.assertEqual([row[3] for row in self.store.entries()], ['YouTube', 'song.wav'])

    def test_concurrent_edits_reject_stale_writer(self):
        key = self.store.remember(uncertain_result())
        other = RecentResults(self.root)
        stale = other.reopen(key, "ko")
        current = self.store.reopen(key, "ko")
        current["bar_lyrics"] = {"1": "먼저 적용"}
        self.assertTrue(self.store.revise(key, current))
        self.assertFalse(other.revise(key, stale))
        self.assertEqual(other.reopen(key, "ko")["bar_lyrics"], current["bar_lyrics"])

    def test_link_history_hides_temporary_name_and_link(self):
        view = ToneMatchApp.__new__(ToneMatchApp)
        view.recent, view.result = self.store, uncertain_result()
        view._completed_link = ("https://example.org/test", self.root / "audio-temp.wav")
        original = view.result["source"]["file_name"]
        view._remember_analysis()
        self.assertEqual(self.store.entries()[0][-1], "YouTube")
        self.assertEqual(view.result["source"]["file_name"], original)
        view._save_recent_edits()
        self.assertEqual(self.store.reopen(view.recent_id, "ko")["source"]["file_name"], "YouTube")
        self.assertNotIn(b"example.org", self.store.path.read_bytes())

    def test_corrupt_record_does_not_replace_view(self):
        key = self.store.remember(uncertain_result())
        with closing(sqlite3.connect(self.store.path)) as db, db:
            db.execute('UPDATE recent SET payload=?', (b'broken',))
        view = ToneMatchApp.__new__(ToneMatchApp)
        view.language, view.recent = 'ko', self.store
        view._can_play_audio = view._suspend_playback = Mock(return_value=True)
        view._show_result = Mock()
        with patch("app.messagebox.showwarning") as warn:
            view._open_recent(key)
            warn.assert_called_once()
        view._show_result.assert_not_called()

    def test_locked_storage_preserves_analysis_and_existing_rows(self):
        self.store.remember(uncertain_result())
        view = ToneMatchApp.__new__(ToneMatchApp)
        result = uncertain_result()
        view.result, view.recent, view.status_var, view.language = result, self.store, Mock(), "ko"
        with closing(sqlite3.connect(self.store.path)) as db:
            db.execute("BEGIN EXCLUSIVE")
            view._remember_analysis()
        self.assertIs(view.result, result)
        self.assertIsNone(view.recent_id)
        view.status_var.set.assert_called_once()
        self.assertEqual(len(self.store.entries()), 1)

    def test_open_recent_keeps_age_and_requires_explicit_relink(self):
        key = self.store.remember(uncertain_result())
        view = ToneMatchApp.__new__(ToneMatchApp)
        view.language, view.recent = 'en', self.store
        view._can_play_audio = view._suspend_playback = Mock(return_value=True)
        view.playback, view._show_result = Mock(), Mock()
        self.clock.return_value += RETENTION - 1
        view._open_recent(key)
        self.assertEqual(view.recent_id, key)
        view.playback.clear.assert_called_once()
        view.playback.play.assert_not_called()
        self.assertIsNone(view._analysis_source_path)
        self.clock.return_value += 1
        view.closing, view.root = False, Mock()
        view._expire_recent()
        with closing(sqlite3.connect(self.store.path)) as db:
            self.assertEqual(db.execute('SELECT COUNT(*) FROM recent').fetchone()[0], 0)
