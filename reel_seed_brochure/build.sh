#!/usr/bin/env bash
# Concat rendered segments, master audio to -14 LUFS / -1 dBTP, mux, write SRT.
set -euo pipefail
cd "$(dirname "$0")"
ls build/seg_*.mp4 | sort | sed "s/^/file '/; s/$/'/; s#file '#file '$(pwd)/#" > build/concat.txt
ffmpeg -loglevel error -y -f concat -safe 0 -i build/concat.txt -c copy build/video.mp4
ffmpeg -loglevel error -y -i build/mix.wav -af loudnorm=I=-14:TP=-1.0:LRA=9 -ar 48000 build/mix_master.wav
mkdir -p output
ffmpeg -loglevel error -y -i build/video.mp4 -i build/mix_master.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 320k -shortest -movflags +faststart output/seed_residences_brochure_reel_1080x1920.mp4
../tools/venv/bin/python - <<'EOF'
import json
N=json.load(open('audio/narration.json')); D=json.load(open('audio/vo/durations.json'))
f=lambda s:'%02d:%02d:%02d,%03d'%(s//3600,s%3600//60,int(s%60),round((s-int(s))*1000)%1000)
open('output/seed_residences_brochure_reel.srt','w').write('\n'.join(f"{i+1}\n{f(L['t'])} --> {f(L['t']+D[L['id']])}\n{L['text']}\n" for i,L in enumerate(N['lines'])))
EOF
ffprobe -v error -show_entries format=duration:stream=codec_name,width,height,r_frame_rate -of compact output/seed_residences_brochure_reel_1080x1920.mp4
