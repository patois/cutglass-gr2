# PHONO, PHONO II and PHONO III: research, design and limits

Research checked 2026-12-16. PHONO II (formerly ACCURATE; saved selections migrate automatically) is a comparison mode, not a
certification of real-vinyl equivalence. There is no defensible percentage of
"vinyl accuracy" without a matched record/cartridge/mixer, recorded gestures,
post-DAC comparison and physical latency measurement.

## What PHONO already gets right

The existing path encodes groove **velocity** with inverse RIAA, reconstructs
it at the signed moving read head, multiplies by signed record speed, and runs
replay equalization in output time. A stationary record supplies no new pickup
drive, although filter state decays. Reverse changes pickup polarity as well as
sample order. Equalization therefore does not simply follow the source pitch.
The 3180/318/75 microsecond replay curve and phase correction are already tested.
PHONO's implementation and coefficients are retained.

[Hansen and Bresin, SMAC 2003](https://www.csc.kth.se/~kjetil/files/papers/2003-SMAC-HansenBresin_Scratching.pdf)
measured record and crossfader gestures using a Technics SL-1210MK2, felt mat
and Shure M44-7. The study treats manipulation and cutting as coordinated
controls. [Hansen, Fabiani and Bresin's later study](https://www.speech.kth.se/~hansen/files/thesis/HansenEtAl09_AAA.pdf)
examines audio and movement from three DJs; its results are specific to those
performers and recordings. Neither provides a universal cartridge or friction
model. Source position, motion timing, reversal and fader articulation remain
central; adding coloration cannot repair incorrect gestures.

## Added model

[Ortofon's classic Concorde Scratch data](https://ortofon.com/pages/scratch)
publishes 450 mH inductance, 750 ohm winding resistance, 47 kohm load and a
200--600 pF recommended capacitive load. This is the **classic** model, not the
MKII, which has different electrical values. PHONO II chooses 400 pF total
cable/input capacitance within that range; the choice is a model assumption.
These four values are the extent of the cartridge specification reproduced here.

[Hagerman's circuit explanation](https://www.hagtech.com/loading.html) describes
the voltage generator, series winding resistance/inductance and parallel
resistive/capacitive load. Its electrical loading response, normalized at DC, is

`H(s) = (Rc + Rl) / (L Rl C s² + (L + Rc Rl C) s + Rc + Rl)`.

This produces a damped treble resonance and subsequent rolloff, rather than a
speed-dependent arbitrary tone control. The circuit runs in output time: its
resonance does not move with playback pitch. It is linear, preserves signed
pickup drive and has independent stereo states. It excludes stylus suspension,
tracing loss, eddy-current losses, mechanical/electrical interaction and actual
unit tolerances. It does **not** reproduce a complete Ortofon cartridge response.

PHONO II also adds `s × .007950 / (1 + s × .007950)`, approximately 20 Hz replay
coupling. This changes very slow drags and low-frequency reversal transients and
allows stored energy to decay at a stop. A documented example is
[Soulution's 751 phono manual](https://soulution-audio.com/wp-content/uploads/2017/05/751_UserManual_E.pdf),
which describes switchable IEC subsonic filtering. This coupling is a selected
phono-chain variant; it is **not** present on every DJ mixer or every vinyl setup.
It is applied on replay only, not inversely encoded into source audio.

The added chain is level matched at 1 kHz. It has no signal-dependent gain,
saturation, added noise, wear, needle jumps or arbitrary reversal impulse.
Existing output protection and optional HF limiting remain separate. Increased
or reduced limiter activity can affect an overloaded A/B; compare at sufficient
headroom and keep the HF limiter setting identical.

## Numerical realization and timing

`tools/design-accurate.py` derives the loaded circuit and coupling with the
bilinear transform at 384 kHz. A 257-tap Kaiser prototype is converted to a
minimum-phase FIR by the real-cepstrum method; polyphase interpolation and
filtered decimation surround the circuit at eight times 48 kHz. This avoids the
large top-octave frequency warping of a direct 48-kHz circuit and rejects images.
Committed coefficients reproduce with Python's standard library. Runtime uses
fixed arrays, no allocation, source re-encoding or worker/cache changes.

The extra converter/circuit runs only for PHONO II and its fade-out. PHONO's
own signal computation remains unchanged, and DIGITAL/PHONO do not acquire a
new delay line. The existing 64-frame alignment/protection budget and gesture
queue are unchanged. PHONO II's minimum-phase converters, cartridge and coupling
add their own frequency-dependent phase/group delay; there is no linear-phase
preringing or fixed 32-frame converter scheduling delay. This is not a claim of
unchanged analog phase or measured end-to-end physical latency.

A 50 ms linear blend selects the added chain, independently of the existing
DIGITAL/PHONO wet ramp. Filter states run throughout that transition and through
stops. The extra states are cleared after full bypass; source-transition
snapshots retain them with the rest of the playback engine. The mode never
changes read-head positions, touch interpolation, pitch, motor or fader mapping.

## Comparing on the instrument

Settings / focused DECK / VINYL / PICKUP offers DIGITAL, PHONO and PHONO II.
Touch cycles them; Operator edits with endpoint clamping. Each deck saves its
choice and COPY VINYL SETUP carries it. Keep the same source, cue, level, EQ,
fader law and HF-limiter state, then compare PHONO and PHONO II on that deck.
Use enough level margin to avoid comparing different amounts of peak reduction.
Try slow drags, forward/backward baby scratches, fast strokes, stops and release.
The new choice is also described in Settings help and the contextual guide.

A glass screen cannot reproduce vinyl/mat friction, finger-pressure feedback or
the physical travel and inertia of a real record. The existing control queue
and finite sensor resolution remain major limits. The
[Goodix product table](https://www.goodix.com/en/product/touch/touch_screen_controller)
lists the GT911's nominal report rate as 100 Hz. That is neither first-contact
latency nor complete finger-to-audio latency. Software fixtures and injected
application gestures cannot establish those physical properties. A reference
turntable/audio comparison and owner listening/feel acceptance remain separate.

## Experimental PHONO III

PHONO III keeps II's signed groove drive and loaded circuit. It adds two
second-order sections after coupling at 384 kHz, before downsampling. The
10 Hz high-pass approximates relative arm motion at a reversal. The 18 kHz
low-pass approximates a damped stylus response as source harmonics sweep
upward. Both use a normalized denominator of `s² + d*s + 1` with damping
coefficients 1.4 and 1.2 respectively. Their states carry through zero speed
and decay on a hold. There is no gesture classifier or extra motion delay.

A symmetric overload curve passes magnitudes up to 0.65 unchanged. Above
that knee it adds `excess / sqrt(1 + (excess / 0.4)²)` to 0.65, preserving
sign. This acts independently on each channel before vinyl trim. The 1.05
asymptote applies only inside the oversampled stage. Resampling and mixing
can still produce larger peaks. Keep the final linked guard enabled.
These parameters are experimental tuning choices. They do not derive from
measured arm compliance, groove geometry or a calibrated preamp overload.

In a local software run of `tests/accurate.c`, both modes read the same
synthetic three-tone groove with identical head positions. The 2 Hz baby
stroke (±0.7×) peaked at 0.6377 in II and 0.6352 in III. The 10 Hz fast
stroke (±6×) peaked at 1.3884 and 1.0543 respectively before the mixer.
The test also checks small-signal transfer, stereo isolation, stop decay
and switching mid-fade. These idealized trajectories bypass finger tracking.
They establish neither real-world peak bounds nor perceived authenticity.
