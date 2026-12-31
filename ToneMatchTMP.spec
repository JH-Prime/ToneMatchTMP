# -*- mode: python ; coding: utf-8 -*-

"""ToneMatch TMP 0.1.27 Windows x64 onedir 배포 사양이다.

PyTorch와 Demucs는 단일 파일 압축 해제 방식보다 onedir에서 첫 실행과 모델
로딩이 안정적이다. AI 모델 가중치는 포함하지 않고 첫 분리 시 사용자 캐시에
받는다.
"""

from pathlib import Path
import ssl
import sys
from PyInstaller.utils.hooks import collect_all, copy_metadata


MAC = sys.platform == "darwin"
APP_VERSION = "0.1.27"
APP_BASENAME = f"ToneMatchTMP-v{APP_VERSION}"

source_files = [
    ("quad_cortex.py", "devsource"),
    ("qc_catalog_ui.py", "devsource"),
    ("app.py", "devsource"),
    ("youtube_input.py", "devsource"),
    ("package_runtime.py", "devsource"),
    ("window_icon.py", "devsource"),
    ("feedback.py", "devsource"),
    ("feedback_ui.py", "devsource"),
    ("auto_update.py", "devsource"),
    ("update_startup.py", "devsource"),
    ("catalog.py", "devsource"),
    ("debug_info.py", "devsource"),
    ("devices.py", "devsource"),
    ("engine.py", "devsource"),
    ("i18n.py", "devsource"),
    ("native_dsp.py", "devsource"),
    ("native/tonematch_dsp.cpp", "devsource/native"),
    ("native/tonematch_dsp.h", "devsource/native"),
    ("recorder.py", "devsource"),
    ("reference_compare.py", "devsource"),
    ("report.py", "devsource"),
    ("separator.py", "devsource"),
    ("spectrum.py", "devsource"),
    ("stem_removal.py", "devsource"),
    ("stem_diagnostics.py", "devsource"),
    ("voicing.py", "devsource"),
    ("harmony_reference.py", "devsource"),
    ("chord_chart.py", "devsource"),
    ("chart_reading.py", "devsource"),
    ("chart_notes.py", "devsource"),
    ("recent_results.py", "devsource"),
    ("chord_positions.py", "devsource"),
    ("help_ui.py", "devsource"),
    ("guitar_shapes.py", "devsource"),
    ("song_chords.py", "devsource"),
    ("chord_methods.py", "devsource"),
    ("chord_assets.py", "devsource"),
    ("tone_afx.py", "devsource"),
    ("chord_madmom.py", "devsource"),
    ("chord_chordino.py", "devsource"),
    ("chord_former.py", "devsource"),
    ("playback.py", "devsource"),
    ("playback_ui.py", "devsource"),
    ("chord_edits.py", "devsource"),
    ("chord_edit_ui.py", "devsource"),
    ("stem_mixer.py", "devsource"),
    ("stem_mixer_ui.py", "devsource"),
    ("chart_pdf.py", "devsource"),
    ("music_diagnostics.py", "devsource"),
    ("practice_blocks.py", "devsource"),
    ("tone_match.py", "devsource"),
    ("tone_match_ui.py", "devsource"),
    ("nam_match.py", "devsource"),
    ("nam_ui.py", "devsource"),
    ("practice_chart.py", "devsource"),
    ("practice_audio.py", "devsource"),
    ("practice_ui.py", "devsource"),
]

notice_files = [
    ("LICENSE.txt", "notices"),
    ("THIRD_PARTY_NOTICES.txt", "notices"),
    ("THIRD_PARTY_RUNTIME_INVENTORY.txt", "notices"),
    ("licenses", "notices/licenses"),
]

# Demucs는 실제 분리 시점에 동적으로 여러 하위 모듈을 불러오므로 패키지
# 전체를 수집한다. torch 자체는 PyInstaller의 공식 hook에 맡긴다.
dynamic_packages = [
    "demucs",
    "huggingface_hub",
    "safetensors",
    "sphn",
    "soundcard",
    "julius",
    "einops",
    "lameenc",
    "yaml",
    "tqdm",
    "httpx",
    "httpcore",
    "hf_xet",
    "librosa",
    "sounddevice",
    "reportlab",
]

extra_datas = []
extra_binaries = []
# Preserve the build runtime's certificate distrust policy in the frozen bundle.
# Stock Python has no such file. A customized runtime missing its resource
# fails here instead of producing an executable unable to initialize HTTPS.
ssl.create_default_context()
rejected_cas = Path(ssl.__file__).with_name("codex-rejected-cas.pem")
if rejected_cas.is_file():
    extra_datas.append((str(rejected_cas), "."))

# SciPy의 vendored NumPy namespace는 문자열 __import__로 FFT를 불러온다.
# PyInstaller 정적 탐색에서 누락되므로 실제 CQT frozen 진단으로 함께 검증한다.
hidden_imports = ["scipy._external.array_api_compat.numpy.fft"]
for package_name in dynamic_packages:
    package_datas, package_binaries, package_hidden = collect_all(package_name)
    extra_datas += package_datas
    extra_binaries += package_binaries
    hidden_imports += package_hidden

# 버전 조회와 Hugging Face 다운로드가 frozen 환경에서도 동작하도록 핵심
# dist-info 메타데이터를 명시적으로 보존한다.
for distribution_name in (
    "demucs",
    "huggingface-hub",
    "safetensors",
    "sphn",
    "SoundCard",
):
    extra_datas += copy_metadata(distribution_name)

a = Analysis(
    ["app.py"],
    pathex=[],
    binaries=([("resources/ffmpeg", "resources"), ("resources/tonematch_dsp.dylib", "resources")]
              if MAC else [("resources/ffmpeg.exe", "resources"), ("resources/tonematch_dsp.dll", "resources")]) + extra_binaries,
    datas=source_files + notice_files + [("resources/fonts", "resources/fonts"),
        ("resources/tonematch.ico", "resources"),
        ("resources/help_pick.png", "resources"),
        ("resources/guitar_reference.npz", "resources"),
        ("resources/quad_cortex_catalog.json", "resources")] + extra_datas,
    hiddenimports=sorted(set(hidden_imports)),
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=["matplotlib", "pandas", "torchaudio", "torchvision"],
    noarchive=False,
    optimize=1,
)
if MAC:
    # Universal sounddevice wheels also ship Windows PortAudio DLLs.
    # The upstream hook runs during Analysis, after collect_all above.
    def mac_entries(entries):
        return [entry for entry in entries if not entry[0].lower().endswith((".exe", ".dll"))]

    a.binaries = mac_entries(a.binaries)
    a.datas = mac_entries(a.datas)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name=APP_BASENAME,
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch="arm64" if MAC else None,
    codesign_identity=None,
    entitlements_file=None,
    icon="build/macos/ToneMatchTMP.icns" if MAC else "resources/tonematch.ico",
    version=None if MAC else "version_info.txt",
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=False,
    upx_exclude=[],
    name=APP_BASENAME,
)

if MAC:
    app = BUNDLE(
        coll,
        name="ToneMatch TMP.app",
        icon="build/macos/ToneMatchTMP.icns",
        bundle_identifier="io.github.jh-prime.tonematchtmp",
        version=APP_VERSION,
        info_plist={
            "CFBundleDisplayName": "ToneMatch TMP",
            "CFBundleShortVersionString": APP_VERSION,
            "CFBundleVersion": "1.27.1",
            "LSMinimumSystemVersion": "14.0",
            "NSHighResolutionCapable": True,
            "NSMicrophoneUsageDescription": "녹음을 시작할 때 선택한 오디오 입력을 사용합니다. ToneMatch TMP uses the selected audio input when you start a recording.",
        },
    )
