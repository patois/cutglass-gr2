# Physical model and evidence boundaries

The default target is the **Technics SL-1200MK2**, not a later high-torque model.
This implementation averages the mechanics and speed servo; it does not recreate
proprietary IC internals or claim measured identity with a reference deck.

See [averaged mechanics](#averaged-mechanics), [touch stabilization](#sensor-aware-touch-stabilization),
[tempo and diagnostics](#tempo-and-diagnostic-signals) and
[buffering and latency](#pcm-buffering-and-latency-evidence). Compare the model
with [scratch tests](SCRATCH_ENGINEERING.md) and [measured evidence](VALIDATION.md).

## Shared two-deck implementation boundary

The native session core now owns two independent renderers and a single stereo
mixer. Each renderer supplies a floating-point deck signal after its
record/cartridge processing and trim, before the global crossfader and sample-peak
guard. Cross-deck recording consumes this signal in dependency order; it never
consumes the combined output. An actual FILE head breaks the audible dependency,
so reciprocal background capture is permitted while at least one head is FILE. A
FILE head whose background source has not yet rendered receives that current block
after both stems exist. One atomic route/mode word validates capture changes, mode
switches and FILE adoption; neither simultaneous LIVE requests nor a replacement
cache may create reciprocal LIVE playback. Both deck locks freeze the graph
through a render block. Restoring both routes is one native transaction. Saved
reciprocal routes wait for FILE readiness at startup; a failed prerequisite keeps
safe hardware inputs.

The shared output retains four frames of branch alignment plus 60 frames of guard
lookahead. Deck signals are mixed before a single guard and final integer
conversion. This preserves the original 64-frame fixed DSP transport budget; it
does not measure total input/output or gesture latency. Capture fanout retains
independent histories and input gains. History and file caches split the existing
combined total-memory allowance between decks.

The I/O adapter owns one playback PCM and one reader for each subscribed physical
input, including subscriptions retained during FILE playback. Workers open,
recover and close their own nonblocking PCM handles; route changes do not perform
device I/O on the UI thread. Per-stream counters distinguish frames, xruns and
recovery attempts. Allocation is separate from audio start so the application can
restore settings and prepare display assets first.

These modules and their Python bindings now drive the two-deck performance entry
point, with selected-deck control routing, dual source monitors and saved session
state. Synthetic tests cover migration and application drawing as well as native
processing. Initial physical integration observations are recorded in
VALIDATION.md. Shared-session audio fidelity, known-signal source independence,
sustained simultaneous playback and full physical control/touch acceptance remain
open; the installed interface does not establish those claims.

## Published constraints

The [Technics service manual](https://www.deepsonic.ch/deep/docs_manuals/technics_sl-1200mk2_sl-1210mk2_service_manual_b.pdf) describes quartz direct drive, a brushless DC motor, a 332 mm / 2 kg platter, 33⅓ and 45 RPM, 1.5 kg·cm starting torque, approximately 0.7 seconds buildup to 33⅓ RPM, and electronic braking. The block diagram identifies AN6680 control and AN6675 drive functions. Those facts guide the model; the control gains below are not extracted IC component values. The [operating instructions](https://steampoweredradio.com/pdf/technics/manuals/Technics%20SL-1200MK2%20Turntable%20Operating%20Instructions.pdf) provide the user-facing pitch and speed specifications.

Record outside diameters use the [RIAA dimensional characteristics](https://www.bostonaudiosociety.org/pdf/RIAA%20Bulletins%20E1%20%26%20E4_1978%20LP%20dimensional%20standards.pdf): 174.6, 250.8 and 301.6 mm. Names such as “12 inch” are nominal.

## Averaged mechanics

The model tracks independent platter and record angular velocities. Torque
transferred through the slipmat acts equally and oppositely on them. While a
finger owns the record, its source-time trajectory controls record displacement
directly; the platter still receives the friction reaction. After release the
record retains estimated hand velocity and converges through friction. After
electronic braking finishes, motor drive turns off so manually spinning the record
can back-drive the platter.

Platter inertia is initially approximated as a uniform 2 kg disc of 166 mm radius, `I = m R² / 2`. The real die-cast platter's mass distribution is not published here and needs measurement. Record inertia uses an annulus with the selected radius and a 3.63 mm center-hole radius. The 12-inch starting mass is 140 g; other sizes default to equal area density. Mass is adjustable from 35 to 250 g in Settings.

The speed controller is a torque-limited PI abstraction (`Kp=0.8`, `Ki=2.0` in SI units) with anti-windup. The default torque limit is `1.5 × 9.80665 × 0.01 = 0.14709975 N·m`. STARTUP changes that limit relative to the 0.7-second setting; nondefault values are custom behavior, not a claim about a stock motor. BRAKE changes the electronic braking envelope; its 0.3-second default is an application choice rather than a published factory braking measurement.

Slipmat torque uses an effective radius `2 R / 3`, corresponding to uniform pressure on a disc. The initial kinetic friction coefficient is 0.16 and static limit is 1.25 times that. These are adjustable engineering starting assumptions, not measured Technics/felt coefficients. Settings adjusts the kinetic coefficient. While rolling, static lock requires the complete sample-step torque needed to join record and platter velocities, including their relative momentum, to fit the static limit. The record receives that torque and the platter its equal opposing reaction; proximity in speed alone cannot authorize an instantaneous catch-up. Bearing drag is modeled by a small smooth Coulomb term and viscous term, also unmeasured assumptions. The touch API does not expose calibrated finger force; it cannot measure downforce or continuously change normal force from pressure.

Tests bound drive torque and rolling near-lock friction/reaction across record
sizes, masses, grip settings, signed speeds and powered/coasting motion, check
buildup against the published approximate timing, exercise hand-hold/slip and
signed releases, and verify that unpowered friction does not create energy or
angular momentum. The default model reaches 99% of nominal speed in approximately
0.711 seconds. Passing that constraint is insufficient to identify the original
motor response, cartridge, slipmat or pressure-dependent scratching.
Reference-deck spin-up, braking, drag and release measurements remain necessary
for tighter fidelity claims. No artificial random wow/flutter is added merely to
match a specification bound.

## Screen geometry and sound quality

Overview projects the record using its physical radius, calibrated X and Y
pixel densities and actual-size zoom. At 100%, a 50 mm horizontal vector
and a 20 mm vertical vector project to the same ruler lengths on a calibrated
screen. The initial fit uses a smaller percentage derived from the geometric
mean pixel density. Pan is in record millimetres. Rendering and touch use
inverse transforms of the same camera.

STANDARD and SPINDLE GUARD both measure signed angles in that calibrated
plane. SPINDLE GUARD adds protection near the center. With ZOOM-INDEPENDENT
TRAVEL on (the default), Cutglass scales the angle and its encoded-cell
uncertainty by actual-size zoom. This preserves travel for equal screen arcs
at the same record radius. With it off, a full circle turns the record once.
The rim always follows its displayed angle. TOUCH TRACK controls estimation
independently. See [settings and migration](CONTROLS.md#scratch-response-and-zoom-compensation).

Scratch trajectories use a bounded source-interval queue and cubic Hermite
segments. Consistent estimated tangents are bounded by neighboring position
secants; contradictory or excessive estimates fall back to a time-weighted
harmonic mean following local monotone interpolation principles. This prevents a
noisy derivative estimate from inventing a reversal inside a monotone run. It is
not a complete identification of hand dynamics.

The first measured endpoint is scheduled 28 ms after its report.
For a 10 ms source interval, the queue waits 18 ms before rendering
the movement. Intervals longer than 28 ms use the full 28 ms with no
initial wait. Recovery from late input can add time. See
[recovery during holds](SCRATCH_ENGINEERING.md#delivery-age-and-whole-gesture-recovery).
The 100 ms pending-input limit is a separate overload safeguard.
When a segment has no successor it lands at its measured endpoint with zero
tangent. Explicit release retains its separately estimated signed velocity. After
a stationary gap, the next movement uses recent report cadence rather than
treating the entire hold as motion time. Quantization, extreme gaps and release
estimation still need physical comparison.

A physical diagnostic captured no clipping in the sampled output but repeated within-gesture speed discontinuities. After the queue and live-edge changes, the owner reported improved crackle on the physical instrument. This is improvement feedback, not final sound-quality acceptance or a reference-deck match. See [motion checks](SCRATCH_ENGINEERING.md) and [measured runs](VALIDATION.md).

Near retained-history limits, sound fades before unavailable samples. At the live
edge forward playback waits for a recording reserve at normal speed;
faster-than-capture playback cannot continuously invent future material. Reverse
motion can leave that boundary. The play head is not jumped to live as a recovery
mechanism.

The visual design references the [SL-1200MK2 silver chassis and platter](https://www.carlsbadrepaircenter.com/turntable_repair.php). The renderer combines calibrated geometry with [prepared theme artwork](BUILDING.md). All records share circular grooves and independent studio reflections. The 332 mm platter and four strobe rows stay independent of selected vinyl size. Platter marks follow motor rotation while the record marker follows the audio play head.

## Turntablism design references

[DJ Shortkut’s demonstration](https://www.wired.com/video/watch/levels-of-turntable-easy-to-complex) distinguishes record motion and fader articulation, and shows hand placement, push/release/drag, tears and cuts. [Hansen’s KTH thesis](https://www.speech.kth.se/publications/pdfs/hansen_k.pdf) studies gesture timing, record speed, sample position and record/fader coordination. The [LCME TTM guide](https://lcme.uwl.ac.uk/media/tmpfvcmu/ttm-guide-may-2021.pdf) represents record displacement against time separately from fader cuts. These inform the controls and test scenarios; reading them does not establish equivalence to a professional performance setup.

In physical millimetres, the instantaneous angular mapping is `dθ = (x·dy − y·dx)/(x²+y²)` about the spindle, integrated using wrapped endpoint angles. Tangential motion rotates the record, radial motion contributes no rotation, and the same tangential distance causes a larger angle at smaller radius. Global hand angle therefore matters without an arbitrary sensitivity preset for each side. With RADIUS LOCK enabled, the first contact sets the lever arm for subsequent
tangential travel. See [scratch travel calibration](TRAVEL_CALIBRATION.md) for the independent numerical reference and pending physical checks.

The performance crossfader mixes Deck 1 on the left and Deck 2 on the right.
Each deck can play a LIVE or FILE source. The default BLEND curve gives
Deck 1 a gain of `min(1, 2(1−x))` and Deck 2 a gain of `min(1, 2x)`.
At the midpoint both play at unity, so loud tracks can trigger limiting.

The shared sample-peak guard applies the same gain to both channels.
It looks ahead 60 frames and limits peaks above 0.999. The tightest pending
peak sets the attack deadline. Gain recovers exponentially over 50 ms.
Four frames of branch alignment bring the fixed DSP delay to 64 frames
(1.333 ms at 48 kHz). Device buffers add their own delay. LIMIT indicates
gain reduction and CLIP counts overflow after protection. The guard cannot
guarantee intersample or analog peak levels.

The LIVE position uses a separate capture clock with a reserve and up
to ±0.2% rate correction for drift. Scratching and cueing affect the
record head. Each deck captures its input before the shared crossfader.
See the [performance controls](CONTROLS.md#performance-deck-1-deck-2-and-combined-view).

Touch pressure is unavailable, so downforce, finger friction, stylus skipping and
detailed cartridge response are not identified by this model. Their absence must
not be hidden behind authenticity claims.

## Tempo and diagnostic signals

The two-deck app estimates LIVE tempo from the floating-point capture ring
and FILE tempo from decoded source audio. These workers run outside audio
delivery. A capture route change marks the first sample of the new source,
including when restoring both routes together. The analyzer drops earlier
evidence at that boundary. A rejected route change preserves the current
analysis. This leaves the recording and playback head intact.

The app uses `session_open_performance`. It skips the separate energy
trackers for quantized input and delivered vinyl. Their historical
`deck_beat_features` and `deck_tempo` interfaces remain available through
`session_open` and standalone decks. The two-deck BPM display uses neither
interface.

Diagnostics are off by default. During an explicitly enabled test,
SIGUSR2 requests up to four seconds of delivered pre-Master audio and
aligned motion tags for the selected deck. The trace includes source
events and transition data. Its files live in a timestamped directory
under the app data folder at `work/runtime/diagnostics`. This measures
software output before conversion to analog. Measuring finger-to-sound
latency requires a separate physical test. Keep recordings out of source
commits and releases.

## Reconstruction bandwidth and cost

The resampler uses 64 logarithmic speed bands, interpolated fractional phases and a normalized Blackman-windowed sinc. Each band retains 128 phases through 2× and uses `ceil(256 / band_speed)` above it, down to four phases at 64×. This keeps at least 256 source-phase intervals per output sample in those higher bands, where the source-domain bandwidth is correspondingly narrower. Each band has approximately `64 × speed` taps and a source cutoff of `0.46 / speed` cycles per input frame, with speed floored to one for reconstruction below nominal. The previous 32-tap / 0.44 design attenuated the tested 20 kHz output tone by approximately 2.1–2.3 dB. The broader kernel keeps the tested passband through 20 kHz within 0.133 dB across the signed-rate regression grid. These are digital filter measurements, not cartridge or analog-output response measurements.

Interior ring windows are split into contiguous spans with one wrap calculation.
ARM64 processes four source frames at once using stereo SIMD accumulators. It
convolves adjacent phase kernels separately, then interpolates their outputs;
linearity avoids forming and duplicating every interpolated stereo weight. Lane
reduction is in double precision; other architectures retain scalar accumulation.
Clamped history edges retain the scalar reference path. Dedicated tests compare
both paths across interior, wrap and unavailable-history boundaries. Filter
coefficient storage is 4,389,888 bytes (about 4.19 MiB), separately from the
history budget, down from 32,635,968 bytes with 128 phases in every band. This
improves high-speed coefficient locality without changing the tap lengths, window
or cutoff. The expanded spectral suite checks 732 signed passband cases and 312
out-of-band tones, including fractional rates on both sides of every neighboring
speed-band pair. Existing 0.2 dB gain, −88 dBr fitted-tone residual and −65 dB
alias-tone limits are unchanged; these finite checks are not universal spectral
guarantees.

The filter has a numerical range of ±64×. Compute-only measurements on the
physical instrument now put settled DIGITAL ±63.83× means around 1.96–1.99
ms/block rather than 3.34–3.40 ms, against the 2.667 ms block duration. Settled
PHONO with a simultaneous unity live branch takes about 2.10–2.14 ms/block at
those rates, with sampled maxima up to 2.37 ms. A halfway DIGITAL/PHONO transition
runs both reconstruction paths and still exceeds the block duration near 64×:
about 3.97–4.06 ms means and up to 4.30 ms sampled maximum with live mixing. This
extreme transition remains a real-time limitation. The finite numerical range and
sampled timings are not continuous-performance guarantees. The benchmark excludes
capture/output/sensor latency and actual device I/O; it does not establish
physical scratch fidelity.

## PCM buffering and latency evidence

The output default requests a 6 ms ALSA buffer, reduced from 12 ms after physical
checks. Capture retains its 40 ms capacity request. Capacity alone does not
establish delay: a physical baseline showed a 576-frame output buffer with 424–576
queued frames, while capture used a 1920-frame buffer with only 48 unread frames
in one sample. The engine now queries buffer/period geometry and synchronized
delay/availability from each stream's owning thread. Timing is sampled
approximately every 2048 successfully transferred frames. Missing/failed queries
have explicit invalid flags.

The [ALSA PCM reference](https://www.alsa-project.org/alsa-doc/alsa-lib/group___p_c_m.html) defines `snd_pcm_get_params` as buffer/period sizes and `snd_pcm_avail_delay` as synchronized availability/delay. These values describe that PCM path. They do not measure sensor scanning, control-trajectory delay, the source read reserve or complete finger-to-sound response. Keep those components separate and measure end-to-end response independently.

The 6 ms request produced a 288-frame output buffer with 72-frame periods on the tested physical instrument. A saved Settings choice offers 6/12/20 ms and applies on reopening. `GR2_OUTPUT_LATENCY_US` is an advanced first-launch override bounded to 6000–40000 microseconds; valid saved preferences take precedence, and malformed values use the default. Continuous capture and shared Master/Phones routing are preserved.

## Stop-before-lift release inference

The contact feed reports coordinate changes rather than repeated stationary scans.
Fitting older movement through a pause formerly allowed a stopped hand to release
at the previous speed; explicit stationary/radial reports could even make the
polynomial derivative reverse. The release estimator now rejects a stationary
final angular report and treats missing movement reports as decreasing evidence of
continued motion. The signed velocity/acceleration prediction is retained for a
fresh lift, weighted by a smoothstep freshness factor: full weight through one
recent report interval, falling to zero at two intervals. Reordered release times,
spindle suspension and insufficient new history cannot create a fling.

This cadence-based stop inference is an engineering policy, not pressure sensing
or proof of exact fingertip velocity within a sensor scan. Fresh sub-frame motion
and coordinate quantization remain uncertain. It changes release momentum only;
measured scratch displacement, the interpolation queue and the torque/slip model
remain separate. Diagnostic status records the last release decision, its source
timestamp, motion age and report cadence for investigation.

## Bounded fresh-release segments

A polynomial cubic can reverse even when its endpoints and endpoint velocities all
indicate forward motion. A fresh-release regression exposed this with a small
endpoint movement and relatively large inferred terminal speed. For streamed spans
and same-direction final-release cases, the engine tests the polynomial
derivative's interior minimum and selects a monotone rational segment if needed.
Direct unqueued drags retain their polynomial interpolation; measured opposing
tangents can still express genuine turns.

Let `D = q1−q0`, `T` be the segment length in output frames, `a = v0*T/D`, `b = v1*T/D`, and `u` run from zero to one. The fallback uses

`q(u) = q0 + D * [a*u*(1−u)^2 + 2*b*u^2*(1−u) + u^3] / [(1−u)^3 + 3*a*u*(1−u)^2 + 3*b*u^2*(1−u) + u^3]`.

For nonnegative a/b, its ordered control points and nonnegative Bernstein weights
keep normalized displacement within zero and one and make it monotone. Endpoint
weights of one keep the denominator positive, including when a or b is zero. Its
endpoint derivatives per output frame remain v0/v1. The engine retains the
existing polynomial for already valid curves and for genuinely opposing tangent
directions. Polynomial evaluation also uses local displacement to reduce
cancellation of large absolute ring-head values. This construction removes a
reproduced interpolation artifact while leaving gesture-estimation uncertainty
explicit; it is not reference-turntable identification or a universal acceleration
bound.

## Optional velocity pickup and record/replay equalization

The [National Semiconductor Audio/Radio Handbook, section 2.11](https://bitsavers.trailing-edge.com/components/national/_dataBooks/1980_National_Audio_Radio_Handbook.pdf) describes magnetic pickup output as proportional to groove velocity and gives the 3180/318/75 microsecond RIAA time constants. The [RIAA recording characteristics](https://static1.squarespace.com/static/627466f87bebb064603bfe81/t/6839ba264c4b603e9ceaf718/1748613681986/RIAA_Bulletins_16pp_PRINT2.pdf) specify the corresponding recorded-velocity curve. The pre-emphasis → variable-rate buffer → de-emphasis arrangement is also described in [US20040069123A1, paragraphs 0158–0161](https://patentimages.storage.googleapis.com/1d/73/53/ac17da4a52d5ca/US20040069123A1.pdf).

For nominal-speed source x, the parallel groove ring stores P*x, where P is the
stable inverse of the playback equalizer H. At output time the model evaluates
this ring at the vinyl head q, multiplies by signed speed r=dq/dt, and applies H.
This represents a linear velocity pickup. At steady speed a source sinusoid at f
has transfer r H(r f)/H(f), including phase; a reverse stroke is not generally
just a polarity-inverted clean reverse sample. At +1×, P and H cancel. At rest the
driving signal is zero and the replay-filter state decays. Anti-alias
reconstruction still runs before the output filter.

Our own Python-stdlib design script `tools/design-phono.py` fits the normalized analog magnitude (1+s*318us)/[(1+s*3180us)(1+s*75us)] to a minimum-phase biquad at 48 kHz. No third-party coefficients are copied. Poles and zeros lie strictly inside the unit circle, permitting a stable exact inverse. Maximum magnitude error over a 2001-point logarithmic 20 Hz–20 kHz sweep is below 0.327 dB. The owned fifth-order allpass fit in `tools/design-phono-phase.py` reduces phase error against the same analog reference to below 0.625 degrees over 20 Hz–20 kHz after removing four samples of bulk delay; magnitude is unchanged. Capture uses a finite time-reversed inverse with 123 frames of future input (2.5625 ms). DIGITAL and live branches share the four-sample alignment, while limiter lookahead is 60 samples, preserving 64 samples of total fixed transport delay. Numerical tests cover inverse cancellation, ring validity and branch alignment; these do not establish physical cartridge fidelity. It does not model cartridge loading, stylus compliance, tracking error, groove cutting limits, crosstalk, distortion or wear. Nominal inverse cancellation is a digital property, not evidence that these physical limitations disappear.

FILE prepares the same groove in a background worker. It keeps the previous
127 stereo velocities beside each new block of up to 128 frames. Computing
adjacent outputs together reuses those samples while preserving the order of
all 128 coefficients for each channel. Only completed frames after the same
123-frame delay enter the cache. LIVE capture retains its streaming filter.

PHONO II is an additional per-deck comparison choice. It retains that PHONO
drive/replay path and adds an eight-times oversampled loaded-MM electrical
circuit plus 7950-microsecond replay coupling, level matched at 1 kHz. The
source-derived circuit, selected load, minimum-phase conversion filters,
frequency-dependent phase and physical limitations are documented in
[PHONO_RESEARCH.md](PHONO_RESEARCH.md). The added circuit precedes vinyl
trim/cut so a cut still mutes its decaying state. Original PHONO, source motion,
queue timing, fixed transport delay and motor mechanics remain unchanged.

PHONO III extends II inside its oversampled path with two damped sections
and soft overload before downsampling. See [design assumptions](PHONO_RESEARCH.md#experimental-phono-iii).
The signed read trajectory stays independent of pickup selection.

PHONO II and III keep processing the decay after a stop. Once 33 exact
zero input frames have cleared the interpolation history, the interpolator
can supply zeros directly. After the coil, coupling, arm and tip states
reach zero, another 33 frames clear the output history. The circuit can
then advance both ring cursors without evaluating the filters until either
channel has a nonzero sample. This adds no noise gate or restart ramp.

The raw and encoded rings retain identical absolute epoch indexing and cyclic
capacity. The encoded valid frontier trails raw capture by 123 frames; reads are
bounded by that frontier. Encoding runs once per captured sample in capture order;
encoded float samples may exceed unity and are not clipped. Live monitoring,
source scopes and WAV export read the raw ring. Both rings are budgeted from total
installed memory. A failed allocation aborts startup; there is no silent history
reduction. The phono mode transition is a 2400-frame linear crossfade. Fully
settled modes use one vinyl reconstruction path; the transition briefly runs both.
Stereo replay-filter states are independent and decay to exact zero below a
negligible threshold to avoid denormal tails. The existing final linked
sample-peak guard handles unusually large scratch/mix peaks.

Queued scratch node velocities now use local nonuniform cubic differentiation with
one already queued future point. A consistent-curvature policy lets a smooth
reversal peak between reports; same-direction streamed spans use the rational
monotonicity guard when their polynomial would reverse. This changes neither the
scheduling reserve nor the physical-distance mapping. Fresh-stroke/reset/backlog
transitions clear the local history. See SCRATCH_ENGINEERING.md for
complete-controller measurements and explicit cases where quantized behavior
remains poor.

Timely touch reports retain source endpoint deadlines, including sparse
coordinate-change reports. Fractional sample-time carry prevents cumulative
rounding drift. The application also supplies source-to-enqueue age. Its minimum
observed age within a gesture is the delivery baseline: constant transport delay
alone is not a stall. An age increase exceeding one source interval plus one
sample marks a late report. A late empty resume retains its source interval
instead of compressing it into a nearly expired deadline. Late spans and their
active refinements use an envelope derived from raw source travel, supplied
velocity and current velocity. The planner extends a span and its deadline when
needed for a feasible trajectory; it never clips rendered velocity or discards
endpoint travel. The 28 ms startup policy and 2 ms minimum source segment remain.
Recovery can add delay, so these constants do not measure complete gesture
latency. Diagnostic counters report recovery extensions, cumulative added frames
and the largest individual extension, including timeline rebasing.

## Sensor-aware touch stabilization

The launcher derives display-space source-count widths from its actual axis
ranges, applying rotation once. These widths describe the encoded coordinate grid,
not touch accuracy, pressure, jitter or scan timing. Cutglass accepts them only
with finite source-fraction coordinates. Geometry propagates a uniform
independent-axis quantization model through the calibrated polar Jacobian and the
overview distance mapping, yielding a source-frame variance scale. Mapped cell
corners provide a conservative angular displacement bound. A cell containing the
spindle is unsuitable for this calculation. No fixed sensor resolution is assumed
by the application.

STABILIZED uses a six-state linear estimator: position, velocity, acceleration and jerk, plus the two preceding positions. Time is normalized to 10 ms and position is in source frames. The motion transition is the constant-jerk Taylor matrix. Continuous white-snap process covariance uses a speed-scaled tuning density of 1–100 in those normalized units (`100 * clamp(16 * rate², .01, 1)`), retaining the original fast-stroke ceiling; position-observation variance is the propagated grid variance. These are engineering priors, not a model of measured hand force or the Technics motor. A scalar update conditions current and past positions together. Only unplayed nodes can be revised, and the touch-down audio anchor remains fixed. Replanning an active span preserves its current position/velocity and remaining endpoint time.

Each proposed correction is clipped to its node's supplied encoded-cell bounds. A
forward/backward interval-chain projection retains the order of reported
positions. Active monotone spans also retain their existing braking allowance so a
correction cannot pull the endpoint back through already played audio. Measured
neighboring turns still permit a peak between reports. Incompatible cell/order
constraints reset the estimator for subsequent input. In the regular queue,
explicit zero-displacement reports retain the preceding target and reset
prediction; no new input leaves the deck held at its final endpoint. Sparse slow
strokes follow the bounded continuation policy below. Same-deck contacts now share
the aggregate trajectory described below: moving handoff retains its history,
while a stationary remaining grip stops stale momentum. DIRECT bypasses the
Gaussian estimator but retains bounded sparse continuation with valid cell
metadata. Absent/invalid metadata cannot enable that continuation.

This Gaussian model approximates uniform quantization and ignores additional
centroid noise and correlation from the initial relative-angle anchor. Its
covariance is not a physical confidence certificate. No algorithm can reconstruct
every unknown movement within a source cell. Cell constraints, conservative
interpolation and reference measurements remain separate from modeled estimates.
The existing release velocity/acceleration estimator is retained; stabilization
changes unplayed scratch positions rather than claiming new release-force
accuracy.

For the underlying quantized-position differentiation problem and model-based filtering, see Bellini, Bifaretti and Costantini, [A Digital Speed Filter for Motion Control Drives with a Low Resolution Position Encoder, 2003](https://hrcak.srce.hr/file/10186). Their motor-drive application does not validate our touch settings. This implementation is original code with its own source-frame tests and explicit physical acceptance limits.

## Continuing strokes with late reports

A report that has no successor at the start of its interpolation span no longer
immediately commits its endpoint velocity to zero. A provisional derivative comes
from four stored endpoint positions and their source intervals, or the supplied
endpoint estimate when there is insufficient history. Its direction follows the
incoming secant and its magnitude is bounded by three times that secant. This is a
causal kinematic estimate, not a measured future hand movement.

A timely continuation replans from the current head/velocity at the existing
endpoint time. The feasibility rule also applies when a delayed packet refines a
span that originally arrived on time. If a successor is still missing within the
final two render blocks (256 frames, 5⅓ ms), a C1 plateau/deceleration finish
reaches zero velocity at the same deadline. For a tracked endpoint, the planner
intersects its encoded measurement cell with the distances reachable inside the
source/current-speed envelope and selects the nearest feasible estimate before
rendering. Raw measured travel is retained. An empty intersection, absent cell or
opposing tangent keeps the original endpoint. Its short initial transition and
final deceleration avoid the large compensating speed hump of a whole-span cubic
stop. Rational monotone fallback and genuine opposing tangents remain available.
An explicit release retains its separately estimated momentum and bypasses this
automatic terminal stop. This is a numerical interpolation policy, not an
emulation of hand force or the motor brake setting.

The first two spans lack the four-node derivative history. Same-direction onsets
use a C1 plateau profile at their original endpoint times, with the supplied
endpoint velocities retained. A very short stroke released before playback starts
also retains its release position, time and inferred momentum; a stopped short
stroke uses symmetric short transitions. This avoids the ordinary Hermite onset
hump without changing contact ownership or inferring momentum from insufficient
release data. Timely endpoint refinement retains that piecewise C1 profile instead
of replacing it with a whole-span cubic. When an already queued successor has the
same raw and estimated position and the fitted endpoint derivative is zero, the
fixed-time stop profile applies from the start of the preceding moving span. This
avoids a compensating speed hump when a stop is already known. Opposing tangents
and rational monotone curves retain their existing policy; raw travel, endpoints,
source deadlines and output buffering are unchanged.

The regular source timeline remains 28 ms. The 2026-12-16 repair removes the
separate 12 ms reserve and lands first anchors and policy handoffs at that
declared deadline, including initially sparse reports. Reducing the delay alone
caused large jitter-dependent trajectory errors in the evaluated fixtures.
Lower-delay provisional variants also trade away some estimation accuracy and are
not enabled. The improvement here removes premature braking inside a continuing
stroke; it does not establish a lower end-to-end gesture latency.

## Optional sharp crossfader contour

BLEND remains the default center-unity curve above. SHARP separates its useful opening interval from the whole travel: for normalized position `x`, dead space `d = cut_lag_mm / 100` and opening width `w = 0.01`, Deck 2 gain is `clamp((x−d)/w, 0, 1)` and Deck 1 gain is `clamp((1−x−d)/w, 0, 1)`. Dead space ranges from 0 to 5 mm, default 1 mm, on nominal 100 mm travel. Both gains are exactly one in the center; the same linked output guard handles their sum. Cut lag is ignored by BLEND.

[Rane's SEVENTY-TWO guide](https://support.rane.com/en/support/solutions/articles/69000814134-rane-dj-seventy-two-setting-the-adjustable-fader-tension-and-cut-in) distinguishes the end dead space from contour slope and describes sharp contours for scratch articulation. Our 1 mm linear opening and 0–5 mm range are application design choices, not coefficients or measurements of that mixer. No mechanical tension, contact behavior or reference-mixer equivalence is inferred.

The existing normalized position slew is retained. SHARP additionally limits each
branch gain change to 1/48 per output frame (1 ms for a full-scale change at 48
kHz). Switching either direction between contours also uses that bound; ordinary
BLEND retains its previous arithmetic. Changing dead space during SHARP playback
uses the same gain ramp. The status exposes native curve, configured dead space
and current branch gains; the strip displays theoretical steady gains for the
selected position. The fixed 64-frame delay includes alignment and peak
protection. These figures are distinct from source-event reporting, processing and
full physical control-to-audio timing.

The input adapter still snaps ADC counts below 256 or above 65279 to their
endpoints and applies its 96-count threshold relative to the last applied sample.
On nominal 100 mm travel those are about 0.39 mm and 0.15 mm respectively, not
measured fader tolerances. Pickup still compares the target with the previous
sample for crossing detection. Actual cut-in travel, rapid cuts and touch/fader
coordination require physical control and listening comparison; exact ADC
linearity or professional mixer response is not established by the configured
curve.

EQUAL POWER (native ID 2) uses `g1=cos(pi*x/2)`, `g2=sin(pi*x/2)`,
with exact muted endpoints; `g1²+g2²=1` and center gains are √0.5.
LINEAR (ID 3) uses `g1=1-x`, `g2=x`, with center gains 0.5.
BLEND/SHARP retain IDs 0/1 and saved names. Cut lag affects SHARP only.
All curve transitions retain branch slew and the shared peak guard; equal
power assumes uncorrelated signals and is not a coherent-sum headroom guarantee.
The read-only gain graphs use the same Python laws as their textual gains;
native PCM/status fixtures independently check the transfer functions.

## Collapsed tracked spans

Encoded-cell refinement can make two adjacent positions equal while the preceding
interval still ends with nonzero velocity. Ordinary cubic Hermite interpolation
with equal positions and same-direction endpoint tangents necessarily leaves that
position and returns. This caused false backtracking even for strictly monotone
raw reports. The streamed planner now holds a zero-distance span fixed when its
endpoint tangents agree in sign or one is zero. It sets those interpolation
tangents to zero; its source endpoint and deadline are unchanged. The existing
DIGITAL stop-gain ramp or PHONO decoder decay still applies.

A nonzero incoming derivative cannot be preserved continuously while traversing zero distance monotonically. This degenerate case therefore makes the explicit stationary choice rather than inventing a return gesture. Opposing tangents still permit a genuine turn between equal endpoint positions. Explicit pending release keeps its separately stored signed velocity and applies it after the held interval. The legacy direct-drag setup with stream mode inactive retains its previous interpolation. The native `flat_holds` counter records nonzero-tangent spans corrected by this rule; it is exposed under trajectory diagnostics.

The regression renders 30 zero-distance same-direction cases with both signs, 2–50
ms intervals and initial rates 0.03/0.5/2×. It also checks genuine opposing turns,
signed release and 8,000 monotone tracked reports with varying intervals and
encoded-cell scales. This is a numerical correction for an identified
interpolation defect. It does not improve the touch sensor's spatial resolution or
establish physical listening acceptance.

## Release after a fresh direction change

A whole-window quadratic fit can mix the preceding stroke into a fresh reverse. In
the reproduced continuous-coordinate case, six 10 ms reports at +1× followed by
one 10 ms report at −1× formerly released at approximately +0.166902× when lifted
at that last report. Two reverse reports yielded about −0.809052× and three about
−1.485149×, although all three cases end with the same constant −1× stroke. The
corrected estimator uses the most recent directional run; those constructed cases
now release at −1×, with signed mirror cases checked too.

Each stored travel point retains its encoded-cell half width in the same mapped
angular units. A new direction is accepted only when movement away from the latest
extremum exceeds the sum of the extremum and current endpoint bounds. A smaller
contrary tick therefore need not replace a sustained stroke. These are geometric
encoded-cell bounds, not a calibration of centroid noise, finger force or
statistical confidence. Missing metadata uses zero bounds and follows signed
measured movement. If no direction is established outside the supplied bounds,
release momentum is zero.

The existing local fit is applied only to points since the latest accepted turn.
Its six-millisecond minimum fit span, curvature prior, ±12× velocity and ±150×/s
acceleration bounds remain. Two/three-point runs use a line; four or more can fit
acceleration. Freshness still fades over one to two recent report intervals, and
stationary/radial reports, stale/reordered time, spindle suspension and
insufficient history retain their stop safeguards. Extrapolation can slow the
latest accepted stroke to rest, but a prediction opposing that stroke is clamped
to zero rather than creating an unreported reverse flick. This is a conservative
inference policy; within-cell movement and lift timing remain uncertain.

This change affects release inference only. Measured drag displacement, the
existing queued interpolation, source scheduling reserve and motor/slip response
remain separate. Moving same-deck handoff now retains the combined grip history
and its geometric bounds; stationary handoff resets stale momentum as described
below. A new full-controller suite checks 76 synthetic cases through geometry,
release estimation, queued native audio and mechanics handoff, with both signs,
0.5/1/2× nominal strokes, 8/10/16 ms report periods, all four orientations, two
record sizes, quantized cells, final motion supplied only on lift and
stopped-before-lift cases. The native handoff receives the estimated signed speed
exactly. PCM is checked against the native source position and gain, so that error
metric verifies reconstruction/transfer rather than independently proving gesture
trajectory or motor fidelity.

## Navigation press response

WIN selects the active deck on its press event; Shift+WIN resets that deck's
Overview camera. MAC opens/closes Settings, and Shift+Preset opens/closes the
selected deck's file browser. A repeated WIN press while held is ignored, and
release has no second action. Contact ownership and other button press-time
ownership remain attached to their original deck across selection changes. Input
reset clears held state on both decks. Play/Preset recovery handling suppresses a
chord even when its presses belong to different decks. Removing an application
wait is not a measurement of panel scanning, event delivery or end-to-end display
latency.

Touch buttons retain release-inside activation and drag-away cancellation. Their
captured UI contact now carries an inside/outside feedback flag; each visible held
target gets an accent outline. Rendering snapshots the contacts before drawing, so
the input worker can update contacts while native graphics calls run. The outline
is drawn after calibration controls and before Help, without covering controls or
adding a menu. This changes press feedback only; it does not change drag
trajectories, source scheduling, audio processing or physical control parameter
meanings.

## Spatial overview and source-change positioning

A spatial overview uses one active camera to project both records. The inactive record receives a world-space horizontal translation; its actual record size and scratch mapping remain its own. Temporary projected camera transforms are used identically for drawing, hit testing, angular motion and encoded-cell uncertainty. Captured contacts retain their deck owner across focus/camera changes and are reanchored before further reports. Touching the inactive record leaves physical-encoder focus unchanged; a separate badge outside the vinyl selects it. The inactive image is composited at 38% opacity. The 453 × 360 mm base footprint follows the published dimensions in the [SL-1200MK2 operating instructions](https://steampoweredradio.com/pdf/technics/manuals/Technics%20SL-1200MK2%20Turntable%20Operating%20Instructions.pdf); spindle placement within that rectangle and the 500 mm center spacing are presentation assumptions, not measured chassis layout or installation geometry.

An optional capture-source jump is armed atomically with a valid route change.
Rendering waits until the current-input delay plus reconstruction support contains
the new source, and until no contact owns the record. It then resets the LIVE
trajectory and ramps its gain from zero. FILE playback only updates its saved LIVE
bookmark. A missing input cannot satisfy the new-source sample count; a rejected
reciprocal route cannot alter the request. The default retains source position.
This is a source-positioning policy, not a sensor or motor change.

## Repeated file records

OFF uses the finite ordered playlist. SINGLE uses one selected track as its
repeated unit, and ALL uses the complete ordered playlist. Forward/reverse/random
order changes the immutable track ordering; source samples within each track keep
their original direction. Random order sorts canonical indices by a SHA-256 key
derived from the saved 32-bit seed and index. Canonical import paths remain
separate from this permutation, preserving track identities and avoiding a second
reorder on reopening.

A repeated unit is projected onto continuous native coordinates. The virtual end
is the largest whole number of units within 2^48 frames; units too long to leave
four cycles are rejected. The initial origin is cycle-aligned at or beyond one
hour or twice the per-deck cache capacity, whichever is larger. This leaves
backward scratch room without starting near the numerical midpoint, where
fractional sample precision would be poorer. These bounds describe a virtual file
record, not a physical recording duration or a RAM allocation. Existing
cache/history budgets are unchanged.

The background reader tiles samples across unit joins before groove encoding and
cache publication. Native interpolation therefore traverses a join without an
automatic seek, source switch or inserted fade. Actual source discontinuities at a
file/unit splice remain part of the material. Units of at most two seconds may be
memoized once per decoder, bounded to 768000 PCM bytes each at 48 kHz stereo
float. File-identity and cancellation checks remain active for memo reads.

Each policy request is immutable and generation-checked. A new window is staged
off the active cache, re-centered if the playing head moved outside it, and
adopted only after release. Canonical identities preserve the current track/offset
and silent Operator selection when possible. A different SINGLE selection is
prepared only on confirmation. Changing the record timeline clears its file cue.
Saved policy follows the adopted record while another request is pending. UI
clocks and track-instance boundaries map the native position back to logical
material time; a SINGLE boundary is labelled LOOP. These are digital source
policies, with no change to the motor or touch model.

## Progressive corner braking

The four chassis-corner SLOW pads are a custom performance gesture, not a control
claimed to exist on an SL-1200MK2. They add an opposing platter load inside the
existing coupled platter/record model; they never seek the audio head, change
pitch trim or replace release velocity. Their envelope advances at the audio
sample rate, independently of display cadence. Pressure approaches one with a
0.4-second time constant while any pad on that deck is held, and returns toward
zero with a 0.06-second time constant after its last pad is released.

The load is `pressure * 1.5 * available_motor_torque * tanh(platter_omega / (0.8 * nominal_omega))`. Its sign opposes platter rotation, including reverse coasting. Scaling with the configured motor torque provides a usable braking range across startup settings; it is an intentional macro policy, not measured fingertip force. The speed servo initially resists the increasing load, then reaches its torque limit. A prolonged hold settles near 64% nominal speed under the default model, with the slipmat transmitting the load to an unheld record. This is a soft limiting equilibrium, not a hard velocity clamp. Motor recovery can include the existing servo's transient overshoot. These envelope constants and response need physical performance/listening acceptance and are not reference-deck identification.

Pads use the same projected chassis coordinates for drawing and hit testing.
Visible pad regions smaller than 24 pixels in either dimension are omitted.
Leaving the pad cancels that contact until it is lifted; sliding back cannot
unexpectedly restart braking or become a scratch. Multiple corner contacts combine
as one pressure request per deck. Releasing one leaves the others active. Camera
changes or deck selection cancel a pad if its projected region moves away from its
captured finger. Opening a modal view or losing input releases braking; an
inactive deck's pad never changes the encoder target. Record scratching remains an
independent contact operation.

## Bidirectional platter pushes and rim contact

FWD/REV pads apply a custom hand-drive torque to the platter while the existing motor continues to target its forward pitch/RPM. Neither pad edits pitch or teleports the record. Signed pressure follows the requested direction with a 0.25-second time constant and releases with a 0.06-second time constant. The applied torque is `available_motor_torque * (1.6 * pressure - 0.35 * abs(pressure) * platter_omega / nominal_omega)`. The velocity-dependent term bounds prolonged acceleration; under the default model a full hold approaches about 1.7 times nominal in its requested direction. A reverse hold must overcome forward drive before crossing zero. These constants are performance choices, not measured Technics hand-force curves or a claim that the original unit has reverse-drive buttons. Duplicate contacts do not multiply force, and holding both directions requests zero signed pressure. Passive corner braking remains independent.

The metal strobe rim at 159–166 mm radius is separately touchable. Its inverse
camera transform uses world millimetres and angles, independent of record zoom
compensation. Moving around a smaller displayed rim therefore requires less screen
travel for the same angular rotation. The first rim contact controls the platter;
additional contacts remain independently captured and can take over without a
jump. Record contacts continue to constrain only the record, so a second hand can
hold the vinyl while the platter moves beneath it.

A rim hand prescribes platter motion, with the native motor reaction and
record/slipmat transfer still evaluated. Incremental measured angles are converted
to normalized platter travel and reconstructed at the audio sample rate using the
same monotone/Hermite segment functions as record trajectories. The separate
bounded 32-point queue retains measured travel, source-event durations and signed
endpoint velocities. Release waits for queued travel, then passes the motion
estimator's signed release velocity into platter inertia; it does not replace
record velocity. A stationary or stale lift supplies zero hand momentum. Encoded
coordinate-cell bounds are transformed into angular half-widths for the shared
release estimator; these bounds describe quantization, not measured fingertip
noise. Queue overflow cancels that rim constraint safely instead of growing an
unbounded stale backlog. Input loss/contact cancellation clears queued rim motion.
Camera edits reanchor the contact and clear old projected travel without
generating a spin. These are control-reconstruction policies; exact fingertip
force, scan latency and reference-turntable equivalence remain unmeasured.

## Capture continuity during input selection

After USB capture is first opened, its reader remains open until session shutdown,
including intervals with no USB-selected deck. The reader drains unused frames,
while native routing prevents them from entering another source's history. Analog
capture retains its subscription-based lifetime. This avoids cycling the USB PCM
merely because the final USB subscriber selects another source. It does not claim
to repair every host/gadget transport stall; physical recovery must be verified
separately.

Input-flow status observes actual received-frame counters independently of
allocated RAM and stale PCM timing-valid flags. With no counter progress for at
least 1.5 seconds between status samples, the source is marked WAITING FOR AUDIO.
Status sampling is once per second, so display detection is correspondingly
coarse. A new received block clears the warning. Valid silent samples still
advance counters and are not classified as missing input. FILE and cross-deck
playback retain their independent behavior. The warning never manufactures
received audio or changes the history/playhead; it distinguishes missing transport
data from a cyclic history boundary.

## Processing placement

On Linux with at least four allowed CPUs, startup keeps the first available CPU
out of the application's display/audio placement. The display uses the third
allowed CPU, both capture workers use the second, and output uses the fourth. On
the tested GR-2 these are display 2, capture 1 and output 3, with USB interrupts
observed on CPU 0. Placement applies before display asset preparation; named
native workers are assigned after startup, and background/input workers that
inherited the display's narrow mask regain the original allowed CPUs. Existing
FIFO priority requests remain separate and unchanged.

This policy addresses an observed capture-endpoint stall following a missed-transfer error and a gap in USB completions. It is not a kernel-driver replacement or proof that every host/device interruption has the same cause. Smaller allowed CPU sets and affinity/name-discovery failures fall back to OS placement. `GR2_CPU_SEPARATION=0` disables placement independently of `GR2_AUDIO_REALTIME`. Runtime status reports whether placement succeeded and the selected CPUs; a failed policy never prevents audio startup.

## Stereo DJ EQ

Each deck stem passes through a stereo DJ EQ and 0–2× trim before cross-deck
capture taps and the global crossfade/peak guard. Classic cascades RBJ low/high
shelves at 250/2500 Hz and a 1000 Hz bell, Q = 1/√2, using −26/+6 dB position
ranges. Isolator uses fourth-order Linkwitz–Riley splits at 250/2500 Hz; the low
branch receives the upper split's allpass compensation so the unity-band sum
is flat in magnitude. Low/mid/high have independent gains: `(1+p)^2` for negative
positions, `10^(6*p/20)` for nonnegative positions. At p=−1 the band is exactly
zero; all three kills give zero output. Finite crossover slopes retain tails
from neighboring bands. Stereo filter states are independent.

Both designs run continuously to keep states warm. UI-side setters design target
coefficients; rendering interpolates stable second-order coefficients, band/trim
gains and the design crossfade over 960 samples (20 ms). Type changes retain all
three positions and trim. No allocations or coefficient design occur per sample.
Native transfer/stereo/kill/transition and session tap-order fixtures cover these
invariants. Cost and instrument checks belong in VALIDATION.md.

At a freshly completed curve node, the next span starts with the completed
curve’s analytic endpoint derivative. Diagnostic velocity remains the actual
per-sample displacement. Its final averaged value can retain a tiny opposite
sign even when the endpoint derivative is zero; using that average as the next
instantaneous tangent could bypass the onset profile after backlog/history
reset. Idle/waiting samples, free motion and resets clear the node-join state.
Genuine opposing endpoint tangents and their existing trajectory policy remain
intact. No new scheduling reserve is introduced; timely endpoint deadlines stay
unchanged. Late-recovery feasibility uses the corrected starting tangent and can
therefore choose different durations.

### Explicit source-head transitions

Cue recall, seek, LIVE/FILE changes and adopted FILE replacements blend 64
samples of the actual outgoing continuation into the incoming source, with
linear incoming weight `n/63` for `n=0..63`. The outgoing continuation is
materialized before its cache/bookmark changes, under the deck lock, using
preallocated playback state and the same reconstruction paths. Repeated
commands before rendering retain the original tail and use the final target;
a command during a fade continues the existing audible blend. Transport and
cue positions change immediately. The blend adds no output buffering: the
existing four-frame phase alignment plus 60-frame guard remain unchanged.
The blend precedes deck EQ and pre-crossfader recording taps. Preparing it adds
64 reconstruction samples of work per audible jump; it is not a solution to
extreme-rate compute limits or a physical latency measurement.

The 32-byte playback-frame ABI now uses its reserved word for a transition
reference: upper 25 bits identify an event, lower seven bits contain its
one-based sample index (zero word means no transition). Diagnostic exports
include `transitions.json` with immutable outgoing source positions, velocities,
gains and nested references. Missing/overwritten history fails the snapshot.
No captured PCM serves as its own expected-waveform reference. The DIGITAL
known-tone checker reconstructs both branches independently and includes every
fade sample. Different source profiles or PHONO require an appropriate
independent reference; this tone model does not establish their fidelity.

## Multiple contacts: one measured rigid grip

Each contact keeps its own angular anchor. For one source report, the selected
travel law supplies each contact's signed angular increment. The grip uses
`sum(radius² * angular_increment) / sum(radius²)` over valid contacts. This is
a tangential least-squares fit to one disc rotation, not pressure sensing or a
measurement of skin friction. Unchanged contacts contribute zero increment;
radial movement adds no rotation. Ambiguous spindle contacts are excluded from
the angular fit while their holds remain tracked independently.

A new contact anchors where it lands and adds no displacement. A departing
contact contributes its genuine final movement at that report; its removal
adds none. The same source report uses a stable membership/weight snapshot, so
message order does not turn a join/lift into extra rotation. Every contact's
source-frame updates refine one endpoint, rather than queuing an entire time
interval per finger. Incomplete/fragmented reports can use a bounded 2 ms
coalescing grace on the input thread. Geometry, speed and release fitting use
source timestamps, never display-frame arrival times.

After a second finger joins, one aggregate Motion history continues until the
last contact leaves, even when only a different finger remains. A moving
successor retains that history; stationary remaining contacts stop stale
momentum. No new native record grab occurs during transfer, so the latched
CURRENT interpolation policy stays fixed. Complete cancellation or
input loss discards pending grip work and clears held state. With Radius Lock OFF, the original single-contact path is unchanged.

The optional per-deck RADIUS LOCK (default OFF) fixes `r_lock` from the first
finger, with the center-hold radius as its minimum. Each existing angular
increment is multiplied by `(r_previous + r_current) / (2 * r_lock)`, using
calibrated world radii. Thus the same tangential travel has the first contact's
sensitivity even after radial drift; pure radial travel contributes zero.
Its touch-noise bounds scale by `r_current / r_lock` too. Valid fingers share
constant `r_lock²` weights rather than their changing individual radii. This is
an optional constant-sensitivity control law, not a measured physical friction
model. First-finger release does not replace the reference; all record contacts
must end before the next grab selects a new radius. Camera reanchoring retains
the world reference, cancellation discards it, and setting edits take effect
on the next grab. Only the preference is persisted/copied.

The optional global SCRATCH GUIDE draws contact points/spokes and the hold
ring for every travel mode and view. It never supplies motion or captures
input. Native PCM equivalence tests cover coherent 2/5-finger motion and moving
handoff under both interpolation policies and trackers; they do not establish
measured pressure, physical scratch feel or reference-turntable equivalence.

## Settings ownership and configuration transfer

The scope registry owns the global field list used by the router, persistence
and scope labels. One canonical global snapshot supplies both controller/native
projections. Schema 3 stores this snapshot once; sources, deck values/cameras,
playlists and the six VINYL setup choices stay in the individual deck records.
Hydration ignores stale duplicate deck copies of global fields. Existing
validated parameter readers still bound malformed values. Legacy conflicting
interface settings remain behind an explicit review without overwriting the
original file; conversion first writes a durable original-preferences backup.

VINYL setup copying snapshots pickup/tracking, mass/slipmat, the complete
travel flags (including dormant legacy flags) and pitch range. It blocks while
any recipient disk/rim/pad/pitch contact is captured. Confirmation applies only
that snapshot to the frozen recipient under the event lock; cancellation, view
change, deck switch and input loss cannot queue a later transfer. Native pitch
is rescaled only if range changes, preserving that deck's fader fraction.
No capture, source, seek, transport, mixer, camera or interpolation command is
part of the transfer. Native mechanics and audio reconstruction are unchanged.

## Optional high-frequency energy limiter — 2026-12-15

The shared output has an optional stereo-linked two-band limiter after deck EQ
and crossfade, before the existing sample-peak guard. OFF is the factory and
missing/invalid-preference default; the saved global choice applies to both
decks in LIVE and FILE. Legacy standalone rendering has the same processor.
Stem rendering, capture history and cross-deck taps remain upstream.

A 4 kHz Linkwitz-Riley fourth-order crossover splits each channel into low and
high bands, using cascaded second-order Butterworth sections at 48 kHz. At
unity reduction, the sum is all-pass: unity magnitude with frequency-dependent
phase. The two high-band squared signals have separate 1 ms exponential power
integrators; the larger channel power drives one shared gain. Above the fixed
-18 dBFS RMS reference (0.1258925412), target gain is reference divided by the
square root of that power; otherwise target is unity. Gain attack is 0.5 ms,
recovery 80 ms. Those are exponential time constants, not hard completion
deadlines. Only the high band receives that gain. Crossover overlap and finite
attack mean this is not an exact final-output band-energy ceiling.

A 10 ms linear blend switches between original dry and recombined output.
Filters and detectors stay warm in bypass; settled OFF returns the original
samples exactly. There is no additional lookahead buffer, allocation, lock or
coefficient design in this sample processor. The enabled crossover adds filter
phase/group delay; toggle blending can briefly alter the crossover response.
The existing output sample-peak limiter remains last and independent. Session
status `hf_gain` and per-deck diagnostic `hf_reduction_db` report high-band gain
separately from peak-guard reduction. These are digital signal measures, not
calibrated headphone/speaker levels or hearing-safety guarantees. Constants
need physical listening acceptance before any instrument-fidelity claim.

## Touch-delay compensation feasibility — 2026-12-15

This review predates the opt-in implementation documented below.

This is an exploratory design review, not an enabled feature or a measured
latency claim. The owner clarified that the idea is exploratory; no runtime
behavior or timing constant was changed.

The shared hardware reference previously identified the unit's touch controller
as Goodix GT911. [Goodix's manufacturer table](https://www.goodix.com/en/product/touch/touch_screen_controller)
lists a nominal 100 Hz report rate (10 ms report interval). That is not a
first-contact or end-to-end delay specification. Actual sensor configuration,
filtering, idle wake, driver behavior, event delivery and queued audio must be
separated. Source timestamps/arrival age cannot measure movement that occurred
before the sensor generated its report. No new hardware inspection was made.

A fixed positive source seek on first contact changes the cue/record position;
it does not remove ongoing finger-following latency. Reverse motion also makes
a positive-only offset inappropriate. A single down report supplies no measured
finger angular velocity. If reconstructing where a freely playing record was
when an earlier grab occurred, the reference is current position minus signed
playback rate times elapsed time, not an unconditional forward seek. Already
delivered/queued output cannot be retroactively stopped. Correcting a position
anchor can itself create a discontinuity and is separate from reducing delay.

A more appropriate future experiment is a bounded signed position prediction
from recent measured motion and a measured prediction horizon. Confidence should
fall near reversals, stops, sparse/old input and spindle ambiguity; updates must
rejoin continuously, without adding permanent source displacement. It must not
feed predicted positions back into measured travel or release-speed fitting.
No prediction on the first point, no repeated onset offset when additional
fingers join, independent deck/grip ownership, and clearing on release/cancel,
input loss, camera reanchor, seeks and source epochs would be required.

Prediction alone must not trigger a track/queue change, repeat wrap or source
adoption. Bound its correction within the active logical track instance, actual
file/cache/history support and resampler margin, with zero usable correction at
the relevant edge. Ordinary measured scratching keeps its existing traversal
policy. First/last tracks, stopped transport, pending queues, repeat/order modes
and LIVE retained-history/fresh-capture limits need separate cases. A fixed
jump plus generic whole-playlist clamping would not meet these requirements.

At this historical feasibility review, the source scheduler retained a 28 ms
minimum timeline delay and 12 ms startup reserve. The repair below supersedes
that startup policy. These interact: they are not independent delays to add blindly,
and they are not measured sensor-to-audio latency. The existing queue comparison
was rerun for this review. All 40 default cases passed; a 24 ms/12 ms candidate
missed two relative stabilization checks, while 20 ms/8 ms missed checks in three
cases. Shortening reserve is therefore not established as a quality-preserving
improvement. See VALIDATION.md for the finite experiment and limits.

Recommended next work, if this becomes an implementation task: measure actual
finger/contact-to-line-output onset and motion latency, separately record source
report age and PCM delay, then compare an explicitly optional prediction mode
against the current path using holds, reversals, fast spins, signed release,
multitouch and boundary fixtures. Keep the existing default until those checks
and physical listening/feel acceptance support a change.

## Experimental scratch prediction implementation — 2026-12-15

This opt-in implementation follows the feasibility review above; it does not
calibrate the sensor; at introduction it retained the then-current 28 ms /
12 ms source scheduler, superseded by the repair below. The saved
global choice defaults OFF and is latched independently by each deck on a new
grip. A mid-grip edit applies on the next grab. All fingers on one deck still
supply one combined measured trajectory.

The native predictor observes signed source displacement/duration without
modifying those measurements. It requires three same-direction reports with
successive rate ratios within 0.5..2, durations 2..25 ms, magnitude above 0.5x,
no detected late delivery and at most 35 ms delivery age. Report confidence
expires after the larger of 30 ms or two recent source intervals. Stops,
reversals, ambiguous/reanchored contacts and stale data withdraw/reset confidence.

When no lead is eligible and both correction position and velocity are zero,
the renderer skips prediction. During active FILE prediction it reuses track
bounds within one audio block while the source epoch and track instance match.

During established motion, the desired read offset is rendered velocity times
288 output samples (6 ms at 48 kHz), capped at ±960 source frames (20 ms of
source audio). Rates beyond 32x receive no requested lead. The requested offset
is also limited to half the remaining distance to the latest measured anchor.
Its slew is at most half the base speed per sample, with a 0.25-frame minimum
when room remains in the 64x resampler-rate budget. An offset on the old side
of a newly reversed anchor withdraws gradually rather than snapping across it.
A same-direction anchor that suddenly moves closer also changes only the
requested offset. The existing offset retires through that same slew limiter;
it may temporarily extend past the new half-distance target while converging.
Clipping it to the new target after slewing created single-sample read-head
jumps and fictitious pickup speeds during irregular scratches; that projection
is removed. Actual track/cache/history bounds remain authoritative.
Boundary clipping is authoritative. Withdrawal can produce a corrective sound;
this remains an experimental policy, not validated physical latency removal.

Reconstruction uses a separate read position and rate, including the offset
change, in DIGITAL and PHONO paths. Measured position, target, queue/deadlines,
mechanics and release estimate retain their original values. Record rotation
and diagnostic source/PCM tags follow the read correction; native status also
exposes the offset and requested/latched policies explicitly. The lead converges
to zero at rest/release, so it is not accumulated into permanent source travel.
Resets with an active correction reuse the existing source-transition tail.

FILE stages carry immutable track starts and repeat-unit length, prepared by
the file worker before adoption. Cache swaps/retirement transfer/free that
metadata with their audio storage. A binary search identifies the current track
instance; no allocation or decoding occurs in rendering. Prediction is bounded
by that track, the actual retained cache/history, the complete timeline and a
conservative reconstruction-kernel margin. If the measured head is outside the
supported interior, its correction is zero. Missing FILE metadata also yields
zero correction. Queued adoption still uses the measured head and existing
held/transport/epoch guards; predicted positions never trigger it. Normal real
scratch travel across boundaries is unchanged. LIVE uses retained/captured
support and never predicts into future capture.

Default OFF is validated against the previous committed renderer with exact
PCM/diagnostic equality in signed/tracker fixtures. ON has synthetic tests for
steady lead, final anchors and release, reversal/stale/stop behavior, logical
track/repeat boundaries, queue non-consumption and independent decks. Those
checks do not establish end-to-end physical latency or listening/feel acceptance.

Finger-placed cues use the existing native cue position and source-head snapshot.
Record on a held vinyl captures the first remaining contact's angle and physical
radius. Its ring and decorative marker phase follow signed source displacement
at 86,400 frames per turn; cue recall therefore restores the placed angle even
when native display rotation has continued. The per-deck LIVE/FILE anchors are
runtime state. Native cue validity and successfully adopted playlist identity
invalidate stale placements; ordinary cache refills do not. This is display
state around the existing cue command, without an additional seek, contact
release, motor change or audio interpolation change.

## Prediction correction continuity — 2026-12-25

Prediction retains correction velocity as well as correction position.
The target error divided by 192 audio samples gives the requested correction
velocity, bounded by the current slew allowance. The velocity follows that
request with a 48-sample response. Normal acceleration is limited to the slew
allowance divided by 192. When the request opposes the existing correction
velocity, the brake retains the previous limit of one part in 96. This lets
the predictor slow the outgoing correction promptly on a turn.

The unsaturated response has a nominal 96-sample pole. These engineering
constants describe the software response. Physical touchscreen latency remains
unmeasured. The requested 6 ms lead and 960-source-frame cap remain. Withdrawal
can briefly coast to preserve velocity before retiring. Actual cache and track
support and the 64× reconstruction range remain hard limits.

A predictor tick computes the next correction state. Rendering uses the current
state for source position and the change to the next state for signed pickup
velocity. Thus every forward source-position step agrees with its reported
velocity; this matters for PHONO as well as reconstruction cutoff selection.
The previous code paired an already advanced position with the preceding offset
change. Prediction OFF, measured anchors, base motion, source timestamps, queue
deadlines, motor and pickup models remain unchanged. No noise, gain reduction or
additional buffering hides the defect.

## Refined stationary successors — 2026-12-16

A queued successor can have the same refined endpoint as the current span even
when their raw reports differ. If that successor's end tangent agrees with the
current node tangent, the existing flat-span rule will hold it stationary. The
preceding moving span must therefore reach it at zero velocity. That decision
now uses the refined endpoint equality and tangent compatibility, both when a
span begins and when its future neighbor refines it. Genuine opposing tangents
still permit a turn between equal endpoints. The existing finish profile keeps
endpoints and source deadlines; no extra buffer or correction noise is added.

## Sparse slow-stroke repair — 2026-12-16

Source intervals now retain 2 ms–1 s of actual report time through both the
controller and native estimator. A sensor-cell step after a long quiet gap is
not rewritten as a short burst. Regular-queue first anchors and handoffs land
28 ms after receipt; the quiet interval is not added as a permanent delay.
Subsequent source endpoint deadlines advance using actual fractional source
time. The existing 64-sample audio transport remains separate; these are not
measurements of fingertip-to-analogue-output latency.

A metadata-bearing same-direction run of at least 300 ms can activate bounded
slow continuation when reports are more than 25 ms apart. A reversal or rate
at least 0.5x returns to the queue; an established one-second slow run can
re-enable continuation. The sparse controller scales its rate and position corrections
to 1.5 estimated coordinate-cell crossings, bounded to 100–300 ms at 48 kHz.
The previous estimate weights the new report. The resulting speed sets
the position correction interval. OBSERVER still supplies its own rate.
The controller damps speed changes and brakes before the latest cell's leading edge. It can
lag during acceleration. A contracted/reanchored cell increases deceleration
before the edge instead of clipping the remaining velocity abruptly. This is
bounded inference within a quantized measurement model, not recovered unseen
finger movement. Rejoining the queue restores its 28 ms endpoint deadline.
Lift joins release speed over 96 samples; cancellation clears the hold.

STABILIZED scales its kinematic model noise with observed speed while retaining
encoded-cell bounds, independent deck state and existing fast-stroke limits.
DIRECT keeps its estimator bypass. Prediction requires three coherent reports
above 0.5x and leaves slow strokes unchanged. The shared near-zero amplitude
fade now finishes at 0.002x instead of 0.02x; PHONO, PHONO II and PHONO III retain their
signed pickup response. Finite declared-motion, PCM and physical-instrument
checks are recorded in VALIDATION.md; listening/feel acceptance remains open.

## Experimental hand observer

HAND FOLLOW / OBSERVER uses weighted polynomial fits to timestamped angular
coordinate intervals, selecting longer straight windows for steady slow travel
and shorter curved fits when justified. Positions stay within input cells;
monotone ordering and the existing bounded trajectory renderer remain active.
Sparse monotone continuation uses the same observer's rate and leading cell
bound. Missing or invalid cell metadata falls back to the CURRENT path.
CURRENT remains the default. This is an angular estimator, not a joint
2D contact reconstruction or a change to the sensor cadence. Release retains
the prior estimator. Fast results are mixed; physical finger-ground-truth and
listening acceptance remain open.

The screen remains a finite gesture surface with compensation enabled. Test
short reachable arcs as well as long circles: compensation changes angular
gain, not the physical room available to the finger. The short-stroke comparison
covers several zooms, compensation states, responses and radii at fixed timing;
both modes retain fast small-stroke limitations documented in VALIDATION.md.

## LIVE recording-front availability policy

LIVE EDGE PROTECTION defaults ON per deck and is separate from the mechanical
model. Requested pitch/RPM continue driving the modeled platter. After the
mechanical step, only positive free-running record velocity may be limited to
available capture headroom; the effective record state follows that delivered
velocity. This is an application availability policy, not a physical friction
or turntable-authenticity claim. It never rewinds the source or repeats a segment.

A 1,024-frame target reserve, 50 ms lag observation, 200 ms return and 2 ms
ceiling-onset smoothing suppress
capture-block phasing while following the existing live-monitor clock estimate
(bounded ±0.2%). A larger exit threshold prevents chatter. The guard requires
successive captures separated by rendering and a capture within 40 ms of the
render clock; static/absent inputs retain finite-boundary handling. It excludes
FILE, held record/platter trajectories, reverse motion and stopped transport.
The original reconstruction, boundary fades, pickup models and peak protection
remain in force. Disabling restores ungoverned record speed; requests remain
saved in either state. Status exposes enabled/active and requested/effective
rates so UI feedback does not infer a limit from a requested pitch alone.

## TECHNO complete-record rendering

TECHNO projects the first and third dedicated saver records onto the existing
calibrated deck plane. Complete albedo, label and grooves rotate together. A
separate reflection quad follows the saver’s ±2.6-degree slow drift, independent
of record angle. Native neutral platter geometry, strobe, markers and hit
geometry remain shared. Both quality settings use full-resolution photographic
art; the retained eighteen-scheme curvature shader does not alter this path.
