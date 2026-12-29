# USB headphone cue

## Setup

Connect a class-compliant USB audio adapter/interface to either GR-2 USB-A
host socket and headphones to that device. Keep computer audio input on the
GR-2 USB-C connection. A normal cable from USB-A to a Mac does not make the
Mac a USB audio peripheral. A separate headphone-capable output device is
required; a stereo USB adapter suffices while onboard main stays in use.

In Global Settings / AUDIO, select **USB PHONES OUTPUT**, then the detected
device and USB connection path. Default OFF opens no cue PCM. Select **PHONES
SOURCE: MAIN / DECK 1 / DECK 2**, also available on Utility RIGHT1.
The output and cue source are saved globally. TOP5 adjusts vinyl trim.
Utility Shift+RIGHT1 is unassigned. Use Shift+Operator to choose a recording
input as described in the [control reference](CONTROLS.md). The output
footer/help reports connection status. Missing devices stay selected as
DISCONNECTED and never redirect onto the main output. Moving the device to
the other port requires choosing that connection explicitly.

Deck cue is post-playback-trim and post-DJ-EQ, before the main crossfade,
HF limiter and Master gain. MAIN follows the protected crossfaded mix before
Master. Cue has separate stereo peak protection and smooth source/volume
transitions. The Phones knob follows the launcher's existing cubic taper and
controls USB cue level; device headphone volume still applies. Built-in Phones
continues following main; Master continues controlling main and its onboard
headphone feed. This feature does not preview an arbitrary unloaded file.

### Latency

USB phones can lag the onboard main output in both LIVE and FILE, regardless
of the selected recording input. Independent USB and onboard clocks are not
sample-synchronized; the interface can add its own processing/conversion delay.
Listening to both copies together can produce an echo or comb filtering.

**USB PHONES BUFFER** defaults to **FAST**, with a smaller cue queue and USB
buffer request. Choose **ROBUST** if a device crackles or cannot sustain FAST;
it adds buffering and delay. Tap the card or use Operator value edit to cycle
the two choices. Changing it briefly restarts cue only, without restarting main
or capture. The choice is saved globally. The Global AUDIO footer and setting
help show the latency limitation. Main is not delayed to match headphones.
These settings reduce transport buffering; they cannot guarantee alignment or
remove a USB interface's internal latency.

### Elektron Tonverk candidate

The [Elektron OS 1.5 manual](https://www.elektron.se/media/2026/11/Tonverk-User-Manual_ENG_OS1.5.0_261125.pdf)
documents USB AUDIO/MIDI mode and direct USB AUDIO IN routing to OUT EF, its
headphone outputs (sections 17.3.3 and 17.5.1). Connect GR-2 USB-A to Tonverk
USB 1 with a data cable, power Tonverk separately, choose USB AUDIO/MIDI
instead of Overbridge, and route USB AUDIO IN to OUT EF. Menu availability
may differ with firmware. This is a documented setup candidate, not an
assertion of measured GR-2 compatibility. Start with low headphone volume.

### Tonverk compatibility workaround

On the inspected GR-2, the installed USB driver initially registered Tonverk
MIDI but rejected audio with `bogus bTerminalLink`. The audio-control interface
was discovered after the MIDI-control interface. Rebinding only this external
device with audio control first restored stereo 48 kHz S24_3LE playback and
four-channel capture. A quiet left/right/both test was physically heard through
the Tonverk headphones. The upper GR-2 USB-A socket mapped to USB `1-1.2` on
this instrument; the lower socket has not yet been physically identified.

Cutglass includes a narrow, volatile workaround for this Tonverk identity when
it is selected and has no audio PCM. It binds audio control first, then restores
MIDI, at most once per USB attachment. OFF and unselected devices are untouched;
an already working PCM or a different device/layout is never rebound. This
requires sysfs binding permission (available in the inspected launcher session).
Failure remains visible as DRIVER REPAIR NEEDED. No module is replaced or
installed, and no stock OS file is written. On other driver/firmware revisions
the workaround may be unnecessary or insufficient. The symptoms match the
upstream [multiple-control-interface issue](https://lists.openwall.net/linux-kernel/2024/08/12/4);
this observation does not establish the inspected module's exact source lineage.

## Implementation and limits

Each deck renders once. The existing main mix is unchanged; a separate cue
bus takes the selected signal. A fixed 4,096-frame ring is fed without USB
calls on the main worker. The separate nonblocking cue worker snapshots its
reconstruction support, then resamples outside the producer lock using the
existing 64-tap windowed-sinc kernel. Bounded queue-fill feedback follows the
independent device clock within +/-0.2%. Startup/reconnect waits for fresh
audio, primes hardware with bounded silence rather than draining the cue queue,
fades in, and never replays an old buffer when the producer stops.
Overflow discards old queued audio and reprimes; starvation waits for new
frames. PCM open/write failure and a one-second no-write-progress timeout
close/retry only cue. Shutdown retries are interruptible. FAST targets 384
input frames (8 ms), requests a 4 ms ALSA buffer and writes 64-frame blocks. ROBUST targets 768 frames (16 ms), requests 12 ms
and writes 128-frame blocks. Actual negotiated buffers depend on the device.
Neither request is a physical end-to-end latency measurement. A bounded
50 ms queue-error filter separates block phasing from clock drift. The cue
worker requests FIFO priority 8, below main/capture, unless real-time scheduling
is disabled; scheduling errors are reported. The fixed ring rejects hardware
buffers that leave insufficient reconstruction/queue support.

Discovery and launcher volume-state reads happen on a background control
thread, outside rendering, input handling and native audio. Discovery filters
USB-host devices; HDMI, onboard and the USB-C gadget are not output candidates.
Persisted selection includes USB connection path, vendor/product, available
serial and PCM device number. Current ALSA card IDs are resolved on discovery;
numeric card assignments are never saved. A missing route is not substituted.
The existing Linux USB audio driver is used; stock OS filesystems stay read-only.
No additional panel/ADC reader or hardware mixer writer is introduced.

During [temporary testing](BUILDING.md#physical-diagnostic-storage), `status.json` adds `usb_cue`, with detected devices, connection state and native
frames/xruns/drops/starves/queue-fill/ratio/gain/PCM-buffer/period/delay, buffering profile/target/request/block size and
scheduling-error counters.
Counters distinguish bounded queue resets from ALSA underruns. `active` means
the PCM was opened; advancing frames and stable counters are needed to assess
streaming. Extra cue latency, device format conversion, USB power limits and
physical dropout behavior require testing for the particular device.

## Validation

Software checks cover unchanged main PCM when cue is enabled, exact selected
post-EQ stem delivery with the crossfader excluding the cued deck, linked
stereo, independent-clock reconstruction and bounded queues at +/-500 and
+/-1,500 ppm for 90 simulated seconds each. Failure checks cover absent devices,
partial writes, prolonged EAGAIN, disconnect/reopen, producer starvation and
joined shutdown. Python checks cover discovery filtering/identity, missing
selection, saved globals, discrete cue controls, unchanged capture selection,
TOP5 trim, and shared Phones gain including unchanged launcher state files.
These are software evidence, not physical streaming or listening results.

The native `tests/usb_cue_benchmark.c` compares cue OFF, cue bus only, and cue
bus plus resampling with synthetic two-deck audio. It opens no PCM devices:

```sh
cc -std=c11 -O2 -Wall -Wextra -Werror tests/usb_cue_benchmark.c -o build/usb-cue-benchmark -lm -ldl -pthread
build/usb-cue-benchmark 2000
```

Compile in the native Debian 12 ARM64 builder and run that executable on the
physical instrument for device CPU evidence. That measures finite rendering
cost, not actual USB scheduling, analog output, listening quality or latency.
The normal source build runs the native cue correctness/failure gate and
Python checks. Physical results and remaining acceptance are recorded in
[VALIDATION.md](VALIDATION.md) and [ROADMAP.md](ROADMAP.md).


For an explicit cue-transport check on a physically connected output, build
`tests/usb_cue_stream.c` in the same native builder and run its executable on
the GR-2 with `plughw:CARD=Tonverk,DEV=0 15` (or the explicitly identified device).
With no arguments it opens nothing. It generates a quiet synthetic tone through
the real cue worker and reports frames/xruns/queue statistics. It opens no main
or capture PCM. This is separate from integrated app, analog and listening tests.


The installed release and finite physical results are in VALIDATION.md. The
accepted three-minute combined workload had zero added main/cue/capture xruns
and zero cue queue resets/starvation, with advancing USB-C input. This does not
close the pre-existing USB receive investigation or establish end-to-end analog
latency. In particular, repeated application JSON counters alone are not proof
that hardware stopped; compare direct ALSA state/pointers and full-window
progress before classifying a stall. Only the upper socket and Tonverk were
physically exercised; other devices/sockets remain device-specific acceptance.


### Confirmed LIVE USB input limitation

After the successful FILE/background-capture run, a separate LIVE USB test was
performed with Deck 2 taking USB-C input, main on Deck 1, and Phones selecting
Deck 2. A verified continuous Mac source remained active. Direct capture
hardware/application pointers did not advance for 45 seconds; the selected
LIVE source diagnostic contained silence. Cue output still advanced roughly
2.09 million frames with no cue/main xruns. A volatile USB-C gadget unbind/rebind
and fresh host source did not recover the capture path. No driver was replaced
and no OS file was written. These symptoms match the already documented receive
problem; its exact cause is not re-established here. Thus working USB-A cue
output does not establish reliable LIVE USB-C input. FILE cueing is independently
usable; the receiver issue remains a separate blocker. Temporary diagnostic
audio was deleted, and the original deck settings were restored.


### Reduced-buffer comparison

On the physical GR-2 with Tonverk, two synthetic FILE decks and rendering active,
90 seconds per profile plus a concurrent scratch protocol check produced no
main/cue xruns or cue starvation/queue resets. The queue/ALSA estimate of extra
cue delay averaged **10.6 ms with FAST**, versus **32.8 ms with ROBUST**. These
sampled estimates are not analog loopback measurements and exclude unreported
interface processing. A smaller reserve that repeatedly starved was rejected.
Device-specific performance and audible alignment remain separate acceptance
checks. See [detailed results](docs/validation/sources.md#usb-headphone-cue-latency-profiles--2026-12-17).
