#!/usr/bin/env bash
# SPDX-License-Identifier: MIT
set -eu
version=$(cat VERSION)
number='(0|[1-9][0-9]*)'
if [[ ${1:-} != "v$version" || ! $version =~ ^$number\.$number\.$number(-(alpha|beta|rc)\.[1-9][0-9]*)?$ ]]; then
    echo "Expected vMAJOR.MINOR.PATCH with optional -alpha.N, -beta.N or -rc.N matching VERSION" >&2
    exit 1
fi
case "$version" in
    *-*) echo prerelease=true ;;
    *) echo prerelease=false ;;
esac
