<!-- SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0 -->
<!-- Copyright (c) 2026 sdkboi -->
# Cutglass for GR-2

Scratch live input or audio files on two independent turntables. Press **MIX** to see both decks and use the fader to blend them.

[![RISOGRAPH with blue and red vinyl, both decks playing and the crossfader centred](docs/screenshots/risograph.png)](docs/screenshots/risograph.png)

Each deck records a rolling history of live audio or plays a playlist as one
continuous record. Scratch across track boundaries, cue either deck, and shape
the mix with three-band EQ and adjustable crossfader curves.

In MIX, colored corners and a filled badge mark the focused deck.
Tap the other badge to move focus there. The right-bank
legend shows the current values. Press EQ to switch between EQ and utility.

Press **MAC** to browse files. Use **ADD BOOKMARK** to save a folder.
To return, choose **BOOKMARKS**, highlight the folder and push Operator.

Tap **SEARCH**, type part of an audio filename on the US QWERTY keyboard,
then tap **ENTER**. The temporary results folder lists matches in the open folder
and its subfolders. Start at `/media` to include internal storage and USB drives. Tap **CANCEL SEARCH** during a scan
or **FILES** after it finishes to return with your selection intact.

In FILE mode, the thin bar above each waveform shows your place in the
current track. The square follows playback and the tick marks a cue in
that track. The larger clock shows elapsed time in the playlist or loop.
Turn Operator to preview a track and push to confirm. Selection wraps from
last to first and first to last, even with repeat off. A new confirmation
replaces a pending track change on that deck.
Each waveform shows its own BPM or scan status when beat counters are on.
A number beside **SCANNING** is an early estimate. It can change as Cutglass hears more of the track.
**RETRYING** means a BPM scan failed and Cutglass will try again.
If you see **TOO SHORT** or need a tempo now, tap the BPM card, tap four
steady beats and choose **USE TAPPED BPM**.

**Shift+Menu** saves up to 30 seconds of live input in the background.
Each deck has its own WAV. Move a take you want to keep before exporting
that deck again. See [Save a live passage](docs/manual/MANUAL.md#save-a-live-passage).

[Take the screenshot tour](TOUR.md) · [Read the user manual](docs/manual/MANUAL.md) · [Look up a control](CONTROLS.md)

[Download Beta 4 for GR-2](https://github.com/patois/cutglass-gr2/releases/tag/v0.3.0-beta.4) · [Release notes](RELEASE_NOTES.md)

## Guided setup

[macOS](https://github.com/patois/cutglass-gr2/releases/download/v0.3.0-beta.4/cutglass-gr2-setup-macos.zip) · [Windows x64](https://github.com/patois/cutglass-gr2/releases/download/v0.3.0-beta.4/cutglass-gr2-setup-windows-x64.zip) · [Linux x64](https://github.com/patois/cutglass-gr2/releases/download/v0.3.0-beta.4/cutglass-gr2-setup-linux-amd64.tar.gz) · [Linux ARM64](https://github.com/patois/cutglass-gr2/releases/download/v0.3.0-beta.4/cutglass-gr2-setup-linux-arm64.tar.gz) · [Setup source](https://github.com/patois/cutglass-gr2/releases/download/v0.3.0-beta.4/cutglass-gr2-setup-source.zip) · [Checksums](https://github.com/patois/cutglass-gr2/releases/download/v0.3.0-beta.4/cutglass-gr2-setup-SHA256SUMS.txt)

Extract the archive for your computer and open Cutglass Setup. Your browser will open a local guide. Close Cutglass and leave GR-2 Launcher open. Connect USB and enable Tools → USB Network / SSH. Select Connect to GR-2, check the fingerprint on a trusted connection and confirm installation. Setup uses the factory login unless you enter a different password. It verifies the download and preserves existing data. Open Cutglass from the launcher when setup finishes.

macOS builds are ad hoc signed and Windows builds are unsigned. If your system blocks setup, use the manual instructions below.

## Get started

For a source build, use a **Debian 12 ARM64** machine. Follow the [build and installation guide](BUILDING.md)
and check [GR-2 Launcher compatibility](BUILDING.md#launcher-compatibility) before installing.

**Lower Master before opening Cutglass.** Deck 1 starts with its motor on,
so a saved playlist can start playing when it loads. Deck 2 starts stopped.

1. Press **WIN** for Deck 1 or **FIL** for Deck 2.
2. Press **MAC** to choose files in playback order, then tap **LOAD**.
   For live input, hold **Shift** and turn **Operator** to preview a source.
   Release **Shift** and push **Operator** to confirm. The bottom-right
   prompt shows what Operator does next when the transport bar is visible.
3. Press **Play** to start a stopped deck. Touch the vinyl to hold it, drag
   around the spindle to scratch, then lift your finger to let it spin.
4. Press **MIX** to see both decks. Tap a deck badge to focus its controls
   and move the physical fader to blend the decks. If you wake the screen
   with the fader, cross the saved mix to take control again.

Press **Menu** for Settings or **Shift + MIX** for the interactive control guide.
In Settings, GLOBAL / ABOUT shows the last deck frame rate, actual main
buffer size and output XRUN count. Settings save automatically. The [starting-point profile](PROFILE.md) suggests
a setup for your first session.

## Project details

[Browse all documentation](docs/README.md) by task, from initial setup to development and testing.

- [Technical notes](REFERENCE.md) cover recording limits, scratch response, audio and display behavior.
- [Roadmap](ROADMAP.md) and [validation results](VALIDATION.md) track outstanding work, including physical scratch testing.
- [Release process](RELEASE.md) and [manual authoring](docs/manual/AUTHORING.md) cover packaging and PDF generation.

## License

Cutglass is source-available careware by **sdkboi**. If it brings you joy,
consider supporting a charity you trust or doing something kind; this is entirely
voluntary. Paid DJ sets, performances, commercial recordings and monetized
creative work are welcome. Selling the covered software, charging for access or
including it in paid products requires separate permission. Shared derivatives
must provide corresponding source under the same terms. Earlier grants and
separately licensed components retain their rights. See [licensing](LICENSING.md).
