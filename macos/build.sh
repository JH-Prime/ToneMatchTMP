#!/usr/bin/env bash
# Run from the project root on a clean Apple Silicon runner.
set -euo pipefail
[[ "$(uname -s)" == Darwin && "$(uname -m)" == arm64 ]]
export MACOSX_DEPLOYMENT_TARGET=14.0
mkdir -p build/macos
root="$PWD"
stage="$PWD/build/macos"
python3 -m venv "$stage/env"
source "$stage/env/bin/activate"
python -c "import platform, tkinter, sys; assert platform.machine() == 'arm64' and sys.version_info[:2] == (3,12); print(tkinter.TkVersion)"
grep -Ev '^(pywin32-ctypes|pefile)==' requirements.txt > "$stage/runtime.txt"
echo 'macholib==1.16.4' >> "$stage/runtime.txt"
python -m pip install --no-cache-dir --only-binary=:all: -r "$stage/runtime.txt"
python -m pip check
python tools/collect_licenses.py --requirements "$stage/runtime.txt" --destination licenses/runtime --inventory THIRD_PARTY_RUNTIME_INVENTORY.txt

clang++ -dynamiclib -std=c++17 -O3 -arch arm64 -ffp-contract=off -install_name @rpath/tonematch_dsp.dylib \
  native/tonematch_dsp.cpp -o resources/tonematch_dsp.dylib
python -c 'from native_dsp import native_runtime_info; info=native_runtime_info(); print(info); assert info["available"]'
python -c 'from PIL import Image; Image.open("resources/tonematch.ico").convert("RGBA").save("build/macos/ToneMatchTMP.icns",format="ICNS")'

# Keep exact source and licenses for the two LGPL components next to the app.
mkdir -p "$stage/components"
cd "$stage/components"
fetch() {
  curl --fail --proto '=https' --proto-redir '=https' --location --retry 3 --max-time 120 "$1" -o "$2"
  printf '%s  %s\n' "$3" "$2" | shasum -a 256 -c -
}
fetch https://distfiles.macports.org/lame/lame-3.100.tar.gz lame-3.100.tar.gz \
  ddfe36cab873794038ae2c1210557ad34857a4b6bdc515785d1da9e175b1da1e
fetch https://ffmpeg.org/releases/ffmpeg-8.1.4.tar.xz ffmpeg-8.1.4.tar.xz \
  8155bdaf6640bfcec206d543a152832d1737a225eb64edf7d9e4f912f0f04bac
cd "$stage"
tar xzf components/lame-3.100.tar.gz
tar xf components/ffmpeg-8.1.4.tar.xz
cp lame-3.100/COPYING "$root/licenses/LAME-COPYING.txt"
cp ffmpeg-8.1.4/COPYING.LGPLv2.1 "$root/licenses/FFmpeg-LGPL-2.1.txt"
cd lame-3.100
CFLAGS="-O2 -Wno-error=implicit-function-declaration" ./configure --prefix="$stage/local" \
  --build=arm-apple-darwin --disable-shared --enable-static --disable-frontend --disable-gtktest > "$stage/encoder.log"
make -j3 > /dev/null
make install > /dev/null

cd "$stage/ffmpeg-8.1.4"
./configure --disable-autodetect --disable-network --disable-doc --disable-debug \
  --disable-everything --disable-programs --enable-ffmpeg --disable-avdevice \
  --extra-cflags="-I$stage/local/include" --extra-ldflags="-L$stage/local/lib" \
  --enable-libmp3lame --enable-protocol=file,pipe,fd \
  --enable-filter=aresample,aformat,anull,atrim,apad,pan,volume,asetpts,abuffer,abuffersink \
  --enable-muxer=wav,mp3,pcm_s16le,pcm_f32le,null --enable-encoder=pcm_s16le,pcm_f32le,libmp3lame \
  --enable-parser=aac,aac_latm,flac,mpegaudio,opus,vorbis,ac3 \
  --enable-demuxer=wav,aiff,mov,mp3,flac,aac,ogg,matroska,asf,avi,mpc,mpc8,wavpack,caf,ac3,mpegts,mpegps,flv,pcm_s16le,pcm_f32le \
  --enable-decoder='pcm_*,aac,aac_latm,ac3,eac3,alac,flac,mp1,mp2,mp3,mp3float,opus,vorbis,wmav1,wmav2,wmapro,wmalossless,wavpack,adpcm_*,mpc7,mpc8' \
  || { tail -60 ffbuild/config.log; exit 1; }
make -j3 ffmpeg > /dev/null
cp ffmpeg "$root/resources/ffmpeg"
cd "$root"
otool -L resources/ffmpeg
resources/ffmpeg -hide_banner -version
python -m PyInstaller --noconfirm --clean ToneMatchTMP.spec
