"""분리 모델 없이 실제 PCM 파일로 믹서의 정렬·레벨·안전 저장을 검증한다."""

from pathlib import Path
import tempfile
import unittest
import wave
import threading
from unittest.mock import Mock, patch

import numpy as np
from stem_mixer import StemBank, MixState, MixReader, MixerSession
from separator import SEPARATOR_STEMS


def fake_decode(source, destination, *args):
    """입력 대신 3초 PCM을 만들어 분리 경계 밖을 재현한다."""
    with wave.open(str(destination), "wb") as output:
        output.setparams((2, 2, 44100, 0, "NONE", "not compressed"))
        output.writeframes(np.zeros((132300, 2), dtype="<i2").tobytes())
    return 3.0


def fake_separate(source, stems, consume, *args, **kwargs):
    """서로 다른 고정값의 정렬된 6 stem을 두 조각으로 전달한다."""
    for length in (65536, 66764):
        consume({name: np.full((2, length), (index + 1) * .01, np.float32)
                 for index, name in enumerate(stems)})
    return None


class StemMixerTests(unittest.TestCase):
    def test_guitar_chordino_uses_only_prepared_stereo_and_preserves_original_times(self):
        """직접 분석은 분리·저장·출력을 재시작하지 않고 구간 시작점을 한 번만 더한다."""
        from scipy.signal import resample_poly
        from tests.test_playback import wait_for
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / "source.mp3"
            source.touch()
            session = MixerSession()
            try:
                with (patch("stem_mixer._decode_input", side_effect=fake_decode),
                      patch("stem_mixer.separate_stem_chunks", side_effect=fake_separate) as separation):
                    session.prepare(source, 37.25, 40.25)
                    wait_for(lambda: (session.poll(), not session.busy)[1])
                    bank = session.bank
                    # Cross the resampling block boundary; preserve anti-phase stereo.
                    rng = np.random.default_rng(101)
                    channel = rng.normal(0, .1, bank.frames - 1).astype("<f4")
                    guitar = np.column_stack((channel, -channel))
                    bank.frames = len(guitar)
                    guitar.tofile(bank.paths["guitar"])
                    files = set(bank.directory.iterdir())
                    session.state.update({"guitar": {"mute": True, "gain": 0}}, original=True)
                    reference = resample_poly(guitar, 1, 2, axis=0)
                    event = {"symbol": "Dm", "start_seconds": .25, "end_seconds": 1.5}
                    with (patch("stem_mixer.analyze_song_chords", return_value={"events": [event]}) as fft,
                          patch.object(bank, "export", side_effect=AssertionError("unexpected export")),
                          patch("stem_mixer.WavPlayer", side_effect=AssertionError("unexpected player"))):
                        session.analyze_guitar(language="en")
                        wait_for(lambda: (session.poll(), not session.busy)[1])
                    self.assertEqual(session.error, "")
                    audio, rate = fft.call_args.args
                    self.assertEqual((rate, fft.call_args.kwargs["method"]), (22050, "chordino"))
                    np.testing.assert_array_equal(reference, audio)
                    self.assertEqual(session.guitar_analysis["analysis_source"], "guitar_stem")
                    self.assertEqual(session.guitar_analysis["source_start_seconds"], 37.25)
                    self.assertEqual(session.guitar_analysis["events"], [event])
                    self.assertEqual(set(bank.directory.iterdir()), files)
                    self.assertEqual(separation.call_count, 1)
                    self.assertIsNone(session.saved_path)
            finally:
                session.clear()
                wait_for(session.is_closed)

    def test_guitar_chordino_cancel_clear_and_late_completion(self):
        """늦은 결과를 무시하고 작업자가 임시 파일을 놓은 뒤에만 회수한다."""
        from tests.test_playback import wait_for
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / "source.mp3"
            source.touch()
            for clear in (False, True):
                with self.subTest(clear=clear):
                    bank, session = self.prepare(source), MixerSession()
                    session.bank = bank
                    entered, finish = threading.Event(), threading.Event()
                    def late(**kwargs):
                        entered.set()
                        if not finish.wait(2):
                            raise TimeoutError("test blocked")
                        return {"events": []}
                    try:
                        with patch.object(bank, "analyze_guitar", side_effect=late):
                            session.analyze_guitar()
                            self.assertTrue(entered.wait(2))
                            with self.assertRaises(RuntimeError):
                                session.analyze_guitar()
                            if clear:
                                session.clear()
                            else:
                                session.cancel()
                            self.assertTrue(bank.directory.exists())
                            finish.set()
                            wait_for(lambda: (session.poll(), not session.busy)[1])
                        self.assertIsNone(session.guitar_analysis)
                        self.assertEqual(session.bank is None, clear)
                        self.assertEqual(bank.directory.exists(), not clear)
                    finally:
                        finish.set()
                        session.clear()
                        wait_for(session.is_closed)

    def test_unavailable_or_truncated_guitar_leaves_bank_reusable(self):
        """파일이 잘리면 명시적 실패를 남기고 같은 세션에서 재시도할 수 있다."""
        from tests.test_playback import wait_for
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / "source.mp3"
            source.touch()
            session = MixerSession()
            with self.assertRaises(RuntimeError):
                session.analyze_guitar()
            session.bank = bank = self.prepare(source)
            try:
                with bank.paths["guitar"].open("r+b") as stream:
                    stream.truncate(4)
                session.analyze_guitar(language="en")
                wait_for(lambda: (session.poll(), not session.busy)[1])
                self.assertIn("PCM", session.error)
                self.assertIsNone(session.guitar_analysis)
                self.enterContext(patch("chord_chordino.run_chordino", return_value=[(0,3,"?")]))
                np.zeros((bank.frames, 2), "<f4").tofile(bank.paths["guitar"])
                session.analyze_guitar(language="en")
                wait_for(lambda: (session.poll(), not session.busy)[1])
                self.assertEqual(session.error, "")
                self.assertEqual(session.guitar_analysis["method_id"], "chordino")
                self.assertEqual(session.guitar_analysis["tonal_coverage"], 0)
                self.assertIs(session.bank, bank)
            finally:
                session.clear()
                wait_for(session.is_closed)

    def test_mixer_button_displays_independent_timed_chart_and_reuses_it(self):
        """가짜 위젯으로 실제 버튼·표시 콜백을 호출하고 새 창·원본 차트 쓰기를 막는다."""
        import importlib.util
        from types import SimpleNamespace
        from tests.test_playback import wait_for

        # Load the same callbacks with an inert window base, even when the
        # suite has guarded tkinter.Toplevel before importing this module.
        path = Path(__file__).resolve().parents[1] / "stem_mixer_ui.py"
        spec = importlib.util.spec_from_file_location("guarded_mixer_ui", path)
        module = importlib.util.module_from_spec(spec)
        with patch("tkinter.Toplevel", object):
            spec.loader.exec_module(module)
        session = MixerSession()
        view = SimpleNamespace(session=session, language="en", can_start=Mock(return_value=True),
                               displayed_guitar=None, guitar_table=Mock(), guitar_panel=Mock(),
                               guitar_detail=Mock(), status_var=Mock(), canvas=Mock(), refresh=Mock())
        view.show_guitar_evidence = lambda: module.MixerWindow.show_guitar_evidence(view)
        view.guitar_table.selection.return_value = ("0",)
        view.guitar_table.get_children.return_value = ()
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / "source.mp3"
            source.touch()
            session.bank = bank = self.prepare(source)
            bank.start_seconds = 17.5
            chart = {"analysis_source": "guitar_stem", "source_start_seconds": bank.start_seconds,
                     "events": [{"start_seconds": .25, "end_seconds": 2, "chord_type": "unknown", "symbol": "?",
                                 "evidence": {"observed_pitch_classes": (0, 4, 7), "uncertainty_reason": "weak_match"},
                                 "alternatives": ({"symbol": "C"}, {"symbol": "Am7/C"})}]}
            try:
                with patch.object(bank, "analyze_guitar", return_value=chart) as fft:
                    module.MixerWindow.analyze_guitar(view)
                    wait_for(lambda: (session.poll(), not session.busy)[1])
                    module.MixerWindow.render_guitar_result(view, session.guitar_analysis)
                    self.assertIn("undetermined", view.guitar_table.insert.call_args.kwargs["values"][0])
                    self.assertEqual(view.guitar_table.insert.call_args.kwargs["values"][1], "17.750 – 19.500")
                    detail = view.guitar_detail.set.call_args.args[0]
                    for expected in ("C · E · G", "C, Am7/C", "weak or competing"):
                        self.assertIn(expected, detail)
                    module.MixerWindow.analyze_guitar(view)
                    fft.assert_called_once()
                    view.guitar_table.focus_set.assert_called_once()
                session.clear()
                module.MixerWindow.render_guitar_result(view, session.guitar_analysis)
                view.guitar_panel.grid_remove.assert_called_once()
            finally:
                session.clear()
                wait_for(session.is_closed)

    def test_separator_cancellation_is_normalized_and_temp_files_cleaned(self):
        """실제 모델의 취소 예외를 UI가 오류로 오인하지 않고 임시 파일도 회수한다."""
        from separator import SeparationCancelled
        from stem_removal import StemRemovalCancelled
        closed = []
        original_close = StemBank.close
        def close(bank):
            """실제 정리 뒤 경로만 남겨 파일 수명을 검사한다."""
            closed.append(bank.directory)
            original_close(bank)
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / "source.mp3"
            source.touch()
            with (patch("stem_mixer._decode_input", side_effect=fake_decode),
                  patch("stem_mixer.separate_stem_chunks", side_effect=SeparationCancelled("cancelled")),
                  patch.object(StemBank, "close", close)):
                with self.assertRaises(StemRemovalCancelled):
                    StemBank.prepare(source)
            self.assertEqual(len(closed), 1)
            self.assertFalse(closed[0].exists())

    def test_session_prepares_once_exports_and_retires_resources(self):
        """비동기 세션은 fader마다 재추론하지 않고 내보내기와 종료를 기다린다."""
        from stem_mixer import MixerSession
        from tests.test_playback import wait_for
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / "source.mp3"
            source.touch()
            session = MixerSession()
            try:
                with (patch("stem_mixer._decode_input", side_effect=fake_decode),
                      patch("stem_mixer.separate_stem_chunks", side_effect=fake_separate) as inference):
                    session.prepare(source)
                    wait_for(lambda: (session.poll(), session.bank is not None)[1])
                    self.assertIsNone(session.player)
                    session.state.update({"guitar": {"solo": True, "gain": .5}})
                    destination = Path(folder) / "mix.wav"
                    session.export(destination)
                    wait_for(lambda: (session.poll(), not session.busy)[1])
                    self.assertTrue(destination.exists())
                    self.assertEqual(inference.call_count, 1)
                    self.assertEqual(session.saved_path, destination)
                    directory = session.bank.directory
                session.clear()
                wait_for(session.is_closed)
                self.assertFalse(directory.exists())
            finally:
                session.clear()
                wait_for(session.is_closed)

    def test_session_cancelled_late_preparation_cannot_replace_state(self):
        """취소 후 도착한 모델 결과는 표시하거나 재생하지 않고 회수한다."""
        from stem_mixer import MixerSession
        from tests.test_playback import wait_for
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / "source.mp3"
            source.touch()
            bank = self.prepare(source)
            entered, finish = threading.Event(), threading.Event()
            def slow(*args, **kwargs):
                entered.set()
                if not finish.wait(2):
                    raise TimeoutError("test preparation blocked")
                return bank
            session = MixerSession()
            try:
                with patch("stem_mixer.StemBank.prepare", side_effect=slow):
                    session.prepare(source)
                    self.assertTrue(entered.wait(2))
                    session.clear()
                    finish.set()
                    wait_for(session.is_closed)
                self.assertIsNone(session.bank)
                self.assertFalse(bank.directory.exists())
            finally:
                finish.set()
                session.clear()
                wait_for(session.is_closed)

    def test_player_uses_mixer_pcm_without_an_extra_wav(self):
        """실제 재생 작업자가 믹서 reader를 소비하고 명시적 요청 전 출력하지 않는다."""
        from playback import WavPlayer
        from tests.test_playback import SilentOutput, wait_for
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / "source.mp3"
            source.touch()
            bank = self.prepare(source)
            player = None
            try:
                state = MixState()
                state.update({"guitar": {"solo": True}})
                output = SilentOutput()
                player = WavPlayer(bank.original_path, source_factory=lambda: MixReader(bank, state),
                                   output_factory=lambda **kwargs: output)
                self.assertFalse(output.blocks)
                player.play()
                wait_for(lambda: player.snapshot()["state"] == "finished")
                pcm = np.concatenate(output.blocks)
                self.assertEqual(len(pcm), bank.frames)
                expected = (SEPARATOR_STEMS.index("guitar") + 1) * .01
                self.assertAlmostEqual(float(pcm[0, 0]), expected, places=3)
            finally:
                if player:
                    player.close()
                    self.assertTrue(player.wait_closed(2))
                bank.close()

    def prepare(self, source):
        """모델 실행만 대체하고 임시 파일·믹싱·내보내기는 실제 구현을 쓴다."""
        with (patch("stem_mixer._decode_input", side_effect=fake_decode),
              patch("stem_mixer.separate_stem_chunks", side_effect=fake_separate)):
            return StemBank.prepare(source)

    def test_gain_mute_solo_and_reader_reuse(self):
        """분리 한 번 이후 상태 변경만으로 같은 파일의 믹스를 바꾼다."""
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / "source.mp3"
            source.touch()
            bank = self.prepare(source)
            try:
                state = MixState()
                with MixReader(bank, state) as reader:
                    baseline = np.frombuffer(reader.readframes(10), "<i2") / 32768
                    self.assertAlmostEqual(baseline[0], .21, places=3)
                    state.update({SEPARATOR_STEMS[0]: {"gain": .5, "solo": True}})
                    reader.setpos(0)
                    self.assertAlmostEqual(np.frombuffer(reader.readframes(10), "<i2")[0] / 32768, .005, places=3)
                    state.update({SEPARATOR_STEMS[0]: {"gain": .5, "solo": True, "mute": True}})
                    reader.setpos(0)
                    self.assertFalse(np.frombuffer(reader.readframes(10), "<i2").any())
            finally:
                directory = bank.directory
                bank.close()
            self.assertFalse(directory.exists())

    def test_export_is_aligned_and_does_not_overwrite(self):
        """개별·믹스 WAV 길이와 기존 파일·원본 보호를 확인한다."""
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / "source.mp3"
            source.touch()
            bank = self.prepare(source)
            try:
                destination = Path(folder) / "guitar.wav"
                bank.export(destination, MixState(), stem="guitar")
                with wave.open(str(destination)) as audio:
                    self.assertEqual(audio.getnframes(), bank.frames)
                    self.assertEqual(audio.getframerate(), 44100)
                before = destination.read_bytes()
                with self.assertRaises(Exception):
                    bank.export(destination, MixState())
                self.assertEqual(destination.read_bytes(), before)
                with self.assertRaises(Exception):
                    bank.export(Path(folder) / "cancel.wav", MixState(), cancel_requested=lambda: True)
                self.assertFalse((Path(folder) / "cancel.wav").exists())
            finally:
                bank.close()

    def test_invalid_levels_and_stem_alignment_are_rejected(self):
        """범위를 벗어난 gain과 모델의 누락·길이 불일치는 즉시 거절한다."""
        state = MixState()
        for update in ({"guitar": {"gain": float("nan")}}, {"guitar": {"gain": 3}}, {"bad": {}}):
            with self.assertRaises(ValueError):
                state.update(update)
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / "source.mp3"
            source.touch()
            def invalid(source, stems, consume, *args):
                """정렬되지 않은 모델 결과를 재현한다."""
                data = {name: np.zeros((2, 30), np.float32) for name in stems}
                data[stems[0]] = np.zeros((2, 31), np.float32)
                consume(data)
            with (patch("stem_mixer._decode_input", side_effect=fake_decode),
                  patch("stem_mixer.separate_stem_chunks", side_effect=invalid)):
                with self.assertRaises(ValueError):
                    StemBank.prepare(source)
