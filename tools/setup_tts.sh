#!/usr/bin/env bash
# Downloads the Kokoro text-to-speech model (about 350 MB) into tools/models/.
# Model files are published on the kokoro-onnx GitHub releases page.
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p models
base=https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0
for f in kokoro-v1.0.onnx voices-v1.0.bin; do
  if [ ! -s "models/$f" ]; then
    echo "downloading $f"
    curl -fL -o "models/$f.part" "$base/$f" && mv "models/$f.part" "models/$f"
  fi
done
echo "voice model ready in tools/models/"
