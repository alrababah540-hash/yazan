# frames:zoom per segment
segs="A:147:1.0 B:209:1.12 C:133:1.0 C2:28:1.16 D:160:1.0 D2:176:1.10 E:224:1.0"
i=0;in="";fc="";cat=""
for s in $segs; do IFS=: read n f z <<<"$s"; in="$in -i $n.mov"; d=$(python3 -c "print($f/30)")
fc="$fc[$i:v]scale=trunc(1080*$z/2)*2:trunc(1920*$z/2)*2:flags=lanczos,crop=1080:1920:(iw-1080)*0.46:(ih-1920)*0.5,setsar=1,trim=end_frame=$f,setpts=PTS-STARTPTS[v$i];[$i:a]apad,atrim=0:$d,asetpts=PTS-STARTPTS,afade=t=out:st=$(python3 -c "print($f/30-.03)"):d=0.03[a$i];"; cat="$cat[v$i][a$i]"; i=$((i+1)); done
ffmpeg -v error -y $in -filter_complex "$fc${cat}concat=n=$i:v=1:a=1[v][a]" -map "[v]" -map "[a]" -c:v libx264 -crf 12 -preset fast -c:a pcm_s16le base.mov
