"""Local cabinet response comparison and manual Quad Cortex Neural Capture offsets."""
from __future__ import annotations

from collections.abc import Mapping
from contextlib import nullcontext
from dataclasses import dataclass
import hashlib
import io
import tempfile
import math
import os
from pathlib import Path, PurePosixPath
import stat
import zipfile
import zlib

import numpy as np
import soundfile as sf


# The display limits are conservative suggestions, not the device's full knob ranges.
MAX_TRIM = 3.0
MAX_SECONDS = 20
MAX_ENTRIES = 12_000
MAX_IR_BYTES = 2 * 1024**2
MAX_LIBRARY_BYTES = 1024**3
_EDGES = np.geomspace(90, 8400, 21)


def capture_adjustments(features):
    """Suggest small changes from neutral on an already similar Neural Capture.

    The level of a processed file says little about playback loudness on the
    player's rig. Keep Volume at unity and let the player level-match by ear.
    """
    def centered(name):
        value = features.get(name) if isinstance(features, Mapping) else getattr(features, name, None)
        if not isinstance(value, (int, float, np.integer, np.floating)):
            return 0.0
        if isinstance(value, (float, np.floating)) and not math.isfinite(value):
            return 0.0
        return 2 * float(min(1, max(0, value))) - 1

    low = centered("body")
    high = centered("brightness")
    offsets = {
        "Gain": 2.5 * centered("saturation") + 0.5 * centered("compression"),
        "Bass": 2 * low,
        "Mid": -0.75 * (low + high),
        "Treble": 2 * high,
        "Volume": 0.0,
    }
    return {name: round(value * 2) / 2 for name, value in offsets.items()}


@dataclass(frozen=True)
class Match:
    name: str
    rate: int
    distance_db: float
    digest: bytes


@dataclass(frozen=True)
class Comparison:
    matches: tuple[Match, ...]
    analyzed: int
    skipped: int


class ScanCancelled(Exception):
    pass


def _profile(power, rate, fft_size):
    """Mean power per FFT bin in each log band, independent of overall level."""
    edges = np.ceil(_EDGES * fft_size / rate).astype(int)
    energy = np.add.reduceat(power[:edges[-1]], edges[:-1]) / np.diff(edges)
    peak = float(energy.max())
    if peak <= 0 or not np.isfinite(peak):
        raise ValueError("No energy in the guitar bands")
    db = 10 * np.log10(np.maximum(energy / peak, 1e-6))
    return db - db.mean()


def guitar_profile(stereo, rate):
    """Use a bounded set of overlapping windows, retaining out-of-phase stereo."""
    if not 18000 <= rate <= 192000 or stereo.ndim != 2 or stereo.shape[1] not in (1, 2):
        raise ValueError("Unsupported guitar format")
    # Keep several FFT bins even in the lowest band on high-rate recordings.
    length = max(4096, 1 << math.ceil(math.log2(rate / 12)))
    if len(stereo) < length or not np.isfinite(stereo).all() or np.max(np.abs(stereo)) < 1e-5:
        raise ValueError("No guitar signal")
    frames = np.lib.stride_tricks.sliding_window_view(stereo, length, axis=0)[::length // 2]
    if len(frames) > 128:
        frames = frames[np.linspace(0, len(frames) - 1, 128, dtype=int)]
    spectra = np.fft.rfft(frames * np.hanning(length), axis=-1)
    return _profile(np.mean(np.abs(spectra) ** 2, axis=(0, 1)), rate, length)


def read_guitar(path, start=0.0, end=0.0):
    """Read at most 20 seconds of a local mono/stereo performance, without playback."""
    from scipy.signal import resample_poly
    from engine import SAMPLE_RATE

    audio, rate = _read_clip(path, start, end)
    factor = math.gcd(rate, SAMPLE_RATE)
    if rate != SAMPLE_RATE:
        audio = resample_poly(audio, SAMPLE_RATE // factor, rate // factor, axis=0)
    if audio.shape[1] == 1:
        audio = np.repeat(audio, 2, axis=1)
    return audio, SAMPLE_RATE


def _read_clip(path, start, end):
    """Retain original rate and channels for the WAV export."""
    if not (math.isfinite(start) and math.isfinite(end) and start >= 0 and (end == 0 or end > start)):
        raise ValueError("Invalid excerpt")
    path = Path(path)
    if not path.is_file():
        raise ValueError("Missing guitar file")
    with sf.SoundFile(path) as source:
        rate = source.samplerate
        if not 18000 <= rate <= 192000 or source.channels not in (1, 2):
            raise ValueError("Unsupported channel count or rate")
        if start >= len(source) / rate:
            raise ValueError("Start outside recording")
        source.seek(round(rate * start))
        duration = min(MAX_SECONDS, end - start) if end else MAX_SECONDS
        audio = source.read(round(rate * duration), dtype="float32", always_2d=True)
    if len(audio) < 2 * rate or not np.isfinite(audio).all() or not 1e-5 <= np.max(np.abs(audio)) <= 100:
        raise ValueError("Choose at least two seconds of audible guitar")
    return audio, rate


def _read_ir(data):
    """Some .wav cabinet libraries include AIFF data. Check the actual container."""
    if (len(data) > MAX_IR_BYTES or (data[:4], data[8:12]) not in {
            (b"RIFF", b"WAVE"), (b"FORM", b"AIFF"), (b"FORM", b"AIFC")}):
        raise ValueError("Expected a small WAV or AIFF impulse")
    with sf.SoundFile(io.BytesIO(data)) as source:
        rate = source.samplerate
        if (not 18000 <= rate <= 192000 or source.channels not in (1, 2)
                or not 16 <= len(source) <= rate * 3
                or source.subtype not in {"PCM_16", "PCM_24", "PCM_32", "FLOAT", "DOUBLE"}):
            raise ValueError("Unsupported IR format")
        samples = source.read(always_2d=True)
    if not np.isfinite(samples).all() or not 1e-7 <= np.max(np.abs(samples)) <= 1e6:
        raise ValueError("Empty impulse")
    return samples, rate


def _ir_profile(data):
    samples, rate = _read_ir(data)
    peak = np.argmax(np.abs(samples)) // samples.shape[1]
    start = max(0, peak - round(rate * 0.003))
    length = 1 << math.ceil(math.log2(rate * 0.12))
    spectrum = np.fft.rfft(samples[start:start + round(rate * 0.12)], n=length, axis=0)
    return _profile(np.mean(np.abs(spectrum) ** 2, axis=1), rate, length), rate


def _check_cancelled(cancelled):
    if cancelled():
        raise ScanCancelled()


def _folder_entries(folder, cancelled):
    """Do not walk into links or Windows junctions inside a selected library."""
    pending = [folder]
    count = 0
    while pending:
        with os.scandir(pending.pop()) as entries:
            for entry in entries:
                _check_cancelled(cancelled)
                count += 1
                if count > MAX_ENTRIES:
                    raise ValueError("Library too large")
                if entry.is_symlink() or os.path.isjunction(entry.path):
                    continue
                if entry.is_dir(follow_symlinks=False):
                    pending.append(Path(entry.path))
                elif entry.name.lower().endswith((".wav", ".aif", ".aiff")) and entry.is_file(follow_symlinks=False):
                    path = Path(entry.path)
                    yield path.relative_to(folder).as_posix(), path.stat().st_size, path


def _zip_entries(archive, cancelled):
    entries = archive.infolist()
    if len(entries) > MAX_ENTRIES:
        raise ValueError("Archive has too many entries")
    for entry in entries:
        _check_cancelled(cancelled)
        name = entry.filename.replace("\\", "/")
        if not name.lower().endswith((".wav", ".aif", ".aiff")):
            continue
        if (entry.flag_bits & 1 or entry.compress_type not in (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED)
                or stat.S_ISLNK(entry.external_attr >> 16) or name.startswith("/")
                or ":" in name or ".." in PurePosixPath(name).parts or not name.isprintable()):
            yield name, 0, entry
        else:
            yield name, entry.file_size, entry


def _distance(a, b):
    return float(np.sqrt(np.mean((a - b) ** 2)))


def compare_library(library, target, *, cancelled=lambda: False, progress=None):
    """Rank local responses by spectral shape. No archive member is extracted."""
    library = Path(library)
    if target.shape != (len(_EDGES) - 1,) or not np.isfinite(target).all():
        raise ValueError("Invalid guitar profile")
    candidates = []
    skipped = 0
    total_bytes = 0

    _check_cancelled(cancelled)
    folder = library.is_dir()
    if not folder and library.stat().st_size > MAX_LIBRARY_BYTES:
        raise ValueError("Archive too large")
    with nullcontext() if folder else zipfile.ZipFile(library) as archive:
        entries = _folder_entries(library, cancelled) if folder else _zip_entries(archive, cancelled)
        for index, (name, size, item) in enumerate(entries, 1):
            if progress and index % 50 == 0:
                progress(index)
            if not 0 < size <= MAX_IR_BYTES:
                skipped += 1
                continue
            total_bytes += size
            if total_bytes > MAX_LIBRARY_BYTES:
                raise ValueError("Library exceeds the uncompressed byte limit")
            try:
                with item.open("rb") if folder else archive.open(item) as stream:
                    data = stream.read(size + 1)
                if len(data) != size:
                    raise ValueError("Unexpected file size")
                profile, rate = _ir_profile(data)
            except (ValueError, OSError, EOFError, sf.SoundFileError, zipfile.BadZipFile, zlib.error):
                skipped += 1
                continue
            candidates.append((Match(name, rate, _distance(profile, target), hashlib.sha256(data).digest()), profile))

    _check_cancelled(cancelled)
    # Common libraries repeat each cabinet at several sample rates. Keep the
    # closest version of almost identical responses and show varied choices.
    selected = []
    for item, profile in sorted(candidates, key=lambda v: (v[0].distance_db, v[0].name)):
        if not any(_distance(profile, previous) < 0.35 for _, previous in selected):
            selected.append((item, profile))
            if len(selected) == 5:
                break
    return Comparison(tuple(item for item, _ in selected), len(candidates), skipped)


def clip_identity(path):
    state = Path(path).stat()
    return state.st_dev, state.st_ino, state.st_size, state.st_mtime_ns


def _load_match(library, match, cancelled):
    """Use the original entry object and verify its bytes, even for duplicate ZIP names."""
    library = Path(library)
    folder = library.is_dir()
    if not folder and library.stat().st_size > MAX_LIBRARY_BYTES:
        raise ValueError("Archive too large")
    with nullcontext() if folder else zipfile.ZipFile(library) as archive:
        entries = _folder_entries(library, cancelled) if folder else _zip_entries(archive, cancelled)
        budget = MAX_LIBRARY_BYTES
        for name, size, item in entries:
            if name != match.name or not 0 < size <= MAX_IR_BYTES:
                continue
            budget -= size
            if budget < 0:
                break
            with item.open("rb") if folder else archive.open(item) as stream:
                data = stream.read(size + 1)
            if len(data) == size and hashlib.sha256(data).digest() == match.digest:
                return _read_ir(data)
    raise ValueError("IR changed. Analyze again.")


def apply_ir(path, start, end, identity, library, match, destination, *, cancelled=lambda: False):
    """Write the selected guitar segment with cabinet response and full decay, without playback."""
    from scipy.signal import oaconvolve, resample_poly
    from stem_removal import _commit_new_output, _normalized_paths

    _check_cancelled(cancelled)
    source, target = _normalized_paths(path, destination, "en")
    if clip_identity(source) != identity:
        raise ValueError("Guitar file changed. Analyze again.")
    clip, rate = _read_clip(source, start, end)
    if clip_identity(source) != identity:
        raise ValueError("Guitar file changed while reading.")
    ir, ir_rate = _load_match(library, match, cancelled)
    if ir_rate != rate:
        factor = math.gcd(ir_rate, rate)
        ir = resample_poly(ir, rate // factor, ir_rate // factor, axis=0) * (ir_rate / rate)
    _check_cancelled(cancelled)
    # Only convolve along time. Mono IRs apply to both inputs and stereo IRs widen a mono DI.
    wet = oaconvolve(clip, ir.astype("float32"), mode="full", axes=0)
    peak = float(np.max(np.abs(wet)))
    if not math.isfinite(peak) or peak <= 0:
        raise ValueError("Invalid IR output")
    # One common trim preserves the stereo balance and never boosts a quiet source.
    wet *= min(1.0, min(0.95, float(np.max(np.abs(clip)))) / peak)
    _check_cancelled(cancelled)
    with tempfile.NamedTemporaryFile(dir=target.parent, prefix=".ir-", suffix=".wav", delete=False) as stream:
        partial = Path(stream.name)
    try:
        sf.write(partial, wet, rate, format="WAV", subtype="PCM_24")
        _check_cancelled(cancelled)
        _commit_new_output(partial, target, "en")
    finally:
        partial.unlink(missing_ok=True)
