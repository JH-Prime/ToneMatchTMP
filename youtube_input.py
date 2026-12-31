"""A single authorized YouTube video as a temporary local audio source."""
from __future__ import annotations

from hashlib import file_digest
from http.client import HTTPException
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import time
from urllib.parse import parse_qs, urlsplit
from urllib.request import urlopen
from uuid import uuid4
import zipfile

YTDLP = ("https://github.com/yt-dlp/yt-dlp/releases/download/2026.12.12/yt-dlp.exe",
         23676803, "4ecf269cf8d492df9a1e5c8b52658a2b531bb18cb7739045229707fa3d8c76b6")
DENO = ("https://github.com/denoland/deno/releases/download/v2.9.9/deno-x86_64-pc-windows-msvc.zip",
        44360302, "efdeb5d780faba02b4af2dddaaae6b360c188f97f0e43774df56e0240b7aeade")
DENO_EXE = (101419296, "0c4af03c7512cd49fb3133539a75d4df13359ea4dc60fbf0029c8303ec061b88")
MAX_BYTES = 256 * 1024 * 1024
CONSENT = "youtube-v1-2026.12.12-2.9.9"
HOSTS = {"youtube.com", "www.youtube.com", "music.youtube.com", "m.youtube.com", "youtu.be"}


class LinkError(ValueError):
    """Only localized, non-sensitive messages cross the UI boundary."""


def _message(lang, ko, en):
    return ko if lang == "ko" else en


def _require_link_support(lang):
    if sys.platform == "darwin":
        from i18n import tr
        raise LinkError(tr("error.mac_links", lang))


def parse_link(text, lang="ko"):
    """Normalize the video ID and optional starting second. Drop all other URL data."""
    _require_link_support(lang)
    bad = LinkError(_message(lang, "YouTube 동영상 한 개의 주소와 시작 시간을 확인하세요.",
                             "Check the link and start time for one YouTube video."))
    if len(text) > 2048 or re.search(r"[\s\\\x00-\x1f\x7f]", text):
        raise bad
    try:
        parts = urlsplit(text if "://" in text else "https://" + text)
        params = parse_qs(parts.query, keep_blank_values=True, max_num_fields=50)
        if parts.fragment.startswith("t=") and "t" not in params:
            params["t"] = [parts.fragment[2:]]
    except ValueError:
        raise bad from None
    host = parts.netloc.lower()
    if parts.scheme not in ("https", "http") or host not in HOSTS:
        raise bad
    if host == "youtu.be":
        video = parts.path.removeprefix("/")
    elif parts.path == "/watch" and len(params.get("v", [])) == 1:
        video = params["v"][0]
    elif parts.path.startswith(("/shorts/", "/embed/", "/live/")):
        video = parts.path.split("/", 2)[2]
    else:
        raise bad
    if not re.fullmatch(r"[A-Za-z0-9_-]{11}", video):
        raise bad
    stamp = params.get("t", params.get("start", ["0"]))[0]
    match = re.fullmatch(r"(?:(\d{1,3})h)?(?:(\d{1,4})m)?(?:(\d{1,6})s?)?", stamp)
    if not match or not stamp:
        raise bad
    h, m, s = (int(n or 0) for n in match.groups())
    return "https://www.youtube.com/watch?v=" + video, h * 3600 + m * 60 + s


def is_link(text):
    return text.lower().startswith(("https://", "http://")) or ("/" in text and text.partition("/")[0].lower() in HOSTS)


def consent_recorded(root):
    try:
        return (root / CONSENT / "accepted").is_file()
    except OSError:
        return False


def _check(cancel, lang):
    if cancel():
        raise LinkError(_message(lang, "분석을 취소했습니다.", "Analysis cancelled."))


def _valid(path, size, expected):
    if path.is_symlink() or not path.is_file() or path.stat().st_size != size:
        return False
    with path.open("rb") as f:
        return file_digest(f, "sha256").hexdigest() == expected


def _fetch(asset, target, cancel, lang):
    url, size, expected = asset
    deadline = time.monotonic() + 240
    with urlopen(url, timeout=15) as response, target.open("xb") as output:
        total = 0
        while True:
            _check(cancel, lang)
            block = response.read(256 * 1024)
            if not block:
                break
            total += len(block)
            if total > size or time.monotonic() >= deadline:
                raise OSError("Unexpected transfer")
            output.write(block)
    if not _valid(target, size, expected):
        raise OSError("Invalid tool")


def prepare_tools(root, approved, cancel, lang):
    """Pin both archive and executable. Never run a partial or unverified download."""
    _require_link_support(lang)
    if not approved and not consent_recorded(root):
        raise LinkError(_message(lang, "링크 분석 도구 사용에 먼저 동의하세요.", "Confirm the link tools first."))
    _check(cancel, lang)
    tools = root / CONSENT
    try:
        tools.mkdir(parents=True, exist_ok=True)
        with TemporaryDirectory(dir=tools) as staging:
            for name, asset, check in (("yt-dlp.exe", YTDLP, YTDLP[1:]), ("deno.exe", DENO, DENO_EXE)):
                target = tools / name
                if _valid(target, *check):
                    continue
                tmp = Path(staging) / name
                if name == "deno.exe":
                    archive = Path(staging) / "tool.zip"
                    _fetch(asset, archive, cancel, lang)
                    with zipfile.ZipFile(archive) as z:
                        if z.namelist() != [name] or z.getinfo(name).file_size != check[0]:
                            raise OSError("Invalid archive")
                        with z.open(name) as source, tmp.open("xb") as output:
                            shutil.copyfileobj(source, output)
                else:
                    _fetch(asset, tmp, cancel, lang)
                _check(cancel, lang)
                if not _valid(tmp, *check):
                    raise OSError("Invalid tool")
                tmp.replace(target)
        if not consent_recorded(root):
            (tools / "accepted").touch(exist_ok=True)
        return tools
    except (OSError, zipfile.BadZipFile, HTTPException):
        raise LinkError(_message(lang, "분석 도구를 받거나 검증하지 못했습니다. 인터넷 연결과 저장 공간을 확인하세요.",
                                 "Could not download or verify the tools. Check network and free space.")) from None


def command(tools, link):
    url, _ = parse_link(link)
    return [str(tools / "yt-dlp.exe"), "--ignore-config", "--no-plugin-dirs", "--no-remote-components",
            "--no-js-runtimes", "--js-runtimes", "deno:" + str(tools / "deno.exe"),
            "--no-cookies", "--no-cookies-from-browser", "--no-cache-dir", "--no-playlist",
            "--xff", "never", "--no-update", "--no-exec", "--no-overwrites", "--fixup", "never",
            "--match-filters", "!is_live", "--max-filesize", str(MAX_BYTES),
            "--socket-timeout", "15", "--retries", "1", "--extractor-retries", "1",
            "--no-progress", "--quiet", "--no-warnings",
            "-f", "bestaudio[protocol=https][ext=m4a]/bestaudio[protocol=https][ext=webm]",
            "-o", "track.%(ext)s", "--", url]


def _stop(process):
    """The Windows single-file launcher may own a worker and a Deno child."""
    if process.poll() is not None:
        return
    try:
        subprocess.run([str(Path(os.environ["SystemRoot"]) / "System32/taskkill.exe"),
                        "/PID", str(process.pid), "/T", "/F"], timeout=8, check=False,
                       creationflags=subprocess.CREATE_NO_WINDOW, capture_output=True)
    except (OSError, subprocess.TimeoutExpired):
        pass
    if process.poll() is None:
        process.kill()
    process.wait(timeout=8)


def _download(tools, folder, url, cancel, lang):
    env = {key: os.environ[key] for key in ("SystemRoot", "WINDIR", "TEMP", "TMP", "LOCALAPPDATA",
                                           "USERPROFILE", "APPDATA") if key in os.environ}
    env.update(PATH=str(Path(env["SystemRoot"]) / "System32"), PYINSTALLER_RESET_ENVIRONMENT="1",
               DENO_NO_UPDATE_CHECK="1", DENO_DIR=str(folder / "deno-cache"), NO_COLOR="1")
    _check(cancel, lang)
    process = subprocess.Popen(command(tools, url), cwd=folder, env=env, stdin=subprocess.DEVNULL,
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                               creationflags=subprocess.CREATE_NO_WINDOW)
    deadline = time.monotonic() + 600
    try:
        while process.poll() is None:
            _check(cancel, lang)
            if time.monotonic() >= deadline:
                raise LinkError(_message(lang, "음원을 받는 시간이 초과됐습니다.", "Audio request timed out."))
            try:
                size = sum(p.stat().st_size for p in folder.glob("track.*") if p.is_file())
            except FileNotFoundError:  # .part was renamed while the directory was being scanned
                continue
            if size > MAX_BYTES:
                raise LinkError(_message(lang, "음원은 256 MiB 이하여야 합니다.", "Audio limit is 256 MiB."))
            time.sleep(.15)
    finally:
        _stop(process)
    _check(cancel, lang)
    files = [p for p in folder.glob("track.*") if p.name in ("track.m4a", "track.webm")]
    if (process.returncode or len(files) != 1 or not files[0].is_file() or files[0].is_symlink()
            or not 0 < files[0].stat().st_size <= MAX_BYTES):
        raise LinkError(_message(lang, "오디오를 가져오지 못했습니다. 공개 여부·접근 제한·파일 크기를 확인하세요. "
                                 "라이브나 로그인이 필요한 영상은 지원하지 않습니다. 원본 파일로도 분석할 수 있습니다.",
                                 "Audio unavailable. Check access, size or network. Live or sign-in-only videos "
                                 "are unsupported. You can use a local file instead."))
    return files[0]


def fetch_audio(link, root, approved, cancel, progress, lang):
    """Return one temporary media file. The analysis session owns its lifetime."""
    url, _ = parse_link(link, lang)
    progress(2, _message(lang, "링크 분석 도구 준비 및 검증 중", "Preparing and checking link tools"))
    tools = prepare_tools(root, approved, cancel, lang)
    progress(3, _message(lang, "YouTube 오디오 받는 중", "Retrieving YouTube audio"))
    try:
        with TemporaryDirectory(dir=root) as tmp:
            path = _download(tools, Path(tmp), url, cancel, lang)
            _check(cancel, lang)
            target = root / ("audio-" + uuid4().hex + path.suffix)
            path.rename(target)
            return target
    except (OSError, subprocess.SubprocessError):
        raise LinkError(_message(lang, "오디오 저장에 실패했습니다. 연결과 디스크 공간을 확인하세요.",
                                 "Could not save audio. Check connection and disk space.")) from None
