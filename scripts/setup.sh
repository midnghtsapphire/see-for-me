#!/usr/bin/env bash
# Download the llama.cpp b11938 CPU binaries and the VisionPsy2-850M GGUF files.
# Nothing here needs a GPU or an API key.
set -euo pipefail
cd "$(dirname "$0")/.."
TAG=b11938
mkdir -p bin models
if [ ! -x "bin/llama-$TAG/llama-mtmd-cli" ]; then
  case "$(uname -s)-$(uname -m)" in
    Linux-x86_64)  ASSET="llama-$TAG-bin-ubuntu-x64.tar.gz" ;;
    Linux-aarch64) ASSET="llama-$TAG-bin-ubuntu-arm64.tar.gz" ;;
    *) echo "No prebuilt binary chosen for this system. Build llama.cpp $TAG yourself and set LLAMA_MTMD_CLI."; exit 1 ;;
  esac
  curl -sL -o bin/llama.tgz "https://github.com/ggml-org/llama.cpp/releases/download/$TAG/$ASSET"
  tar -xzf bin/llama.tgz -C bin
  rm bin/llama.tgz
fi
for f in VisionPsy2-850M-q4_k_m-imat.gguf mmproj-VisionPsy2-850M-q8.gguf; do
  if [ ! -s "models/$f" ]; then
    curl -sL -o "models/$f" "https://huggingface.co/qvac/VisionPsy2-850M-GGUF/resolve/main/$f"
  fi
done
if python3 -c "import PIL, numpy" 2>/dev/null; then
  echo "Pillow and NumPy are already installed."
elif python3 -m pip --version >/dev/null 2>&1; then
  python3 -m pip install -q -r requirements.txt
elif command -v uv >/dev/null 2>&1; then
  uv pip install --system -r requirements.txt || uv pip install -r requirements.txt
else
  echo "Install Pillow and NumPy, for example: pip install -r requirements.txt"
fi
echo "Optional, for spoken readings: install espeak-ng (for example: sudo apt-get install espeak-ng)"
echo "Setup done. Try: python3 -m seeforme.agent examples/01_medicine_label.png"
