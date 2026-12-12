# Later sound character options

Owner request, 2026-12-12: add optional vinyl surface crackle, needle/cartridge character and record wear in a later phase.

The optional PHONO velocity/equalization model is implemented; measured cartridge-specific behavior, surface noise and wear remain open. These character options are separate from fixing unintended playback crackles. Keep them disabled by default and independently controllable. First establish clean scratching and reliable capture/playback. Do not mask defects with simulated surface noise. Cartridge, stylus and wear behavior need their own reference research and validation before claiming physical accuracy.

# Visual themes

Owner request, 2026-12-12: provide more visually pleasing color schemes. CLUB/CLASSIC/EMBER selection is implemented and installed; physical rendering has been inspected. Explore coordinated, selectable palettes for the deck, waveform channels, highlights and low-light use while retaining readable labels, useful contrast and clear playhead feedback. Treat these as a later visual design pass.

# Later two-deck mode

Owner request, 2026-12-12: consider two vinyl decks, each recording a different source (analog input and USB input), with simultaneous playback and a mixer/crossfader.

A physical probe has already observed simultaneous analog and USB capture with both hardware pointers advancing. This supports concurrent capture feasibility; it does not yet verify source independence with two known different test signals, two simultaneous scratch/DSP paths, sustained performance, or routing acceptance. Before implementation, measure those conditions on the physical instrument, budget two ring buffers from total installed RAM, and preserve shared Master/Phones volume. Two software decks can be mixed to a stereo output; do not imply two independent stereo physical output pairs without separate evidence. Prioritize clean single-deck scratching and responsive rendering first.

# Later scratch-distance normalization across view scales

Owner request, 2026-12-12: improve scratch-distance mapping by relating the size of the on-screen vinyl to a real vinyl record.

The calibrated 1:1 view works in physical millimetres. A REAL MM overview mapping is now implemented alongside the selectable original DISPLAY mapping. Deterministic checks cover the physical arc, contact radius, 7/10/12-inch sizes, anisotropic calibration, signed wrap and consistent release units. Complete physical gesture comparison remains open. The mapping must account for the displayed record's physical size, the selected real 7/10/12-inch record diameter, and the finger's radius from the spindle. Distinguish a cropped life-size view from a genuinely scaled view. Define and compare equal-distance gestures across views against a real record, including the resulting audio travel, pitch and release momentum. Do not equate pixel-angle consistency in the current overview with correct real-vinyl finger distance.

# Autonomous implementation status

The owner subsequently authorized implementing the goal and the roadmap autonomously, followed by continued authenticity improvements. The withdrawn POD nudge and withdrawn monitor-position swap are excluded: POD edits the focused value, live monitor remains left and vinyl monitor right. Current work first preserves clean single-deck signal/control behavior, DJ-style mixing and near-60-fps responsiveness. BLEND mixing now has an optional SHARP contour with adjustable cut lag; physical cut-in/rapid-articulation acceptance remains open. Scale-normalized scratch travel is implemented with physical acceptance still open. An optional linear velocity/RIAA pickup model is implemented for DIGITAL/PHONO comparison; cartridge-specific reference accuracy remains open. Surface noise, wear and two independent capture decks remain implementation work with their own physical/evidence gates. Do not mark the roadmap complete based on a UI toggle or a narrow software test.

# Scratch input fidelity

Source-clock continuity and sparse-report recovery are implemented. Optional sensor-aware STABILIZED tracking now reduces modeled quantization error in the checked complete-path scenarios; DIRECT remains available. The mode uses encoded grid metadata and calibrated geometry without a larger startup reserve. Fine movement near the spindle, high-frequency material, unmeasured touch centroid noise, end-to-end delay, reference recordings and physical listening/gesture acceptance remain open. Do not equate finite software improvements or installed integration checks with completion of authentic scratching.

# Accepted continuous file playlist and camera work

The owner selected a LIVE / FILE source switch with a playlist of 1–N WAV, FLAC, AIFF and MP3 files acting as one continuous virtual record. Scratching must cross file boundaries in either direction. Keep live capture and monitoring independent. Use a bounded RAM cache, preserving the total-memory history policy; never block the audio renderer on disk I/O. In file performance mode Operator should have a stable track-selection role rather than following touched parameters: turn selects a track and push seeks to its start. The source-built audio decoder and bounded raw/groove cache primitives are implemented, with synthetic decoding and cache checks. The native engine source context is implemented and has synthetic signed DIGITAL/PHONO comparison checks. The cache worker, application bindings/browser, Operator integration and corresponding physical verification remain implementation work. No FILE performance mode is exposed yet.

Free camera pan/zoom is implemented in both views using RIGHT3/RIGHT4/RIGHT6, with a CAMERA Settings group and reset. Physical gesture acceptance remains open. Rendering and touch must use inverse transforms of the same camera: at 2× zoom the same screen distance corresponds to half the real-record travel. Preserve calibrated 1:1 behavior at unit zoom, contact-radius dependence, rotation signs and source-frame travel. Ordinary touch remains scratching; view manipulation must be explicit.

Latest UI direction: the virtual fader and monitors are read-only overlays; their contacts pass to the vinyl beneath them. Monitor opacity belongs in Settings and on a right encoder. Settings occupies the complete screen with readable grouped cards; the owner rejected the virtual-encoder prototype. Right-encoder adjustments should show semi-transparent, touch-through popups with the actual parameter label and current value. Input gain remains on RIGHT1 after the owner withdrew the proposed Settings-only restriction. Performance top and bottom bars do not belong on Settings. Keep Master/Phones shared. The owner asked whether performance LVL is necessary; retain per-deck premix trim for headroom, and keep TOP5 trim; RIGHT6 now provides zoom.

# Five selectable vinyl labels

Owner revision, 2026-12-12: provide five distinct record-label designs selectable in Settings, including a warm sepia paper/ink design. Save the selected label across launches and show it consistently in both vinyl views. Keep lettering readable and preserve the label's physical alignment, record-size relationship and rotation timing. The previous request for a sepia-only label is superseded by this five-label selection.

Review any perceived rotation-speed issue against selected RPM, pitch and source travel before altering animation timing; the visual record and audio must stay linked. The measured normal-speed telemetry check is recorded in VALIDATION.md.
