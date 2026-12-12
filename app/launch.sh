#!/bin/bash
set -euo pipefail
runtime=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd -P)
export PYTHONDONTWRITEBYTECODE=1
export SDL_VIDEODRIVER=${SDL_VIDEODRIVER:-kmsdrm}
export SDL_KMSDRM_REQUIRE_DRM_MASTER=1
exec /usr/bin/python3 -I "$runtime/cutglass.py" "$@"
