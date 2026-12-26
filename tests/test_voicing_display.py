"""실제 창을 열지 않고 코드 타임라인의 출처·미확정·보조 분석 표시를 검증한다."""

from __future__ import annotations

from copy import deepcopy
from pathlib import Path
from types import SimpleNamespace
import sys
import unittest


MODULE_DIR = Path(__file__).resolve().parents[1]
if str(MODULE_DIR) not in sys.path:
    sys.path.insert(0, str(MODULE_DIR))

from app import ToneMatchApp  # noqa: E402
from i18n import tr, voicing_context_lines  # noqa: E402


def _known_event() -> dict:
    """역위와 운지 후보를 가진 명확한 테스트 이벤트를 만든다."""
    return {
        "start_seconds": 1.0,
        "end_seconds": 3.0,
        "chord_type": "major",
        "symbol": "C/E",
        "confidence": 0.81,
        "pitch_classes": [0, 4, 7],
        "bass_pc": 4,
        "register": "low",
        "spacing": "close",
        "inversion": "inversion",
        "candidate_shapes": [{"label": "TEST_SHAPE_ONLY", "frets_low_e_to_high_e": [0, 3, 2, 0, 1, 0]}],
    }


from unittest.mock import Mock
from chart_reading import chart_text
from chord_chart import build_chord_chart


class DisplayTests(unittest.TestCase):
    def test_source_metadata_and_concert_chord_survive_without_evidence(self):
        """구형 메타데이터를 정규화하고 후보와 근거를 코드표에 넣지 않는다."""
        for lang in ("ko", "en"):
            for separated in (True, False):
                event = _known_event()
                event["alternatives"] = [{"symbol": "Am7/C"}]
                source = {"events": [event]}
                before = deepcopy(source)
                app = SimpleNamespace(result={"source": {"start_seconds": 90},
                    "source_separation": {"used": separated}}, language=lang, _render_chord_chart=Mock())
                ToneMatchApp._render_voicing(app, source)
                data = app._render_chord_chart.call_args.args[0]
                self.assertEqual(data["source_start_seconds"], 90)
                self.assertEqual(data["analysis_source"], "guitar_stem" if separated else "provided_audio")
                text = chart_text(build_chord_chart(data, bpm=120), 0, lang)
                self.assertIn("C/E", text)
                for detail in ("Am7/C", "TEST_SHAPE_ONLY", "/100", "근거"):
                    self.assertNotIn(detail, text)
                self.assertEqual(before, source)

    def test_short_events_and_partial_last_measure(self):
        """같은 박의 변화와 마지막 불완전 마디도 누락하지 않는다."""
        data = dict(events=[dict(_known_event(), symbol=s, start_seconds=a, end_seconds=b)
                            for a,b,s in [(0,.1,"C6/9"),(.1,.2,"Dm"),(.2,33,"G")]])
        lines = chart_text(build_chord_chart(data, bpm=120), 0, "ko").splitlines()
        self.assertEqual(len(lines), 17)
        self.assertIn("C6/9 Dm G", lines[0])
        self.assertEqual(lines[-1], "17 | G |  |  |  |")
