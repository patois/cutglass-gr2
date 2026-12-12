#!/bin/bash
set -euo pipefail
cd -- "$(dirname -- "$0")"
if [ "$(uname -s):$(uname -m)" != Linux:aarch64 ]; then
  echo 'Use a native Debian 12 ARM64 builder.' >&2; exit 1
fi
. /etc/os-release
[ "$ID:$VERSION_ID" = debian:12 ]
if [ -e /home/gr2/ursengine ] || [ -e /usr/local/libexec/gr2-boot-hook.py ]; then
  echo 'Build only in a dedicated builder.' >&2; exit 1
fi
python3 tools/build.py "$@"
