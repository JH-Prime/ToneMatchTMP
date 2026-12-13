"""Private desktop reports and the standard-library wire contract shared with the intake."""

import json
import http.client
import math
import re
import tempfile
import unicodedata
import uuid
from pathlib import Path
from urllib import error, request
from urllib.parse import urlsplit


SCHEMA = "tonematch-feedback/v1"
MAX_BODY_BYTES = 16_384
METHODS = {"legacy", "cqt", "fft", "madmom", "chordino", "tmp_madmom", "tmp_chordino", "madmom_chordino", "all_three", "chordformer", "chordformer_combo"}
JUDGMENTS = ("recording", "confirmed", "arrangement", "uncertain")
# The protocol accepts the v1 product vocabulary. This standalone allowlist is
# checked against voicing.CHORD_SUFFIX in the desktop contract tests.
_SUFFIXES = set("""5 m sus2 sus4 dim 7 maj7 m7 6 m6 m7b5 dim7 aug add9 m(add9)
9 maj9 m9 7sus4 7sus2 11 maj11 m11 13 maj13 m13 m(maj7) m(maj9) 6/9 m6/9
7b5 7#5 7b9 7#9 7#11 7b13 maj7#5 maj7#11 add11 m(add11)""".split()) | {""}
_VERSION = re.compile(r"[0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3}")
_LOCAL_PATH = re.compile(r"(?:\b[A-Za-z]:[\\/]|\\\\[^\\\s]+\\|(?:^|\s)/(?:Users|home)/)", re.I)


def _keys(value, names):
    if type(value) is not dict or set(value) != set(names):
        raise ValueError("Invalid feedback fields")


def _symbol(value):
    if not isinstance(value, str) or len(value) > 32:
        raise ValueError("Invalid chord")
    value = value.strip().replace("♭", "b").replace("♯", "#")
    if value != "?":
        m = re.fullmatch(r"[A-G][b#]?(.*?)(?:/[A-G][b#]?)?", value)
        if not m or m[1] not in _SUFFIXES:
            raise ValueError("Invalid chord")
    return value


def _text(value, limit):
    if not isinstance(value, str) or not value.strip() or len(value) > limit:
        raise ValueError("Invalid report text")
    if _LOCAL_PATH.search(value) or any(unicodedata.category(c).startswith("C") and c != "\n" for c in value):
        raise ValueError("Remove local paths and control characters")


def _choice(value, allowed):
    if not isinstance(value, str) or value not in allowed:
        raise ValueError("Invalid feedback choice")


def validate_payload(payload):
    """접수 서버와 클라이언트가 같은 허용 목록 및 길이·타입 제약을 검사한다."""
    _keys(payload, ("schema", "submission_id", "app_version", "kind", "details"))
    ident = payload["submission_id"]
    if not isinstance(ident, str) or not re.fullmatch(r"[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}", ident):
        raise ValueError("Invalid submission ID")
    if payload["schema"] != SCHEMA or not isinstance(payload["app_version"], str) or not _VERSION.fullmatch(payload["app_version"]):
        raise ValueError("Unsupported feedback version")
    _choice(payload["kind"], ("general", "chord"))
    fields = payload["details"]
    if payload["kind"] == "general":
        _keys(fields, ("operation", "symptom"))
        _text(fields["operation"], 300)
        _text(fields["symptom"], 1500)
        return
    _keys(fields, ("analysis_version", "method", "priority", "input_source", "judgment", "original_chord",
                   "user_chord", "engine_labels", "observed_pitch_classes", "duration_ms"))
    if fields["analysis_version"] is not None and (
            not isinstance(fields["analysis_version"], str) or not _VERSION.fullmatch(fields["analysis_version"])):
        raise ValueError("Invalid analysis version")
    _choice(fields["method"], METHODS)
    _choice(fields["priority"], ("root", "chord"))
    _choice(fields["input_source"], ("original_mix", "guitar_stem", "provided_audio", "unknown"))
    _choice(fields["judgment"], JUDGMENTS)
    original = _symbol(fields["original_chord"])
    suggestion = _symbol(fields["user_chord"])
    if fields["judgment"] == "confirmed" and suggestion != original:
        raise ValueError("Confirmed chord differs")
    if fields["judgment"] == "recording" and suggestion in (original, "?"):
        raise ValueError("Enter a correction or choose a different judgment")
    labels = fields["engine_labels"]
    if type(labels) is not dict or not set(labels) <= {"cqt", "fft", "madmom", "chordino", "chordformer"}:
        raise ValueError("Invalid engine labels")
    for value in labels.values():
        _symbol(value)
    pcs = fields["observed_pitch_classes"]
    if pcs is not None and (type(pcs) is not list or len(pcs) > 12 or
                            any(type(pc) is not int or not 0 <= pc < 12 for pc in pcs) or len(set(pcs)) != len(pcs)):
        raise ValueError("Invalid pitch evidence")
    if type(fields["duration_ms"]) is not int or not 0 <= fields["duration_ms"] <= 1_201_000:
        raise ValueError("Invalid interval duration")


def make_report(kind, details, app_version):
    """하나의 미리보기에 하나의 접수 번호를 배정한다."""
    payload = dict(schema=SCHEMA, submission_id=str(uuid.uuid4()), app_version=app_version, kind=kind, details=details)
    validate_payload(payload)
    return payload


def chord_details(result, index, judgment, symbol):
    """원래 분석 이벤트에서 허용된 정보만 복사하고 현재 사용자 판단을 따로 담는다."""
    from song_chords import chord_method_id

    analysis = result["chord_voicing"]
    event = analysis["events"][index]
    evidence = event.get("evidence") or {}
    labels = {key: _symbol(value) for key, value in evidence.get("engine_labels", {}).items()
              if key in {"cqt", "fft", "madmom", "chordino", "chordformer"}}
    length = float(event["end_seconds"]) - float(event["start_seconds"])
    if not math.isfinite(length) or length <= 0:
        raise ValueError("Invalid chord interval")
    pcs = evidence.get("observed_pitch_classes")
    source = analysis.get("analysis_source", "unknown")
    return dict(analysis_version=result.get("app_version"), method=chord_method_id(analysis),
                priority=analysis.get("priority", "chord"), input_source=source, judgment=judgment,
                original_chord=_symbol(event["symbol"]), user_chord=_symbol(symbol), engine_labels=labels,
                observed_pitch_classes=None if pcs is None else list(pcs), duration_ms=round(length * 1000))


def serialize_payload(payload):
    """미리보기, 파일, HTTPS 본문에 동일한 바이트를 사용한다."""
    validate_payload(payload)
    raw = (json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True, allow_nan=False) + "\n").encode("utf-8")
    if len(raw) > MAX_BODY_BYTES:
        raise ValueError("Feedback exceeds size limit")
    return raw


def save_draft(path, payload):
    """사용자가 선택한 파일을 온전한 미리보기로 원자적으로 교체한다."""
    content = serialize_payload(payload)
    path = Path(path)
    if path.is_symlink():
        raise ValueError("Invalid draft path")
    tmp = None
    try:
        with tempfile.NamedTemporaryFile(dir=path.parent, prefix=".feedback-", delete=False) as out:
            tmp = Path(out.name)
            out.write(content)
        tmp.replace(path)
    finally:
        if tmp is not None:
            tmp.unlink(missing_ok=True)


def load_draft(path):
    """명시적으로 선택한 초안 파일의 크기와 스키마를 재검증한다."""
    with Path(path).open("rb") as src:
        raw = src.read(MAX_BODY_BYTES + 1)
    if len(raw) > MAX_BODY_BYTES:
        raise ValueError("Feedback exceeds size limit")
    try:
        payload = json.loads(raw.decode("utf-8"))
        validate_payload(payload)
        return payload
    except RecursionError as exc:
        raise ValueError("Invalid draft") from exc


def operator_intake():
    """관리자가 검증 후 등록한 Windows 컴퓨터 단위 개인 접수 설정만 읽는다."""
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\ToneMatchTMP\Feedback") as key:
            settings = [winreg.QueryValueEx(key, name) for name in ("VerifiedEndpoint", "Operator", "Retention")]
        if any(kind != winreg.REG_SZ or not isinstance(v, str) or not v.strip() or len(v) > 512 for v, kind in settings):
            return None
        endpoint, operator, retention = (v for v, _ in settings)
        _validate_endpoint(endpoint)
        return endpoint, operator, retention
    except (ImportError, OSError, ValueError):
        return None


def _validate_endpoint(endpoint):
    parts = urlsplit(endpoint)
    if (parts.scheme != "https" or not parts.hostname or parts.username is not None or parts.password is not None or
            parts.path != "/v1/feedback" or parts.query or parts.fragment or "\\" in parts.netloc or
            any(c.isspace() or ord(c) < 32 for c in endpoint)):
        raise ValueError("Invalid private intake URL")
    _ = parts.port  # Verify the supplied port is numeric and valid.


class _NoRedirect(request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def send_report(endpoint, payload):
    """사용자가 확인한 내용만 지정된 HTTPS 서버로 전송하고 영수증을 검증한다."""
    _validate_endpoint(endpoint)
    body = serialize_payload(payload)
    req = request.Request(endpoint, data=body, method="POST", headers={
        "Content-Type": "application/json; charset=utf-8", "Accept": "application/json"})
    try:
        with request.build_opener(_NoRedirect()).open(req, timeout=12) as response:
            status = response.status
            if response.geturl() != endpoint:
                raise ValueError("Invalid feedback destination")
            raw = response.read(4097)
    except error.HTTPError as exc:
        exc.close()
        raise OSError("Private intake unavailable") from exc
    except http.client.HTTPException as exc:
        raise OSError("Private intake receipt unavailable") from exc
    if len(raw) > 4096:
        raise ValueError("Invalid private receipt")
    try:
        receipt = json.loads(raw)
        _keys(receipt, ("submission_id", "status"))
        if receipt["submission_id"] != payload["submission_id"] or (status, receipt["status"]) not in (
                (200, "accepted"), (201, "accepted"), (202, "pending")):
            raise ValueError("Invalid private receipt")
    except RecursionError as exc:
        raise ValueError("Invalid private receipt") from exc
    return receipt["status"]
