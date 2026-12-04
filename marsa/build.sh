#!/usr/bin/env bash
# Master audio (two-pass loudnorm -14 LUFS / -1 dBTP) and mux with the rendered picture.
set -euo pipefail
cd "$(dirname "$0")"
IN=audio/build/mix.wav
J=$(ffmpeg -hide_banner -i $IN -af loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json -f null - 2>&1 | sed -n '/^{/,/^}/p')
g(){ echo "$J" | python3 -c "import json,sys;print(json.load(sys.stdin)['$1'])"; }
ffmpeg -v error -y -i $IN -af "loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=$(g input_i):measured_TP=$(g input_tp):measured_LRA=$(g input_lra):measured_thresh=$(g input_thresh):offset=$(g target_offset):linear=true,aresample=48000" -ar 48000 audio/build/master.wav
ffmpeg -v error -y -i build/video.mp4 -i audio/build/master.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 320k -ar 48000 -ac 2 \
  -shortest -movflags +faststart -metadata title="MARSA VIEWS — FOUR YEARS LATER" output/MARSA-VIEWS-FOUR-YEARS-LATER.mp4
echo built
