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

# Dialogue + music stems for ducking.py (in stems/ so loudness.py on before/ and after/ sees only the masters): speech-like bursts (1.2 s on, 0.8 s off) and a music bed.
# before: the bed stays at one level, close under the voice. after: sidechain-ducked under the voice and lowered.
ffmpeg -loglevel error -y -f lavfi -i "anoisesrc=c=pink:r=32000:a=0.5:d=8:s=7" \
  -af "bandpass=f=900:width_type=o:w=2,volume='if(lt(mod(t,2),1.2),1,0)':eval=frame,loudnorm=I=-16:TP=-2" -ar 32000 -c:a flac stems/voice.flac
ffmpeg -loglevel error -y -f lavfi -i "aevalsrc=$SYN:s=32000:d=8" -af "loudnorm=I=-20:TP=-2" -ar 32000 -c:a flac before/stems/music-bed.flac
ffmpeg -loglevel error -y -i before/stems/music-bed.flac -i stems/voice.flac -filter_complex \
  "[0:a]volume=-6dB[m];[m][1:a]sidechaincompress=threshold=0.03:ratio=4:attack=20:release=300:makeup=1" -ar 32000 -c:a flac after/stems/music-bed.flac
