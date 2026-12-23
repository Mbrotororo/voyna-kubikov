#!/bin/bash
# sheet.sh out.jpg a.jpg b.jpg ... : до восьми снимков на одном листе по два в ряд
cd "$(dirname "$0")/../../shots"; out=$1; shift; i=(); f=""; r=""; n=0
for a in "$@"; do i+=(-i "$a"); f+="[$n]scale=960:460:force_original_aspect_ratio=increase,crop=960:460[a$n];"; n=$((n+1)); done
[ $((n%2)) = 1 ] && { i+=(-i "$1"); f+="[$n]scale=960:460,drawbox=t=fill[a$n];"; n=$((n+1)); }
for ((k=0;k<n;k+=2)); do f+="[a$k][a$((k+1))]hstack[r$k];"; r+="[r$k]"; done
if [ $n = 2 ]; then f="${f%[r0];}"; else f+="${r}vstack=$((n/2))"; fi
/c/1DEX1/tools/ffmpeg.exe -v error -y "${i[@]}" -filter_complex "$f" "$out" && echo ok
