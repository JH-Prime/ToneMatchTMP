"""Deliver explicitly submitted ToneMatch feedback to a single private GitHub repository."""

from __future__ import annotations

import base64
from contextlib import closing
import hashlib
from http import HTTPStatus
from http.client import HTTPException
import json
import os
from pathlib import Path
import re
import sqlite3
import subprocess
import time
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import HTTPRedirectHandler, Request, build_opener

from feedback import MAX_BODY_BYTES, validate_payload


class IntakeError(Exception):
    def __init__(self, status, code):
        super().__init__(code)
        self.status = status
        self.code = code


class GitHubUnavailable(Exception):
    """A local or upstream failure. Exposes only the HTTP status, when known."""

    def __init__(self, status=None):
        super().__init__("GitHub request unavailable")
        self.status = status


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def _json(value):
    return json.dumps(value, ensure_ascii=False, allow_nan=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


def _b64(value):
    return base64.urlsafe_b64encode(value).rstrip(b"=")


class PrivateIssues:
    def __init__(self, app_id, installation_id, repo_id, repo_name, key_file):
        if any(not isinstance(n, int) or n < 1 for n in (app_id, installation_id, repo_id)):
            raise ValueError("Expected positive GitHub App, installation and repository IDs")
        if not re.fullmatch(r"[\w.-]+/[\w.-]+", repo_name, re.ASCII) or any(
            part in {".", ".."} for part in repo_name.split("/")
        ):
            raise ValueError("Expected configured repository owner/name")
        if not key_file.is_absolute() or not key_file.is_file():
            raise ValueError("Expected an absolute path to the GitHub App private key")
        self.app_id = app_id
        self.installation_id = installation_id
        self.repo_id = repo_id
        self.repo_name = repo_name
        self.key_file = key_file
        self.http = build_opener(NoRedirect())

    def _jwt(self):
        now = int(time.time())
        header = _b64(_json({"alg": "RS256", "typ": "JWT"}))
        claims = _b64(_json({"iss": str(self.app_id), "iat": now - 60, "exp": now + 480}))
        message = header + b"." + claims
        try:
            signature = subprocess.run(
                ["openssl", "dgst", "-sha256", "-sign", str(self.key_file)],
                input=message, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, check=True, timeout=5,
            ).stdout
        except (OSError, subprocess.SubprocessError):
            raise GitHubUnavailable() from None
        return (message + b"." + _b64(signature)).decode("ascii")

    def _request(self, path, token, data=None):
        headers = {"Authorization": "Bearer " + token, "Accept": "application/vnd.github+json",
                   "Content-Type": "application/json", "X-GitHub-Api-Version": "2022-11-28",
                   "User-Agent": "ToneMatchTMP-private-feedback"}
        request = Request("https://api.github.com" + path, headers=headers,
                          data=None if data is None else _json(data))
        try:
            with self.http.open(request, timeout=10) as result:
                value = json.loads(result.read(512 * 1024))
            if not isinstance(value, dict):
                raise ValueError("Invalid GitHub response")
            return value
        except HTTPError as exc:
            exc.close()
            raise GitHubUnavailable(exc.code) from None
        except (OSError, HTTPException, URLError, ValueError, RecursionError):
            raise GitHubUnavailable() from None

    def private_session(self):
        response = self._request(
            f"/app/installations/{self.installation_id}/access_tokens", self._jwt(),
            {"repository_ids": [self.repo_id], "permissions": {"issues": "write"}},
        )
        token = response.get("token")
        if not isinstance(token, str) or not token:
            raise GitHubUnavailable()
        repo = self._request("/repos/" + self.repo_name, token)
        if (repo.get("id") != self.repo_id or repo.get("full_name") != self.repo_name
                or repo.get("visibility") != "private" or repo.get("private") is not True
                or repo.get("has_issues") is not True or repo.get("archived") is not False
                or repo.get("disabled") is not False):
            raise GitHubUnavailable()
        return token

    @staticmethod
    def _marker(report_id, digest):
        return f"<!-- tonematch-feedback {report_id} {digest} -->"

    def create(self, token, payload, digest):
        report_id = payload["submission_id"]
        # Indented JSON renders as a code block, including user-supplied Markdown.
        body = self._marker(report_id, digest) + "\n\n    " + _json(payload).decode("utf-8")
        issue = self._request("/repos/" + self.repo_name + "/issues", token,
                              {"title": "ToneMatch feedback " + report_id, "body": body})
        if type(issue.get("number")) is not int or issue["number"] <= 0:
            raise GitHubUnavailable()
        return issue["number"]

    def reconcile(self, token, report_id, digest):
        title = "ToneMatch feedback " + report_id
        query = urlencode({"q": f'repo:{self.repo_name} is:issue in:title "{report_id}"', "per_page": 10})
        result = self._request("/search/issues?" + query, token)
        if result.get("incomplete_results") is not False or not isinstance(result.get("items"), list):
            raise GitHubUnavailable()
        for issue in result["items"]:
            if (isinstance(issue, dict) and issue.get("title") == title and isinstance(issue.get("body"), str)
                    and issue["body"].startswith(self._marker(report_id, digest) + "\n")
                    and issue.get("repository_url") == "https://api.github.com/repos/" + self.repo_name
                    and type(issue.get("number")) is int and issue["number"] > 0):
                return issue["number"]
        return None


class ReceiptStore:
    """Atomic reservations shared by all workers on one persistent local database."""

    def __init__(self, path, daily_limit):
        if not path.is_absolute() or daily_limit < 1:
            raise ValueError("Expected an absolute receipt database path and a positive quota")
        self.path = path
        self.daily_limit = daily_limit
        with closing(self._connect()) as db, db:
            db.execute("""CREATE TABLE IF NOT EXISTS receipt (
                id TEXT PRIMARY KEY, digest TEXT NOT NULL, state TEXT NOT NULL,
                created INTEGER NOT NULL, next_check INTEGER NOT NULL, issue INTEGER)""")
            db.execute("CREATE INDEX IF NOT EXISTS receipt_created ON receipt(created)")

    def _connect(self):
        return sqlite3.connect(self.path, timeout=3)

    def reserve(self, report_id, digest):
        now = int(time.time())
        with closing(self._connect()) as db, db:
            db.execute("BEGIN IMMEDIATE")
            row = db.execute("SELECT digest, state, next_check FROM receipt WHERE id = ?", (report_id,)).fetchone()
            if row is None:
                used = db.execute("SELECT count(*) FROM receipt WHERE created >= ?", (now - 86400,)).fetchone()[0]
                if used >= self.daily_limit:
                    raise IntakeError(429, "quota")
                db.execute("INSERT INTO receipt VALUES (?, ?, 'pending', ?, ?, NULL)",
                           (report_id, digest, now, now + 60))
                return "write"
            stored_digest, state, next_check = row
            if digest != stored_digest:
                raise IntakeError(409, "submission_conflict")
            if state == "accepted":
                return state
            if now < next_check:
                if state == "retry":
                    raise IntakeError(503, "unavailable")
                return "pending"
            db.execute("UPDATE receipt SET state='pending', next_check=? WHERE id=?", (now + 60, report_id))
            return "write" if state == "retry" else "reconcile"

    def set_retry(self, report_id):
        with closing(self._connect()) as db, db:
            db.execute("UPDATE receipt SET state='retry', next_check=? WHERE id=? AND state='pending'",
                       (int(time.time()) + 15, report_id))

    def accept(self, report_id, issue):
        with closing(self._connect()) as db, db:
            db.execute("UPDATE receipt SET state='accepted', issue=? WHERE id=?", (issue, report_id))


def deliver(payload, store, github):
    report_id = payload["submission_id"]
    digest = hashlib.sha256(_json(payload)).hexdigest()
    action = store.reserve(report_id, digest)
    if action == "accepted":
        return 200, {"status": "accepted", "submission_id": report_id}
    pending = (202, {"status": "pending", "submission_id": report_id})
    if action == "pending":
        return pending
    try:
        token = github.private_session()
    except GitHubUnavailable:
        if action == "write":
            store.set_retry(report_id)
        raise IntakeError(503, "unavailable") from None

    if action == "reconcile":
        try:
            issue = github.reconcile(token, report_id, digest)
        except GitHubUnavailable:
            return pending
        if issue is None:
            # Search can lag after creation. An ambiguous submission never writes a second issue.
            return pending
    else:
        try:
            issue = github.create(token, payload, digest)
        except GitHubUnavailable as exc:
            if exc.status in {401, 403, 404, 410, 422, 429}:
                store.set_retry(report_id)
                raise IntakeError(503, "unavailable") from None
            return pending
    store.accept(report_id, issue)
    return 201 if action == "write" else 200, {"status": "accepted", "submission_id": report_id}


def _unique_fields(pairs):
    out = {}
    for key, value in pairs:
        if key in out:
            raise ValueError("Duplicate feedback field")
        out[key] = value
    return out


def _read_payload(env):
    if env.get("CONTENT_TYPE", "").split(";", 1)[0].strip().lower() != "application/json":
        raise IntakeError(415, "content_type")
    length = env.get("CONTENT_LENGTH", "")
    if not re.fullmatch(r"[0-9]{1,10}", length):
        raise IntakeError(411, "length_required")
    length = int(length)
    if length > MAX_BODY_BYTES:
        raise IntakeError(413, "too_large")
    try:
        data = env["wsgi.input"].read(length)
        if len(data) != length:
            raise ValueError("Incomplete request")
        payload = json.loads(data.decode("utf-8"), object_pairs_hook=_unique_fields)
        validate_payload(payload)
        # Reject unpaired surrogates before attempting to canonicalize or deliver.
        _json(payload)
        return payload
    except (ValueError, TypeError, RecursionError):
        raise IntakeError(400, "invalid_feedback") from None


def application(store, github):
    def handle(env, start_response):
        try:
            if env.get("wsgi.url_scheme") != "https":
                raise IntakeError(403, "secure_transport_required")
            if env.get("PATH_INFO") != "/v1/feedback" or env.get("QUERY_STRING"):
                raise IntakeError(404, "not_found")
            if env.get("REQUEST_METHOD") != "POST":
                raise IntakeError(405, "method")
            status, result = deliver(_read_payload(env), store, github)
        except IntakeError as exc:
            status, result = exc.status, {"status": "error", "code": exc.code}
        except (sqlite3.Error, OSError):
            status, result = 503, {"status": "error", "code": "unavailable"}
        body = _json(result)
        headers = [("Content-Type", "application/json"), ("Content-Length", str(len(body))),
                   ("Cache-Control", "no-store")]
        if status == 405:
            headers.append(("Allow", "POST"))
        start_response(f"{status} {HTTPStatus(status).phrase}", headers)
        return [body]
    return handle


def create_app():
    """WSGI factory for a dedicated host behind an operator-controlled TLS proxy."""
    if os.environ.get("TONEMATCH_FEEDBACK_ENABLED") != "1":
        raise ValueError("Private intake is disabled")
    env = os.environ
    github = PrivateIssues(int(env["TMF_APP_ID"]), int(env["TMF_INSTALLATION_ID"]),
                           int(env["TMF_REPO_ID"]), env["TMF_REPO_NAME"], Path(env["TMF_KEY_FILE"]))
    store = ReceiptStore(Path(env["TMF_RECEIPT_DB"]), int(env["TMF_DAILY_LIMIT"]))
    return application(store, github)
