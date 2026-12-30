#!/bin/bash
# Installs everything make_video_ko.py needs. Safe to run again. ffmpeg and Chromium (/opt/pw-browsers) must already exist.
set -e
CACHE="${ANT_CACHE:-$HOME/.cache/ant-news-ko}"; mkdir -p "$CACHE" "$HOME/.fonts"
[ -x "$CACHE/venv/bin/python" ] || python3 -m venv "$CACHE/venv"
"$CACHE/venv/bin/pip" install -q sherpa-onnx numpy soundfile playwright &
if ! ls "$CACHE"/sherpa-onnx-supertonic-3*/vocoder.int8.onnx >/dev/null 2>&1; then
  curl -sL --fail -m 300 https://github.com/k2-fsa/sherpa-onnx/releases/download/tts-models/sherpa-onnx-supertonic-3-tts-int8-2026-05-11.tar.bz2 | tar xj -C "$CACHE" &
fi
font() { # npm package, file name pattern
  local u t; t=$(mktemp -d)
  u=$(curl -s --fail -m 30 "https://registry.npmjs.org/$1/latest" | python3 -c "import json,sys;print(json.load(sys.stdin)['dist']['tarball'])")
  curl -s --fail -m 200 "$u" | tar xz -C "$t"; find "$t" -type f \( -name '*.ttf' -o -name '*.otf' \) | grep -E "$2" | while read -r f; do cp "$f" "$HOME/.fonts/"; done
}
font @expo-google-fonts/anton Anton &
font @expo-google-fonts/archivo-black Archivo &
font @expo-google-fonts/black-han-sans BlackHan &
font @expo-google-fonts/fira-sans '(400Regular|600SemiBold|700Bold|800ExtraBold)\.ttf' &
font pretendard 'static/Pretendard-[A-Za-z]+\.otf' &
wait
fc-cache -f
for f in "Anton" "Archivo Black" "Black Han Sans" "Fira Sans" "Pretendard"; do fc-list | grep -q "$f" || { echo "MISSING FONT $f"; exit 1; }; done
ls "$CACHE"/sherpa-onnx-supertonic-3*/vocoder.int8.onnx >/dev/null
"$CACHE/venv/bin/python" -c "import sherpa_onnx, soundfile, playwright"
echo "SETUP OK"
