#!/bin/bash
set -euo pipefail
cd -- "$(dirname -- "$0")"
export DEBIAN_SNAPSHOT=${DEBIAN_SNAPSHOT:-20261201T000000Z}
bash tools/configure-build-apt.sh
apt-get update
apt-get install -y --no-install-recommends build-essential python3 python3-venv ca-certificates git pkg-config lame libsdl2-2.0-0 libsdl2-dev libgles2-mesa-dev libegl1-mesa libgl1-mesa-dri libasound2
