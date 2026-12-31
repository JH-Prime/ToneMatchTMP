"""Validate the Apple Silicon developer ZIP after a Mac-native round trip."""

from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import platform
import plistlib
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from catalog import APP_VERSION
from tools.verify_headless import verify

NAME = f"ToneMatchTMP-v{APP_VERSION}"
STEM = NAME + "-macOS-arm64"
APP = "ToneMatch TMP.app"


def require(ok, reason):
    if not ok:
        raise RuntimeError(reason)


def run(*args, **kwargs):
    subprocess.run(args, check=True, **kwargs)


def check_executable(binary):
    require(binary.is_file() and os.access(binary, os.X_OK), f"Not executable: {binary.name}")
    run("lipo", binary, "-verify_arch", "arm64")
    libs = subprocess.check_output(["otool", "-L", binary], text=True).splitlines()[1:]
    for dep in libs:
        require(dep.strip().startswith(("@", "/System/", "/usr/lib/")), f"Unbundled dependency: {dep}")


def check_bundle(folder):
    bundle = folder / APP
    contents = bundle / "Contents"
    metadata = plistlib.loads((contents / "Info.plist").read_bytes())
    require(metadata.get("CFBundleShortVersionString") == APP_VERSION, "Incorrect app version")
    require(metadata.get("NSMicrophoneUsageDescription") and metadata.get("CFBundleExecutable") == NAME,
            "Missing privacy notice or wrong launcher")
    require((contents / "Resources" / metadata["CFBundleIconFile"]).is_file(), "Missing application icon")
    for item in bundle.rglob("*"):
        if item.is_symlink():
            require(item.resolve(strict=True).is_relative_to(bundle.resolve()), "External symlink in app")
        require(item.suffix.lower() not in {
            ".wav", ".mp3", ".flac", ".m4a", ".nam", ".ckpt", ".safetensors", ".pfx", ".key", ".exe", ".dll",
        } and not item.name.endswith(".local.json"), "Unexpected runtime payload: " + item.name)
    binary = contents / "MacOS" / NAME
    resources = contents / "Frameworks" / "resources"
    ffmpeg = resources / "ffmpeg"
    portaudio = tuple(contents.rglob("libportaudio.dylib"))
    require(portaudio and all(p.is_file() for p in portaudio), "Missing Mac PortAudio library")
    for target in (binary, ffmpeg, resources / "tonematch_dsp.dylib"):
        check_executable(target)
    run("codesign", "--verify", "--deep", "--strict", bundle)
    with tempfile.TemporaryDirectory(prefix="TMP 진단 ") as scratch:
        home = Path(scratch)
        # Synthetic silence only, decoded and encoded off line, without opening a device.
        mp3 = home / "연습.mp3"
        run(ffmpeg, "-v", "error", "-f", "s16le", "-ar", "44100", "-ac", "2", "-i", "pipe:0",
            "-c:a", "libmp3lame", mp3, input=bytes(44100 * 4))
        pcm = subprocess.check_output([ffmpeg, "-v", "error", "-i", mp3, "-f", "s16le", "pipe:1"])
        require(len(pcm) > 160000, "MP3 round trip failed")
        report = home / "check.json"
        env = dict(os.environ, HOME=str(home), PATH="/usr/bin:/bin", PYINSTALLER_RESET_ENVIRONMENT="1",
                   HF_HUB_OFFLINE="1", PYTHONNOUSERSITE="1")
        for key in ("VIRTUAL_ENV", "PYTHONPATH", "PYTHONHOME", "NUMBA_CACHE_DIR", "DYLD_LIBRARY_PATH"):
            env.pop(key, None)
        proc = subprocess.run([binary, "--self-test-output", report], cwd=home, env=env, timeout=480)
        require(report.is_file(), f"Self-test did not write a report (exit {proc.returncode})")
        result = json.loads(report.read_text(encoding="utf-8"))
        if proc.returncode or not result.get("ok"):
            print(json.dumps(result, ensure_ascii=False)[:6000])
            raise RuntimeError("Frozen application failed its offline self-test")
        dsp = result["native_dsp"]
        require(result["app_version"] == APP_VERSION and dsp["backend"] == "cpp" and dsp["parity_ok"]
                and dsp["float32_parity_ok"], "Incorrect version or native DSP fallback")
        require(not (contents / "MacOS" / "data").exists(), "Application wrote data inside the bundle")
    run("codesign", "--verify", "--deep", "--strict", bundle)


def main():
    require(sys.platform == "darwin" and platform.machine() == "arm64", "An ARM Mac runner is required")
    tests = verify(pattern="test_mac*.py")
    require(tests["ok"] and tests["tests"] > 0 and not tests["skipped"], "Mac path tests failed")
    dist = ROOT / "dist"
    archive = dist / (STEM + ".zip")
    with tempfile.TemporaryDirectory() as tmp:
        package = Path(tmp) / STEM
        package.mkdir()
        run("ditto", dist / APP, package / APP)
        shutil.copytree(ROOT / "build/macos/components", package / "Sources")
        shutil.copyfile(ROOT / "macos/build.sh", package / "Sources/build.sh")
        shutil.copyfile(ROOT / "macos/README_KO.md", package / "README_KO.md")
        run("ditto", "-c", "-k", "--keepParent", package, archive)
    with tempfile.TemporaryDirectory() as tmp:
        run("ditto", "-x", "-k", archive, tmp)
        check_bundle(Path(tmp) / STEM)
    with archive.open("rb") as stream:
        sha = hashlib.file_digest(stream, "sha256").hexdigest()
    receipt = dict(version=APP_VERSION, commit=os.environ.get("GITHUB_SHA"), machine=platform.machine(),
                   runner=platform.mac_ver()[0], archive=archive.name, size=archive.stat().st_size,
                   sha256=sha, guarded_tests=tests["tests"], ad_hoc_signature_verified=True,
                   developer_id=False, notarized=False, frozen_self_test=True,
                   native_audio_dsp=True, mp3_round_trip=True, ui_tested=False, playback_tested=False)
    document = json.dumps(receipt, indent=2)
    print(document)
    (dist / "mac-checks.json").write_text(document + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
