#!/bin/bash
# Friends x Circus summer 2027 joint video - assemble 15s vertical (run from this folder)
set -e
A=../../../media/ads; M=../../../studio/music/applause/cuts/applause_tail_logo_3.8s.wav; R=../../real/2026-12-13_bravo-v03-promo-master.mp4
V="fps=30,scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1,format=yuv420p"
ffmpeg -v error -y \
 -ss 42.50 -t 1.40 -i $R -ss 0.30 -t 3.00 -i src/k1-out.mp4 -ss 0.05 -t 0.80 -i $R \
 -ss 53.00 -t 0.80 -i $R -ss 38.15 -t 0.70 -i $R -ss 39.05 -t 0.75 -i $R \
 -ss 47.75 -t 0.75 -i $R -ss 50.62 -t 0.62 -i $R -ss 1.375 -t 2.00 -i src/k2-out.mp4 \
 -i endcard/endcard.mp4 -loop 1 -t 15 -i endcard/tagline.png -i src/C50-summer-dream-build.m4a -i $M \
 -filter_complex "\
[0:v]$V,trim=duration=1.3333,setpts=PTS-STARTPTS[v0];[1:v]$V,trim=duration=3,setpts=PTS-STARTPTS[v1];[2:v]$V,trim=duration=0.7333,setpts=PTS-STARTPTS[v2];[3:v]$V,trim=duration=0.7333,setpts=PTS-STARTPTS[v3];[4:v]$V,trim=duration=0.6667,setpts=PTS-STARTPTS[v4];[5:v]$V,trim=duration=0.7,setpts=PTS-STARTPTS[v5];[6:v]$V,trim=duration=0.7,setpts=PTS-STARTPTS[v6];[7:v]$V,trim=duration=0.6333,setpts=PTS-STARTPTS[v7];[8:v]$V,trim=duration=2.0167,setpts=PTS-STARTPTS[v8];[9:v]$V,trim=duration=4.5,setpts=PTS-STARTPTS[v9];[v0][v1][v2][v3][v4][v5][v6][v7][v8][v9]concat=n=10:v=1:a=0[base];\
[10:v]format=rgba,fade=in:st=4.4:d=0.3:alpha=1,fade=out:st=8.2:d=0.3:alpha=1[tg];[base][tg]overlay=0:0:enable='between(t,4.3,8.55)',format=yuv420p[vout];\
[11:a]atrim=0:15,asetpts=N/SR/TB[mus];[12:a]adelay=10500|10500,volume=0.35[ap];[mus][ap]amix=inputs=2:normalize=0,atrim=0:15,afade=out:st=14.2:d=0.8[aout]" \
 -map "[vout]" -map "[aout]" -c:v libx264 -crf 17 -preset slow -profile:v high -r 30 -c:a aac -b:a 192k -ar 48000 -movflags +faststart -t 15 out/friends-circus-summer-916.mp4
