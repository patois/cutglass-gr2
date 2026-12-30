# Cutglass 0.3.0 Beta 3 for GR-2

Scratch two independent decks, capture live input into rolling buffers, play
files as a continuous record and mix with the hardware crossfader. Check
**Settings → Global → About** for your version and build ID.

## Changes since Beta 2

- Open Files and tap **SEARCH** to find audio by filename with the on-screen
  US QWERTY keyboard. Search covers the open folder and its subfolders.
  Start at `/media` to include internal storage and connected USB drives.
- Tap **CANCEL SEARCH** to stop a scan. Browser symbols now display fully
  with software rendering.
- In FILE mode, turn Operator past the last track to preview the first,
  or turn back from the first to preview the last. Push to confirm.

## Build and install

For the ready-to-install ARM64 bundle, follow the installer and checksum
instructions on the [Beta 3 release page](https://github.com/patois/cutglass-gr2/releases/tag/v0.3.0-beta.3).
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
