"""Run the optional Sonic Annotator 1.7 and NNLS Chordino Windows tools on local PCM.

Sonic Annotator (sonic-visualiser/sonic-annotator) includes COPYING.txt and notices.
The NNLS Chroma plugin by Matthias Mauch and colleagues (c4dm/nnls-chroma) is
provided by the jotapemj/nnls-chroma-win64 build. Both upstream projects use GPL.
Only their pinned upstream downloads are needed. Audio stays on this computer.
"""

import csv
import hashlib
import io
import math
import os
from pathlib import Path
import subprocess
import tempfile
import time
import zipfile

import numpy as np


_HOST = (
    "sonic-annotator-1.7-win64.zip",
    "https://github.com/sonic-visualiser/sonic-annotator/releases/download/sonic-annotator-1.7/sonic-annotator-1.7-win64.zip",
    "c40717e029210cf1e1c97bc7dadea00cf4386327e67fdf9ca66027a91ea26693", 6618013,
)
_PLUGIN = (
    "nnls-chroma.dll",
    "https://github.com/jotapemj/nnls-chroma-win64/releases/download/v1.1-win64/nnls-chroma.dll",
    "ba0f3b35dcc77d5d48b65d72794e37a0dc1f97aa953e9e1dfdcca7bc27d22ad9", 2825607,
)
_HOST_FILES = (
    "CHANGELOG.txt", "CITATION.txt", "COPYING.txt", "README.txt", "libsndfile-1.dll",
    "msvcp140.dll", "Qt6Core.dll", "Qt6Network.dll", "Qt6Test.dll", "Qt6Xml.dll",
    "sonic-annotator.exe", "vcruntime140.dll", "vcruntime140_1.dll",
)


def _check_cancelled(check):
    """Propagate cancellation under the shared optional-engine contract."""
    if check and check():
        raise InterruptedError("Chord analysis cancelled")


def _pinned_bytes(path, asset):
    """Read the exact bytes that will be staged, including on an offline cache hit."""
    name, _, checksum, size = asset
    with Path(path).open("rb") as stream:
        data = stream.read(size + 1)
    if len(data) != size or hashlib.sha256(data).hexdigest() != checksum:
        raise RuntimeError(f"Chordino component failed verification: {name}")
    return data


def _stage_runtime(directory, cancel_requested):
    """Assemble the pinned components inside this job's private directory."""
    from chord_assets import cached_download

    archive = cached_download(*_HOST, cancel_requested=cancel_requested)
    plugin = cached_download(*_PLUGIN, cancel_requested=cancel_requested)
    _check_cancelled(cancel_requested)
    staging = directory / "staging"
    staging.mkdir()
    with zipfile.ZipFile(io.BytesIO(_pinned_bytes(archive, _HOST))) as package:
        prefix = "sonic-annotator-win64/"
        if sorted(package.namelist()) != sorted(prefix + name for name in _HOST_FILES):
            raise RuntimeError("Unexpected contents in the Sonic Annotator package")
        for name in _HOST_FILES:
            _check_cancelled(cancel_requested)
            (staging / name).write_bytes(package.read(prefix + name))
    plugins = staging / "plugins"
    plugins.mkdir()
    (plugins / "nnls-chroma.dll").write_bytes(_pinned_bytes(plugin, _PLUGIN))
    _check_cancelled(cancel_requested)
    runtime = directory / "runtime"
    staging.rename(runtime)
    return runtime


def _read_events(lines, duration):
    """Convert change timestamps to continuous local-time intervals, retaining gaps as unknown."""
    events = []
    current_start = 0.0
    current_label = "?"
    previous = 0.0
    saw_change = False
    for row in csv.reader(lines):
        if not row:
            continue
        if len(row) not in (2, 3):
            raise RuntimeError("Malformed Chordino output")
        try:
            timestamp = float(row[-2])
        except ValueError as exc:
            raise RuntimeError("Invalid Chordino timestamp") from exc
        label = row[-1].strip()
        if not math.isfinite(timestamp) or timestamp < previous or not label:
            raise RuntimeError("Invalid Chordino change")
        previous = timestamp
        saw_change = True
        timestamp = min(timestamp, duration)
        label = "?" if label == "N" else label
        if label != current_label:
            if events and timestamp == current_start and events[-1][2] == label:
                current_start, _, current_label = events.pop()
                continue
            if timestamp > current_start:
                events.append((current_start, timestamp, current_label))
            current_start, current_label = timestamp, label
    if not saw_change:
        raise RuntimeError("Chordino returned no chord changes")
    if current_start < duration:
        events.append((current_start, duration, current_label))
    return events


def _run_host(directory, runtime, duration, cancel_requested):
    """Poll the child without a visible console and reap it before temporary files are removed."""
    environment = dict(os.environ)
    for name in ("QT_PLUGIN_PATH", "QT_QPA_PLATFORM_PLUGIN_PATH"):
        environment.pop(name, None)
    environment["VAMP_PATH"] = str(runtime / "plugins")
    system_root = Path(os.environ["SystemRoot"])
    environment["PATH"] = os.pathsep.join(map(str, (runtime, system_root / "System32", system_root)))
    command = [
        str(runtime / "sonic-annotator.exe"), "-d", "vamp:nnls-chroma:chordino:simplechord",
        str(directory / "input.wav"), "-w", "csv", "--csv-stdout",
    ]
    with (directory / "events.csv").open("w+b") as output, (directory / "errors.log").open("w+b") as errors:
        _check_cancelled(cancel_requested)
        process = subprocess.Popen(command, cwd=directory, env=environment, stdin=subprocess.DEVNULL,
                                   stdout=output, stderr=errors, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        try:
            deadline = time.monotonic() + max(120.0, 2 * duration)
            while process.poll() is None:
                _check_cancelled(cancel_requested)
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    raise TimeoutError("Chordino analysis timed out")
                try:
                    process.wait(timeout=min(.2, remaining))
                except subprocess.TimeoutExpired:
                    continue
            if process.returncode:
                errors.seek(max(0, errors.seek(0, os.SEEK_END) - 1024))
                message = errors.read().decode("utf-8", errors="replace").strip()
                raise RuntimeError(f"Chordino exited with code {process.returncode}. {message}")
            _check_cancelled(cancel_requested)
            output.seek(0)
            with io.TextIOWrapper(output, encoding="utf-8-sig", newline="") as lines:
                return _read_events(lines, duration)
        finally:
            if process.poll() is None:
                process.kill()
                process.wait()


def run_chordino(samples, sample_rate, cancel_requested=None):
    """Analyze local mono/stereo samples, returning (start seconds, end seconds, chord symbol)."""
    import soundfile as sf

    if os.name != "nt":
        raise RuntimeError("The optional Chordino runtime requires Windows")
    audio = np.asarray(samples)
    if (audio.ndim not in (1, 2) or (audio.ndim == 2 and audio.shape[1] not in (1, 2))
            or not len(audio) or audio.dtype.kind not in "fiu"
            or isinstance(sample_rate, bool) or not isinstance(sample_rate, (int, np.integer))
            or not 8000 <= sample_rate <= 192000 or len(audio) > sample_rate * 1200):
        raise ValueError("Invalid Chordino PCM or sample rate")
    _check_cancelled(cancel_requested)
    with tempfile.TemporaryDirectory(prefix="tonematch-chordino-") as temporary:
        directory = Path(temporary)
        channels = 1 if audio.ndim == 1 else audio.shape[1]
        with sf.SoundFile(directory / "input.wav", "w", samplerate=int(sample_rate),
                          channels=channels, format="WAV", subtype="FLOAT") as wave:
            for offset in range(0, len(audio), 65536):
                _check_cancelled(cancel_requested)
                chunk = np.asarray(audio[offset:offset + 65536], dtype=np.float32)
                if not np.all(np.isfinite(chunk)):
                    raise ValueError("Non-finite Chordino PCM")
                wave.write(chunk)
        runtime = _stage_runtime(directory, cancel_requested)
        return _run_host(directory, runtime, len(audio) / sample_rate, cancel_requested)
