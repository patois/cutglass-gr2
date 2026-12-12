# Cutglass development

Use the physical GR-2 for requested instrument testing. Record what was actually tested and distinguish physical measurements, protocol-driven application checks, synthetic fixtures and unverified assumptions.

Software-only rendering or simulated workflow checks are non-authoritative for instrument behavior. They must not establish audio fidelity, latency, timing, motor or scratching realism, physical controls, touch behavior or hardware compatibility. A request to view a software preview does not authorize physical testing. Validate those claims separately on the physical instrument when authorized.

Keep private operational infrastructure details, credentials and personal audio captures out of source, tests, documentation, generated deliverables and reports. Keep operational helpers outside this repository. Synthetic test tones and generated gesture fixtures may be included when they contain no personal recordings.

Preserve independent contact tracking, launcher input ownership and shared Master/Phones control. Keep the current performance decisions: horizontal monitors keep live left and vinyl right; optional edge layouts place live and vinyl next to each other with vertical time axes; centre-unity live/vinyl crossfade; Operator selects tracks in FILE performance mode and edits the focused value in LIVE mode; it never applies tempo nudge. Overview is the sole vinyl performance view. WIN resets its framing; MAC toggles Settings and Shift+MAC toggles Help. Screen navigation tabs remain removed. Transport and fader status bars have independent visibility toggles; hiding them must not disable physical controls. Do not mask unintended playback defects with optional surface noise or wear effects.

Use the pinned native Debian 12 ARM64 source build and required validation before packaging. Commit completed current-task source changes after appropriate validation; exclude generated binaries, caches, downloads and personal data. Export source from the committed revision with the existing license and build files.


Vertical monitors use two adjacent 60-pixel lanes, flush to the chosen display edge, with a full-height background. Keep top parameter text at the encoder centers; move adjacent record controls and the visual fader track clear of the lanes using matching draw/hit geometry. Do not rescale or recenter the calibrated record to accommodate the dock.


The virtual fader and both monitors are read-only overlays. They never capture touch; touches pass to the actual record geometry underneath. Scope gain, time and opacity use Settings and the right bank (RIGHT5 opacity, RIGHT7 amplitude, RIGHT8 time). Settings uses full-screen grouped label/value cards, without performance top or bottom bars. The owner rejected replacing Settings with virtual encoders. Right-encoder changes show brief semi-transparent, non-interactive label/value popups. Input gain remains on RIGHT1; its proposed Settings-only restriction was withdrawn.

Camera controls in Overview are stable: RIGHT3/RIGHT4 pan, RIGHT6 zoom, RIGHT5 common opacity including the lower readouts. Mass and slipmat friction are Settings-only, with no dynamic performance mapping. Keep render and touch camera transforms inverse, preserve independent held contacts on camera edits, and keep camera operations separate from scratch gestures. TOP5 remains vinyl trim.

Zoom is an actual-size percentage: 100% uses calibrated real vinyl dimensions. Keep the sole Overview view; do not reintroduce the retired 1:1 page or its toolbar. Camera Settings offers zoom/pan/size/reset/100%. Shift+Preset opens the full-screen ordered file browser. FILE Operator turn selects a track and push cues its start; both remain discrete and direction-normalized once. Keep file decoding/publication off rendering, live capture independent, and replacement adoption atomic and delayed until record release. Never infer physical fidelity from workflow checks.

Shift+Operator press switches LIVE/FILE using the press-time Shift state; FX retains the direct analog/USB capture switch. The next priority is a shared two-deck session, not two competing ALSA output owners. Keep capture-reader fanout and independent deck histories/gains, the existing aggregate total-memory budget, pre-crossfader cross-deck taps, and native rejection of reciprocal capture dependencies even during FILE playback. See ROADMAP.md for the selected-deck UI, monitor/fader changes and queued per-deck playlist options.
