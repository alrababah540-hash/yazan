# per-segment level matching, gentle denoise, then two-pass loudness
G="volume=volume='pow(10,(if(lt(t,4.9),-0.7,if(lt(t,11.867),1.9,if(lt(t,16.3),3,if(lt(t,17.233),1.7,if(lt(t,28.433),0.35,-0.9))))))/20)':eval=frame"
P="highpass=f=80,afftdn=nr=5:nf=-50,$G,acompressor=threshold=-24dB:ratio=1.8:attack=12:release=180:makeup=2"
M=$(ffmpeg -i base.mov -af "$P,loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json" -vn -f null - 2>&1 | sed -n '/^{/,/^}/p')
g(){ echo "$M" | python3 -c "import json,sys;print(json.load(sys.stdin)['$1'])"; }
ffmpeg -v error -y -i base.mov -framerate 30 -i g/fr/%05d.png -filter_complex "[0:v][1:v]overlay=format=auto:eof_action=pass,fade=t=out:st=35.65:d=0.25,format=yuv420p[v];[0:a]$P,loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=$(g input_i):measured_TP=$(g input_tp):measured_LRA=$(g input_lra):measured_thresh=$(g input_thresh):offset=$(g target_offset):linear=true,aresample=48000,afade=t=out:st=35.6:d=0.3[a]" -map "[v]" -map "[a]" -c:v libx264 -crf 17 -preset medium -profile:v high -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a aac -b:a 256k -movflags +faststart -t 35.9 ${1:-out.mp4}
