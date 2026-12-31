# Source tempo analysis

Cutglass estimates the source's pulse over a series of attacks. It does not
synchronize playback, delay the audio, or infer tempo from scratched output.
The original native analysis is supplemented by a separately source-built
CPU beat-model worker. Both LIVE capture routes and decoded files use these
features. LIVE applies [additional pulse and continuity checks](#live-pulse-selection). Start with [display timing](#when-the-bpm-display-updates)
and [playback priority](#playback-priority). The [hybrid architecture](#version-4-hybrid-implementation--2026-12-18),
[version 5 timing](#version-5-timing-update--2026-12-21) and
[FILE opening estimates](#file-opening-estimates--2026-12-21) build on the
earlier analysis and experiments documented below.

## When the BPM display updates

Two FILE workers share the scans. When both decks use the same recording,
a single scan supplies both BPM displays. A loop setting only affects the
scan for clips under 16 seconds. Each deck applies its own pitch and RPM.

If one deck changes tracks, the original scan stays with the other deck
even if it is still waiting for playback to settle. The free worker can
take the new track. Only completed results enter the persistent cache.
Provisional and final estimates can appear while a cache write is pending.
If analysis fails, both displays drop the provisional value. RETRYING
indicates that another attempt is scheduled. A completed scan with no
credible pulse shows NO ESTIMATE.

LIVE sampling keeps its half-second interval. Two decks on the same
hardware input with identical nonzero input gain use one analysis per
poll. The session sends them the same incoming samples. When a deck joins
its peer, the peer’s existing analyzer can continue serving both decks.
Each deck applies only its own pitch and RPM to that shared source.
Different inputs or gains use independent analyzers. The capture watchdog
and display timeout remain per deck. When the routes separate, the next
observation must come from the deck's own capture history.

A deck set to OTHER follows the source deck's speed as well as its own.
Additional FILE notifications never count as LIVE votes.

## LIVE pulse selection

LIVE uses the pulse selection and stabilization approach from Audio Station.
The capture analyzer groups the existing crossover energies into 10 ms
observations. It compares the spacing of attacks, bass accents and backbeats
with the native tempo candidates and the most recent usable model result.
These cues help distinguish the pulse from offbeats, hats and half or double
time. The display waits for corroboration across polls and tolerates missing
accents. A settled reading requires at least 4.5 seconds of consistent
contrary evidence to switch to half or double time. A four-second drum
fill can otherwise look like a real tempo change.

A stopped capture cannot keep a reading alive. On return from at least 1.8 s
of silence, the analyzer starts a new evidence window. Neither the old pulse
nor a pending model result can vote for the new section. The source clock
and raw capture chronology continue across the gap.

Scratching and slow frames continue to defer sampling. If the sixteen-second
capture history rolls over during a gesture, the worker analyzes that new
window from scratch. A current pulse that agrees with an unexpired reading
can replace it on the first poll. A different pulse needs corroboration.

The extra checks run on the background path after releasing the capture
lock. They use bounded histories with no extra spectral transform, inference
process or playback buffer. LIVE skips a model snapshot when a strong,
unambiguous bass-supported pulse also has high drum occupancy and alignment.
If the cues diverge, normal eligibility resumes on the next poll. The FILE
estimator, cache version, manual overrides and pitch scaling are unchanged.

Run `python3 tests/live_benchmark.py --runtime build/runtime` after the native
build to compare the previous lock and LIVE on the same synthetic signals.
The two policies share native observations and maintain separate model
request histories. Omit `--runtime` for the native-only check. The test
delivers completed model jobs on the next half-second poll to make the
comparison reproducible in source time. It reports the first reading after
the last miss within a 2% tolerance and requires at least five seconds of
stable readings at the end.
Times for tempo changes start at the switch. This measures the decisions on
known signals. Test responsiveness and audio under load on the instrument.

## Worker features and bounded context

At the fixed 48 kHz source clock, stereo one-pole crossovers at 180 and
1800 Hz form independently normalized bass/mid/treble transient envelopes at
100 Hz. Separate channel states/energies prevent anti-phase cancellation.
The performance app computes these features in the source worker. Separate
input and output energy histories remain available through the compatibility
session. The audio workers perform no spectral analysis, period search or
decoding.

On ARM64 the period search compares eight adjacent lags at once using
four pairs of double-precision lanes. Each lane accumulates a single
lag in chronological order. Short tails and leftover lags finish in
scalar code. This keeps the original summation order for every lag,
including the low-energy samples at the end of a window.

The version 2 background analyzer uses an original 2048-point radix-two FFT
with a Hann window every 480 source frames. Stereo power is combined before
flux extraction. The bass vote uses independently normalized low-frequency
**log-power** flux: resolving the low-frequency bins and retaining power
contrast reduces pad/hat leakage and faint subdivision attacks in the earlier
one-pole bass envelope. Mid/treble retain their energy features. A hybrid of
energy and spectral flux supplies the correlated aggregate, with only half a
vote. Bass retains two votes, mid one and treble 0.75. This remains a musical
heuristic. Optional per-bin adaptive whitening is exposed to the benchmark
runner and is off by default; no held-out corpus comparison yet establishes a
preferred feature. The version 2 path embeds no external FFT, analyzer or learned model.

LIVE consumes new source samples incrementally from the existing capture ring,
copying at most 128 frames under the engine mutex and releasing it before
analysis. It retains only the latest 16 seconds of low-rate features. A source
epoch change or a missed/overwritten history span resets the worker history.
No capture/output buffering or reconstruction changes are introduced.

## Competing tempo hypotheses and beat sequences

Local floor removal, accent compression, fractional-lag harmonic
autocorrelation and multi-beat regression retain their 40–240 BPM range.
The single-envelope Python reference and the energy-only diagnostic API retain
their established amplitude-periodicity profile and numerical parity. The
production spectral worker uses a pulse profile: magnitude autocorrelation
also proposes periods where alternating accents anti-correlate, and explicit
half/triple-period relations survive through beat-grid scoring. Up to twelve
candidates **per feature** are retained after scoring. Every retained candidate
must support at least five attacks and 55% of predicted grid positions.

Pulse-frequency coherence complements pattern repetition. The analyzer restores
uncompressed positive novelty before the Fourier sum, preventing square-root
accent compression from turning very faint background attacks into beats.
The normalized Fourier magnitude weights explained onset coverage and timing
residual. Candidate strength averages autocorrelation evidence with a bounded
phase-concentration heuristic, using squared Fourier magnitude relative to
three times summed squared novelty, a unit noise allowance and an exponential
response scale of eight. These are heuristic overlap/response coefficients,
not calibrated probabilities or independent sample counts.

A faster grid that adds little Fourier evidence over a supported half/third
rate is retained with a quarter sequence weight: a sharp once-per-beat attack
has overtones too. This check compares coherence at the same underlying source
clock; it does not impose a tempo range or blindly double low readings. The
combined comparison distinguishes a repeating two-beat accent pattern from its
supported beat pulse while retaining legitimate slow material in regression
checks. Timing residual and explained onset coverage remain part of the score.

Fusion compares all retained hypotheses, taking at most one vote per feature
within 1.5% or 0.8 BPM. An integer-related faster pulse with at least 80% of a
slower candidate's fused evidence discounts that redundant slow interpretation
by 0.7. This documented metrical heuristic is not blind doubling or a preferred
DJ BPM range. It can still choose the wrong intended metre. Candidates retain
periodicity strength separately from sequence/fusion score. The result also
reports the strongest competing level's score ratio as ambiguity; a near tie
reduces published confidence by 25%. LIVE uses the additional drum and
continuity checks above. Repeated polls without new attacks cannot refresh
the displayed lock.
The sequence check is a bounded grid/regression comparison, not a variable-tempo
dynamic-programming tracker. Changing-tempo music remains a limitation.

## Whole-track FILE analysis

The two background workers scan each complete decoded
source in chunks of at most eight seconds. They publish provisional consensus
after each 16 seconds of context and at the tail. Neither a long FILE scan nor
the other deck's scan blocks the LIVE polling worker. Short explicitly looped
files are tiled to 16 seconds; non-looped files are not artificially repeated.

PCM and feature histories stay bounded independently of track length. Fixed
logarithmic tempo bins retain weighted competing hypotheses from rhythmic
regions over the entire track; silent regions contribute no votes. Version 2
preserves each region's fused evidence strength instead of normalizing a weak
outro to the same vote as a strong drum section. Region support uses those
same weights. Near-equal
strong competing levels or incompatible region votes return unknown. This is
whole-track constant-tempo consensus, not a beat map or a guarantee of correct
metre. Only the bounded final feature window overlaps when the tail is short.

Mode/source/track changes cancel further analysis between bounded reads and
before result publication. Decoder cancellation also interrupts shutdown.
Cancelled/failed jobs never become cached unknown results. The 32-entry FILE
cache includes file identity, loop policy and analyzer version/options, so
older algorithm results cannot be reused. Provisional state is source-scoped;
playback RPM/pitch scaling still happens exactly once outside analysis. The
manual Tap Tempo override and all performance controls retain their behavior.

When a restored track is ready before the first scene, the BPM card can
already show its saved estimate at the current pitch and RPM. The first
draw only uses completed cache entries. A miss leaves analysis to the
background workers after the scene appears, with the usual output and
frame budget checks.

## Validation and music benchmark

`tests/test_tempo_analysis.py` compiles the native engine and standalone
fixtures. It checks the original energy pipeline, spectral streaming across
arbitrary chunk boundaries, invalid-chunk atomicity, silence expiry, source
resets and overwritten LIVE history. The generated kick/snare/hat/pad sweeps
cover 40–239 BPM, dominant offbeats, missing kicks, anti-phase stereo and
fractional tempos. Additional generated feature fixtures cover alternating
accents at 110–208 BPM, genuinely missing intervening beats (which must retain
the slower pulse), and nonperiodic input. Router/worker tests cover bounded whole-file reads, silent
intros, short loops, versioned caching, cancellation, stale results and FILE/LIVE
independence and automatic playlist advancement/wrap while browser selection
stays fixed. These are synthetic/software checks, not music acceptance.

Use a locally source-built runtime to benchmark private annotated music:

```sh
python3 tools/benchmark-tempo.py /path/outside-checkout/corpus.json \
  --library build/runtime/libcutglass.so --decoder build/runtime/decoder \
  --output /path/outside-checkout/file-results.json
```

The manifest is a JSON list of objects with opaque `id`, audio `path`, annotated
`bpm`, and `split` (`development` or `held-out`). Keep manifests, music and
reports outside the source checkout. Reports omit paths and audio; use opaque
IDs without personal metadata. `--live` causally replays half-second chunks
through the LIVE pulse analyzer and lock, recording the input-context length
at first acquisition. With a model worker present it uses the asynchronous
LIVE policy and paces source chunks in real time, so completion latency and
source age remain causal.
Without a model worker, native-only replay can run faster than real time.
Neither mode is a physical input/timing test. `--whiten` selects the optional whitening
experiment. Repeated `--baseline` arguments accept externally generated JSON
lists of `{"id":"opaque-id","bpm":120}` (or null for unknown), allowing Queen
Mary/Essentia comparisons without importing their code/licenses into Cutglass.

Reports separate development and held-out strict (4% relative error) and
half/double-tolerant accuracy, confidence coverage, absolute BPM error, tempo
contours, processing CPU/wall time and process peak RSS. Unknowns count as
misses in accuracy and reduce coverage. Peak RSS includes the process's prior
allocations; it is not isolated per-track memory. Process CPU/RSS excludes
decoder child processes. Beat alignment/drift cannot
be measured by this scalar detector because it publishes no beat timestamps.

The version 2 pre-install analyzer checks on the physical GR-2 return 148.0069
for the owner's tapped 148-BPM example, 150.0052 for the earlier 75/150 example,
and 143.9882 for the tapped 144-BPM control. These are development spot checks
on three tracks, not a held-out corpus or external-analyzer comparison. Track
identity is read from the actual playback head; an advancing playlist does not
turn a pinned problem-file comparison into an annotation of the next track.
See [VALIDATION.md](VALIDATION.md) for installed-app tests, measured scope and
remaining acceptance.

## Manual source-scoped tap tempo

The selected-deck BPM field opens a separate draft counter. Two source-timed
taps yield a preview; at least three consistent intervals enable explicit
application. A bounded twelve-interval history uses median-based outlier
rejection, isolated missed-beat normalization and a mean interval. Sub-160 ms
bounce/duplicate contacts are ignored; a gap over three seconds restarts.
Manual input accepts 30–300 BPM and is not constrained by the automatic range.
The popup compares its draft against the automatic estimator without changing
that estimator or another deck. USE TAPPED BPM stores the tapped value divided
by the current nominal speed, so later pitch/RPM edits scale it exactly once.
Source/track identity changes invalidate the override. Other-deck dependencies
include the upstream source and speed for invalidation, without propagating
manual values. This performance state is not serialized. See
[CONTROLS.md](CONTROLS.md#tap-tempo-and-readable-bpm-field) for ownership and
modal behavior, and VALIDATION.md for software/physical validation boundaries.


## Detector improvement research — 2026-12-18

Historical research proposal. The original implementation experiment above now
implements multi-candidate fusion, worker spectral flux and whole-track FILE
consensus. External-method/corpus selection and physical acceptance remain open.
An owner-reported half-tempo result motivates the work; no private track files,
paths, recordings or operational logs form part of this document.

The present estimator chooses one autocorrelation candidate per onset band,
then combines those four winners. Bass receives twice a full vote. A strong
bass pattern repeating every two intended beats can therefore support a slower
metrical level; this is a plausible failure mechanism, not a measured diagnosis
of any particular recording. The phase-grid check tests only the chosen period,
not competing beat sequences. FILE consensus samples at most three 16-second
regions and caches its single winner; the LIVE TempoLock does not select or
stabilize FILE results. More display smoothing cannot repair a wrong FILE
metrical choice.

Primary references and their implications:

- [Queen Mary Tempo and Beat Tracker documentation](https://www.vamp-plugins.org/plugin-doc/qm-vamp-plugins.html)
  describes complex-domain onset detection, optional adaptive whitening and a
  hybrid context-dependent/dynamic-programming tracker. Its bar tracker first
  estimates a tempo contour and then recovers beat locations.
- [Mixxx's Queen Mary analyzer integration](https://github.com/mixxxdj/mixxx/blob/main/src/analyzer/plugins/analyzerqueenmarybeats.cpp)
  uses complex spectral difference and TempoTrackV2; its current integration
  disables adaptive whitening. Treat whitening as a benchmark choice rather
  than assuming every established implementation enables it.
- [Mixxx's beat-detection manual](https://manual.mixxx.org/2.5/en/chapters/preferences/beat_detection)
  documents complete-track analysis by default and a faster first-minute mode.
  This is a useful FILE design reference, not a guarantee of correct estimates.
- [Essentia's rhythm tutorial](https://essentia.upf.edu/tutorial_rhythm_beatdetection.html)
  recommends multifeature extraction for offline analysis and explicitly says
  its whole-track statistics are unsuitable for real-time detection. Its
  [extractor reference](https://essentia.upf.edu/reference/streaming_RhythmExtractor2013.html)
  requires 44.1 kHz input; never feed Cutglass's 48 kHz samples without resampling.
- [FMP: tempo and beat](https://www.audiolabs-erlangen.de/resources/MIR/FMP/C6/C6S2_TempoBeat.html)
  explains half/double-tempo ambiguity and the different harmonic biases of
  Fourier versus autocorrelation tempograms. [FMP: dynamic-programming tracking](https://www.audiolabs-erlangen.de/resources/MIR/FMP/C6/C6S3_BeatTracking.html)
  scores onset-aligned beat sequences with a tempo-deviation penalty and states
  the limitations of a fixed-tempo formulation for changing-tempo music.

Recommended implementation experiment:

1. Retain several period hypotheses per feature, including half/double and
   relevant triple relations, before band fusion. Add spectral onset evidence
   in a background analyzer; compare complex-domain/spectral-flux features and
   whitening on held-out music. Keep audio callbacks and reconstruction unchanged.
2. For FILE, accumulate low-rate onset features over the whole track in a
   cancellable, low-priority worker, initially publishing a provisional result
   from several beat-rich regions. Keep bounded decoding and memory, avoid
   treating silent intros/outros as equally informative, and compare retained
   hypotheses using beat-sequence consistency and tempo contours. More context
   alone cannot eliminate metrical ambiguity.
3. For LIVE, use a causal rolling feature history and incremental hypothesis
   tracking. Measure acquisition/reacquisition and worker cost separately from
   offline accuracy. Do not transplant the whole-track algorithm into capture
   or output workers or add audio buffering to improve a visual estimate.
4. Return candidates and ambiguity separately from periodicity strength.
   Permit unresolved/low-confidence feedback rather than a deceptively certain
   number. Do not blindly double low BPM or force every genre into a DJ range.
   A documented tempo-range preference or explicit half/double override can
   complement automatic selection, subject to owner approval of that UI.
5. Cache analysis by file identity plus analyzer/version/options; invalidate
   older results after an algorithm change. Preserve source/track identity,
   stale-result cancellation and exactly-once playback-speed scaling.
6. Compare against Queen Mary and Essentia offline as external research
   baselines before selecting an integration. Their source/model licenses must
   be reviewed against this project's careware terms; no library/model/code is
   imported by this research task. [Essentia's licensing page](https://essentia.upf.edu/licensing_information.html)
   lists AGPLv3/commercial library options and separate model terms. An original
   implementation can use the published methods without copying their code.

Acceptance needs an annotated, diverse real-music corpus with a held-out split,
including the owner's failing examples analyzed privately. Report strict
metrical-level accuracy separately from octave-tolerant accuracy, BPM error,
beat alignment/drift, confidence coverage, acquisition time and CPU/memory.
Include slow material, fast techno/drum-and-bass, half-time arrangements,
syncopation, weak/noisy attacks, intros/breaks, silence and tempo changes. Retain
synthetic regression fixtures, but do not equate ideal-click success with music
accuracy. Benchmark physical background analysis during dual-deck playback and
scratching; owner comparison/listening and performance acceptance remain open.

## Installed version 2 music limitation (historical)

Physical-instrument complete-file spot checks include two independent 170-BPM
GiantSteps drum-and-bass previews and two published 90-BPM hip-hop tracks.
The drum-and-bass results are approximately 170.95 and 169.97 BPM; both hip-hop
tracks still return approximately 180 BPM. A plausible subdivision grid does
not establish the intended musical beat level. These double-time results are
known failures against the published 90-BPM references. Tap Tempo remains the
available manual correction. See VALIDATION.md for source credits, exact values
and the distinction between analyzer preflight and installed workflow checks.

## Candidate-distribution LIVE fallback

The fallback integrates full candidate distributions over time before
scalar locking. A four-second exponential decay uses elapsed observation time;
repeated overlapping windows are not counted as independent samples. At most one
candidate contributes per small tempo neighbourhood in each observation. A
consistent leading neighbourhood is required for 2.5 seconds before acquisition
feedback; existing lock/reacquisition hysteresis still applies. Close competing
hypotheses suppress provisional output. Historical support alone cannot refresh
a lock without current matching evidence, and native capture epochs invalidate
old evidence even if the route name stays the same. LIVE retains this path
as a fallback when drum measurements cannot choose a level. The causal
benchmark includes lock state in its contours. See ROADMAP.md for active status.

## Historical percussion-role version 3 experiment

Uninstalled development source changes the worker frontend and metrical fusion.
A geometric mean of 600–5000 Hz power suppresses isolated tonal bins before
extracting positive midrange attacks. Treble uses spectral flux; bass retains
its activity floor to avoid amplifying faint hat leakage. Timing proposals use
one-, two- and four-period correlations. Midrange may describe a backbeat, and
treble retains both eighth/sixteenth interpretations as one correlated vote.
A backbeat requires corroboration from bass or treble. Strong matching raw
pulse trains use direct pulse fusion instead of inventing percussion roles.
These are musical heuristics, not instrument classification or probabilities.
The original energy reference and previous pulse diagnostic profiles remain
available unchanged. The analyzer cache identity advances to version 3.

LIVE now receives actual available source-context seconds; acquisition cannot
qualify before eight seconds for this role interpretation. Longer consistent
moderate-strength evidence can qualify without raising the reported native
confidence. Related competing levels may preserve a currently supported lock.
The acquisition policy is still under evaluation: an initially wrong level can
remain plausible, and thresholds that prevent this can delay correct slow-track
acquisition. Do not equate passing generated state-machine tests with musical
reliability. See ROADMAP.md and the dated validation checkpoint for the separate
real-music results and remaining work.


## Version 4 hybrid implementation — 2026-12-18

The development implementation combines the original percussion-role candidate
scorer with MIT-licensed [Beat This! small0](https://github.com/CPJKU/beat_this)
(2,099,960 parameters). [ONNX Runtime](https://github.com/microsoft/onnxruntime)
is compiled from pinned source. No external analyzer is linked into the audio
engine. The candidate passes finite physical application checks. The version 4 detector is installed as of 2026-12-19; the current
release also separates optional analysis CPU work. Owner listening/feel
acceptance remains pending. See ROADMAP.md for current gates.

The native worker retains bass, broadband midrange and treble hypotheses. Bass
supports quarter notes, midrange backbeats require independent corroboration,
and treble contributes competing eighth/sixteenth interpretations as one vote.
Clear common pulse trains preserve the direct-pulse interpretation. The worker
also reports bass support for its winning quarter-note hypothesis.

An optional worker-owned raw ring retains exactly 16 seconds of stereo source
PCM per active analyzer. Snapshots never run in capture/output callbacks. The
original C++ frontend resamples 48 kHz to 22.05 kHz with a 96-tap polyphase sinc,
then computes stereo-power-pooled 1024-point Hann spectra, 128 Slaney mel bands
and log magnitude at 50 frames/second. Anti-phase channels cannot cancel. The
model receives 800 frames and returns beat logits. Local peaks and consistent
multi-beat spans yield a quarter-note estimate and heuristic timing quality;
that quality is not a calibrated probability of correct musical metre.

A strong bass-supported native pulse remains authoritative unless a different
model level also has strong native periodicity support. Clear isolated pulse
trains bypass inference. Otherwise model-supported native candidates receive
more weight, while uncorroborated native region votes receive one-quarter
weight. A fresh model estimate may supply a missing related level when current
native rhythm supports it. Unsupported, stale or conflicting evidence stays
unknown. Two strongly confident model regions that disagree cannot be resolved
by piling up weak classical-only sections; further semantic regions must supply
consensus. No genre label, file name or preferred DJ BPM range selects the level.

## Playback priority

The display publishes timing and pressure flags without waiting for analysis.
New work waits through startup and active FILE loading, decoding, encoding and
publication. A cache refill delays admission by 350 ms, a touch or frame over
25 ms by 500 ms, and an xrun by 10 seconds. An interval over 20 ms or
pre-presentation work over 15 ms also closes admission for 120 ms. Permission
expires after 100 ms without a frame. The longest outstanding delay wins.

FILE checks between chunks and before analysis. When the display observes a
track change or a return to LIVE, it wakes the tempo sampler. The sampler
drops obsolete pending scans and cancels an outstanding analysis decoder
read for a different source. A seek within the same analysis key retains
the scan. Playback and prefetch have separate decoders. For loops shorter
than 16 seconds, the final partial repeat uses a view of the opening samples.

LIVE skips observations under
pressure and ages its prior estimate. Cached FILE results remain available.
The model reads native snapshots through a read-only view. A single pipe
reader checks the gate while waiting for inference, normally every 20 ms,
and stops and resumes only its own child process. Both the model reader and FILE caller exclude deferrals from their
timeouts. The caller still checks source ownership during each wait and
discards cancelled results. During [temporary testing](BUILDING.md#physical-diagnostic-storage), `status.json` reports `tempo_deferred` and per-pool `paused`, `pauses`,
`idle_cpu`, completed and failed request counts in `tempo_model`.

On four CPUs the FILE and LIVE coordinators and decoder children use the first
allowed CPU. Single-threaded inference requests Linux SCHED_IDLE on the display
CPU so runnable display work takes precedence. Capture and playback retain
their dedicated CPUs. Placement failure leaves background execution available.
Shared memory bandwidth, an ongoing decoder read, native analysis and pipe
writes can still overlap rendering. Sustained load can delay BPM indefinitely.

The model’s bounded queue prioritizes LIVE and replaces obsolete requests by owner;
FILE workers wait outside the audio engine. Production FILE jobs also wait
for half a second of accepted output progress before starting decoder/model
work, giving audio initialization priority. LIVE inference normally runs every
16 source seconds, or eight seconds while prior model evidence lacks support.
Before semantic evidence arrives, ambiguous classical observations remain below
lock thresholds. Model evidence expires after 40 source seconds. Source epochs,
missed history, cancellation and mode changes invalidate pending work. A capture
stall over 1.5 seconds discards history at the current capture head, preventing
pre-gap audio or late model results from reacquiring a lock on resume. The
existing display hold still expires after 30 seconds. Disabling beat counters
closes model processes and unused analysis contexts.

Analyzer version 4 includes model identity in the FILE cache key. Publication
rechecks cancellation after blocking inference. Status exposes bounded model
queue/process counters for diagnostics. Input routing, audio callbacks,
scheduling buffers, reconstruction, controls and playback-speed scaling retain
their existing paths. Added software gates cover the frontend, protocol,
queue cancellation, source epochs, stalled capture, cache publication and
required bundle/model/license members. Build inputs, update overrides and
pretrained-weight limitations are documented in BUILDING.md.

The current 92-track development/integration comparison yields 85 exact-level
results within 4%, five wrong levels and two unknowns, compared with 44/92 for
the installed method and 68/92 for the percussion-only prototype. All 92 have
now been inspected during development and must not be called an untouched
holdout. The hybrid also preserves all 72 generated pulse fixtures spanning
40–239 BPM. These offline checks alone establish neither universal metre detection nor
physical LIVE acquisition, audio fidelity or scratch robustness. See
VALIDATION.md for the separate finite physical application checks.


## Persistent FILE results — 2026-12-19

Completed whole-source results, including completed unknown/nonrhythmic results,
are retained in `data/tempo-cache.json` across application restarts. The cache
holds at most 32 entries. Keys include the absolute source path, device/inode/
size/modification-time fingerprint, loop interpretation and full analyzer/model
revision. Changed files and updated analyzers therefore require fresh analysis.
Only final completed jobs write the cache, using atomic replacement on the
analysis worker; provisional regional readings and cancelled/transient failures
are excluded. Invalid, obsolete or oversized caches are ignored. Read/write
failure leaves ordinary in-memory analysis available. This avoids repeating
expensive scans on reopen; a previously unseen source still incurs its first
scan and can temporarily lower FPS. It does not improve the classifier's known
remaining metrical ambiguities.

## Version 5 timing update — 2026-12-21

One missed or inserted prediction changes the implied beat count of every
overlapping span crossing it. For steady music, estimate the pulse from the
median adjacent interval when a majority agrees. Walk the peaks in order,
ignoring off-grid extras and allowing up to two skipped beats. Fit time against
the resulting integer beat indices by least squares. Reject fits with fewer
than seven matches, less than 72% coverage of either peaks or beat positions,
or any residual over 10% of a beat (minimum tolerance 30 ms). The previous
span estimator handles rejected fits. The grid score combines mean peak
strength with coverage. These thresholds are engineering choices.

This original implementation draws on interval agreement in
[Dixon's BeatRoot](https://webspace.eecs.qmul.ac.uk/s.e.dixon/pub/2007/ica2007.pdf)
and the spacing constraint in [Ellis's beat tracker](https://labrosa.ee.columbia.edu/~dpwe/pubs/Ellis06-beattrack.pdf).
It uses the existing [Beat This!](https://arxiv.org/abs/2407.21658) outputs.
There is no new dependency, inference pass, source read or audio/UI callback.
The fit examines at most 84 peaks per completed model request. The analyzer
version invalidates previous FILE results on upgrade, so initial scans recur.
A consistently wrong beat level can still pass. No claim is made for music
with tempo changes or for the earlier 92-track development set.

The seeded test in tests/test_tempo_model.py uses one 16-second prediction
sequence per integer BPM from 40 through 240. A success is within 4% at the
specified level. Missing and halfway extra predictions each have independent
18% probability. Jitter varies successive intervals uniformly by ±5%.

| Input | v4 correct / wrong / unknown | v5 correct / wrong / unknown |
| --- | --- | --- |
| Clean | 201 / 0 / 0 | 201 / 0 / 0 |
| Missing | 56 / 26 / 119 | 181 / 3 / 17 |
| Extra | 25 / 57 / 119 | 194 / 5 / 2 |
| Both | 27 / 19 / 155 | 114 / 5 / 82 |
| Jitter | 201 / 0 / 0 | 201 / 0 / 0 |

All 201 random peak sets returned unknown in both versions. These are
synthetic model-output tests. They do not measure track-level accuracy.

### Physical GR-2 comparison, 2026-12-21

During playback, a separate idle-priority process compared the installed
version 4 function with the version 5 source in memory. Both runs reproduced
the table. Across both runs and all six input groups, group medians were
0.49–0.64 ms of thread CPU for v5. The largest group p95 was 1.10 ms for
jitter versus 0.86 ms for v4. Some inputs incur the cost of both fits.

In a second check the installed model processed eight generated 16-second
48 kHz stereo kick patterns. Both timing functions received identical model
outputs. Both recovered all clean patterns at 90, 120, 128 and 165 BPM.
Omitting every fifth kick left both accurate at 120 and unknown at 90 and
165. At 128 only v5 recovered the pulse (128.03 BPM). This tests the model
branch in isolation. Direct native pulse handling can bypass this branch.

The extra concurrent inference process ran without the application's display
budget for this check. Reported FPS fell from 53.1 before inference to 45.5
at the end. Output advanced with zero reported xruns. Avoid concurrent model
instances. Production retains the existing shared worker and pressure gates.

Finally, four consecutive 16-second windows ran the timing function twice
each, eight seconds apart, in v4/v5/v5/v4 order without another model.
For 33 synthetic 128 BPM peaks with every fifth omitted, v4 returned 102.56
and v5 returned 127.96 BPM. Frame counter deltas divided by status time
gave 59.18 FPS combined for v4 and 59.32 for v5. Output advanced throughout
with zero reported xruns. A v5 window included a reported 48.8 ms maximum
frame. This short separate-process check cannot establish causation, exclude
rare stalls or measure contention inside the application interpreter.

## FILE opening estimates — 2026-12-21

For files at least 16 seconds long, the model-enabled worker can show a
provisional BPM after analyzing eight seconds of audio. Elapsed time depends
on decoding and available processing time. This native check reuses the first
chunk, needs a direct or bass-supported beat and rejects strong rivals.
The winning pulse must agree with the native BPM within 1.5% or 0.8 BPM,
whichever is larger. The check adds no input reads, model inference or votes
to the final estimate. At 16 seconds the next result replaces or clears the
number. The focused card keeps SCANNING visible for all provisional readings
until the track finishes analysis. Only completed results enter the cache.

On a long source the first 16 seconds can emphasize every other beat. When
two native candidates at half/double rate are within 25% of the leading score
and both have at least .45 periodicity, the worker waits for the next disjoint
16 seconds before publishing the intro. This requires at least 32 seconds of
source. A clear second winner (periodicity at least .55, rival at most 40%
of its score) must agree within 1.5% with a strong opening candidate. Either
rate may win. During a two-region tie the provisional reading can remain until
the next region. Without a close octave contest a direct or clear bass-supported
pulse can appear after the first native region.

One frozen stereo float snapshot (5.86 MiB per ambiguous deck) lets inference
process the same windows in order without rereading the file. The native
analysis uses the original chunks. It can start in a gap 25 ms after file
activity with 12 seconds ahead and eight behind on active FILE decks (history
excepted at the start of the buffer when it starts at source zero). Initial
loads, contact, late frames, audio recovery and stalled rendering still defer
the preview. The full model keeps its 350 ms file cooldown. These are admission
checks, so a bounded read already started can overlap new file activity.
Only provisional publication and scheduling change. Completed v5 results
remain valid and are never replaced with an early estimate. Short clips
without a reliable train of attacks can still show no tempo.

### Retrying a deferred preview

At 60 Hz a 50 ms retry can land on every third frame. During repeated file
work this can miss the same short gap each time. The worker now checks the
remaining cooldown and waits 20–50 ms, with a 43 ms minimum for previews
during file cooldown. It then checks admission and track ownership again.
A shorter wait never grants permission to decode or run inference.

When all FILE decks have the reserves above and a preview is waiting
during file work, the next optional refill can leave a 95 ms gap after
it finishes. The two decks share this pause, at most once per half second.
A request expires after 80 ms unless renewed. This gives the worker a
chance to see 25 ms of quiet time and retry. The usual permission checks
still apply. Initial loads, explicit seeks, queue preparation and refills
with less than eight seconds left in the refill direction bypass the pause.

In a simulated 60 Hz schedule with one quiet frame in three, the previous
worker found a gap within one second for 9 of 50 starting offsets. The new
worker found a gap for all 50. This measures the first opportunity to work.
A BPM reading still depends on decoding, available headroom and the beat
evidence. The full model keeps the same cooldown. A fully buffered finite
ending can use a preview with less than 12 seconds ahead when repeat is off.

### Short loops during file loading

A track under 16 seconds can also give an early reading when it is
explicitly repeated (SINGLE, or ALL with one track). The worker fills
one 16-second window by repeating the same samples. Each slice checks
that the track still owns the job and playback has enough headroom.

Only a direct pulse shared across the frequency bands qualifies. The
same competing-tempo check as the final result must also pass. Repeats
do not count as additional votes. Ambiguous loops wait for the full
analysis. Inference and writing a completed estimate to the cache
still require the full cooldown.

### Short tracks played once

Below four seconds, FILE shows TOO SHORT and skips both the scan and
any older cached reading. The native detector checks the source tick
count before looking for subdivisions. Interpolation can refine timing
but cannot supply missing audio. Tap tempo remains available. SINGLE
repeat and ALL repeat with one track allow the analyzer to repeat the
audio to fill its window. Repeating a longer playlist does not.

For a track lasting at least four seconds but less than 16 seconds,
the worker can show a reading during a quiet loading gap after
checking the entire track once. Both the job queue and the analyzer
use the same four-second minimum for a single pass. The audio output
must already be running, and both decks need adequate buffered audio.
The worker uses the actual samples without
extending the recording. The native detector needs at least 400
feature ticks. The model requires 16 seconds, so it cannot change
this single-pass reading.

The preview requires either a direct pulse or the existing strong
bass support, confidence and ambiguity checks. A competing tempo
can still veto the reading. The worker waits for the full cooldown
before completing the job or updating the persistent cache.

Single-pass tracks shorter than 16 seconds retain the same native analysis
and model confidence rules without reserving the 768,000-frame stereo
model buffer. The model cannot receive a full window from that track.
Explicit loops, LIVE and tracks of 16 seconds or more keep the buffer.
