#!/bin/bash
set -euo pipefail
export GR2_APP_ROOT=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd -P)
exec /bin/bash "$GR2_APP_ROOT/current/launch.sh" "$@"
