#!/bin/bash
set -euo pipefail
cd -- "$(dirname -- "$0")"
python3 tools/bundle.py pack build/runtime dist/cutglass-gr2.tar.gz
