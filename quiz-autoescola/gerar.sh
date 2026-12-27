#!/bin/sh
# Uso: sh gerar.sh <python com piper-tts e numpy> <voz.onnx> <pasta temporária>
# Edite quiz.json para mudar as perguntas. Requer node + playwright e ffmpeg.
cd "$(dirname "$0")" && "$1" audio.py "$2" "$3" || exit 1
for f in "$3"/*-*.json; do b=$(basename "$f" .json)
node render.mjs "$f" "$3/$b.v.mp4" && ffmpeg -y -v error -i "$3/$b.v.mp4" -i "$3/$b.wav" -c:v copy -af "aformat=channel_layouts=stereo,loudnorm=I=-14:TP=-1.5:LRA=11,volume=0.7dB,alimiter=limit=0.84:level=0" -ar 48000 -c:a aac -b:a 192k -movflags +faststart "$b.mp4" && echo "ok $b"; done
