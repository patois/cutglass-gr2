# Cutglass 0.3.0 Beta 4 for GR-2

Scratch two independent decks, capture live input into rolling buffers, play
files as a continuous record and mix with the hardware crossfader. Check
**Settings → Global → About** for your version and build ID.

## Changes since Beta 3

- LIVE counters follow sustained tempo changes and hold through short fills.
  Half-time and double-time readings are still possible.
- Matching LIVE inputs at the same nonzero gain share one analysis. Each
  deck keeps its own pitch and RPM. FILE playback and detection are unchanged.
- Guided desktop setup verifies the release and installs over USB networking.

## Build and install

For the ready-to-install ARM64 bundle, follow the installer and checksum
instructions on the [Beta 4 release page](https://github.com/patois/cutglass-gr2/releases/tag/v0.3.0-beta.4).
Keep your existing data directory when upgrading.

To build from source, download both `cutglass-gr2-source.tar.gz` and its `.sha256` file. On a
dedicated Debian 12 ARM64 builder, run the following in the download directory.

```sh
sha256sum -c cutglass-gr2-source.tar.gz.sha256
tar -xzf cutglass-gr2-source.tar.gz
cd cutglass-gr2
```

Follow BUILDING.md for dependencies, compilation, verification and installation.

## Testing and feedback

Scratch feel, touch latency, live USB input reliability and sustained operation
under heavy load still need evaluation. Please include the version, build ID,
input mode, steps and expected and observed behavior in feedback. Leave
personal recordings and private paths out of reports.
