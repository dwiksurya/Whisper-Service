#!/usr/bin/env bash
set -euo pipefail

ROOT=${1:-/opt}
MODEL=${2:-base.en}

sudo apt-get update
sudo apt-get install -y git cmake build-essential ffmpeg

if [ ! -d "$ROOT/whisper.cpp" ]; then
  sudo git clone https://github.com/ggml-org/whisper.cpp.git "$ROOT/whisper.cpp"
fi

cd "$ROOT/whisper.cpp"
sudo git pull

sudo cmake -B build
sudo cmake --build build -j --config Release

sudo bash ./models/download-ggml-model.sh "$MODEL"

echo "Done. whisper-cli: $ROOT/whisper.cpp/build/bin/whisper-cli"
echo "Model: $ROOT/whisper.cpp/models/ggml-$MODEL.bin"
