"""배포 Python 소스의 모든 함수와 한글 docstring을 Markdown 표로 만든다."""

from __future__ import annotations

import ast
from pathlib import Path


SOURCE_NAMES = (
    "youtube_input.py", "package_runtime.py", "update_startup.py", "auto_update.py",
    "tools/package_msix.py", "tools/finalize_signed_release.py", "tools/prepare_ci.py",
    "quad_cortex.py", "qc_catalog_ui.py", "tools/import_quad_cortex.py", "tools/verify_qc_chords.py",
    "song_chords.py", "window_icon.py", "feedback.py", "feedback_ui.py", "feedback_service/broker.py", "chord_methods.py", "chord_assets.py", "tone_afx.py", "chord_madmom.py", "chord_chordino.py", "chord_former.py", "playback.py", "playback_ui.py", "chord_edits.py", "recent_results.py", "chord_edit_ui.py",
    "stem_mixer.py", "stem_mixer_ui.py", "chart_pdf.py", "music_diagnostics.py",
    "practice_blocks.py", "tone_match.py", "tone_match_ui.py", "nam_match.py", "nam_ui.py",
    "practice_chart.py", "practice_audio.py", "practice_ui.py",
    "tests/test_song_chords.py", "tests/test_playback.py", "tests/test_playback_ui.py",
    "tests/test_chord_edits.py", "tests/test_recent_results.py", "tests/test_chord_edit_ui.py", "tests/test_stem_mixer.py",
    "tests/test_stem_mixer_ui.py", "tests/test_chart_pdf.py", "tests/test_chart_pdf_ui.py",
    "tests/test_music_diagnostics.py", "tools/compare_chord_frontends.py", "tools/verify_chart_pdf.py",
    "app.py",
    "catalog.py",
    "debug_info.py",
    "devices.py",
    "engine.py",
    "i18n.py",
    "native_dsp.py",
    "recorder.py",
    "reference_compare.py",
    "report.py",
    "separator.py",
    "spectrum.py",
    "stem_removal.py",
    "stem_diagnostics.py",
    "voicing.py",
    "harmony_reference.py",
    "chord_chart.py",
    "chart_reading.py",
    "help_ui.py",
    "tests/test_chart_reading.py",
    "guitar_shapes.py",
    "tests/test_chord_chart.py",
    "tests/test_chord_chart_ui.py",
    "tests/test_guitar_shapes.py",
    "tests/test_harmony_reference.py",
    "tests/test_harmony_reference_ui.py",
    "tests/test_developer_mode.py",
    "tests/test_engine.py",
    "tests/test_input_ui.py",
    "tests/test_recorder.py",
    "tests/test_reference_compare.py",
    "tests/test_separator.py",
    "tests/test_spectrum.py",
    "tests/test_stem_removal.py",
    "tests/test_stem_removal_ui.py",
    "tests/test_stem_diagnostics.py",
    "tests/test_native_dsp.py",
    "tests/test_native_integration.py",
    "tests/test_voicing_display.py",
    "tests/test_voicing.py",
    "tools/collect_licenses.py",
    "tools/build_native.py",
    "tools/benchmark_voicing.py",
    "tools/verify_native.py",
    "tools/generate_function_reference.py",
    "tools/write_manifest.py",
)


def _function_rows(path: Path) -> list[tuple[int, str, str]]:
    """한 소스 파일에서 함수 줄 번호·정규 이름·설명을 소스 순으로 모은다."""
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    rows: list[tuple[int, str, str]] = []

    def walk(body: list[ast.stmt], prefix: str = "") -> None:
        """클래스와 중첩 함수의 이름 경로를 유지하며 AST 본문을 순회한다."""
        for node in body:
            if isinstance(node, ast.ClassDef):
                walk(node.body, f"{prefix}{node.name}.")
            elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                qualified = f"{prefix}{node.name}"
                description = " ".join((ast.get_docstring(node) or "설명 누락").split())
                rows.append((node.lineno, qualified, description))
                walk(node.body, f"{qualified}.<local>.")

    walk(list(tree.body))
    return sorted(rows)


def generate(project_root: Path, output: Path) -> None:
    """모든 배포 모듈의 함수 설명을 버전이 적힌 단일 문서로 저장한다."""
    catalog_tree = ast.parse((project_root / "catalog.py").read_text(encoding="utf-8"))
    version = next(ast.literal_eval(node.value) for node in catalog_tree.body
                   if isinstance(node, ast.Assign)
                   and any(isinstance(target, ast.Name) and target.id == "APP_VERSION" for target in node.targets))
    lines = [
        f"# ToneMatch TMP {version} 함수 설명서",
        "",
        "이 문서는 배포 소스의 모든 함수와 한국어 docstring을 자동으로 모은 색인입니다.",
        "파일 이름과 줄 번호를 기준으로 해당 버전의 소스를 확인할 수 있습니다.",
        "",
    ]
    total = 0
    for file_name in SOURCE_NAMES:
        rows = _function_rows(project_root / file_name)
        lines.extend([f"## `{file_name}`", "", "| 줄 | 함수 | 설명 |", "|---:|---|---|"])
        for line_number, name, description in rows:
            escaped = description.replace("|", "\\|")
            lines.append(f"| {line_number} | `{name}` | {escaped} |")
        if not rows:
            lines.append("| - | 함수 없음 | 상수·카탈로그 데이터 모듈 |")
        lines.append("")
        total += len(rows)
    lines.extend(["---", "", f"총 함수 수: **{total}**", ""])
    output.write_text("\n".join(lines), encoding="utf-8", newline="\n")


def main() -> int:
    """현재 프로젝트 기준 함수 색인을 기본 파일명으로 생성한다."""
    project_root = Path(__file__).resolve().parents[1]
    generate(project_root, project_root / "FUNCTION_REFERENCE_KO.md")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
