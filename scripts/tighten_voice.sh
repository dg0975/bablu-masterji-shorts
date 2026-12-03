#!/usr/bin/env bash
# Tighten narrated clips (horror stories): shorten pauses longer than 0.28 s and speed up slightly.
# usage: scripts/tighten_voice.sh <voice-dir> [tempo]   (default tempo 1.06; originals kept in <voice-dir>/orig)
set -euo pipefail
D=$1/clips; T=${2:-1.06}
mkdir -p "$1/orig"
for f in "$D"/*.wav; do
  b=$(basename "$f"); [ -f "$1/orig/$b" ] || cp "$f" "$1/orig/$b"
  ffmpeg -nostdin -v error -y -i "$1/orig/$b" -af "silenceremove=start_periods=1:start_threshold=-45dB:stop_periods=-1:stop_duration=0.28:stop_threshold=-42dB:stop_silence=0.22,atempo=$T" "$f"
done
echo "tightened $(ls "$D" | wc -l) clips (tempo $T)"
