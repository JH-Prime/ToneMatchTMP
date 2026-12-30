"""Opt-in TONE3000 Tone2Vec search. No catalog, credentials or recordings are cached."""
from dataclasses import dataclass, field
import http.client
import io
import json
import math
import os
from pathlib import Path
import re
import time
from urllib.parse import urlencode, urlsplit
import wave

import numpy as np


SITE = "https://www.tone3000.com"
ACTIVATE = SITE + "/activate"
_RATE = 48000
_RESPONSE_LIMIT = 512 * 1024


class MatchError(Exception):
    """Safe error codes only. Never include provider bodies, file names or URLs."""


def client_id():
    """Public OAuth identifier, configured only by an operator ready to enable the API."""
    key = os.environ.get("TONEMATCH_TONE3000_CLIENT_ID", "").strip()
    if re.fullmatch(r"[A-Za-z0-9_-]{8,160}", key) and not key.lower().startswith(("t3k_cs_", "sk_")):
        return key
    return ""


def bounds(start, end):
    try:
        start, end = float(start), float(end)
        if math.isfinite(start) and math.isfinite(end) and 0 <= start and 2 <= end - start <= 30:
            return start, end
    except (TypeError, ValueError, OverflowError):
        pass
    raise MatchError("range")


def excerpt(path, start, end):
    """Read only the chosen section. Re-encode to drop tags, original channels and paths."""
    import soundfile as sf
    from scipy.signal import resample_poly

    start, end = bounds(start, end)
    try:
        source = Path(path)
        if source.suffix.lower() not in {".wav", ".flac", ".mp3", ".ogg", ".aif", ".aiff"}:
            raise MatchError("audio")
        if source.drive.startswith("\\\\") or not source.is_file():
            raise MatchError("audio")
        with sf.SoundFile(str(source)) as audio:
            rate = audio.samplerate
            if not 8000 <= rate <= 192000 or audio.channels not in (1, 2):
                raise MatchError("audio")
            first, last = round(start * rate), round(end * rate)
            if first >= len(audio):
                raise MatchError("range")
            audio.seek(first)
            data = audio.read(last - first, dtype="float32", always_2d=True)
    except (OSError, TypeError, ValueError, RuntimeError, OverflowError):
        raise MatchError("audio") from None
    if len(data) < rate * 2:
        raise MatchError("range")
    if not np.isfinite(data).all():
        raise MatchError("audio")
    mono = data.mean(axis=1)
    if rate != _RATE:
        divisor = math.gcd(_RATE, rate)
        mono = resample_poly(mono, _RATE // divisor, rate // divisor)
    peak = float(np.max(np.abs(mono)))
    if not math.isfinite(peak) or peak < 1e-6:
        raise MatchError("audio")
    output = io.BytesIO()
    sf.write(output, mono[:30 * _RATE] / max(1.0, peak), _RATE, format="WAV", subtype="PCM_24")
    return output.getvalue()


@dataclass(frozen=True)
class Account:
    name: str
    token: str = field(repr=False)
    expires: float


@dataclass(frozen=True)
class Result:
    title: str
    model: str
    creator: str
    license: str
    gear: str
    url: str


def _request(method, host, target, headers, body=None):
    """Do not follow redirects or carry authorization into an upload request."""
    connection = http.client.HTTPSConnection(host, timeout=25)
    try:
        connection.request(method, target, body, headers)
        response = connection.getresponse()
        raw = response.read(_RESPONSE_LIMIT + 1)
        if len(raw) > _RESPONSE_LIMIT:
            raise MatchError("response")
        return response.status, raw
    except (http.client.HTTPException, OSError, ValueError):
        raise MatchError("network") from None
    finally:
        connection.close()


def _api(resource, payload=None, token=None):
    headers = {"Accept": "application/json"}
    if token:
        headers["Authorization"] = "Bearer " + token
    body = None
    if payload is not None:
        if resource.startswith("oauth/"):
            headers["Content-Type"] = "application/x-www-form-urlencoded"
            body = urlencode(payload).encode("ascii")
        else:
            headers["Content-Type"] = "application/json"
            body = json.dumps(payload, allow_nan=False).encode("utf8")
    status, raw = _request("GET" if body is None else "POST", "www.tone3000.com",
                           "/api/v1/" + resource, headers, body)
    if status in (401, 403, 422, 429, 503):
        raise MatchError({401: "expired", 403: "denied", 422: "audio", 429: "busy", 503: "busy"}[status])
    try:
        result = json.loads(raw)
    except (ValueError, RecursionError):
        raise MatchError("response") from None
    if not isinstance(result, dict):
        raise MatchError("response")
    if status == 400 and resource == "oauth/token":
        error = result.get("error")
        if error in ("authorization_pending", "slow_down"):
            return {"error": error}
        raise MatchError("denied" if error == "access_denied" else "expired")
    if not 200 <= status < 300:
        raise MatchError("network")
    return result


def _clean(value, limit=256):
    if not isinstance(value, str) or not value.strip() or len(value) > limit or not value.isprintable():
        raise MatchError("response")
    return value


def _seconds(value, maximum):
    if type(value) is not int or not 0 < value <= maximum:
        raise MatchError("response")
    return value


def _check(cancel):
    if cancel.is_set():
        raise MatchError("cancelled")


def login(show_code, cancel):
    """Device grant for the local app without a redirect listener. Session ends at close."""
    key = client_id()
    if not key:
        raise MatchError("configuration")
    _check(cancel)
    data = _api("oauth/device_authorization", {"client_id": key})
    if data.get("verification_uri") != ACTIVATE:
        raise MatchError("response")
    code = _clean(data.get("user_code"), 24)
    if not re.fullmatch(r"[A-Za-z0-9-]+", code):
        raise MatchError("response")
    body = {"client_id": key, "device_code": _clean(data.get("device_code"), 2048),
            "grant_type": "urn:ietf:params:oauth:grant-type:device_code"}
    deadline = time.monotonic() + _seconds(data.get("expires_in"), 1800)
    interval = _seconds(data.get("interval", 5), 120)
    _check(cancel)
    show_code(code)
    while time.monotonic() < deadline:
        if cancel.wait(min(interval, max(0, deadline - time.monotonic()))):
            raise MatchError("cancelled")
        if time.monotonic() >= deadline:
            break
        result = _api("oauth/token", body)
        if result.get("error") == "slow_down":
            interval += 5
            continue
        if result.get("error") == "authorization_pending":
            continue
        token = _clean(result.get("access_token"), 8192)
        expires = time.monotonic() + _seconds(result.get("expires_in"), 31536000)
        _check(cancel)
        user = _api("user", token=token)
        return Account(_clean(user.get("username"), 120), token, expires)
    raise MatchError("expired")


def _destination(url):
    try:
        parts = urlsplit(_clean(url, 16384))
        if (parts.scheme == "https" and parts.hostname and parts.port in (None, 443)
                and not parts.username and "@" not in parts.netloc and not parts.fragment
                and re.fullmatch(r"[A-Za-z0-9.-]+", parts.hostname) and parts.path.startswith("/")):
            return parts
    except ValueError:
        pass
    raise MatchError("response")


def _put(upload, wav):
    dest = _destination(upload.get("url"))
    if upload.get("method") != "PUT" or not (
        dest.hostname in ("tone3000.com", "storage.googleapis.com")
        or dest.hostname.endswith((".tone3000.com", ".amazonaws.com", ".r2.cloudflarestorage.com",
                                    ".storage.googleapis.com", ".blob.core.windows.net", ".supabase.co"))
    ):
        raise MatchError("response")
    headers = upload.get("headers")
    if not isinstance(headers, dict) or len(headers) > 24:
        raise MatchError("response")
    for key, value in headers.items():
        if not re.fullmatch(r"content-(type|length|md5|disposition)|x-(amz|goog|ms)-[a-z0-9-]+", key.lower()):
            raise MatchError("response")
        if key.lower() == "content-length" and str(len(wav)) != value:
            raise MatchError("response")
        _clean(value, 4096)
    target = dest.path + ("?" + dest.query if dest.query else "")
    status, _ = _request("PUT", dest.hostname, target, headers, wav)
    if not 200 <= status < 300:
        raise MatchError("network")


def _result(row):
    if not isinstance(row, dict) or not isinstance(row.get("tone"), dict) or not isinstance(row.get("model"), dict):
        raise MatchError("response")
    tone = row["tone"]
    if not isinstance(tone.get("user"), dict):
        raise MatchError("response")
    dest = _destination(tone.get("url"))
    if dest.hostname not in ("www.tone3000.com", "tone3000.com") or not dest.path.startswith("/tones/"):
        raise MatchError("response")
    # Do not expose share tokens in browser history or application state.
    return Result(_clean(tone.get("title")), _clean(row["model"].get("name")),
                  _clean(tone["user"].get("username")), _clean(tone.get("license")),
                  _clean(tone.get("gear")), SITE + dest.path)


def search(account, wav, *, consent, cancel):
    """Upload exactly the confirmed encoded bytes once. Never silently retry."""
    if consent is not True:
        raise MatchError("permission")
    if not account or time.monotonic() >= account.expires:
        raise MatchError("expired")
    _check(cancel)
    if not isinstance(wav, bytes) or len(wav) > 30 * 3 * _RATE + 44:
        raise MatchError("audio")
    try:
        with wave.open(io.BytesIO(wav)) as clip:
            if ((clip.getnchannels(), clip.getsampwidth(), clip.getframerate()) != (1, 3, _RATE)
                    or not 2 * _RATE <= clip.getnframes() <= 30 * _RATE
                    or len(wav) != clip.getnframes() * 3 + 44):
                raise MatchError("audio")
    except (wave.Error, EOFError):
        raise MatchError("audio") from None
    upload = _api("uploads", {"kind": "audio", "filename": "guitar.wav", "size_bytes": len(wav)}, account.token)
    upload_id = _clean(upload.get("upload_id"), 1024)
    _check(cancel)
    _put(upload, wav)
    _check(cancel)
    result = _api("embeddings", {"audio": {"upload_id": upload_id}}, account.token)
    vector = result.get("embedding")
    if (not isinstance(vector, list) or len(vector) != 128
            or not all(type(x) in (float, int) and -1.001 <= x <= 1.001 for x in vector)):
        raise MatchError("response")
    _check(cancel)
    matches = _api("models/similar", {"embedding": vector, "limit": 5, "gear": ["amp", "amp-cab"]},
                   account.token).get("data")
    if not isinstance(matches, list) or len(matches) > 5:
        raise MatchError("response")
    return [_result(row) for row in matches]
