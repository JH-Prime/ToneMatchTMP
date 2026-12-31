"""6개 분리음을 디스크에 보관하며 다시 추론하지 않는 믹서와 안전한 WAV 저장."""

from contextlib import ExitStack, contextmanager
import math
import os
import queue
from pathlib import Path
import shutil
import tempfile
import threading
import wave

import numpy as np

import youtube_input

from chord_methods import DEFAULT_METHOD
from i18n import tr
from separator import SEPARATOR_SAMPLE_RATE, SEPARATOR_STEMS, SeparationCancelled, separate_stem_chunks
from song_chords import ChordAnalysisCancelled, analyze_song_chords
from playback import WavPlayer
from stem_removal import MAX_REMOVAL_SECONDS, StemRemovalCancelled
from stem_removal import (_decode_input, _segment_request, _check_cancelled,
                          _normalized_paths, _commit_new_output)


class MixState:
    """UI와 재생 작업자가 일관된 불변 레벨 사본을 교환한다."""

    def __init__(self):
        """기본값은 모든 분리음의 원래 상대 레벨이다."""
        self._lock = threading.Lock()
        self._channels = {name: {"gain": 1.0, "mute": False, "solo": False} for name in SEPARATOR_STEMS}
        self._original = False

    def update(self, changes, *, original=None):
        """유효한 변경을 한 번에 적용하며 실패하면 이전 상태를 보존한다."""
        with self._lock:
            candidate = {name: dict(values) for name, values in self._channels.items()}
            for name, fields in changes.items():
                if name not in candidate or not isinstance(fields, dict) or set(fields) - {"gain", "mute", "solo"}:
                    raise ValueError("Invalid mixer channel")
                candidate[name].update(fields)
                gain = candidate[name]["gain"]
                if type(gain) not in (int, float) or not math.isfinite(gain) or not 0 <= gain <= 2:
                    raise ValueError("Gain must be between 0 and 2")
                if any(type(candidate[name][key]) is not bool for key in ("mute", "solo")):
                    raise ValueError("Mute/solo must be boolean")
            if original is not None and type(original) is not bool:
                raise ValueError("Original selection must be boolean")
            self._channels = candidate
            if original is not None:
                self._original = original

    def snapshot(self):
        """한 블록에 적용할 레벨과 원본 비교 선택을 일관되게 반환한다."""
        with self._lock:
            solo = any(item["solo"] for item in self._channels.values())
            gains = tuple(0.0 if item["mute"] or (solo and not item["solo"]) else item["gain"]
                          for item in self._channels.values())
            return gains, self._original

    def controls(self):
        """창을 다시 열 때 음소거·솔로 이전의 fader 값도 복원한다."""
        with self._lock:
            return {name: dict(values) for name, values in self._channels.items()}, self._original


class StemBank:
    """정렬된 float32 분리음과 공통 헤드룸을 소유하며 원본은 변경하지 않는다."""

    def __init__(self, source):
        """전용 임시 폴더만 소유하고 사용자 경로를 쓰기 대상으로 쓰지 않는다."""
        self.source = Path(source).resolve(strict=True)
        if not self.source.is_file():
            raise ValueError("Mixer source is not a file")
        self._identity = self._source_identity()
        self.link_url = None
        self._owns_media = False
        self._segment = None
        self._temporary = tempfile.TemporaryDirectory(prefix="tonematch-mixer-")
        self.directory = Path(self._temporary.name)
        self.original_path = self.directory / "original.wav"
        self.paths = {name: self.directory / (name + ".f32") for name in SEPARATOR_STEMS}
        self.frames = 0
        self.sample_rate = SEPARATOR_SAMPLE_RATE
        self.start_seconds = 0.0
        self.headroom = 1.0

    @classmethod
    def prepare(cls, source, start=0, end=0, *, compute="auto", language="ko",
                progress=None, cancel_requested=None):
        """한 번만 분리하고 조각별로 저장해 긴 곡의 메모리 사용을 제한한다."""
        start, duration = _segment_request(start, end)
        bank = cls(source)
        bank.start_seconds = start
        try:
            _decode_input(bank.source, bank.original_path, start, duration, progress, cancel_requested, language)
            with bank.capture(start, end, compute, cancel_requested, language) as consume:
                bank.separation_info = separate_stem_chunks(
                    bank.original_path, SEPARATOR_STEMS, consume, progress, cancel_requested, language, compute)
            return bank
        except SeparationCancelled as exc:
            bank.close()
            raise StemRemovalCancelled(str(exc)) from exc
        except BaseException:
            bank.close()
            raise

    def _source_identity(self):
        stat = self.source.stat()
        return stat.st_dev, stat.st_ino, stat.st_size, stat.st_mtime_ns, stat.st_ctime_ns

    def matches(self, source, start, end, compute):
        """Never reuse a different file, time range or compute request."""
        try:
            return (self._segment == (*_segment_request(start, end), compute)
                    and ((self.link_url is not None and self.link_url == source)
                         or self.source == Path(source).resolve(strict=True))
                    and self._identity == self._source_identity())
        except (OSError, ValueError, RuntimeError):
            return False

    @contextmanager
    def capture(self, start, end, compute, cancel_requested, language):
        """Receive aligned channels from either the tone pass or a standalone mixer job."""
        self.start_seconds = start
        with wave.open(str(self.original_path)) as original:
            expected_frames = original.getnframes()
        if shutil.disk_usage(self.directory).free < expected_frames * 2 * 4 * 6 + 64 * 1024 * 1024:
            raise ValueError("분리음을 저장할 임시 디스크 공간이 부족합니다. / Not enough temporary disk space.")
        bound = 0.0
        with ExitStack() as resources:
            files = {name: resources.enter_context(path.open("wb")) for name, path in self.paths.items()}

            def consume(stems):
                """여섯 조각의 정렬과 유한 값을 검사한 뒤 같은 길이로 기록한다."""
                nonlocal bound
                _check_cancelled(cancel_requested, language)
                if set(stems) != set(SEPARATOR_STEMS):
                    raise ValueError("Missing mixer stems")
                arrays = [np.asarray(stems[name]) for name in SEPARATOR_STEMS]
                if len({array.shape for array in arrays}) != 1 or arrays[0].ndim != 2 or arrays[0].shape[0] != 2:
                    raise ValueError("Unaligned mixer stems")
                if not arrays[0].shape[1] or any(not np.all(np.isfinite(array)) for array in arrays):
                    raise ValueError("Invalid mixer PCM")
                peak = np.zeros_like(arrays[0], dtype=np.float64)
                for name, array in zip(SEPARATOR_STEMS, arrays):
                    peak += np.abs(array)
                    if np.max(np.abs(array)) > np.finfo(np.float32).max:
                        raise ValueError("Mixer PCM outside float32 range")
                    files[name].write(np.asarray(array.T, dtype="<f4").tobytes())
                bound = max(bound, float(np.max(peak)))
                self.frames += arrays[0].shape[1]

            yield consume
        _check_cancelled(cancel_requested, language)
        if self.frames != expected_frames:
            raise ValueError("Stem duration differs from original")
        # 모든 fader가 2배여도 클리핑하지 않는 공통 계수. 개별 정규화하지 않는다.
        self.headroom = min(1.0, .98 / max(1e-12, 2 * bound))
        if self._identity != self._source_identity():
            raise ValueError("분석 중 파일이 변경되었습니다. / Source changed during analysis.")
        self._segment = (*_segment_request(start, end), compute)

    def replay(self, names, consume, cancel_requested, language, progress):
        """Stream unscaled separation results. Fader and solo choices do not affect removal."""
        with ExitStack() as stack:
            streams = {name: stack.enter_context(self.paths[name].open("rb")) for name in names}
            if any(os.fstat(f.fileno()).st_size != self.frames * 8 for f in streams.values()):
                raise ValueError("분리음 길이 오류 / Invalid stem length")
            for pos in range(0, self.frames, 65536):
                _check_cancelled(cancel_requested, language)
                count = min(65536, self.frames - pos)
                consume({name: np.frombuffer(f.read(count * 8), '<f4').reshape(count, 2).T
                         for name, f in streams.items()})
                progress(18 + 50 * (pos + count) / self.frames, tr("progress.separation_done", language))
        return self.separation_info

    def close(self):
        """재생·저장이 끝난 뒤 직접 만든 임시 파일만 회수한다."""
        self._segment = None
        self._temporary.cleanup()
        if self._owns_media:
            try:
                if self.source.exists() and self._identity == self._source_identity():
                    self.source.unlink()
            except OSError:
                pass
            self._owns_media = False

    def guitar_pcm(self, language, progress, cancel_requested):
        """준비된 스테레오 기타를 원래 레벨로 읽어 선택 구간의 코드표를 만든다."""
        from scipy.signal import firwin, resample_poly

        _check_cancelled(cancel_requested, language)
        rate = self.sample_rate // 2
        message = tr("mixer.analyzing_guitar", language)
        with self.paths["guitar"].open("rb") as stream:
            if (self.sample_rate != SEPARATOR_SAMPLE_RATE or not 0 < self.frames <= self.sample_rate * MAX_REMOVAL_SECONDS
                    or os.fstat(stream.fileno()).st_size != self.frames * 8):
                raise ValueError(tr("mixer.invalid_guitar_pcm", language))
            # Match the 44.1 → 22.05 kHz polyphase FIR used in the paired study.
            # Carry both sides of the 41-tap filter and stay on even input frames.
            half_width = 20
            kernel = firwin(2 * half_width + 1, .5, window=("kaiser", 5.)).astype(np.float32)
            samples = np.empty(((self.frames + 1) // 2, 2), dtype=np.float32)
            block_frames = 131072
            for start in range(0, self.frames, block_frames):
                _check_cancelled(cancel_requested, language)
                stop = min(start + block_frames, self.frames)
                left, right = max(0, start - half_width), min(self.frames, stop + half_width)
                stream.seek(left * 8)
                raw = stream.read((right - left) * 8)
                if len(raw) != (right - left) * 8:
                    raise ValueError(tr("mixer.invalid_guitar_pcm", language))
                stereo = np.frombuffer(raw, "<f4").reshape(-1, 2)
                if not np.isfinite(stereo).all():
                    raise ValueError(tr("mixer.invalid_guitar_pcm", language))
                filtered = resample_poly(stereo, 1, 2, axis=0, window=kernel)
                samples[start // 2:(stop + 1) // 2] = filtered[(start - left) // 2:(stop - left + 1) // 2]
                if progress:
                    progress(10 * stop / self.frames, message)
        return samples, rate

    def analyze_guitar(self, *, language="ko", progress=None, cancel_requested=None):
        """분리된 기타를 기본 엔진으로 분석하고 원본 구간 시작점을 기록한다."""
        samples, rate = self.guitar_pcm(language, progress, cancel_requested)
        message = tr("mixer.analyzing_guitar", language)
        result = analyze_song_chords(
            samples, rate, method=DEFAULT_METHOD, cancel_requested=cancel_requested,
            progress=(lambda fraction: progress(10 + 90 * fraction, message)) if progress else None)
        _check_cancelled(cancel_requested, language)
        result.update(analysis_source="guitar_stem", source_start_seconds=self.start_seconds)
        return result

    def export(self, destination, state, *, stem=None, cancel_requested=None, language="ko"):
        """레벨 사본을 새 WAV에 기록하고 취소·이름 충돌 시 기존 파일을 보호한다."""
        _check_cancelled(cancel_requested, language)
        _, target = _normalized_paths(self.source, destination, language)
        gains, _ = state.snapshot()
        if stem is not None:
            if stem not in SEPARATOR_STEMS:
                raise ValueError("Unknown stem")
            gains = tuple(float(name == stem) for name in SEPARATOR_STEMS)
        frozen = MixState()
        # Original comparison is for monitoring only, even on direct exports.
        frozen.update({name: {"gain": gain} for name, gain in zip(SEPARATOR_STEMS, gains)})
        descriptor, partial_name = tempfile.mkstemp(prefix=".mix-", suffix=".partial.wav", dir=target.parent)
        os.close(descriptor)
        partial = Path(partial_name)
        try:
            with MixReader(self, frozen) as reader, wave.open(str(partial), "wb") as output:
                output.setparams((2, 2, self.sample_rate, 0, "NONE", "not compressed"))
                while reader.position < self.frames:
                    _check_cancelled(cancel_requested, language)
                    output.writeframes(reader.readframes(65536))
            _check_cancelled(cancel_requested, language)
            _commit_new_output(partial, target, language)
        finally:
            partial.unlink(missing_ok=True)
        return target


class MixReader:
    """WAV reader 계약으로 원본 또는 실시간 fader 합산 PCM을 제공한다."""

    def __init__(self, bank, state):
        """파일 핸들을 한 재생 작업자에 한정하고 배열은 블록만 할당한다."""
        self.bank, self.state, self.position = bank, state, 0
        self._original_weight = None
        self._original_gain = 1.0
        self._resources = ExitStack()
        try:
            self.original = self._resources.enter_context(wave.open(str(bank.original_path)))
            self.stems = [self._resources.enter_context(bank.paths[name].open("rb")) for name in SEPARATOR_STEMS]
        except BaseException:
            self._resources.close()
            raise

    def __enter__(self):
        """읽기 범위 동안 핸들을 소유한다."""
        return self

    def __exit__(self, *args):
        """모든 파일 핸들을 닫은 뒤 임시 폴더 정리를 허용한다."""
        self._resources.close()

    def getnframes(self):
        """원본과 정렬된 전체 길이를 반환한다."""
        return self.bank.frames

    def getframerate(self):
        """분리 모델과 같은 샘플레이트를 반환한다."""
        return self.bank.sample_rate

    def getnchannels(self):
        """출력은 스테레오이다."""
        return 2

    def getsampwidth(self):
        """공통 헤드룸이 적용된 PCM16을 출력한다."""
        return 2

    def setpos(self, frame):
        """읽기 위치만 검증해 바꾸며 fader 상태는 유지한다."""
        if type(frame) is not int or not 0 <= frame <= self.bank.frames:
            raise ValueError("Mixer position outside audio")
        # The playback worker also calls setpos before every contiguous block.
        if self.position != frame:
            self._original_weight = None
            self._original_gain = 1.0
        self.position = frame

    def _mix_pcm(self, count, gains):
        """비교와 재생에 같은 fader와 헤드룸을 사용하고 PCM16 변환 전까지 부동소수점을 유지한다."""
        mixed = np.zeros((count, 2), np.float64)
        for stream, gain in zip(self.stems, gains):
            if not gain:
                continue
            stream.seek(self.position * 8)
            data = stream.read(count * 8)
            if len(data) != count * 8:
                raise ValueError("Truncated stem PCM")
            mixed += np.frombuffer(data, "<f4").reshape(-1, 2) * gain
        if not np.all(np.isfinite(mixed)):
            raise ValueError("Invalid mixed samples")
        return np.rint(np.clip(mixed * self.bank.headroom, -1, 1) * 32767)

    def _comparison(self, mixed, original):
        """원본의 피크와 RMS를 같은 구간의 믹스 이하로 제한하고 전환을 부드럽게 한다."""
        count = len(mixed)
        self.original.setpos(self.position)
        raw = self.original.readframes(count)
        if len(raw) != count * 4:
            raise ValueError("Truncated original PCM")
        source = np.frombuffer(raw, "<i2").reshape(-1, 2).astype(np.float64)
        peak = float(np.max(np.abs(mixed)))
        energy = float(np.sum(mixed * mixed))

        def ceiling(samples):
            # Same length and channel count, so the ratio of RMS uses just the energies.
            return min(1.0, peak / max(1.0, float(np.max(np.abs(samples)))),
                       math.sqrt(energy / max(1.0, float(np.sum(samples * samples)))))

        limit = ceiling(source)
        # Immediate attenuation, gradual recovery after a quiet passage or a transient.
        if limit > self._original_gain:
            fraction = np.minimum(1.0, np.arange(1, count + 1) / (self.bank.sample_rate * .25))
            gains = self._original_gain + (limit - self._original_gain) * fraction
            source *= gains[:, None]
            self._original_gain = float(gains[-1])
        else:
            source *= limit
            self._original_gain = limit
        if self._original_weight == original:
            return source
        step = np.arange(1, count + 1) / (self.bank.sample_rate * .01)
        weight = np.clip(self._original_weight + (step if original else -step), 0, 1)
        self._original_weight = float(weight[-1])
        blend = mixed + (source - mixed) * weight[:, None]
        # A changing blend can combine the loud halves of two different blocks.
        return blend * ceiling(blend)

    def readframes(self, count):
        """믹스 또는 같은 위치에서 음량을 맞춘 모니터 비교 신호를 읽는다."""
        if type(count) is not int or count < 0:
            raise ValueError("Invalid mixer block size")
        count = min(count, self.bank.frames - self.position)
        if not count:
            return b""
        gains, original = self.state.snapshot()
        mixed = self._mix_pcm(count, gains)
        if self._original_weight is None:
            self._original_weight = float(original)
        if original or self._original_weight:
            mixed = self._comparison(mixed, original)
        raw = mixed.astype("<i2").tobytes()
        self.position += count
        return raw


class MixerSession:
    """메인 스레드에서 분리·내보내기 결과와 재생 자원 수명을 직렬화한다."""

    def __init__(self):
        """파일과 출력 장치를 열지 않는 빈 세션을 만든다."""
        self.bank = self.player = None
        self.state = MixState()
        self.error = self.message = ""
        self.saved_path = None
        self.guitar_analysis = None
        self.progress = 0.0
        self.operation = ""
        self._generation = 0
        self._cancel = threading.Event()
        self._events = queue.Queue()
        self._workers = []
        self._retired = []

    @property
    def busy(self):
        """완료 큐 처리 전이나 취소 후 정리 중에도 중복 작업을 막는다."""
        return bool(self.operation or self._workers or self._retired)

    def _start(self, operation, action):
        """작업자는 Tk에 접근하지 않고 세대가 붙은 이벤트만 전달한다."""
        self.operation = operation
        self.error = self.message = ""
        self.saved_path = None
        self.progress = 0.0
        self._cancel = threading.Event()
        generation, cancel = self._generation, self._cancel

        def report(percent, message):
            self._events.put((generation, "progress", (percent, message)))

        def run():
            try:
                value = action(cancel.is_set, report)
                self._events.put((generation, operation, value))
            except (StemRemovalCancelled, ChordAnalysisCancelled):
                self._events.put((generation, "cancelled", None))
            except Exception as exc:
                self._events.put((generation, "error", str(exc)))

        worker = threading.Thread(target=run, name="ToneMatchMixer", daemon=True)
        self._workers.append(worker)
        worker.start()

    def adopt(self, bank, selected):
        """Accept a completed tone job without opening the output device."""
        if not selected or len(set(selected)) != len(selected) or set(selected) - set(SEPARATOR_STEMS):
            raise ValueError("Invalid instrument selection")
        if self.busy or self.bank is bank or not bank._segment:
            raise RuntimeError("Mixer not ready")
        state = MixState()
        state.update({name: {"solo": True} for name in selected})
        self.clear()
        self.bank, self.state = bank, state
        self.progress = 100.0

    def prepare(self, source, start=0, end=0, *, compute="auto", language="ko",
                link_tools=None, link_approved=False, cached_media=None):
        """Resolve a permitted link on the worker only after the same consent as MR."""
        self.poll()
        if self.busy:
            raise RuntimeError("Mixer is busy")
        link = None
        if youtube_input.is_link(str(source)):
            link, seconds = youtube_input.parse_link(str(source), language)
            start = start or seconds
            if cached_media is None and link_tools is None:
                raise ValueError(tr("link.bad", language))
        _segment_request(start, end)

        def separate(cancel, progress):
            media = None
            try:
                path = source
                if link:
                    if cached_media is not None:
                        path = cached_media
                    else:
                        media = youtube_input.fetch_audio(link, link_tools, link_approved, cancel, progress, language)
                        path = media
                _check_cancelled(cancel, language)
                bank = StemBank.prepare(path, start, end, compute=compute, language=language,
                                        progress=progress, cancel_requested=cancel)
                bank.link_url = link
                bank._owns_media = media is not None
                media = None
                return bank
            except youtube_input.LinkError as exc:
                _check_cancelled(cancel, language)
                raise ValueError(str(exc)) from None
            finally:
                if media is not None:
                    media.unlink(missing_ok=True)

        self.clear()
        self.state = MixState()
        self._start("prepare", separate)

    def export(self, destination, *, stem=None, language="ko"):
        """저장 시점 레벨을 고정하고 내보내기를 백그라운드에서 실행한다."""
        self.poll()
        if self.busy or self.bank is None:
            raise RuntimeError("Mixer is not ready")
        controls, original = self.state.controls()
        frozen = MixState()
        # 원본 비교는 모니터 전용이며 '믹스 저장'은 항상 fader 믹스를 저장한다.
        frozen.update(controls, original=False)
        bank = self.bank
        self._start("export", lambda cancel, progress: bank.export(
            destination, frozen, stem=stem, language=language, cancel_requested=cancel))

    def analyze_guitar(self, *, language="ko"):
        """분리된 기타를 작업자에게 빌려주고 세션의 별도 코드 결과만 갱신한다."""
        self.poll()
        if self.busy or self.bank is None:
            raise RuntimeError("Mixer is not ready")
        bank = self.bank
        self._start("guitar_chords", lambda cancel, progress: bank.analyze_guitar(
            language=language, cancel_requested=cancel, progress=progress))

    def toggle(self):
        """명시적인 재생 클릭 때만 장치를 열고 같은 분리음 파일을 사용한다."""
        if self.busy or self.bank is None:
            return
        if self.player is None:
            bank, state = self.bank, self.state
            self.player = WavPlayer(bank.original_path, source_factory=lambda: MixReader(bank, state))
        if self.player.snapshot()["state"] in ("playing", "draining"):
            self.player.pause()
        else:
            self.player.play()

    def stop(self):
        """준비된 분리음을 유지하며 오디오 출력만 멈춘다."""
        if self.player:
            self.player.stop()

    def cancel(self):
        """현재 파일 작업만 취소하며 이미 준비된 분리음을 보존한다."""
        self._cancel.set()

    def clear(self):
        """새 세대로 바꾸고 작업자 종료 후에만 임시 파일을 정리한다."""
        self._cancel.set()
        self._generation += 1
        self.operation = ""
        if self.player:
            self.player.close()
        if self.bank or self.player:
            self._retired.append((self.player, self.bank))
        self.player = self.bank = None
        self.guitar_analysis = None
        self.error = self.message = ""
        self.saved_path = None
        self.poll()

    def poll(self):
        """오래된 완료는 버리고 파일과 출력 작업자 종료를 확인해 회수한다."""
        while True:
            try:
                generation, kind, value = self._events.get_nowait()
            except queue.Empty:
                break
            if generation != self._generation or (self._cancel.is_set() and kind in ("prepare", "guitar_chords")):
                if kind == "prepare":
                    self._retired.append((None, value))
                if generation == self._generation:
                    self.operation = ""
                continue
            if kind == "progress":
                percent, self.message = value
                self.progress = max(self.progress, min(100.0, max(0.0, float(percent))))
                continue
            self.operation = ""
            if kind == "prepare":
                self.bank = value
                self.progress = 100.0
            elif kind == "export":
                self.saved_path = value
                self.progress = 100.0
            elif kind == "guitar_chords":
                self.guitar_analysis = value
                self.progress = 100.0
            elif kind == "error":
                self.error = value
        self._workers = [worker for worker in self._workers if worker.is_alive()]
        pending = []
        for player, bank in self._retired:
            if not self._workers and (not player or player.wait_closed()):
                if bank:
                    bank.close()
            else:
                pending.append((player, bank))
        self._retired = pending

    def suspend(self):
        """캡처·AI 시작 전에 출력 해제와 파일 작업 종료 여부를 확인한다."""
        self.stop()
        self.poll()
        return not self.busy and not (self.player and self.player.snapshot()["output_active"])

    def is_closed(self):
        """종료 시 마지막 작업자와 임시 파일이 모두 회수되었는지 확인한다."""
        self.poll()
        return not self.bank and not self.player and not self.busy
