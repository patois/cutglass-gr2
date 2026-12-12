# Later sound character options

Owner request, 2026-12-12: add optional vinyl surface crackle, needle/cartridge character and record wear in a later phase.

The optional PHONO velocity/equalization model is implemented; measured cartridge-specific behavior, surface noise and wear remain open. These character options are separate from fixing unintended playback crackles. Keep them disabled by default and independently controllable. First establish clean scratching and reliable capture/playback. Do not mask defects with simulated surface noise. Cartridge, stylus and wear behavior need their own reference research and validation before claiming physical accuracy.

# Visual themes

Owner request, 2026-12-12: provide more visually pleasing color schemes. CLUB/CLASSIC/EMBER selection is implemented and installed; physical rendering has been inspected. Explore coordinated, selectable palettes for the deck, waveform channels, highlights and low-light use while retaining readable labels, useful contrast and clear playhead feedback. Treat these as a later visual design pass.

Five original record-label choices are implemented in DISPLAY → RECORD LABEL: SEPIA (default), DUB, ACID, WHITE and NIGHT. The choice is persistent per deck and follows the existing individual/both-decks visual scope. All label textures and the initial displayed scene are prepared before audio starts. These are appearance options, independent of motor and sound behavior.

# Two-deck core: next implementation priority

Owner expansion, 2026-12-12: implement two independent vinyl decks now, with higher priority than the remaining playlist features. Each deck needs its own playhead, motor, scratch state, cue, file playlist and source choice. Controls act on the selected deck; shared Master/Phones and the global fader remain global. The fader mixes Deck 1/Deck 2 with the established center-unity contour, replacing live/vinyl mixing. Default monitors show Deck 1 and Deck 2. Show the selected deck number at the very left of the compact top strip without moving the five encoder-aligned labels.

Implementation progress: the shared native renderer/mixer, subscription-driven I/O adapter, split-budget Python deck bindings, independent file workers and selected-deck input router are implemented. Synthetic checks cover pre-fader taps, reciprocal rejection, atomic restore, shared output accounting, held file adoption and retained contact/button ownership across deck switches. The performance entry point now uses the shared session: WIN deck selection, the leftmost deck number, dual playhead-centered monitors, persistent session/deck state, global deck mixing and recording-source selection are integrated. The initial update is running on the physical instrument, with capture/display and protocol-driven UI observations recorded in VALIDATION.md. Complete physical simultaneous-playback, controls, touch, source-independence and listening acceptance remain open.

The integrated quick, direct deck switch uses this mapping: WIN switches the selected deck and Shift+WIN resets its camera. Shift+Operator push switches the selected deck's LIVE/FILE source, and Operator retains stable FILE track selection. Captured fingers and press-time button ownership must remain safe across deck switches; releasing one contact must not release another deck's held record.

Each deck may use analog, USB, files/playlist, or the other deck as its input. Cross-deck sampling taps that deck's signal before the global crossfader/mixed output. Permit Deck 1→Deck 2 or Deck 2→Deck 1, but never both. Enforce this in native routing transactions as well as the UI, including restored presets and persistent background capture routes while FILE playback is selected. Reject an unsafe route without changing the existing valid routes. Never record the combined output back into either deck.

Use a single output/mixer owner and one capture reader per needed hardware input, with independent deck histories and gain processing. Budget combined history/cache memory from total installed RAM, not free memory. A conservative initial history allocation splits the existing total budget: approximately 10.5/21/42 minutes per deck on 2/4/8 GiB tiers at 48 kHz stereo float raw+groove planes. Split the existing aggregate file-cache allowance between decks too. Budget decoding/staging, waveform snapshots and worst-case two-deck DSP, and preserve the source-only native build workflow.

A physical probe observed simultaneous analog and USB capture with both hardware pointers advancing. This supports concurrent-capture feasibility; distinct known-signal independence, sustained dual rendering, routing, touch/control ownership, crossfade and cross-deck recording still need physical verification. Mix both software decks to the existing stereo output; do not imply additional independent stereo physical outputs.

Follow-up physical validation completed 19 protocol-driven source/audio checks: per-deck USB/FILE/analog switching, shared USB and shared analog capture with both motors running, simultaneous independent playlists, both one-way cross-deck routes, and reciprocal-route rejection. See VALIDATION.md for measurement scope and limits. Sustained reliability, simultaneous distinct-source isolation, physical control/gesture acceptance and scratch listening remain open; the finite routing run added no output underruns but does not resolve earlier ones.

# Current source and spatial performance controls

Implemented: SOURCE TO LIVE per-deck preference, selectable individual/linked visual scope, a spatial overview revealing a faded neighboring deck, record-specific touch without changing encoder focus, explicit focus badges, persistent active-source readouts, and FILE in the RIGHT2/FX source list. Software/native checks and initial physical UI inspection are recorded in VALIDATION.md; full physical gesture/listening acceptance remains open. Link future label/color options through the visual-scope policy. Keep source-follow preferences, record size and sound settings independent.

Investigate output-thread deadline misses and startup contention on the physical instrument. Existing and new sessions have reported output underruns; neither passing numerical tests nor near-60-fps steady display samples resolve that audio requirement.

Output timing now separates render wall/CPU time, render lock waits and successful-write gaps, with the most recent underrun context in status JSON. The shared session requests modest FIFO audio-worker priorities with priority-inheritance locks and reports actual scheduling/fallback errors. Deck monitors skip the unused live-waveform calculation. Continue physical workload and listening validation; these changes do not establish unconditional underrun-free operation or reference-turntable fidelity.

Production file loading now validates decoded samples in native code while releasing Python execution. A physical startup observation reached roughly 57–60 fps during cache filling without the earlier 100+ ms regular-frame stalls; see VALIDATION.md for the finite measurements and remaining initial artwork-preparation cost. Preserve invalid-sample rejection and the standalone decoder fallback.

# Per-deck playlist options and transition cues

Owner requests, 2026-12-12: add an enable/disable toggle and configurable warning lead time for a playhead-following track countdown and flashing cue on the corresponding deck monitor lane. Track joins, holds, reverse scratching, seeks and the final record end must be handled correctly; each deck keeps its own state. Keep the indication compact and visual only.

Implemented: FILES Settings, independent warning toggle and 1–120-source-second lead, NEXT/END readout and a one-Hz lane pulse. Boundary metadata is captured in the same file-adoption epoch; the final countdown uses the native reachable playhead limit. Holds/reverse/stop/cache loading suppress the pulse. Playlist repeat and ordering below remain separate unfinished work.

Add Repeat Off / Single Track / All and track order Forward / Reverse / Random. Reverse changes file order, not sample playback direction. Random establishes a shuffled virtual record that remains consistent when scratching backward across joins. Implement looping at the source/render timeline, not by polling track ends and seeking from the UI; retain seamless interpolation and background capture. Build these on the two-deck core so source routing, mixer behavior and Settings scope remain coherent.

Implemented: immutable ordered/repeated file timelines, OFF/SINGLE/ALL and FORWARD/REVERSE/RANDOM choices, saved deterministic shuffle, per-deck policy, staged adoption after release, and logical track readouts over continuous native positions. Short repeated units use a bounded decoder memo to avoid a decoder process per tiny cycle; playback never performs per-cycle transport seeks. Native/decoder fixtures compare loop-join raw/groove samples and traverse both directions. Physical natural-wrap observations and their limits are recorded in VALIDATION.md. Complete scratch/listening and sustained-load acceptance remain separate work.

Resolved the older-record activation race during new FILE preparation while LIVE. Mode retries wait for preparation, failed requests restore the prior mode intent only if no newer explicit choice intervened, and superseding requests retain the proper fallback. Gated native fixtures and a physical browser/failure/LIVE-override workflow cover these paths; broader source/disconnection and endurance acceptance remain open.

# Later scratch-distance normalization across view scales

Owner request, 2026-12-12: improve scratch-distance mapping by relating the size of the on-screen vinyl to a real vinyl record.

The calibrated 1:1 view works in physical millimetres. A REAL MM overview mapping is now implemented alongside the selectable original DISPLAY mapping. Deterministic checks cover the physical arc, contact radius, 7/10/12-inch sizes, anisotropic calibration, signed wrap and consistent release units. Complete physical gesture comparison remains open. The mapping must account for the displayed record's physical size, the selected real 7/10/12-inch record diameter, and the finger's radius from the spindle. Distinguish a cropped life-size view from a genuinely scaled view. Define and compare equal-distance gestures across views against a real record, including the resulting audio travel, pitch and release momentum. Do not equate pixel-angle consistency in the current overview with correct real-vinyl finger distance.

# Autonomous implementation status

The owner subsequently authorized implementing the goal and the roadmap autonomously, followed by continued authenticity improvements. The withdrawn POD nudge and withdrawn monitor-position swap are excluded: POD edits the focused value, the initial monitor-position swap remained withdrawn; the subsequent explicit two-deck design now places Deck 1 left and Deck 2 right. Current work preserves clean signal/control behavior while integrating independent decks, DJ-style mixing and near-60-fps responsiveness. BLEND mixing now has an optional SHARP contour with adjustable cut lag; physical cut-in/rapid-articulation acceptance remains open. Scale-normalized scratch travel is implemented with physical acceptance still open. An optional linear velocity/RIAA pickup model is implemented for DIGITAL/PHONO comparison; cartridge-specific reference accuracy remains open. Surface noise and wear remain implementation work; the integrated two-deck system still needs its complete physical acceptance gates. Do not mark the roadmap complete based on a UI toggle or a narrow software test.

# Scratch input fidelity

## Progressive corner nudging

Owner request, 2026-12-12: add touch nudge zones at the corners of the vinyl player. Holding a corner progressively slows the selected deck: a longer hold applies more braking, with a bounded slowdown and smooth motor recovery on release. Keep this separate from record scratching and Operator control; Operator must not become a tempo-nudge control. Make the zones visually discoverable and track each contact independently, including cancellation and deck changes. Tune the progression and recovery on the physical instrument rather than claiming a particular turntable response from a software check.

Source-clock continuity and sparse-report recovery are implemented. Optional sensor-aware STABILIZED tracking now reduces modeled quantization error in the checked complete-path scenarios; DIRECT remains available. The mode uses encoded grid metadata and calibrated geometry without a larger startup reserve. Fine movement near the spindle, high-frequency material, unmeasured touch centroid noise, end-to-end delay, reference recordings and physical listening/gesture acceptance remain open. Do not equate finite software improvements or installed integration checks with completion of authentic scratching.

# Accepted continuous file playlist and camera work

The owner selected a LIVE / FILE source switch with a playlist of 1–N WAV, FLAC, AIFF and MP3 files acting as one continuous virtual record. Scratching must cross file boundaries in either direction. Keep live capture and monitoring independent. Use a bounded RAM cache, preserving the total-memory history policy; never block the audio renderer on disk I/O. In file performance mode Operator should have a stable track-selection role rather than following touched parameters: turn selects a track and push seeks to its start. The source-built audio decoder and bounded raw/groove cache primitives are implemented, with synthetic decoding and cache checks. The native engine source context is implemented and has synthetic signed DIGITAL/PHONO comparison checks. The cache worker, application bindings/browser and stable Operator track selection are implemented. Physical integration checks are in progress; listening and gesture acceptance remain open.

Free camera pan/zoom is implemented using RIGHT3/RIGHT4/RIGHT6, with a CAMERA Settings group and reset. The latest owner direction retains Overview as the sole performance view, removes the 1:1 page, and makes zoom an actual-size percentage with 100% life-size. Physical gesture acceptance remains open. Rendering and touch must use inverse transforms of the same camera: at 2× zoom the same screen distance corresponds to half the real-record travel. Preserve calibrated 1:1 behavior at unit zoom, contact-radius dependence, rotation signs and source-frame travel. Ordinary touch remains scratching; view manipulation must be explicit.

Latest UI direction: the virtual fader and monitors are read-only overlays; their contacts pass to the vinyl beneath them. Monitor opacity belongs in Settings and on a right encoder. Settings occupies the complete screen with readable grouped cards; the owner rejected the virtual-encoder prototype. Right-encoder adjustments should show semi-transparent, touch-through popups with the actual parameter label and current value. Input gain remains on RIGHT1 after the owner withdrew the proposed Settings-only restriction. Performance top and bottom bars do not belong on Settings. Keep Master/Phones shared. The owner asked whether performance LVL is necessary; retain per-deck premix trim for headroom, and keep TOP5 trim; RIGHT6 now provides zoom.

# Five selectable vinyl labels

Owner revision, 2026-12-12: provide five distinct record-label designs selectable in Settings, including a warm sepia paper/ink design. Save the selected label across launches and show it throughout the vinyl Overview. Keep lettering readable and preserve the label's physical alignment, record-size relationship and rotation timing. The previous request for a sepia-only label is superseded by this five-label selection.

Implemented and installed with per-deck persistence and visual-scope linking. A follow-up correction aligns label/record rendering to the spindle, removes the fixed pale backing and centers visible lettering. Software and physical display/Settings validation are recorded in VALIDATION.md; these appearance changes make no new scratch-fidelity claim.

Review any perceived rotation-speed issue against selected RPM, pitch and source travel before altering animation timing; the visual record and audio must stay linked. The measured normal-speed telemetry check is recorded in VALIDATION.md.

Progress: progressive corner braking is implemented as an audio-clock external platter load with independent contact ownership and cancellation. The native suites and a finite physical application-event/display run pass; manual feel and listening tuning remain open. The next extension adds both a direct metal-rim gesture and forward/reverse hold pads, as requested by the owner. These apply hand influence to the platter while retaining the forward motor servo and separate record/slip mechanics.
