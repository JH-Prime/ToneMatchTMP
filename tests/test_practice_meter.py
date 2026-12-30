"""Headless checks for block timing, pasted text and project persistence."""

from dataclasses import replace
import json
from pathlib import Path
import tempfile
import unittest
import wave

import numpy as np

from practice_audio import PARTS, RATE, MixSettings, render_practice
from practice_chart import (
    Bar, ChartError, METERS, PracticeProject, STYLES, build_prompt, cadence_chart,
    format_chart, load_project, meter_slots, parse_chart, save_project, transpose_chart,
)


class PracticeMeterTests(unittest.TestCase):
    def test_paste_spaces_do_not_merge_roots_or_split_chord_symbols(self):
        bars = parse_chart("[Verse 1]\n｜ C / E ： 2   F ♯ m7 : 2 ｜ B ♭ maj7   G 7 b9 ｜"
                           "\n| C 6 / 9 ／ G\tA m ( add9 ) | C  D   E   F |")
        self.assertEqual(bars[0], Bar("Verse 1", ("C/E", "F#m7"), (2, 2)))
        self.assertEqual(bars[1].chords, ("Bbmaj7", "G7b9"))
        self.assertEqual(bars[2].chords, ("C6/9/G", "Am(add9)"))
        self.assertEqual(bars[3].chords, ("C", "D", "E", "F"))
        self.assertEqual(parse_chart(format_chart(bars)), bars)

    def test_meter_sets_bar_width_and_validates_manual_lengths(self):
        for meter, widths in (("3/4", (2, 1)), ("4/4", (2, 2)), ("6/8", (3, 3))):
            with self.subTest(meter=meter):
                self.assertEqual(parse_chart("| C G |", meter)[0].beats, widths)
                slots = meter_slots(meter)
                for count in range(1, slots + 1):
                    bar = parse_chart("| " + "C " * count + "|", meter)
                    self.assertEqual(sum(bar[0].beats), slots)
                    self.assertEqual(parse_chart(format_chart(bar), meter), bar)
                explicit = parse_chart(f"| C:1 F:{slots - 1} |", meter)
                self.assertEqual(parse_chart(format_chart(explicit), meter), explicit)
                for bad in (f"C:{slots - 1}", "C:1 D", "C:" + "1" * 512, "C " * (slots + 1),
                            "C / E F /", "G maj7 unsupported"):
                    with self.subTest(bad=bad), self.assertRaises(ChartError) as caught:
                        parse_chart("| D |\n| " + bad + " |", meter)
                    self.assertEqual((caught.exception.line, caught.exception.bar), (2, 2))
        for meter in (None, "", "3/8", "6/4", 4, [], " 3/4 "):
            self.assertRaises(ValueError, parse_chart, "| C |", meter)
        self.assertRaises(ValueError, PracticeProject, parse_chart("| C |"), meter="6/8")
        mixed = parse_chart("| C |", "3/4") + parse_chart("| F |")
        self.assertRaises(ValueError, format_chart, mixed)
        self.assertRaises(ValueError, PracticeProject, mixed)

    def test_cadence_transposition_and_prompt_preserve_meter(self):
        for meter in METERS:
            bars = cadence_chart("A Minor", cycle=True, meter=meter)
            self.assertEqual(len(bars), 48)
            self.assertTrue(all(bar.beats == (meter_slots(meter),) for bar in bars))
            shifted = transpose_chart(bars, 1)
            self.assertEqual(parse_chart(format_chart(shifted), meter), shifted)
            for lang in ("ko", "en"):
                question = build_prompt("Exercise", "A Minor", lang, meter)
                self.assertIn(meter, question)
                self.assertIn(f"C:1 F:{meter_slots(meter) - 1}", question)

    def test_saved_project_keeps_continuations_and_validates_their_source(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "blocks.json"
            for meter in METERS:
                project = PracticeProject(parse_chart("| - C/E | C/E F | F |", meter),
                                          meter=meter, held_bars=(1, 2, 3))
                save_project(project, path)
                self.assertEqual(load_project(path), project)
                data = json.loads(path.read_text(encoding="utf-8"))
                for bad in (None, [True], [0], [-1], [4], [1, 1], [2, 1], "2", [1.0]):
                    path.write_text(json.dumps({**data, "held_bars": bad}), encoding="utf-8")
                    self.assertRaises(ValueError, load_project, path)
                self.assertRaises(ValueError, replace, project, bars=parse_chart("| C | D | F |", meter))

    def test_legacy_files_have_no_implicit_held_slots(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "legacy.json"
            contents = dict(schema="tonematch.practice/v1", chart="| C | C |", title="", key="",
                            bpm=110, style="Pop", count_in=1, loop=True)
            path.write_text(json.dumps(contents), encoding="utf-8")
            project = load_project(path)
            self.assertEqual(project.meter, "4/4")
            self.assertEqual(project.held_bars, ())
            for invalid in (dict(contents, meter="3/4"), dict(contents, held_bars=[2]),
                            dict(contents, schema="tonematch.practice/v2")):
                path.write_text(json.dumps(invalid), encoding="utf-8")
                self.assertRaises(ValueError, load_project, path)
            save_project(project, path)
            self.assertNotIn("held_bars", json.loads(path.read_text(encoding="utf-8")))

    def test_fractional_tempo_count_in_and_export_use_absolute_bar_boundaries(self):
        for meter, pulses in (("3/4", 3), ("4/4", 4), ("6/8", 2)):
            with self.subTest(meter=meter), tempfile.TemporaryDirectory() as folder:
                project = PracticeProject(parse_chart("| C | - | C |", meter),
                                          meter=meter, bpm=153.75, count_in=2)
                expected = tuple(round(i * pulses * 60 * RATE / project.bpm) for i in range(2, 6))
                self.assertAlmostEqual(project.seconds_per_slot * meter_slots(meter),
                                       pulses * 60 / project.bpm)
                audio = render_practice(project)
                try:
                    self.assertEqual(audio.bar_starts, expected[:-1])
                    self.assertEqual(audio.frames, expected[-1])
                    for part in PARTS:
                        path = audio.export(Path(folder) / f"{part}.wav", MixSettings(), part=part)
                        with wave.open(str(path), "rb") as source:
                            self.assertEqual(source.getnframes(), expected[-1] - expected[0])
                finally:
                    audio.close()

    def test_six_eight_click_accents_and_slot_timing_across_all_styles(self):
        for style in STYLES:
            with self.subTest(style=style):
                bars = parse_chart("| - C/E - C/E - D |", "6/8")
                project = PracticeProject(bars, meter="6/8", bpm=120, style=style, count_in=1)
                audio = render_practice(project)
                try:
                    self.assertEqual(audio.start_frame, RATE)
                    self.assertEqual(audio.frames, 2 * RATE)
                    click = MixSettings(levels=(1, 1, 1, 1), solo="click")
                    with audio.open_mix(lambda: click) as reader:
                        count = np.frombuffer(reader.readframes(RATE), dtype="<i2")
                        main = np.frombuffer(reader.readframes(RATE), dtype="<i2")
                    np.testing.assert_array_equal(count, main)
                    peaks = np.max(np.abs(count.reshape(6, -1)), axis=1)
                    self.assertGreater(peaks[0], peaks[3])
                    self.assertGreater(peaks[3], max(peaks[[1, 2, 4, 5]]))
                    for part in ("bass", "chords"):
                        with audio.open_mix(lambda: MixSettings(solo=part)) as reader:
                            reader.setpos(audio.start_frame)
                            frames = np.frombuffer(reader.readframes(RATE), dtype="<i2")
                        self.assertEqual(np.any(frames.reshape(6, -1), axis=1).tolist(),
                                         [False, True, False, True, False, True])
                finally:
                    audio.close()
