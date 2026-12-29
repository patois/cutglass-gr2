# Scratch reference benchmark — 2026-12-20

Status: research and finite numerical baseline complete; musical listening,
matched vinyl output and physical touch-to-output timing remain open. No audio
DSP, installed release, mappings or saved settings changed in this task.

## What published measurements tell us

The useful comparison is coordinated record motion, pickup response and fader
articulation. A turntable recording is not just a sample with changing pitch.

- [Hansen, Fabiani and Bresin, *Analysis of the acoustics and playing strategies
  of turntable scratching*](https://www.speech.kth.se/~hansen/files/thesis/HansenEtAl09_AAA.pdf),
  manuscript sections 5.1.3–5.1.6: three DJs, one sound and a Vestax setup.
  Crossfader onsets account for 54% of segmented tones. About 78% of audible
  gestures fall between 116 and 276 degrees/s, against a roughly 180-degree/s
  nominal speed. These are sample-specific observations, not universal limits.
  They motivate ordinary-speed and coordinated-cut tests before extreme speeds.
- [Hansen and Bresin, SMAC 2003](https://www.csc.kth.se/~kjetil/files/papers/2003-SMAC-HansenBresin_Scratching.pdf)
  used a Technics SL-1210MK2, felt mat, Shure M44-7 and Vestax mixer/faders.
  This reference chain differs from the later Vestax study and PHONO II's
  selected Ortofon electrical model. Do not mix their parameters into one
  supposedly measured reference instrument.
- [Hansen, *The basics of scratching*](https://www.speech.kth.se/~hansen/files/thesis/Hansen02_JNMR.pdf),
  sections 4.1–4.2, distinguishes sample-boundary, record-motion and fader
  attacks. That distinction should survive a benchmark; the same source must
  be used when comparing attack shapes.
- [Jack, Stockman and McPherson, Audio Mostly 2016](https://andrewmcpherson.org/instrumentslab-data/data/andrew/jack_am2016.pdf)
  found poorer subjective ratings for 20 ms and 10 ms ±3 ms jitter conditions
  than their zero-latency condition on a percussion interface. This supports
  investigating both delay and variation. It does not establish a scratch-DJ
  acceptance threshold. A ≤10 ms total delay / ≤1 ms jitter goal is a design
  aspiration informed by this literature, not a measured Cutglass capability.
- [Fukuchi, ICEC 2007](https://fukuchi.org/research/smartskin/smartskin-scratch-icec2007.pdf),
  section 5, identifies the 50 ms delay of its 20 Hz touch implementation as
  a performance problem. Its finding is specific to that implementation.
- [Bryan and Wang, NIME 2011](https://njb.github.io/research/turntable/NIME2011-turntable.pdf),
  sections 5–6, separates resampling from gesture sensing. Its 3–5 ms number
  measures one-way network transport, not complete action-to-audio delay.
- [Goodix's product table](https://www.goodix.com/en/product/touch/touch_screen_controller)
  lists GT911 at 100 Hz with five touch points. This is not a measurement of
  this unit's scan cadence, first-contact delay or effective motion resolution.

Sources checked on 2026-12-20. The author's [multimedia example index](https://www.speech.kth.se/~hansen/thesis/examples.php?ex=1)
includes external performances, and some examined entries report removed
examples. It is useful for context, not a synchronized raw gesture/audio dataset.
No web audio was downloaded, auditioned, redistributed or scored in this task.

## New coordinated-cut measurement

`tests/scratch_coordination.c` runs the production engine and shared mixer
without opening audio or input devices. It constructs a sinusoidal source
trajectory with a 576 ms period, peak speed 1× and 12 ms reports, using a quiet
1 kHz source in DIGITAL. Deck 2 is silent. The measured negative-to-positive
turn occurs at source frame 20,736, or 432 ms. A SHARP fader with 1 mm cut lag
is commanded closed from 427 to 437 ms, using positions 0.96 and 1.0 to cut
Deck 1. Source reports and fader commands use one exact constructed clock.

The probe tracks the delivered record-velocity tag and independently retains
the actual mixer gain at the shared guard's write/read indices. This reports
the fader envelope at that delivered tag; it is not an envelope inferred from
zero crossings in the tone. Filter state, sensors and ADC scanning are not
used to manufacture a physical onset measurement.

| Constructed case | Delivered turn after source turn | Fully muted output interval | Gain at delivered turn |
| --- | ---: | ---: | ---: |
| Simultaneous gestures, prediction OFF | 29.354 ms | 429.271–438.271 ms | 1.0 |
| Simultaneous gestures, prediction ON | 29.354 ms | 429.271–438.271 ms | 1.0 |
| Fader commands moved 28 ms later, prediction OFF | 29.354 ms | 457.271–466.271 ms | 0.0 |
| Fader commands moved 28 ms later, prediction ON | 29.354 ms | 457.271–466.271 ms | 0.0 |

The record turn is delivered at 461.354 ms. With simultaneous gestures, the
mute has ended **23.083 ms earlier**. Moving fader commands in the diagnostic
comparator confirms the relative-path effect. It changes the constructed
gesture; it is not a fix, a lower-latency profile or a recommended user workaround.
Prediction does not repair this turn in the checked fixture.

**Finding:** the separate record queue and immediate fader path can misalign
a deliberately coordinated cut even with exact reports and no delivery jitter.
This is a demonstrated numerical coordination failure for the declared intent,
not proof that it explains every audible complaint. One turn, one fader side,
DIGITAL and a constructed waveform do not cover chirps in general, PHONO tone,
real hand motion or a performer adapting to delay.

The probe passes strict compiler checks on the workstation and native Debian
12 ARM64, and workstation ASan/UBSan execution reports no findings. Its four
rows reproduce exactly when the ARM64 executable runs on the physical GR-2.
All 33 application C/header source hashes match the installed release's source
provenance. This is **synthetic computation on hardware**, not physical panel,
touch or analog-output validation. Concurrent application playback adds zero
reported xruns/recoveries during that finite check.

Reproduce without instrument access:

```sh
cc -std=c11 -O2 -Wall -Wextra -Werror tests/scratch_coordination.c \
  -o /tmp/cutglass-scratch-coordination -lm -ldl -pthread
/tmp/cutglass-scratch-coordination
```

This standalone diagnostic deliberately reports the current mismatch; it is
not a build acceptance gate that requires preserving that mismatch.

### Both fader ends and both turn directions

Run the same executable with `--sweep` to print 768 JSON rows. This holds
the record through the turn and centers each fader command pair on the
intended reversal. It mirrors both fader ends and both stroke directions,
runs all four pickups with prediction off and on, and places the turn on
a report or halfway between reports at 8, 10 and 12 ms intervals. The
source goes through groove encoding. The probe checks for signal before
the cut and measures the mixer gain at the delivered turn tag.

| Commanded cut | Time at zero gain | Turns at zero gain |
| --- | --- | --- |
| 6 ms | 5 ms | 0 / 192 |
| 10 ms | 9 ms | 0 / 192 |
| 40 ms | 39 ms | 0 / 192 |
| 60 ms | 59 ms | 192 / 192 |

In this [host sweep](docs/validation/gestures.md#coordinated-cuts-on-both-decks) the
turn arrived 29.333–29.354 ms after the scripted reversal. For the shorter
cuts the gain had already returned to unity. The sides matched exactly.
The widths illustrate timing sensitivity. They do not specify a minimum
cut for a performer. These are exact displacement reports without touch
quantization, late delivery or hand release. Gain at the tag describes
the mixing envelope only. It cannot establish audible pickup transients
or physical finger-to-output latency.

## Late reports and release

Run the same executable with `--delivery` for 240 synthetic DIGITAL cases
on Deck 1. The first movement report at or after the turn waits for the
specified stall. Later reports retain their original timestamps and arrive
in order as soon as possible. Fader commands stay on time to isolate motion
delivery. The 60 ms cut is centered on the source turn. Half the cases lift
one report after the blocked report, using its measured release velocity.
The other half continue through the opposite turn 288 ms later.

| Stall | Muted at first turn | First turn delay | Next turn delay while held |
| --- | ---: | ---: | ---: |
| 0 or 12 ms | 48 / 48 each | 29.33–29.35 ms | 29.33–29.35 ms |
| 24 ms | 0 / 48 | 37.33–43.35 ms | 33.33–43.35 ms |
| 36 ms | 0 / 48 | 49.33–55.35 ms | 45.33–55.35 ms |
| 48 ms | 0 / 48 | 61.33–67.35 ms | 57.33–67.35 ms |

The held and released cases shared the same first-turn ranges. Delay
persisted into the next reversal without a second stall. The separate
stationary recovery in `tests/motion_delivery.c` requires a confirmed
stop, so these continuous turns remain an open coordination problem.

In 60 synthetic stop-and-reverse cases, 4, 8 and 12 ms reports continued
through a 240 ms hold after a 0–48 ms delivery stall. The longest scheduled
delay at the next stroke fell from 66 to 28 ms. Every case kept a stationary
head after settling and reached the opposite endpoint on schedule. The 240
continuous and release results above stayed byte-identical. These timings
measure the internal movement queue only.
Neither report timing nor release speed here came from a performer.

## Slow-motion and current physical baseline

The existing controller/audio suite passes **40 cases**. The slow-motion suite
passes **196 OFF/ON replays**: 36 steady signed and 160 reversing cases. The
worst steady relative speed RMS error is **47.20%** at +0.005× with tracking
disabled, 25% zoom and change-only quantized coordinates. Its speed ranges from
0.001537× to 0.011811×, with zero measured idle fraction in the scored interval.
The longest report gap in that case is 180 ms. Prediction OFF/ON are identical
for these slow cases. Reversing-case position RMS reaches **1.1603 times** its
encoded cell half-width. These pass the existing uncertainty-aware bounds;
they do not imply perceptually smooth or accurate sub-cell finger motion.

Read-only status sampling of the normal installed physical application spans
10.042 seconds and 11 distinct published snapshots. The selected 6 ms output
request has a 288-frame buffer and 72-frame period. Twenty observations, some
repeating the same snapshot, report **5.667–6.000 ms**, median **5.833 ms**, of
queued output. Both FILE decks are playing with PHONO II, STABILIZED tracking,
prediction ON and HF limiting ON; the crossfader is SHARP, fully toward Deck 2.
Deck levels are 1.0 and 0.7540. The final snapshot has no active touch contacts;
counter deltas show no added reported xruns/recoveries or clips. This is an observed owner setup, not a
controlled unity-gain listening profile or scratch stress run.

This measurement used baseline release
`c0a42c86d9704563da0b343d0d8f16c308bbf37713490cfd43f6ca7ff128f636`;
see [ROADMAP.md](ROADMAP.md) for subsequent deployment records.
Queue observations cannot simply be summed with separate historical medians
to claim a measured end-to-end delay. The 28 ms regular source-timeline policy
and fixed 64-frame transport are distinct known software costs. PHONO II has
additional frequency-dependent phase, and prediction is conditional; neither
provides a blanket subtraction from total physical latency.

## Next sound work

1. Investigate coordinated record/fader timing as a P0 issue. Follow the synthetic release and late-recovery probes
   with measured event cadence and shared input stalls. Preserve an immediate fader path as the latency
   baseline. Do not silently delay it by 28 ms to make the comparator pass.
2. Prototype reduced-delay record scheduling behind explicit experimental
   comparisons. Retain all signed endpoints, real reversals and existing
   waveform/rate/slow-motion bounds. Previous lower-delay failures still count;
   constants alone are not the solution. Test synchronization and motion
   accuracy together, including prediction's transitions.
3. Use published gesture ranges to select ordinary musical workloads, alongside
   slow/inner-radius probes and bounded extremes. Compare held motion, pickup
   coloration and mechanics/release separately. Existing PHONO II modeling
   does not establish a matched cartridge.
4. Perform level-matched listening using identical source material and declared
   settings when suitable recordings exist. Web demonstrations with different
   sources, performers, mastering and unknown processing are qualitative
   references, not scores for model accuracy.
5. Retain physical touch-onset and analog-output measurement on a common clock
   as an open requirement. No external turntable/recorder is available for this
   session. Software results and USB enumeration cannot close that requirement.

No honest percentage of real-vinyl equivalence follows from these checks.
