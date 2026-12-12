# SPDX-License-Identifier: GPL-3.0-or-later
# Adapted from dragonfly-reverb-gr2 integration; see tools/provenance.json.
FROM debian:12@sha256:1d04200c2ece1d4d75a2a6f8e11ebce7d86a2ae28b34bb2c9cbb3ee9f4953e75
ARG DEBIAN_SNAPSHOT=20261201T000000Z
COPY . /src
RUN bash /src/prepare-build.sh
WORKDIR /src
ENTRYPOINT ["/bin/bash", "/src/build.sh"]
