#!/bin/sh
# Rebuild the example tracks: two demo loops mastered inconsistently (before), then matched to -14 LUFS (after).
set -e
cd "$(dirname "$0")"
SYN='0.5*sin(2*PI*220*t)*(0.6+0.4*sin(2*PI*2*t))+0.3*sin(2*PI*277.2*t)+0.25*sin(2*PI*329.6*t)+0.4*sin(2*PI*55*t)*exp(-6*(t-floor(2*t)/2))'
ffmpeg -loglevel error -y -f lavfi -i "aevalsrc=$SYN:s=32000:d=8" -af "volume=14dB,alimiter=limit=0.99:level=false" -c:a flac before/demo-a.flac
ffmpeg -loglevel error -y -f lavfi -i "aevalsrc=$SYN:s=32000:d=8" -af "volume=-12dB" -c:a flac before/demo-b.flac
for f in demo-a demo-b; do
  ffmpeg -loglevel error -y -i before/$f.flac -af "loudnorm=I=-14:TP=-1.5:LRA=11,aresample=32000" -c:a flac after/$f.flac
done
