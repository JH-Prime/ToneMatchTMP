"""Offline contract tests for private intake, including interrupted writes and retries."""

from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from io import BytesIO
import json
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
from threading import Event
import unittest
from unittest.mock import Mock, patch

from feedback import MAX_BODY_BYTES, make_report
from feedback_service.broker import (GitHubUnavailable, NoRedirect, PrivateIssues, ReceiptStore,
                                     application, create_app)


class FeedbackServiceTests(unittest.TestCase):
    def setUp(self):
        directory = self.enterContext(TemporaryDirectory())
        self.path = Path(directory) / "receipt.db"
        self.store = ReceiptStore(self.path, daily_limit=2)
        self.github = Mock(spec=PrivateIssues)
        self.github.private_session.return_value = "ephemeral"
        self.github.create.return_value = 17
        self.app = application(self.store, self.github)
        self.payload = make_report("general", {"operation": "Export PDF", "symptom": "Export stopped."}, "0.1.17")

    def send(self, payload=None, *, raw=None, env=None, app=None):
        if raw is None:
            raw = json.dumps(self.payload if payload is None else payload).encode()
        start = Mock()
        request = {"wsgi.url_scheme": "https", "wsgi.input": BytesIO(raw), "CONTENT_LENGTH": str(len(raw)),
                   "REQUEST_METHOD": "POST", "PATH_INFO": "/v1/feedback", "CONTENT_TYPE": "application/json"}
        request.update(env or {})
        result = json.loads(b"".join((app or self.app)(request, start)))
        status, headers = start.call_args.args
        self.assertEqual(dict(headers)["Cache-Control"], "no-store")
        return int(status.split()[0]), result

    def test_repeat_after_restart_and_conflicting_reuse(self):
        self.assertEqual(self.send(), (201, {"status": "accepted", "submission_id": self.payload["submission_id"]}))
        restarted = application(ReceiptStore(self.path, daily_limit=2), self.github)
        self.assertEqual(self.send(dict(reversed(list(self.payload.items()))), app=restarted)[0], 200)
        different = dict(self.payload, details={"operation": "Open file", "symptom": "A new report."})
        self.assertEqual(self.send(different)[0], 409)
        self.github.create.assert_called_once()
        db_bytes = self.path.read_bytes()
        self.assertNotIn(b"Export stopped.", db_bytes)
        self.assertNotIn(b"ephemeral", db_bytes)

    def test_two_inflight_submissions_create_one_issue(self):
        started, finish = Event(), Event()

        def wait_for_duplicate(*args):
            started.set()
            self.assertTrue(finish.wait(4))
            return 17

        self.github.create.side_effect = wait_for_duplicate
        with ThreadPoolExecutor(max_workers=1) as pool:
            first = pool.submit(self.send)
            try:
                self.assertTrue(started.wait(4))
                self.assertEqual(self.send()[0], 202)
            finally:
                finish.set()
            self.assertEqual(first.result(timeout=4)[0], 201)
        self.github.create.assert_called_once()

    def test_indeterminate_issue_recovers_without_second_write(self):
        with patch("feedback_service.broker.time.time") as clock:
            clock.return_value = 20000
            self.github.create.side_effect = GitHubUnavailable()
            self.assertEqual(self.send()[0], 202)
            clock.return_value += 61
            restarted = application(ReceiptStore(self.path, daily_limit=2), self.github)
            self.github.reconcile.return_value = None
            self.assertEqual(self.send(app=restarted)[0], 202)
            clock.return_value += 61
            self.github.reconcile.return_value = 17
            self.assertEqual(self.send(app=restarted)[0], 200)
        self.github.create.assert_called_once()
        self.assertEqual(self.github.reconcile.call_count, 2)

    def test_new_submissions_are_limited_and_old_receipts_still_work(self):
        self.assertEqual(self.send()[0], 201)
        for expected in (201, 429):
            fresh = make_report("general", self.payload["details"], "0.1.17")
            self.assertEqual(self.send(fresh)[0], expected)
        self.assertEqual(self.send()[0], 200)
        self.assertEqual(self.github.create.call_count, 2)

    def test_recoverable_private_session_error_checks_again_before_write(self):
        with patch("feedback_service.broker.time.time") as clock:
            clock.return_value = 20000
            self.github.private_session.side_effect = [GitHubUnavailable(403), "renewed"]
            self.assertEqual(self.send()[0], 503)
            self.assertEqual(self.send()[0], 503)
            self.github.create.assert_not_called()
            clock.return_value += 16
            self.assertEqual(self.send()[0], 201)
        self.assertEqual(self.github.create.call_args.args[0], "renewed")

    def test_user_input_stops_at_validation_before_reservation(self):
        malformed = [
            self.send(env={"wsgi.url_scheme": "http"}), self.send(env={"QUERY_STRING": "recording=private"}),
            self.send(env={"PATH_INFO": "/preview"}), self.send(env={"REQUEST_METHOD": "GET"}),
            self.send(env={"CONTENT_TYPE": "application/octet-stream"}),
            self.send(env={"CONTENT_LENGTH": ""}), self.send(env={"CONTENT_LENGTH": str(MAX_BODY_BYTES + 1)}),
            self.send(dict(self.payload, filename="local.mp3")), self.send(raw=b'{"kind":"a","kind":"b"}'),
            self.send(raw=b"\xff"), self.send(raw=b"{}", env={"CONTENT_LENGTH": "8"}),
        ]
        self.assertEqual([status for status, _ in malformed], [403, 404, 404, 405, 415, 411, 413, 400, 400, 400, 400])
        self.github.private_session.assert_not_called()
        with closing(sqlite3.connect(self.path)) as db:
            self.assertEqual(db.execute("SELECT COUNT(*) FROM receipt").fetchone()[0], 0)

    def test_private_repository_id_name_and_visibility_must_match(self):
        key = self.path.with_name("fake.pem")
        key.write_text("unit test")
        api = PrivateIssues(8, 9, 11, "owner/inbox", key)
        repo = {"id": 11, "full_name": "owner/inbox", "private": True, "visibility": "private",
                "has_issues": True, "disabled": False, "archived": False}
        with patch.object(api, "_jwt", return_value="app-jwt"), patch.object(api, "_request") as req:
            for change in ({"id": 12}, {"full_name": "owner/other"}, {"private": False}, {"visibility": "public"},
                           {"visibility": None}, {"disabled": True}, {"has_issues": False}, {"archived": True}):
                req.side_effect = [{"token": "scoped"}, dict(repo, **change)]
                with self.assertRaises(GitHubUnavailable):
                    api.private_session()
            req.reset_mock()
            req.side_effect = [{"token": "scoped"}, repo]
            self.assertEqual(api.private_session(), "scoped")
            self.assertEqual(req.call_args_list[0].args,
                             ("/app/installations/9/access_tokens", "app-jwt",
                              {"repository_ids": [11], "permissions": {"issues": "write"}}))
        self.assertIsNone(NoRedirect().redirect_request(None, None, 307, "redirect", {}, "https://another.invalid/"))

    def test_unverified_reconciliation_match_keeps_submission_pending(self):
        key = self.path.with_name("fake.pem")
        key.write_text("unit test")
        api = PrivateIssues(8, 9, 11, "owner/inbox", key)
        report_id = self.payload["submission_id"]
        issue = {"title": "ToneMatch feedback " + report_id, "body": api._marker(report_id, "digest") + "\n",
                 "repository_url": "https://api.github.com/repos/owner/inbox", "number": 81}
        with patch.object(api, "_request") as req:
            for change in ({"title": "Different ticket"}, {"body": "Unverified"},
                           {"repository_url": "https://api.github.com/repos/other/inbox"}):
                req.return_value = {"incomplete_results": False, "items": [dict(issue, **change)]}
                self.assertIsNone(api.reconcile("token", report_id, "digest"))
            req.return_value = {"incomplete_results": False, "items": [issue]}
            self.assertEqual(api.reconcile("token", report_id, "digest"), 81)

    def test_disabled_service_does_not_access_credentials_or_db(self):
        with patch.dict("os.environ", {}, clear=True), self.assertRaisesRegex(ValueError, "disabled"):
            create_app()
