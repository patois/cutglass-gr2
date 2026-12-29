# Cutglass 0.3.0 Beta 2 for GR-2

Scratch two independent decks, capture live input into rolling buffers, play
files as a continuous record and mix with the hardware crossfader. Check
**Settings → Global → About** for your version and build ID.

## Changes since Beta 1

- Scratch releases use the last part of the stroke to distinguish a slow glide
  from a deliberate stop. Some rounded stops can still drift.
- FILE can show a provisional BPM while SCANNING remains visible. The final
  reading can change as more of the track is analyzed.
- Files scans listed folders in the background and offers recovery hints when
  a folder changes or becomes unavailable.
- The Operator display shows the next action and track preview timeout.
  The illustrated manual now walks through playing, mixing and troubleshooting.
- Playback, waveform drawing and the stereo peak guard do less repeated work.

## Build and install

For the ready-to-install ARM64 bundle, follow the installer and checksum
instructions on the [Beta 2 release page](https://github.com/patois/cutglass-gr2/releases/tag/v0.3.0-beta.2).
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
