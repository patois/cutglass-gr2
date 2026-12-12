# Validation status

Development checkpoint, not a physical acceptance or fidelity claim.

Source checks cover independent five-contact ownership, cancellation/input-loss reset, reserved transport chords, encoder direction/fine arithmetic, and fader pickup with slow movement. Motion tests exercise forward/backward releases, acceleration, angular wrap, stale-motion rejection and bounded jitter. Native engine checks verify the implemented motor ramp, nominal pitch/RPM arithmetic, stationary hold, exact reverse scratch displacement, release-direction continuity, brake convergence and ring overwrite boundaries. These prove software invariants only; they do not prove equivalence to a Technics deck or instrument behavior.

Physical acceptance is in progress on the owner-authorized physical session: display fit/touch alignment, five simultaneous gestures and handoff, audio input/output and long-run stability, measured latency, release momentum and motor feel, both encoder directions/fine mode, fader pickup/endpoints, shared volume, dialogs, saved capture persistence, return and reopening. The observations below are the current physical evidence; they do not establish full acceptance.

Continuous-history checks cover total-memory tier selection without querying free pages, capture advancing during stationary hold, signed scratch release without resetting the capture head, chronological snapshot export across ring wrap, explicit oldest/live limits, and cue placement without clearing recorded audio. These are deterministic software checks, not audio timing or physical acceptance measurements.

Resampler checks retain the synthetic passband tone and reject the specific synthetic out-of-band tones by more than 50 dB at signed rates 2, 4, 8, 16, 32 and 64. They also check stereo independence, the cyclic storage seam, and retained-history bounds using invalid cells outside the readable range. These checks do not establish whole-band frequency response, runtime deadlines or physical audio quality. Source-time ramp checks preserve the same read-head displacement at 10 and 20 ms intervals; spindle-crossing checks prevent artificial jumps and release flings. Artwork caching and label rotation require visual review and physical touch alignment remains unverified.

Physical session started 2026-12-12 with source commit 4bc5860 and locally built runtime identity dc3d7d093ddde05209b800f36af85ea2a06b95625534b98e0fc76b732a66c826. Installation verified the bundle and preserved the app ID and existing data paths. Cutglass opened through the launcher after its readiness announcement. The physical display reports 1024×600, and an on-device screenshot shows the complete panel and scope. This establishes rendered fit, not finger alignment.

The physical unit reported 8,189,259,776 bytes of total memory; the app selected 5,040 seconds of history and a 1,935,360,000-byte ring. Analog capture and playback PCM streams were RUNNING. At a sampled 45.4 seconds of captured input, the app reported no audio errors or xruns, and one real touch contact with negative scratch velocity while the capture counter continued advancing. This is a limited observation of ongoing capture and a single scratch gesture, not a long-run stability, audio quality or latency measurement. Owner assessment of scratch feel, touch alignment and the remaining physical controls is pending.

The owner described the first physical scratch prototype as feeling “alright”, while later reporting that scratch audio lacked fidelity. This is qualitative feedback, not a match to a reference turntable. A physical concurrent-input probe subsequently showed both analog and USB capture hardware pointers advancing while USB was streaming; the analog stream remained running after the USB probe closed. This establishes simultaneous capture feasibility only, not two-deck DSP/mixing acceptance.

The new source-time cubic path is compared with the former constant-speed segments on a synthetic 1 kHz source and 4 Hz scratch, including the production motion estimator and an 800×480 coordinate-quantization test lattice mapped into physical-size geometry. The modeled quantized case reduced RMS error from 0.4541 to 0.2775; the continuous-coordinate case reduced it from 0.4055 to 0.07185. These are narrow synthetic comparisons, not measured physical sound quality or a claim of reference-deck equivalence. Geometry checks verify physical arc/radius scaling, unequal pixel spacing, RIAA diameters, full-width top-card hit regions and contact cancellation across view changes. Physical ruler calibration and listening acceptance of this update are pending.

The owner confirmed that the physical calibration bars measure the displayed 50 mm horizontally and 20 mm vertically. The same feedback rejected the scratch audio as poor, requested a vertical vinyl layout, and subsequently reported crackle without a reliable volume correlation. Physical sound quality therefore remains an open failure, not an accepted or completed requirement.

The next source checkpoint adds vertical/horizontal camera orientation and an averaged torque-limited platter/record model. Mechanical unit checks give a 0.7111-second buildup to 99% of 33⅓ RPM and verify torque bounds, signed release, braking, unpowered back-drive, energy dissipation and angular-momentum accounting. They do not prove reference-deck equivalence. A bounded output/motion diagnostic tap is included to investigate the physical crackle with actual data rather than extrapolate from synthetic tests.

## Full-width performance update

The native source-interval queue is exercised with 12 ms source samples and alternating ±4 ms delivery jitter. It retains the final measured anchor, lands stationary without a hard terminal tangent cut, and preserves signed release. The tested maximum single-sample speed step is 0.007253 nominal-speed units. Separate checks cover live-limit reserve waiting without a play-head jump, output-scope chronology under partial writes, one-sample peak retention at maximum zoom, and independent onset-feature clocks.

The 36 Python checks include scope pinch/handoff, time/amplitude zoom, fader cut pickup and continued operation during record touch, Settings toggle/control wiring, radial/tangential geometry, both vertical contact sides, silence/noise rejection and synthetic BPM pulses. Native resampler/mechanics/continuous-history checks also pass. Isolated Hermite error comparisons above concern the segment renderer, not a complete measurement of the newer queued path.

A native synthetic PCM test drives the actual capture and delivered-output feature paths: a 90 BPM source is estimated at approximately 89.94 BPM, and playback at 45 RPM is estimated independently at approximately 121.64 BPM (expected 121.5). These are deterministic software checks, not physical music-detection acceptance.

The update was installed and opened on the physical GR-2. Both capture and output continued, status reported no errors or xruns during sampled operation, and the physical screenshot showed the full-width record and separate signal scopes. The owner then reported that crackle was improved. The sampled diagnostic no longer showed the earlier multi-unit within-stroke terminal speed cuts; touch-down stops remain intentional. This does not establish post-DAC fidelity, end-to-end latency, all gestures, reference Technics equivalence, or final listening acceptance. New Settings, clock-position choices and scope gestures still require complete physical acceptance.

## Centered scrolling waveform update

The owner clarified that the vinyl panel should scroll the recorded source under a centred playhead instead of drawing the outgoing scratch waveform. The live panel centres the capture head; each panel has a fixed marker, horizontal time ruler and a translucent trail. Future and overwritten material are not fabricated. Source snapshots are copied under a short audio-state lock and peak reduction runs outside it.

Native regression checks cover exact source translation under signed head movement, stationary hold, independent capture position, ring wrap, unavailable history/future, fractional zoom and invalid window rejection. The native waveform test also passes AddressSanitizer and UndefinedBehaviorSanitizer on the development host; this is a software memory check, not physical gesture or fidelity acceptance. All 36 Python tests and the native build checks remain required.

The centred-waveform update was then installed on the physical GR-2. Its captured screen showed both centre markers, time rulers, translucent trails, a shaded unrecorded half of the live view and a recorded waveform around the vinyl head with a numeric live offset. Sampled runtime status continued to report capture/playback with no errors or xruns. This verifies installation, rendering and sampled runtime state; it does not independently establish complete physical gesture acceptance or measured audio fidelity.

## Responsiveness and control checkpoint

The owner confirmed that a physical two-finger hold stays engaged after the first finger is released, until the remaining finger lifts. This confirms that specific handoff; it does not establish all five-contact and cancellation cases. The owner subsequently reported scratch sound as still unacceptable, so sound-quality acceptance remains open despite earlier crackle improvement.

Frame instrumentation on the physical instrument reported a 60 Hz display with the OpenGL ES 2 renderer. Before optimization, sampled Overview playback measured approximately 18.4–18.6 fps, 46–47 ms average draw time, around 27–29 ms for Python waveform drawing, and roughly 166 ms 95th-percentile frame intervals. After native waveform geometry/artwork/tempo analysis, batched glyph geometry and removal of the extra presentation delay, sampled Overview, Vinyl and Settings runs measured approximately 59.94 fps. Typical 95th-percentile intervals were about 16.7–16.75 ms; the largest sampled transition interval was about 19.8 ms. Beat counters were enabled and sampled audio xruns remained zero. Views were selected through the application's input protocol on the physical instrument; this is rendering evidence, not proof of manual button identity, end-to-end touch latency or long-run frame stability.

The live input panel now returns to a full recent oscilloscope window without a playhead or ruler, in a distinct blue palette. The vinyl panel retains source-follow scrolling, a fixed centre marker, ruler and offset. A physical screenshot after native rendering confirmed visible text, artwork and both panels.

Additional native checks cover bounded delayed-event recovery, actual read-head/graphic phase agreement at a retained-history edge, and early high-speed fading based on reconstruction support. The native beat estimator agrees with the Python reference on the synthetic capture/output pipeline. The Python suite now has 40 checks, including batched glyph geometry and Shift + Play live-jump routing with press-time Shift retention and recovery-chord suppression. The new combo still requires manual physical acceptance.

## Mixer and trajectory correction checkpoint

The fader is reassigned to live-input/vinyl crossfade, with source recording kept unmixed. Native tests verify both endpoints, the midpoint, gain slew, independent continuous live read position under burst capture, live playback while vinyl is held, and live-jump alignment. In the half-second burst test, live read travel stayed approximately 0.99991146–0.99999752 source frames per rendered frame, without block repetition or head jumps. These checks are software signal-path evidence, pending physical endpoint/routing acceptance.

Monotone trajectory regressions reproduce and correct fit-induced reverse motion in strictly ordered source positions. For a known steady signed stroke, the 1 kHz PCM test has approximately 0.00001074 RMS signal error after startup. A separate short-first-interval regression corrects repeated artificial slowing during steady subsequent movement. A held-gap test checks that old stationary time cannot dilute a new stroke or contaminate release history. These do not establish overall sound quality or end-to-end latency.

The Python suite now has 43 checks, including old CUT-fader preference migration, retained modern mixer values, pickup/endpoints, focused Operator behavior, Shift + Play and source timing. The Operator nudge experiment was withdrawn before deployment; POD retains focused editing.

The owner described the corrected scratch build as improved but still needing work. A physical mixed-playback sample with the fader near 46% and the vinyl under touch reported approximately 59.94 fps, no xruns, and a live read reserve near 20.7 ms. The latter is internal source buffering, not measured input-to-output latency.

The follow-up fader curve now retains both branches at unity at the centre, with native audio checks at 0/25/50/75/100% and separate centre tests for each branch. The on-screen indicator includes A/B assignment, branch percentages, a physical-pickup ghost and a touch edit path. Actual output overload has a CLIP indication. Theme selection adds three palettes; monitors retain their original positions. The Python suite has 45 checks. Status-structure size is checked against the native library before the engine opens. This checkpoint still needs physical rendering, control and listening validation.

The centre-unity/CLUB build was installed on the physical instrument. Its screen showed the full fader rail, A/LIVE and B/VINYL assignment, source-gain percentages, position percentage and the two monitors in their original positions. A sampled full-live run measured approximately 59.98 fps with no xruns. The output clip counter continued increasing at full-live gain, so output overshoot protection is a separate open issue; centre gain must not be silently reduced as a workaround.

## Linked stereo peak protection

The full Debian 12 ARM64 build passes 45 Python checks and the native suite, including a new three-second deterministic linked-stereo stress test, isolated overload, exact 64-frame delay, unity below the ceiling and release recovery. The peak guard also passes host AddressSanitizer/UndefinedBehaviorSanitizer. Existing PCM trajectory checks compensate for the known output delay rather than comparing different times. Both the motion diagnostic and premixer vinyl beat stream are delayed with their matching output frames.

The update was installed on the physical GR-2. An initial full-live sample reported zero post-protection clips, zero xruns and approximately 60 fps; gain reduction was active on source/reconstruction peaks. This contrasts with the preceding physical run’s increasing clip counter. It establishes sampled pre-Master output protection and runtime operation, not post-DAC capture quality, reference-turntable fidelity or listening acceptance.

## Overview physical-distance mapping

The full native ARM64 build passes 49 Python checks and the native suite. New deterministic checks compare integrated angular travel with an independent millimetre polyline-length reference across three record sizes, three contact radii, both directions, multiple clock positions and angle wrap. They check report subdivision consistency, radial holds, scaled release velocity, Settings/Operator selection and safe capture cancellation. The life-size mapping remains unchanged. This establishes implementation consistency with the documented kinematic model; physical equal-distance gesture and listening acceptance remain open.

The distance-mapping build was installed on the physical instrument. Its captured Settings screen shows the saved REAL MM option, both scopes in the requested order and the full fader rail. Sampled steady views measured approximately 59.94 fps with zero xruns. The first uncached life-size artwork transition produced a roughly 130 ms frame; a requested diagnostic screenshot separately caused a roughly 797 ms stall. These are identified rendering/diagnostic costs, not evidence of touch or audio latency. Physical equal-distance gesture comparison remains open.

## First-open and diagnostic rendering costs

Both current camera textures are now prepared before performance input starts, and Settings skips artwork hidden by its opaque panel. Screenshot encoding uses bulk byte-plane copies and atomic replacement instead of per-pixel Python iteration. The full ARM64 build passes 50 Python checks and the native suite; the new screenshot check verifies RGB ordering, complete dimensions and replacement of an existing capture.

On the physical GR-2, the first sampled Overview → Vinyl → Settings → Overview sequence after reopening remained approximately 59.94 fps; the largest sampled transition interval was below 19 ms. The requested diagnostic screenshot separately produced a roughly 75 ms maximum frame interval, compared with about 797 ms before the encoding change. Sampled output clips and audio xruns remained zero. Geometry changes that generate new camera artwork may still incur a preparation cost; this optimization covers the two initial cameras, not every possible calibration/record-size combination. These are rendering measurements, not end-to-end gesture/audio latency.

## Source coordinate fractions

A read-only physical capability query reports touch axes 0–799/0–479 and five kernel slots, separately from prior owner gesture checks. The new optional launcher message field retains unrounded coordinates and source timestamps through queued frames, independent contact releases, cancellation, rotation and clamping. Legacy integer event coordinates remain available. Launcher validation passes 147 checks on the host (13 platform skips) and Debian 12 ARM64 (2 platform skips). Cutglass passes 52 Python checks and the native suite, including malformed-field fallback and actual angle/displacement use. Both integration patches apply in order to the pinned launcher base and reproduce the tested integration sources. The quantified synthetic benefit and its limitations are recorded in SCRATCH_ENGINEERING.md. Physical installation and real-contact receipt still require separate evidence.

The updated app and launcher integration were installed on the physical GR-2; installed integration checksums match the tested source bundle. Saved settings/source were retained and Cutglass reopened on USB. A subsequent sampled run reported approximately 59.94 fps, zero xruns and zero post-protection clips. No real touch contact had yet arrived in that sample, so physical receipt of the new coordinate field and listening/feel acceptance remain open. The patch-chain check also exposed and repaired a malformed new-test-file path in the earlier timestamp patch; reconstructing the pinned source with both patches now reproduces and passes the 147-check launcher suite on the host.

## Wider-band reconstruction and ARM64 cost

The full native build passes 52 Python checks and the native suite. New checks cover 228 signed-rate passband cases through 20 kHz (worst absolute gain error 0.1325 dB, worst fitted-tone residual −89.11 dBr) and 74 out-of-band tone cases (worst output power −89.71 dB relative to the source tone). Scalar-reference comparisons cover interior windows, physical ring wrap and clamped history boundaries on a non-power-of-two ring capacity. The bandwidth/reference checks also pass AddressSanitizer and UndefinedBehaviorSanitizer on the ARM64 development host. These are finite digital signal tests, not post-DAC or listening measurements.

A compute-only benchmark was built natively and run on the physical GR-2 while the existing app continued playback. The final implementation combines a 64-tap base kernel, wider cutoff, contiguous ring spans and ARM64 stereo SIMD. The coefficient allocation is 32,635,968 bytes, compared with 16,339,656 previously. The output block has a 2.667 ms duration.

| Signed speed magnitude | Previous mean ms/block | Updated mean ms/block |
| --- | --- | --- |
| 1.00× | 0.1850–0.1960 | 0.1520–0.1612 |
| 3.83× | 0.4320–0.4339 | 0.3247–0.3279 |
| 11.73× | 1.1872–1.1922 | 0.8346–0.8347 |
| 31.71× | 2.6848–2.6857 | 1.8400–1.8551 |
| 63.83× | 4.8923–4.9457 | 3.3238–3.3611 |

The updated integer 12× case measured about 0.573–0.576 ms/block. The fractional 31.71× sampled maximum was about 2.50 ms; fractional 63.83× still exceeded the block budget, with sampled maxima around 4.00 ms. This identifies an extreme sustained-rate limitation rather than establishing a universal real-time guarantee. This probe opens no ALSA or input devices; it excludes capture/output/sensor latency and actual control-gesture acceptance. Its source and reproduction command are provided in tests/render_benchmark.c and BUILDING.md.

The final build was installed on the physical instrument and reopened with its saved source/settings. A sampled USB/full-live run reported approximately 59.94 fps, zero xruns and zero post-protection clips. No new physical scratch/listening acceptance was obtained; the production quantized-gesture error remains a broader unresolved issue.
