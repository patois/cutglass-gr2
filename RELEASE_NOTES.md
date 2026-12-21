## Cutglass 0.3.0 Beta 1 for GR-2

Scratch two independent decks, capture live input into rolling buffers, play
files as a continuous record and mix with the hardware crossfader. Check
**Settings → Global → About** for your version and build ID.

### Build and install

Download both `cutglass-gr2-source.tar.gz` and its `.sha256` file. On a
dedicated Debian 12 ARM64 builder, run the following in the download directory.

```sh
sha256sum -c cutglass-gr2-source.tar.gz.sha256
tar -xzf cutglass-gr2-source.tar.gz
cd cutglass-gr2
```

Follow BUILDING.md for dependencies, compilation, verification and installation.
This beta ships as source only. Keep the existing data directory when upgrading.

### Testing and feedback

Scratch feel, touch latency, live USB input reliability and sustained operation
under heavy load still need evaluation. Please include the version, build ID,
input mode, steps and expected and observed behavior in feedback. Leave
personal recordings and private paths out of reports.
