# Independent headphone cueing feasibility — 2026-12-17

**Conclusion:** the inspected GR-2 onboard line and headphone sockets cannot
carry separate stereo main and cue buses through their existing codec.
This is a codec signal-path limitation, rather than a Cutglass menu omission
or a general prohibition on separate outputs from the Raspberry Pi CM4.
A separate audio output could make Deck 1 / Deck 2 / MAIN cueing feasible,
but no such routing has been implemented or physically accepted.

## Evidence and limits

Read-only inspection of the physical instrument on 2026-12-17 found kernel
`6.6.78-v8-fastgoodix+`, I2C device `1-001a` identifying as `ssm2603`,
and ALSA card `audioinjectorpi` exposing one playback and one capture PCM.
Its active playback parameters were stereo, 48 kHz, S16_LE,
MMAP_INTERLEAVED, period 72 and buffer 288 frames. These are current stream
settings, not a hardware-capability probe. The system also enumerated two
HDMI playback endpoints and a UAC2 gadget playback/capture endpoint; no
external USB audio interface appeared in this inventory.

The [Analog Devices SSM2603 Rev. D datasheet](https://www.analog.com/media/en/technical-documentation/data-sheets/ssm2603.pdf),
page 1 Figure 1 and page 14 Figure 21, establishes the relevant limitation:
one stereo DAC pair feeds a shared output mixer, which feeds both line and
headphone outputs. The headphone amplifier has a separate volume stage,
but no independent stereo DAC or per-destination source-selection matrix.
Bypass and microphone sidetone join that shared mixer; they do not supply a
second independently routed stereo playback bus. Changing a driver, ALSA
configuration or codec registers cannot create the missing signal path.

Separate volume knobs therefore do not imply separate audio buses. The
launcher's `gr2launcher/volume.py` supplies Master through an ALSA softvol
stage before the onboard output and Phones through the codec headphone
volume. In the current route, Master gain also affects the headphone signal.
The inspected mixer exposed `GR2 Launcher Master` as well as codec `Master`
and shared output-mixer controls; these names are not extra audio outputs.

This conclusion combines physical device identification with the published
codec topology. No enclosure inspection, PCB schematic verification,
analog loopback, listening test, multichannel capability probe or external
interface test was performed. It does not exclude undiscovered board-level
circuitry; no evidence of an additional independent onboard playback path
was found. No audio streams were opened, controls written, applications
stopped or stock filesystems modified for this investigation.

## Cutglass implementation boundary

`app/session_core.h:session_core_render` already renders independent stereo
`stem[0]` and `stem[1]`, applies per-deck DJ EQ, then crossfades them into a
single protected stereo mix. These stems provide a practical location for
pre-crossfader cue taps. Here MAIN means the actual crossfaded main mix,
not both decks summed at unity and not a recording input.

`app/session_io.h:session_output_worker` currently opens only ALSA `default`
and writes stereo PCM. It would need a separate cue bus and output transport;
changing only the UI or selecting a different existing capture source would
not deliver independent headphones. Render each deck once and fan out the
result. Cue needs its own headroom/limiting, smooth selection changes and a
clear gain policy independent of main crossfader and Master attenuation.
Decide explicitly whether cue is pre/post EQ and trim; post-EQ/pre-crossfader
is a reasonable starting point, not an accepted specification.

## Possible output arrangements

| Arrangement | Feasibility / consequence |
| --- | --- |
| Existing onboard main and headphone sockets only | Separate stereo cue/main blocked by shared codec path. |
| Onboard main plus external USB headphone output | Feasible in principle; headphones move to the external device. Requires cue routing, separate-device buffering/clock-drift handling and a deliberate Phones-control integration. |
| Onboard headphones plus external USB main output | Feasible in principle; built-in line outputs then carry the cue signal too. Onboard cue must bypass main attenuation safely; launcher Master routing must govern the external main instead. |
| One USB interface with at least four independently addressable playback channels | Feasible in principle for stereo main plus stereo cue, with a shared output clock. Its headphone socket must support the intended pair independently. Requires explicit routing and Master/Phones integration. |
| USB-C audio to a computer, with monitoring there | Existing gadget transport provides another digital destination, but needs a host and output hardware, channel mapping and measured monitoring delay. It does not separate the onboard sockets. |

CM4 supports USB and HDMI audio paths alongside its PCM/I2S interface
([CM4 datasheet](https://datasheets.raspberrypi.org/cm4/cm4-datasheet.pdf)).
The observed HDMI cards are not proof of an accessible usable connector or a
tested cue route. No additional hardware or particular interface is certified
by this assessment. A mono L/R split plus external breakout could trade stereo
for main/cue, but would still put both channels on the built-in sockets; it is
not a solution for independent built-in stereo main and headphones.

## Coexistence with USB audio input

A further read-only physical check on 2026-12-17 confirmed that the running
kernel already has `snd-usb-audio.ko.xz` installed and resolvable with
`/sbin/modinfo`; it was not loaded. USB host xHCI root hubs and a downstream
hub coexist with the separate `fe980000.usb` gadget controller. A headphone
interface attached to a USB-A host port therefore need not replace or change
the USB-C audio connection from a computer. Cutglass would continue reading
UAC2 gadget capture while sending cue PCM to the external USB card.

No new driver installation or stock OS modification is expected for an
appropriate class-compliant interface. Automatic module loading on attachment
and device-specific compatibility still need physical verification. The work
is application/launcher routing, stable device selection, gain ownership and
independent-clock handling. Existing USB-input reliability limitations remain
separate; coexistence is not a claim that those issues are resolved. No USB
audio interface was attached or concurrent input/cue streams tested here.

## Remaining work

Choose the desired physical output arrangement before implementation. Then
add cue source selection (Deck 1 / Deck 2 / MAIN), protect and route that bus,
preserve launcher ownership and recovery, and define shared Master/Phones
behavior without competing ADC readers. Separate-device designs need bounded
queues, drift correction and hot-unplug behavior that cannot stall main audio.
Validate channel isolation, levels, source changes, both volume controls,
latency, drift, underruns, unplug/reconnect and return/reopening on the physical
instrument. Built-in stereo separation remains blocked without hardware
changes; external-output routing remains unimplemented and untested.
