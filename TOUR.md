<!-- SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0 -->
<!-- Copyright (c) 2026 sdkboi -->
# Cutglass screenshot tour

Scratch live input or audio files on two independent turntables. Press **MIX** to see both decks and use the fader to blend them.

[![RISOGRAPH with blue and red vinyl, both decks playing and the crossfader centred](docs/screenshots/risograph.png)](docs/screenshots/risograph.png)

The colored corners and filled **DECK 1** badge show where the top knobs and Play button will act. Tap **DECK 2** to switch focus without changing the mix.

Press **WIN** or **FIL** to see a single deck. Move the waveforms to the sides to keep both inputs in view while scratching. The screenshots use example tracks and synthetic waveforms.

| Both decks · **MIX** | Deck 1 · **WIN** |
| --- | --- |
| [![ORBITAL with blue and violet records and horizontal waveforms](docs/screenshots/orbital.png)](docs/screenshots/orbital.png) **ORBITAL** | [![DUB with a wood surround, black record and vertical waveforms](docs/screenshots/dub.png)](docs/screenshots/dub.png) **DUB** |
| [![8BIT with matching red and blue decks and pixel art labels](docs/screenshots/8bit.png)](docs/screenshots/8bit.png) **8BIT** | [![SUGAR with pink vinyl, a rose label and the pitch slider on the right](docs/screenshots/sugar.png)](docs/screenshots/sugar.png) **SUGAR** |

## Feature tour

Press **Menu** for settings or **Shift + MIX** for the [interactive control guide](docs/screenshots/guide.png). Select any screenshot to view it full size.

### Choose a source for each deck

| File browser | Live USB-C input |
| --- | --- |
| [![Three files numbered in playback order, starting with Drum break.flac](docs/screenshots/browser.png)](docs/screenshots/browser.png) | [![Input selector with analog active and USB highlighted for preview](docs/screenshots/usb-input.png)](docs/screenshots/usb-input.png) |
| Press **MAC** and tap files in playback order. **LOAD** joins them into one record you can scratch across track boundaries. Hold **Shift** to append instead. The example uses sample filenames. | Hold **Shift** and turn **Operator** to preview a source. Push **Operator** to confirm USB. Here analog is still active. You can also feed one deck from the other. |

### Adjust the feel and sound of the record

| Slipmat and record mass | Pickup types |
| --- | --- |
| [![Advanced Vinyl with slipmat friction at 0.220 and record mass at 140 grams](docs/screenshots/slipmat.png)](docs/screenshots/slipmat.png) | [![Deck 1 Vinyl settings with PHONO III selected](docs/screenshots/pickup.png)](docs/screenshots/pickup.png) |
| Open **Deck → Vinyl → Advanced Vinyl**. Lower **Slipmat** for more slip under your hand or raise it for a firmer grip on the platter. Adjust **Record Mass** separately to change inertia. | In **Deck → Vinyl → Pickup**, try **Digital** for clean playback or **Phono** for a speed-sensitive sound with RIAA equalization. **Phono II** adds cartridge loading and a 20 Hz low cut. Experimental **Phono III** adds arm and stylus damping and soft overload. |

### Shape the mix

| Three-band DJ EQ | Crossfader curves |
| --- | --- |
| [![Control guide showing Deck 1 bass fully cut in Isolator mode](docs/screenshots/eq.png)](docs/screenshots/eq.png) | [![Crossfader selector comparing four gain curves with Equal Power active](docs/screenshots/curves.png)](docs/screenshots/curves.png) |
| With **EQ** lit, the left encoder column controls Deck 1 and the right controls Deck 2. From top to bottom, adjust highs, mids, lows and trim. Under **Global → Audio → EQ Type**, switch from **Classic** to **Isolator** to cut a band completely. | With **EQ** unlit, turn the top-right encoder. **Blend** keeps both decks at full gain in the centre. **Sharp** gives quick cuts with adjustable cut lag. At the centre, **Equal Power** drops each deck by 3 dB and **Linear** by 6 dB. |

### Monitor a deck or leave the mix running

| USB-A headphone cueing | Screen saver |
| --- | --- |
| [![Global Audio with Phones Source set to Deck 2 and USB Phones Output off](docs/screenshots/usb-cue.png)](docs/screenshots/usb-cue.png) | [![Screen saver set to Bouncing Vinyl after three minutes with low LED brightness](docs/screenshots/saver.png)](docs/screenshots/saver.png) |
| In **Global → Audio → USB Phones Output**, choose a USB-A audio device. Set **Phones Source** to **Deck 2** to hear it after EQ even with the fader fully on Deck 1. Plug headphones into the USB device. The example shows output still **OFF**. | In **Global → Display → Screen Saver**, set the idle time and LED brightness. Choose **Blank**, [**Bouncing Vinyl**](docs/screenshots/vinyl-saver.png) or [**Game of Life**](docs/screenshots/life.png). Audio keeps playing. Touch the screen or use a panel control to wake it. |

USB headphones can lag the main mix. Some instruments can also experience a [USB-C input stall](docs/validation/sources.md#usb-headphone-cue-implementation--2026-12-17).

See the [user manual](docs/manual/MANUAL.md) for a guided first session and the [control reference](CONTROLS.md) for all shortcuts.
