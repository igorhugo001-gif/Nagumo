#!/bin/sh
# Uso: sh gerar.sh <python com kokoro-onnx e numpy> <kokoro-v1.0.onnx> <voices-v1.0.bin> <pasta temporária>
# Modelos: github.com/thewh1teagle/kokoro-onnx/releases/tag/model-files-v1.0
# Edite quiz.json para mudar as perguntas. Requer node + playwright e ffmpeg.
cd "$(dirname "$0")" && "$1" audio.py "$2" "$3" "$4" || exit 1
for f in "$4"/*-*.json; do b=$(basename "$f" .json)
node render.mjs "$f" "$4/$b.v.mp4" && ffmpeg -y -v error -i "$4/$b.v.mp4" -i "$4/$b.wav" -c:v copy -af "aformat=channel_layouts=stereo,loudnorm=I=-14:TP=-1.5:LRA=11,volume=0.7dB,alimiter=limit=0.84:level=0" -ar 48000 -c:a aac -b:a 192k -movflags +faststart "$b.mp4" && echo "ok $b"; done
