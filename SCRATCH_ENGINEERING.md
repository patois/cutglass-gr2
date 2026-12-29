# Scratch synthesis: engineering references and current gaps

Start with the [implementation summary](#what-the-present-implementation-establishes)
and [required audio evaluation](#required-audio-evaluation). The dated sections
record individual changes. See [the motion model](MODEL.md), [reference tests](SCRATCH_REFERENCE_BENCHMARK.md)
and [open acceptance work](ROADMAP.md#remaining-work-index) for context.

## Braking into a turn — 2026-12-26

If the last three intervals slow down in the same direction, check that
both speed drops exceed the combined uncertainty of the two measurements.
That uncertainty includes both endpoint cells and rounding of the clocks.
Use the gentler of the two supported decelerations to limit release speed.
For rounded coordinates also compare the first and last interval directly.
Their speed difference can clear the two intervals’ error bounds even when
each adjacent drop is ambiguous. Reduce this longer estimate by any easing
in the two observed slopes and cap it at the gentler measured slope.
Use the stronger supported limit.
Stop the prediction at zero. Only measured travel can reverse the stroke.

Two limits protect a hand easing into a glide. The correction cannot exceed
the speed loss supported over the last three intervals. Extrapolation below
the final interval’s upper speed is limited by how far the fitted velocity
at the last report exceeded that speed. Reduce this allowance by half the
change in deceleration times the window duration when braking eases.
This is a release heuristic. The last few measurements cannot distinguish
all glides, stops and reversals that happen between reports.

### Braking after a steady approach

Rounded reports can still leave too much speed in the fit. Use the three
intervals before braking as an independent reference if their interior
points agree with steady travel within the projected cells. The first
and last braking speeds must differ beyond their error bounds. Check
that the middle speed and the approach are consistent with the estimated
deceleration. Skip the correction for unrounded reports.

With constant deceleration, mean speed over the three braking intervals
equals speed at the centre of that window. Estimate the decline between
the first and last interval midpoints. Project the mean to the end of
the window and add one estimated RMS error. The same coordinates occur in
both terms, so combine their coefficients before computing the error.
This estimate uses the independent uniform cell model described below.

When the first braking interval is slower than the lower bound on approach
speed and the last movement fits within endpoint rounding, cross-check the
projection. For a linear decline, twice the mean speed minus the approach
speed estimates speed at release. Combine the two contributions of the
shared endpoint before computing RMS error. Use the magnitude plus one
RMS error so an implausibly large negative estimate weakens the correction.
This check alone cannot cap speed below the original projection or more
than one such error below the last measured speed.

Limit the additional reduction to the supported drop from the approach
to the final interval. This extra check cannot take the prediction below
the lower edge of the final interval’s speed range. A real hand can slow
nonlinearly, so compare both hard brakes and easing strokes.

## Levelling out before lift — 2026-12-26

With at least four intervals in the last directional stroke, the quadratic
fit can retain an earlier acceleration after the hand reaches steady speed.
For example, scripted steps of 0.25×, 6×, 6× and 6× at 8 ms intervals gave
a 7.63× release on the GR-2 with build 93c7926.

Bound the predicted speed using the last three interval speeds in the
stroke direction. For constant acceleration each interval measures the
speed at its midpoint. Divide the speed range by the time between the
first and last midpoints, then allow that much acceleration from the last
midpoint to the lift prediction time. Add the allowance to the highest of
the three speeds to limit overshoot. Three equal speeds leave no allowance.

An earlier slowdown can cause the opposite error. Four 6× steps followed
by three steady 1× steps at 8 ms intervals produced a stop on lifting
6 ms later in a software replay. For the lower limit, subtract the same
allowance from the slowest speed. Reduce it further for coordinate uncertainty.
Each interval has a possible speed error equal to the sum of its endpoint
half widths divided by its duration. Subtract the largest error once from
the speed and twice from the speed range used for extrapolation. This lets
equal pixel steps conceal real braking.

After a sharp drop, check the net travel across three intervals. The
intermediate coordinate errors cancel. Subtract the endpoint half widths
once and divide by elapsed time for a conservative glide speed. Use this
only when the prior speed clears the peak, its uncertainty and the speed
range, and both interior points agree with a straight line within their
projected errors. A final step clearing its endpoint uncertainty supplies
direct evidence for this floor.

At combined size, the last interval can be smaller than one projected
pixel. In this case require two fast intervals before the glide. Travel
over the three slower intervals must exceed 1.5 times the combined endpoint
uncertainty. Compare the first and last interval speeds. Treat a loss as
plausible rounding only within one RMS difference, estimated by modelling
each angular cell as independently uniform. Divide each half width by its
interval duration, take the Euclidean norm of those four terms and divide
by the square root of three. This is a heuristic for encoded positions,
not a noise measurement. The slower of the two preceding speeds must lie
between the proposed floor and 1.5 times the final speed. Cap the floor
at the measured final speed. Explicit stationary reports still stop the
record. A very slow tail can remain indistinguishable from a glide.

Apply only a positive lower limit
to strokes long enough to fit. The existing delayed-lift fade, stop guards
and held trajectory stay in place. Check irregular touch reports and actual
spin feel on the instrument.

## Shared grip at lift — 2026-12-25

A radial lift can change the resistance to another finger’s turn in the
same report. Recompute the weighted turn with the last valid lever arm,
including zero weight inside the spindle hold. Cancellation and rejected
lift coordinates retain the previous weight. Keep the report’s weights
when clearing momentum under a stationary finger. If a departing finger
turns first, give its partner the existing 2 ms window before deciding
whether the remaining grip is stationary. This cannot revise an interval
already delivered to audio after the deadline.

## Stopping just before lift — 2026-12-24

With zoom compensation off, the release guard can reject one or two
unsupported fast intervals at lift. Check for a stationary final report
on the retained part of that stroke. Otherwise a rejected interval can
restart a stopped record. A release older than the newest observed MOVE
also carries no momentum, even when that MOVE fails the guard. Both rules
apply to the shared grip as well as a single finger. The held path and
28 ms queue are unchanged. The [checks](docs/validation/gestures.md#scratch-stops-and-input-recovery)
use constructed contacts. Physical lift behavior still needs listening
and touch evaluation.

## Coordination and motion measurements

The [2026-12-20 reference benchmark](SCRATCH_REFERENCE_BENCHMARK.md) adds a
reproduced record/fader coordination gap: a 10 ms cut centered on a constructed
record turn reopens 23.083 ms before the delivered turn. The same four numerical
cases run on the physical instrument, without opening audio/input devices.
This elevates relative control timing alongside absolute latency; no production
timing change or physical listening acceptance is implied. Fresh slow-motion
checks pass existing bounds while retaining up to 47.20% relative speed RMS
error in the slowest checked steady case. Read that dated record for sources,
settings, measurement scope and precise next work.

The owner still reports poor scratch sound. Passing narrow resampler checks,
improving crackle, or reaching the display refresh target does not establish an
authentic scratch instrument. This note distinguishes measured research,
signal-processing design and the work still required.

## Primary technical references

| Reference | Engineering relevance |
| --- | --- |
| Hansen and Bresin, **DJ Scratching Performance Techniques: Analysis and Synthesis**, SMAC 2003. [Author PDF](https://www.csc.kth.se/~kjetil/files/papers/2003-SMAC-HansenBresin_Scratching.pdf) | Sensor measurements of record and fader gestures, followed by a Pure Data synthesis model. Its equipment includes a Technics SL-1210MK2, felt slipmat and Shure M44-7. |
| Hansen, Fabiani and Bresin, **Analysis of the Acoustics and Playing Strategies of Turntable Scratching**, Acta Acustica 2011. [Author manuscript](https://www.speech.kth.se/~hansen/files/thesis/HansenEtAl09_AAA.pdf), [published record](https://doi.org/10.3813/AAA.918410) | Joint audio/gesture measurements from three DJs; sample position, direction changes, attacks, fader coordination, speed and level. The reported gesture distributions are specific to their performers and sample. |
| Bryan and Wang, **Two Turntables and a Mobile Phone**, NIME 2011. [Author PDF](https://njb.github.io/research/turntable/NIME2011-turntable.pdf) | Separates sensor estimation, host resampling and visual feedback. Higher-order interpolation improved on their initial linear prototype. Their measured 3–5 ms network delay is not an end-to-end gesture/audio latency specification. |
| Fukuchi, **Multi-track Scratch Player on a Multi-touch Sensing Device**, ICEC 2007. [Author PDF](https://fukuchi.org/research/smartskin/smartskin-scratch-icec2007.pdf) | Directly relevant to touch-controlled playback: reports quality loss from discrete resampling and an unacceptable 50 ms delay with its 20 Hz touch sensor. This is not a measured latency claim about the GR-2. |
| Fritsch and Butland, **A Method for Constructing Local Monotone Piecewise Cubic Interpolants**, SIAM 1984. [Publication](https://doi.org/10.1137/0905021), [paper copy](https://anthonylloyd.github.io/public/interp/pchip/A_method_for_constructing_local_monotone_picewise_cubic_interpolants_fritsch1984.pdf) | Local slope selection can preserve the direction of position samples and avoid interpolation overshoot. This applies to the hand-to-read-head trajectory, separately from PCM interpolation. |
| Niemitalo, **Polynomial Interpolators for High-Quality Resampling of Oversampled Audio**, revised 2001. [Author page](https://yehar.com/blog/?p=197) | Practical interpolation designs and quality/cost comparisons. Its emphasis on oversampled input matters: an arbitrary cubic applied directly to raw PCM is not automatically an anti-aliasing resampler. |

## Signal model

Let `q[n]` be the fractional source-frame position and `r[n] = q[n+1] - q[n]` its signed playback rate. A variable-speed sampler evaluates

`y[n] = g[n] × sum_k x[k] × h_r(q[n] - k)`.

The source reconstruction kernel must suppress frequencies that would fold above output Nyquist when `abs(r) > 1`; its source-domain cutoff therefore decreases with increasing speed. At slower rates it must accurately reconstruct between samples. Reverse playback traverses the same source continuously in the opposite direction. A discontinuity in `q` changes waveform phase abruptly; an erroneous reversal changes the perceived scratch, even when the PCM interpolator itself is excellent.

Physical touch mapping uses angular displacement about the calibrated spindle: one
revolution corresponds to 1.8 seconds of source audio at the nominal 33⅓ RPM
recording reference. Position, hand velocity, motor/platter state and the fader
are different signals. Pitch-preserving time stretching is inappropriate for this
basic model: changing record speed changes both duration and pitch. The mixer cut
must remain independent of direction and motor response.

## What the present implementation establishes

The native engine has independent capture and playback heads, a cyclic RAM
history, reverse-capable speed-dependent sinc reconstruction, a bounded
source-interval trajectory queue, and independent platter/record mechanics.
Physical measurements now address rendering separately from sound. A 60 Hz display
does not make the audio control signal sample-accurate or prove low gesture/audio
latency.

The physical input trace contains fitted endpoint velocities that oppose some
measured movements. That alone does not prove a false audible reversal, because a
performer can reverse between samples. It does identify a concrete case for
regression: monotonically ordered position samples must not produce an extra
direction change solely because a polynomial derivative estimate overshoots. The
source now bounds consistent tangents against both neighboring secants and uses
their time-weighted harmonic mean when a fit is contradictory or excessive.
Regressions cover both directions and genuine measured reversals; physical
listening acceptance remains open.

Position quantization also requires explicit evaluation. Smoothly joining every
noisy endpoint can still create pitch modulation. Test a known continuous gesture
after realistic coordinate quantization, irregular source intervals and delivery
jitter; measure both geometric error and unwanted modulation. Do not equate an
improvement relative to an especially poor baseline with high fidelity.

The current regular queue lands its first measured anchor at a 28 ms
source-timeline delay. The former separate 12 ms minimum reserve is retired; long
initial source intervals do not become permanent extra playback delay. Its
complete latency also includes sensor scanning, feed delivery, rendering blocks
and audio buffering. These must be measured and budgeted together. Backlogged
input is bounded rather than allowed to queue seconds of stale motion.

## Required audio evaluation

Use known tones, multitone/noise material and spoken/percussive phrases with
controlled forward, reverse, stationary, accelerating and repeated reversal
trajectories. Check passband and alias energy, phase continuity, unintended
reversals, stop/release behavior and parameter changes. Replay recorded gesture
timing separately from the original user audio. Retain private recordings outside
source exports.

Then compare actual physical output and listening results. Without a reference turntable recording and end-to-end measurements, the motor, slipmat, cartridge and finger-pressure response remain approximations. Optional surface crackle and wear belong to the later roadmap; they must not mask faulty playback or controller modulation. The PHONO II pickup (formerly ACCURATE) models electrical loading and IEC replay coupling as a separate A/B choice; [its research and limits](PHONO_RESEARCH.md) distinguish that circuit from a complete cartridge or physically matched scratch instrument.

A second reproduced defect was phase-dependent control flutter: a 4 ms first
report followed by steady 12 ms reports produced rates around 0.0043–1.2489 for a
true constant rate of 0.8333. The minimum source-timeline delay removes that case
in the software regression. This is a material latency/continuity tradeoff, not
proof that the current sensor-to-audio path meets professional turntablism latency
expectations.

The native steady-stroke regression with contradictory endpoint estimates now
retains the measured direction and yields approximately 0.00001074 RMS PCM error
for a 1 kHz source at a steady signed 0.8333 playback ratio, after startup. This
is a narrow synthetic case; quantized curved gestures and subjective sound remain
broader requirements.

## Output peaks

Hämäläinen, [“Smoothing of the Control Signal without Clipped Output in Digital Peak Limiters” (DAFx 2002)](https://users.aalto.fi/~hamalap5/dafx2002/dafx_hamalainen.pdf), explains why smoothing a detector or merely delaying audio can still allow peaks through, especially during release. The implementation uses its own bounded future-sample deadline calculation rather than reproducing that paper’s detector: for a sample k frames ahead with permitted gain t, the next gain step cannot exceed `(t−g)/(k+1)`. Checking the outgoing sample as k=0 enforces its ceiling; future constraints begin attack before that sample is emitted. Stereo linking preserves channel ratios. Isolated peaks, overload transitions, polarity changes, below-ceiling identity and exact latency are regression checks. This stage fixes output overflow, not motion-estimation defects or aliasing.

## Touch coordinate quantization

Read-only capability inspection on the physical instrument reports MT X 0–799, MT
Y 0–479 and slots 0–4. This describes the kernel coordinate range and slot
capability, not all-contact gesture acceptance or effective physical accuracy. The
launcher formerly rounded the transformed source coordinates to integer 1024×600
display pixels. The optional source-fraction feed now retains the unrounded
transformation alongside those legacy coordinates. Cutglass uses the fractions for
record angle while preserving integer hit regions. This avoids an additional
quantization step; it cannot recover movement lost in the sensor’s original grid.

The existing 1 kHz/4 Hz synthetic, quantized gesture test reports curved-path RMS
error about 0.27868 with display rounding and 0.25519 with retained sensor
fractions (about 8.4% lower). Both remain much worse than continuous coordinates,
about 0.07214 with the production estimator in that scenario. This is a narrow
signal comparison, not a physical listening score or evidence that the broader
quantization problem is solved. Do not trade deliberate reversals for a
superficially smoother trajectory without separate evaluation.

## Wider-band reconstruction

A separate defect was measurable high-frequency attenuation: the former filter lost about 2.1–2.3 dB at a 20 kHz output tone in the sampled rate cases. Doubling the base kernel length and raising its normalized cutoff to 0.46 improves this while retaining anti-alias margin. The expanded native regression measures 228 signed passband cases through 20 kHz (worst absolute gain error 0.1325 dB, worst fitted-tone residual about −89.11 dBr) and 74 out-of-band tone cases (worst output power about −89.71 dB relative to the source tone). Rates, tones and boundaries are enumerated in `tests/resampler_bandwidth.c`; these finite tests are not universal spectral bounds for every possible gesture.

The contiguous/SIMD path is compared with scalar convolution on a ring whose
capacity is not a power of two, including physical wrap and clamped history edges.
The optimization improves target CPU cost despite the longer kernel. It does not
fix coordinate quantization, control latency or unmeasured cartridge mechanics;
the production quantized-gesture RMS error remains approximately 0.255 in the
existing narrow test.

## Audio-path delay

Do not infer audible delay directly from the requested ALSA capacity. Physical
baseline inspection found 12 ms output capacity and 40 ms capture capacity, but
capture was being read with only about 1 ms unread in one sample. A matched
40-sample kernel output-status comparison reduced the median queued count from 488
frames (10.17 ms) to 244 frames (5.08 ms) with the 6 ms output request. These are
queue observations on this instrument, not complete sensor-to-sound measurements.
The 28 ms minimum source-timeline policy remains a separate control-path cost.
Reducing the output queue helps response but does not solve quantized trajectory
fidelity.

## Stopped hand versus release momentum

A deterministic production-estimator probe reproduced two defects: an unchanged
position followed by a lift 40 ms later retained a prior ±1× speed, and three
explicit stationary reports after forward travel produced about −0.317× inferred
release. These are estimator errors, not measured physical gestures. Release now
uses the latest angular movement and report cadence, with zero momentum for an
explicitly stationary final report and smooth freshness reduction across one to
two missed report intervals. Fresh signed acceleration-based releases remain
supported. Tests cover both signs, paused/radial stops, reordered lift time,
continuous decay and resuming movement after a stop. This does not resolve every
contradictory derivative fit in a freshly released queued segment; that remains
part of the wider trajectory audit.

## Fresh release tangent consistency

A native regression reproduced a separate issue from stopped-hand release: a
forward 48-source-frame endpoint over 12 ms with a forward 1× release tangent
first moved approximately 51.84 frames backward, reaching about −0.225× speed. The
polynomial Hermite curve was satisfying its endpoint constraints through an
artificial reverse excursion.

For a final pending-release segment, the engine now checks the minimum of the
polynomial derivative. When endpoint velocities and displacement have the same
direction but that polynomial would reverse, it uses an ordered scalar rational
Bézier segment. Ongoing scratch strokes retain their established interpolation
path. Its control points are fixed at fractions 0, 1/3, 2/3 and 1 of the
displacement; endpoint weights are one and interior weights are the two
velocity/secant ratios. This keeps the path inside its measured endpoints and
retains both endpoint derivatives. Ordinary valid cubic segments and opposing
tangents retain their established behavior. The segment duration and scheduling
policy are unchanged.

For the general rational Hermite construction and endpoint derivative relation, see Farin, [“Geometric Hermite interpolation with circular precision,” 2008, Section 5](https://www.farinhansford.com/gerald/papers/CAD_article.pdf). The scalar shape-selection policy here is an application engineering choice. It does not establish that an estimated hand derivative is physically correct; steep constraints can still imply large acceleration. Opposing or zero-distance constraints and broader coordinate-noise modelling remain separate questions.

## Reversal timing through the complete controller path

The older `motion_quality.py` probe joins production-estimated points using the direct drag API; it does not exercise the queued controller path. The new `controller_audio.py` → `controller_audio.c` regression sends known physical-coordinate gestures through Controls, calibrated Geometry, Motion and the actual stream queue. Synthetic capture continues while the read head scratches retained source tones. Delivered PCM and its delayed diagnostic head are compared with the declared gesture at the existing 28 ms source-timeline offset plus 64-frame protection delay. There is no correlation search to select a favorable alignment. This tests software behavior, not physical sensor timing.

The queue formerly used a backward-looking fitted tangent, and its
direction-preserving bounds could force the audio to pause at a sample near a real
turn. A smooth hand trajectory can peak between two sensor reports. At an interior
queued node, the engine now differentiates a local nonuniform cubic using the
completed interval, current interval and one already queued following interval. It
uses no additional sensor report or scheduling reserve. Local divided differences
avoid fitting large absolute read-head coordinates.

A consistent-curvature guard permits a measured turn to retain a nonzero node
tangent, or a same-direction tangent bounded by the incoming secant. Adjacent
curvature must agree in sign and remain within a 4:1 ratio; this is an engineering
policy, not a physical identification of hand force. Abrupt corners and plateaus
retain the conservative slope policy. When a streamed span has same-direction
endpoint velocities but the polynomial would reverse, the existing rational guard
now protects that span as well as final releases. Opposing tangents can still
express a genuine measured turn. Direct unqueued drags retain their established
interpolation behavior. History is reset on a fresh stroke, input/head reset or
backlog coalescing, and reused only when the preceding endpoint actually landed.

Sixteen complete-path cases cover both directions, 2/3/4/7 Hz gestures,
250/1000/4000 Hz source tones, irregular intervals, ±4 ms delivery variation, all
four contact orientations, and 7/10/12-inch geometries. Continuous-coordinate head
error falls substantially. The 4 Hz, 12-inch outer-radius case changes from about
3.465 to 0.0446 source frames RMS; delivered PCM error changes from 0.1473 to
0.0210 full scale. PCM includes the existing low-speed gain policy, so its
residual is not solely trajectory error.

Sensor-grid input remains a serious limitation. In that same synthetic case, head
error changes from about 5.718 to 4.819 frames RMS and PCM error from 0.2430 to
0.2124. The 7 Hz case improves more, but the 2 Hz/4 kHz case slightly worsens (PCM
0.4944 to 0.5056), as does the 7-inch inner-radius case (0.5189 to 0.5239). These
are not high-fidelity results or listening acceptance. The declared quantization
variance is propagated through the polar Jacobian for finite regression bounds; it
does not establish actual touch accuracy. Existing direct-drag scores remain
unchanged and must not be presented as measurements of this queue change.

Further noise rejection must explicitly balance spatial uncertainty, deliberate reversals and delay. Casiez, Roussel and Vogel's [1€ Filter, CHI 2012](https://gery.casiez.net/publications/CHI2012-casiez.pdf) describes adapting smoothing to speed to balance jitter and lag in interactive input. That does not validate any particular scratch filter or remove this application's latency budget; a generic low-pass filter must not be assumed to preserve turntablism gestures.

### Change-only reports and timeline continuity

An additional eight cases omit repeated quantized coordinates, matching the
launcher's change-only emission policy. In the 7-inch inner-radius case this
reduces 200 nominal reports to 179 movement reports, with gaps up to 30 ms. The
previous queue treated every empty queue as a new stroke and reinserted its
startup reserve. Repeated short gaps therefore accumulated gesture latency. Its
head error in that case was approximately 534.76 source frames RMS, rather than
the roughly 24.17 frames measured when duplicate reports were artificially
retained. This demonstrates why those two input policies must not be conflated.

The queue now retains a source endpoint deadline against its render-frame clock. A
short starved continuation rejoins that deadline from the held position without
another startup wait; raw source interval and remaining render interval are stored
separately. If a continuation arrives after a span has begun, its endpoint tangent
can be revised while preserving current position, velocity and endpoint time. A
genuinely stale/new stroke still gets the original startup reserve. Backlog
coalescing rebases the bounded timeline and clears curvature history. Diagnostic
status counts these late continuations and starved resumes.

Source intervals also retain fractional sample time. Rounding each 12.2 ms report
separately would round 585.6 to 586 frames and add 800 frames after 2000 reports.
Carrying the rounding remainder keeps the cumulative schedule aligned; a native
2000-report constant-speed check measures at most 0.009484 source frames of head
error. This validates software clock conservation, not measured finger-to-output
latency.

With all three corrections, the change-only negative 4 Hz outer-radius case
changes from about 15.02 to 5.51 source frames RMS; the 7 Hz case from 21.83 to
6.51; and the inner-radius case from 534.76 to 32.22. The inner-radius PCM error
remains about 0.5323 full scale, with incorrect direction relative to the known
continuous gesture in roughly 1.94% of evaluated samples outside its slowest
region. The 2 Hz/4 kHz case also remains poor. The timeline defect is fixed in
these regressions; spatial quantization and broader scratch fidelity are not
solved.

## Stabilized encoded-cell tracking

The native tracker conditions two past positions on the next reports already
arriving within the existing queue. It changes no startup reserve. A corrected
node remains within its supplied encoded-cell bounds; order projection and
retained active-span braking allowance prevent a correction from pulling a
monotone stroke back through audio already played. DIRECT remains available and is
bit-identical to the existing native path in the mode comparison regression.
Unknown or invalid grid metadata does not enable stabilization.

Fast turns can leave the constant-jerk prediction behind. When the measured
position differs by more than two modeled standard deviations, the tracker
allows more variation on the next report. The contribution ramps from zero
at 0.4× measured speed to full at 0.65×. Each report retains 75% of the
previous correction so it can carry through zero speed without amplifying
a slow drag from rest. The extra process variance is capped at 400 in the
normalized model and resets on initialization. This alters the estimate
inside the existing cell bounds without moving the audio deadline.
[Fast turn measurements](docs/validation/gestures.md#tracking-fast-scratch-reversals)
include the tradeoff with a shorter queue.

The complete controller/audio suite now runs 40 scenarios: all 24 prior cases and
16 corresponding stabilized quantized cases. Every tested stabilized case reduces
head RMS error by at least 5% and delivered PCM error by at least 0.5% relative to
its actual direct counterpart. These are finite software gates, not perceptual
thresholds. The 4 Hz outer-radius positive case changes from about 4.8192 to
3.3912 source frames RMS, with PCM error 0.2124 to 0.1520. The left-side case
changes from about 5.6609 to 3.4862 frames. The sparse inner-radius case changes
from about 32.2195 to 26.0949 frames, but PCM error remains about 0.4881. The 2
Hz/4 kHz case also remains poor, around 0.4970. Stronger source reconstruction and
smoother head estimates do not establish authentic turntable sound for those
cases.

Encoded width and calibrated geometry define the modeled noise scale and
correction bound; the model does not treat encoded counts as exact finger
position. It cannot remove unmeasured touch centroid jitter or recover arbitrary
within-cell movement. Reference-deck recordings, actual physical gestures and
listening remain required. Release inference and motor/cartridge assumptions
remain separately documented.

## Holding a measured position through repeated grabs

A single tracked movement from rest can have no successor in the queue
when playback begins. If the head is still exactly on the previous raw
anchor, plan a start and stop at the measured positions. This prevents
the terminal brake from moving the estimated endpoint a few frames on
each grab. An earlier continuation can still revise the trajectory.

In the last two braking ramp lengths, at most 32 samples, a new coordinate
could force a full cell correction into as little as one sample. Keep the
stop fixed and begin the next span from rest instead. Queued nodes can still
be refined. This deliberately trades a possible brief stop for avoiding a
speed spike. Keep the original deadline. Reports classified as delayed by
the delivery clock retain separate bounded recovery. DIRECT and the hand
observer keep their existing behavior.

The [software checks](docs/validation/gestures.md#held-returns-and-braking-continuations)
cover isolated steps and continuation timing. They do not guarantee exact
returns for multi-report gestures, sparse tracking or real finger motion.

## Premature braking under late continuation

A steady stroke with 12 ms source intervals and alternating 0/8 ms delivery delay
exposed another artifact. A continuation can arrive 4 ms after the preceding
interpolation span began. Committing a zero terminal tangent at the beginning of
that span made the read head surge and slow before the arriving continuation could
replan it.

The new regression uses a 1 kHz source and constant signed 0.833333 playback
ratio. In the previous source revision 0b33c3f, its evaluated speed ranged about
0.611112–1.111109 and PCM RMS error was 0.246279 full scale. Provisional
continuation followed by a deferred zero-speed finish keeps the tested steady
range at 0.833333 and reduces PCM error to about 0.000008952, while retaining the
exact final held position and zero final speed. Both signs are checked with a
fixed declared timeline and protection delay. Startup and the intentional final
stop are excluded from that steady-stroke error measurement.

This is a demonstrated software continuity correction, not a universal fidelity
score. The original final-2-ms cubic stopping policy has been replaced by a
same-deadline plateau/deceleration finish prepared within the last 256 frames; its
detailed perceptual character and actual hand dynamics remain unverified. Sparse
quantized gestures, high-frequency material, release-force accuracy and total
physical gesture latency retain their separate limits. The existing 40
full-controller quality gates pass without lowering their bounds. The source
scheduling reserve was not shortened.

## False return gestures on collapsed intervals

Further quantized-motion work exposed a defect independent of choosing a stronger
smoothing filter. The current tracker can refine two successive positions to the
same value while incoming velocity remains nonzero. A same-direction Hermite span
with zero net displacement then moves away and back. The previous native source
c56124d shows up to 47.495665 source frames of reverse excursion in an
8,000-report synthetic monotone test, with reverse rate up to 0.051607×. The fixed
streamed planner measures zero reverse excursion and rate in that same fixture,
retaining all original controller/audio quality gates.

Thirty direct constructions of the degenerate streamed span check both signs, 2–50
ms source intervals and initial rates of 0.03/0.5/2×. Previous code reached
711.111111 source frames of artificial excursion in the extreme 50 ms/2×
construction. Holding those spans fixed reduces its maximum excursion to zero. A 1
kHz PCM comparison against the fixed source position with matching delivered gain
changes worst RMS error from 0.280560 to 0.000004577 full scale. These constructed
zero-distance cases are separate from the complete controller scores and are not
measurements of finger movement or perceived sound.

Opposing endpoint tangents retain their between-node turn, and explicit signed
release velocity is still handed to the mechanics after the held interval. The
stationary policy necessarily gives up a continuous nonzero derivative in a
mathematically incompatible zero-distance monotone span. Physical response and
listening require separate comparison. Interval-observation and multiple-model
tracking candidates did not improve the checked cases consistently and were not
enabled; the existing STABILIZED/DIRECT choices and scheduling reserve are
unchanged.

## Fresh-reversal release inference

The prior 65 ms release fit could combine opposite strokes and release in the
wrong direction after a clear new movement. The known +1× / −1× construction in
MODEL.md changes from +0.166902× to −1× after a single reverse report. The fix
fits the latest accepted directional run, using encoded endpoint-cell bounds to
avoid interpreting a small opposite tick as a turn. It also prevents acceleration
extrapolation from inventing an unseen reverse between the last movement and lift.
It does not smooth the held scratch trajectory or shorten its scheduling delay.

The 76-case end-to-end software suite separately checks direction/source-rate
error against the constructed stroke and exact native momentum handoff. Its worst
delivered 1 kHz PCM RMS error is approximately 0.000008501 full scale against the
native position/gain reference; this is not a score against an independently known
continuous finger trajectory or reference deck. Quantized rate tolerances derive
from two endpoint-cell bounds with an explicit finite margin. Real centroid noise,
pressure, lift timing and physical release feel still need separate measurements
and listening.

## Queue-delay comparison against fixed gesture references

A finite physical-input observation contained 3,096 touch reports with source
fractions and grid metadata. Source timestamp to application receipt was
approximately 1.59 ms median, 3.55 ms at the 95th percentile, 4.74 ms at the 99th,
and 14.87 ms maximum. The intervals between coordinate-change reports were much
wider: about 12.02 ms median and 31.99 ms at the 95th percentile, with long gaps
during low-motion/held contacts. These are recent application-feed observations
including UI activity, not an isolated sensor scan-rate benchmark, a timing bound,
or complete fingertip-to-audio latency. Private event/audio captures are not
distributed.

`tools/compare-scratch-queues.py` now compiles the production default and two explicit test-only scheduling profiles, replaying the same 40 complete-controller cases against each profile's declared phase. Existing quality thresholds are shared with the normal controller suite; they are not relaxed for the candidates. The comparison does not search for a favorable phase offset. Successful tool exit means measurement completion and a passing default, not candidate acceptance.

In that historical comparison, the 28 ms / default-reserve policy passed the
existing bounds. A 24 ms minimum with 12 ms reserve fails the required
stabilized-position improvement in both 7 Hz quantized cases. A 20 ms minimum / 8
ms reserve additionally fails the smooth unquantized 7 Hz position bound: RMS
error rises from approximately 0.27986 to 1.49740 source frames. In its
change-only stabilized 7 Hz case, position RMS rises from about 5.34591 to 9.83360
frames and delivered 250 Hz PCM RMS from 0.05994 to 0.10820 full scale. These
finite results reject simply lowering the queue constants as a fidelity
improvement; production defaults remain unchanged. Reducing delay requires better
treatment of sparse/noisy continuation while retaining source endpoints and
genuine turns, followed by separate physical listening/timing validation.

## Delivery age and whole-gesture recovery

Input supplies the original motion timestamp through the typed, GIL-retaining
native call. Age is measured at enqueue, with a per-gesture minimum separating
constant transport delay from an actual delivery stall. Timely sparse reports
retain the existing deadline join. Late resumes preserve their source interval;
late spans/refinements (including a timely span refined by a delayed packet) extend time only when required by the observed source
travel/velocity envelope. Full endpoint travel is retained. The tradeoff is
additional recovery latency, recorded by the native motion-extension counters.

Once the queue drains, an on-time stationary report can absorb extra delay.
Both measured and estimated endpoints must coincide with the stopped head,
with zero displacement and zero reported velocity.

While reports are still queued, two consecutive on-time reports can also
confirm a hold. Both must have zero travel and velocity at the same raw
and estimated position. Observer refinements are excluded. Shorten only
the new stationary interval, keeping at least 96 frames and the original
source interval for the tangent fit. Only time added during recovery can
be reclaimed. The normal 28 ms reserve remains. Moving reports,
late reports and intervals already being rendered keep their scheduled times.
The extension counters remain cumulative. A new stroke or a backlog reset
clears the outstanding extension. A continuous gesture can still carry extra
delay into later reversals. See the [delivery probe](SCRATCH_REFERENCE_BENCHMARK.md#late-reports-and-release).

First-two-span onset profiles and the same-deadline terminal profile remove
separate cubic startup/stopping humps. A final tracked estimate is projected into
the intersection of its encoded measurement cell and the fixed-time finish’s
source/current-speed envelope, when that intersection exists; raw travel stays
unchanged. Opposing tangents and infeasible cells retain their previous endpoint.
Quick releases preserve exact endpoint
time and inferred momentum, including a zero-momentum short stroke. These are
numerical continuity choices; their audible character and real touch response
still need independent physical acceptance. The 28 ms source-timeline policy
and output buffering are unchanged.

The required delivery probe now checks complete gestures, including onset and
held tail, all gain states, 16 phases through the actual combined-view router and both deck geometries with delivery jitter, and constant
12/35-ms transport baselines. It checks every waveform frame and every ordered
analytic source crossing. In its idealized 60-ms stall case, source-crossing
lag settles near 71.625 ms before the fixed 64-frame guard; zero-delay lag is
28.000 ms. This is measured software timing, not physical touch-to-output delay.

## Analytic endpoint tangents after backlog coalescing

A completed zero-tangent span still has a tiny nonzero last-sample displacement.
After backlog coalescing resets derivative history, that sample’s averaged
velocity can oppose its successor’s measured displacement. Treating the average
as an instantaneous tangent bypasses the onset profile and recreates the cubic
startup speed hump. A freshly completed node now supplies its analytic endpoint
derivative to the next curve, while diagnostics keep actual per-sample travel.
Idle/waiting samples, free motion and resets clear the node state so an old
endpoint velocity cannot reappear after a pause. Genuine opposing endpoint
tangents retain the existing trajectory policy. No new scheduling reserve is added and timely endpoint deadlines stay unchanged.
Late-recovery feasibility uses the corrected tangent and can select different
durations.

The required native regression drives real queue coalescing followed by a
reversal in both directions. It checks exact endpoint/deadline, retained reverse
travel and no added recovery time at the unchanged 3.5× rate bound. Separate
checks retain opposing derivatives, preserve each sample’s actual displacement,
join a fresh endpoint with its true tangent, and clear that tangent after an
idle sample.

## Cue seams during peer scratching

An ordinary cue recall can click even when source reconstruction matches its
tag and the output reports zero underruns. Resetting incoming gain alone drops
the outgoing waveform abruptly. Explicit head/source changes now retain a
64-sample outgoing continuation and blend it into the incoming reconstruction
before EQ and cross-deck taps. This is separate from the motion planner: source
travel, cue destination, transport, reconstruction support and the existing
output delay are preserved. No noise or wear effect masks the seam.

The required source-transition fixture checks every sample across all 48-by-48
phases of a 1 kHz half-scale source, repeated/unrendered commands, a cue during
an active fade, and FILE replacement after freeing its prior cache. Frozen
source references include nested fades and reject overwritten history. The
full-stream DIGITAL tone checker uses those references to predict both branches;
it includes transition frames rather than splitting them out. See
[validation](docs/validation/calibration.md#cue-recall-seams-during-peer-scratching--2026-12-14)
for the finite instrument workload and remaining analog/listening limits.

## Refinement and known stationary successors

A timely continuation can refine a playing first span after its plateau onset
has started. Rebuilding that remainder as an ordinary Hermite curve loses the
chosen profile and adds a compensating speed hump. Timely refinement now
retains the piecewise C1 onset/finish when its tangents remain compatible.
Late recovery keeps its existing feasibility calculation. If an already queued
successor has identical raw and estimated position and the fitted derivative
is zero, the preceding moving span uses its fixed-time finish from the start;
it need not wait for the missing-continuation terminal-stop path. Both branches
retain endpoints, source time and current boundary velocity. Genuine opposing
tangents and rational monotone paths remain available; no rendered-speed cap
or scheduling reserve is added.

The required native delivery test covers signed timely onset refinement and
known stationary successors through the real queue, checking every rendered
speed, exact endpoint/time, unchanged current position/velocity at refinement
and no added recovery time. All earlier recovery, analytic-join, coalescing,
release and derivative checks remain required. Captured command replay and
normal instrument validation are recorded in VALIDATION.md.

## Compensation-off lift guard — 2026-12-15

Release-only motion validation rejects terminal angular intervals above 2x
nominal speed when they exceed three times the median signed speed of up to
four preceding intervals (at least two are required for support). Opposite
intervals count as zero support. With exactly two preceding intervals, the
faster second interval could raise their mean enough to validate another spike.
If that second interval itself exceeded both 2× and three times the first
interval in the lift direction, the pair supplies no support. Three sustained
fast steps can still establish a spin. Repeated trimming removes unsupported
terminal spikes. The signed-run fit, coordinate-cell bounds and freshness decay
then use the retained timestamps, so removing a spike leaves the age of the
older stroke intact. These thresholds are engineering choices. A genuine
abrupt one- or two-report fast flick can also be rejected.

With compensation OFF, each departing finger's final coordinate is checked
before publishing extra travel. The aggregate grip applies the release fit only
when its last contact leaves. Already published held movement is not undone;
the guard only changes final lift travel and release momentum. Compensation ON
uses the existing policy, including when a held compensation edit is pending.
Synthetic tests cover signed isolated/two-report spikes, sustained 1–12x spins,
acceleration, stops, sparse/stale history, all response modes, one to five
contacts and a deferred compensation edit. Physical lift/feel acceptance remains
unverified. This change does not add spectral limiting or alter anti-aliasing,
output peak protection, native interpolation or mechanics.

## Stop followed by a small lift movement — 2026-12-25

For either zoom policy, an explicit stationary angular interval stops the
record's release momentum. A later report must move beyond the sum of its
own angular half-width and the stationary endpoint's half-width before
momentum can return. Compare displacement from that stop, so several small
steps can establish new movement. Another stationary interval resets the
reference. Fit release velocity from that reference even when the new
stroke follows the old direction. With zoom compensation off, a spin above
2× needs fresh support after the stop. One or two isolated fast intervals
cannot borrow speed from the previous stroke. This can suppress a deliberate
short flick that would otherwise inherit evidence from before the pause.

Change-only input may omit stationary reports. A gap of at least two report
intervals exhausts the old momentum. Treat it as a pause when the previous
step exceeded its endpoint cells or the gap also reached twice the previous
interval. The latter covers steady strokes near the label where successive
cells can overlap. If the next displacement stays within the sum of the two
cell half-widths, its endpoint becomes the new reference for release
velocity and fast-lift support. Use the cadence measured before the gap.
For multiple fingers, check the combined endpoint after all contacts at
that timestamp have contributed. A later deliberate stroke can establish
fresh momentum in either direction. When several long intervals share the
fit window, use the latest one whose final displacement stayed within
its endpoint cells. A delayed report that moved farther cannot erase an
earlier pause.

This rule leaves held travel, source timestamps and the playback fit intact.
Consecutive small steps retain their full source intervals. A very small
intentional movement after a pause can still be indistinguishable from
a shift of the contact at lift.

This policy uses encoded coordinate bounds. It can suppress an intentional
tiny flick inside those bounds. Real fingertip accuracy and feel still
need physical assessment.

## Remaining prediction crackle identified — 2026-12-16

The owner reports audible scratching crackles in DIGITAL, PHONO and ACCURATE.
Zero output underruns in the prior finite workflow test did not establish clean
scratch sound. A replay of seven recent physical-input gesture sequences through
the production controller found sample-to-sample speed jumps of 0.75--2.08x
with prediction enabled, versus roughly 0.012--0.044x with prediction disabled.
Those replays use a generated tone, not an exported personal recording, and are
software measurements distinct from actual sensor-to-sound evidence.

Position-only slewing starts and ends a correction ramp with a step in its
derivative; a new report can likewise reverse that derivative instantly. The
predictor now smooths correction velocity with bounded acceleration. It also
uses current/next correction states consistently so source travel and signed
pickup speed agree. See [the model](MODEL.md#prediction-correction-continuity--2026-12-25).
This removes a reproduced common-path fault without changing measured anchors
or adding noise, limiting or buffering. It does not identify every possible
cause of audible crackle or close owner listening acceptance.

## Slow motion is a separate unresolved quality failure — 2026-12-16

History replay shows the recent retained, ACCURATE and crackle-fix engines have
essentially identical prediction-OFF behavior for the tested steady slow inputs.
However, the behavior itself is poor. A change-only quantized 0.01x forward
gesture produces long stationary portions and bursts nearly ten times its true
speed. Motion.move's >50 ms rule, introduced in `82bd6d5`, replaces a long report
interval with an estimated short cadence. Native spans also cap source intervals
at 50 ms. Slow continuous movement and a genuine pause are therefore not treated
with an adequate uncertainty-aware model. The sparse cadence problem is not
solved by a higher-quality PCM resampler or an extra cartridge circuit.

Prediction can amplify the remaining noisy/bursty velocity estimates and retire
its lead through false reverse motion during a forward-only slow fixture. Its
recent continuity correction reduces several errors but does not make this
feature dependable at slow speeds. Prediction is now OFF on the instrument;
the setting remains available and defaults OFF. This does not resolve the base
slow-motion defect. See [the audit](docs/validation/controls.md#slow-scratch-historical-comparison--2026-12-16).

Future validation must compare rendered head motion with a declared slow gesture,
including sparse coordinate-change reports, tiny-radius motion and genuine
stop/resume/reversal cases. Matching audio to the engine's own head positions
only establishes signal transfer; it cannot establish that the generated motion
is faithful to the finger. Slow quality gates must precede further tuning.

## Sparse slow-stroke repair — 2026-12-16

Cell-scale steps preserve actual source gaps through the controller and native
queue/estimator, up to one second; the old native 50 ms cap is removed. A large
multi-cell stroke after a held pause retains the short restart policy, as does
input without cell metadata. The first regular anchor lands at the declared
28 ms deadline even if its first coordinate change took longer to arrive.
Policy handoffs restore that same endpoint delay. Replaying a whole quiet
interval at startup, or treating a handoff's source interval as a new latency,
caused lasting phase errors in slow reversing strokes and is now covered by
regressions. Source time and playback span duration are distinct quantities.

Entry to bounded continuation requires valid metadata, an agreeing signed velocity hint,
a 300 ms monotone run and a report interval above 25 ms. Reversals or rates at
least 0.5x return to the ordinary queue. A one-second slow run can re-enable it.
The controller uses 4800-frame rate/position scales, 240-frame speed damping and
an acceleration bound. A 960-frame approach to the leading cell edge prevents
unbounded continuation. A tight/reanchored cell raises deceleration using the
discrete stopping-distance term `v*v/(2*distance+v)`; the signed 0.25x/24-frame
stop case peaks at 0.00130x speed change per sample instead of a 0.132x–0.179x
last-sample clip. Lift joins release speed over 96 frames. No delivered audio
position is rewritten. This controller cannot observe the true sub-cell path.

STABILIZED's white-snap density scales smoothly from 1 to the original 100
ceiling with measured speed, reducing low-speed noise without changing cell
bounds or fast-stroke limits. DIRECT keeps its estimator bypass. The shared
near-zero gate reaches unity at 0.002x, preserving the DC fade without the old
0.02x suppression. Experimental lead requires rates above 0.5x and bypasses
slow strokes.

The expanded regression contains 196 OFF/ON replays: 36 steady signed cases and
160 reversing sweeps from 0.25 to 4 Hz, including starts from rest and both
tracker choices. Coordinates stay on-screen. Position is compared to the
declared source trajectory and the fixed regular timeline; no correlation fit
selects a favourable phase. Cycle bounds explicitly account for coordinate-cell
uncertainty when differentiating low-resolution positions. C cases separately
cover long source time, startup deadlines, tight stops, turns, release,
reanchor, cancellation and fast handoff. These finite checks are not a claim
of perfect vinyl realism or physical listening acceptance.
