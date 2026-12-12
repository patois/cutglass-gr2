# Cutglass

An original live stereo scratch deck for the GR-2, drawn as a close view of a vinyl turntable with live-input and vinyl-source stereo scopes along the bottom. The selected analog or USB input records continuously into a cyclic RAM history. Hold the record to stop its playback, then rotate around its spindle to scratch forwards or backwards. One full turn moves 1.8 seconds of audio, matching 33⅓ RPM. The record and scope fit the native 1024×600 display.

Capture and playback have independent absolute heads. Capture continues while you scratch, while the motor is stopped, and after release. Releasing resumes from the scratched position with the estimated hand momentum; there is no automatic jump back to live. The ring overwrites its oldest audio when full. At the oldest retained frame playback is bounded to retained history; at the live edge it waits for new material. Both limits are visible. LIVE is the explicit jump to current input. Input switching appends the newly selected source to the same history without clearing it.

History size uses total installed RAM (physical page count), never current free memory. Kernel-reserved memory is accounted for when selecting the 2/4/8 GiB tier:

| Total RAM tier | Maximum history | Raw stereo float | Total raw + groove history |
| --- | --- | --- | --- |
| 2 GiB | 21 minutes | 483,840,000 bytes | 967,680,000 bytes / 923 MiB |
| 4 GiB | 42 minutes | 967,680,000 bytes | 1,935,360,000 bytes / 1.80 GiB |
| 8 GiB or more | 84 minutes | 1,935,360,000 bytes | 3,870,720,000 bytes / 3.60 GiB |

The native engine captures 16-bit stereo PCM into 32-bit floating-point history; float storage does not add capture resolution. A parallel pre-emphasized groove history permits immediate DIGITAL/PHONO comparison at any retained position. Both histories are continuously recorded and included in the total above, even with PHONO disabled. This uses about 45% of the nominal RAM tier; operating system, interface and other audio state need additional memory. Allocation failure stops startup explicitly rather than silently resizing history based on free RAM.

See [MODEL.md](MODEL.md) for the published constraints, model equations and unmeasured assumptions. The direct-drive model has 33⅓/45 RPM, ±8% pitch, quartz reset, adjustable startup and braking, and a driven platter separate from record motion. Release momentum is estimated from recent angular velocity and acceleration; stale movement cannot trigger a fling. Multiple platter contacts keep the record held until the last contact leaves, with the oldest remaining contact driving motion. At least five contacts are tracked independently. Cancellation releases the corresponding contact; input loss clears every held action.

Audio is read with a speed-dependent windowed-sinc filter, including reverse playback. Filter coefficients and artwork are prepared once; the label rotates from the same integrated record position that drives audio. A bounded native queue uses a minimum 28 ms source-timeline delay and at least 12 ms of scheduling reserve for source-interval cubic interpolation (intervals bounded to 2–50 ms). DIRECT preserves measured endpoints; STABILIZED refines unplayed endpoints within encoded-cell bounds; an uncontinued stroke lands with zero speed rather than abruptly discarding a moving tangent. This adds scheduling latency, which is not an end-to-end latency measurement, and the spindle has a small dead zone to avoid angle singularities. The filter bank covers speeds up to 64 times nominal; larger jumps fade to silence while the read head still follows the gesture, rather than producing unfiltered audio. Release momentum remains bounded to 12 times nominal. These are explicit implementation limits pending physical feel checks.

The model is work in progress; release acceptance remains open. See [VALIDATION.md](VALIDATION.md) for physical observations and the owner’s improvement feedback. Scratch realism, latency, motor response, all gestures, physical mappings and reopening still need complete physical GR-2 validation before release. It is not affiliated with Technics or Tasty Chips.

## Performance controls

| Control | Action |
| --- | --- |
| TOP1–TOP5 | Pitch, 33/45 RPM, startup time, brake time, record level |
| Right row 1 | Input gain / live-input level |
| Right row 2 | Pan horizontally / pan vertically |
| Right row 3 | Overlay opacity / vinyl zoom |
| Right row 4 | Scope gain / scope time |
| Fader | DJ crossfade: fully left = live input, fully right = vinyl; pickup after a saved target change |
| Operator turn | FILE: select track; LIVE/Settings: edit focused value; browser: select row |
| Operator push | FILE: cue selected track; LIVE: quartz reset; browser: open folder/select file |
| WIN / FIL / MIX / ENV | Reset Overview framing / Set cue / 33 RPM / 45 RPM |
| MOD / FX / EQ / MAC | Quartz / Input source / Jump live / Settings (Shift: Help) |
| Play / Record | Start/Stop motor / Set cue at playback position; Shift + Play jumps live without changing motor state |
| Preset / Menu | Recall cue / Settings; Shift + Preset opens files; Shift + Menu saves latest 30 seconds |
| Shift | Half encoder travel, no acceleration; Shift + Operator push switches LIVE/FILE |

Record sets its cue on press. WIN and MAC also act once on press; held duplicates and releases do not retrigger. Both close calibration before navigating. Other panel buttons fire on release. The press-time Shift state is retained. Launcher recovery combinations suppress conflicting Play/Preset actions. The launcher retains exclusive panel/touch/ADC ownership and shared Master/Phones volume; output uses ALSA `default`. No other encoder push actions are assumed. The right-bank layout uses the documented logical row-major convention; physical confirmation is pending.

Touch buttons and Settings categories show a pressed outline while the finger stays inside their hit region. They still activate on release inside; moving away or cancelling clears the highlight and cancels that tap. Each contact retains independent feedback. Touch the top parameter cards and drag vertically to edit. The vinyl Overview uses the full screen width without a right-side menu; transport and source actions remain on the physical panel. Help shows the control map. Cues expire if their audio is overwritten; recalling an expired cue leaves playback where it is. Shift + Menu saves the latest available input history, capped at 30 seconds, to `data/capture.wav` as stereo 48 kHz 16-bit WAV. Saving uses short bounded reads while capture continues; it never freezes the ring. Installation preserves this directory. The RAM history is temporary and is lost when the app exits. Saved audio is never included in source exports.

## Vinyl size and calibrated zoom

Overview is the sole vinyl performance view. WIN and the on-screen RESET restore its default framing. Settings → CAMERA provides zoom, horizontal/vertical pan, record size, RESET VIEW and ACTUAL SIZE. Zoom is shown as a percentage of the selected record's real dimensions: **100% is life-size**, using the saved X/Y display calibration. The default Overview framing is smaller; zooming to 100% naturally crops a large record to the display. The five performance labels remain centered under the five top encoders.

Record sizes use the [RIAA dimensional characteristics](https://www.bostonaudiosociety.org/pdf/RIAA%20Bulletins%20E1%20%26%20E4_1978%20LP%20dimensional%20standards.pdf): 7-, 10- and 12-inch are nominal names, with outside diameters 174.6, 250.8 and 301.6 mm. Finger coordinates use the inverse calibrated camera before computing angle about the spindle. A 10 mm arc at 50 mm radius therefore rotates twice as far as at 100 mm radius at life size. At 200%, an equal screen movement spans half as much record distance. Radial motion does not scratch. Rotation maps to audio at the nominal 33⅓ RPM recording reference; 45 RPM changes motor speed, not the physical finger-distance conversion.

The initial profile is 154×86 mm, as reported by the physical unit's DRM connector. Its driver identifies a Waveshare 7-inch DSI (C) panel. The manufacturer's [front-view drawing](https://www.waveshare.com/img/devkit/LCD/7inch-DSI-LCD-C/Exterior-Size.jpg) specifies a 154.88×86.72 mm viewing window, which is not the same as a precise active-pixel measurement. Settings → CALIBRATE DISPLAY provides a horizontal 50 mm and vertical 20 mm ruler check. Width/height, record size, zoom, pan and Settings values persist in `data/geometry.json`. Millimetre accuracy requires the ruler check on the actual unit. Camera edits reanchor held contacts without moving the audio head; changes to record dimensions cancel captures and block those contacts until release.

Startup defaults to a torque-limited response targeting the published 0.7-second buildup at 33⅓ RPM, informed by the [SL-1200MK2 operating instructions](https://steampoweredradio.com/pdf/technics/manuals/Technics%20SL-1200MK2%20Turntable%20Operating%20Instructions.pdf). Platter and record now exchange slipmat torque in an averaged mechanical model; it is not measured electrical or mechanical identification of a particular deck. Brake time defaults to 0.3 seconds as an application choice.

See [BUILDING.md](BUILDING.md) for native builds, installation and source exports. The optional checked launcher patch adds source-frame touch timestamps for motion estimation. Older launchers work with arrival-time fallback, which is not suitable evidence of accurate scratch timing.

## Waveforms, Settings and beat counters

The bottom display is split into visually distinct stereo views. **LIVE INPUT** is a cool-blue oscilloscope of the latest input window, with no playhead or time ruler. **VINYL / FOLLOW** uses a warm panel with teal/copper channels: the recorded source scrolls beneath a fixed centre marker and horizontal time ruler. Holding the record leaves that waveform still; reversing scrolls it backward; release continues from the same head. A translucent trail marks the past and a numeric label shows seconds behind live. Future and overwritten material are not fabricated. The vinyl waveform is source history, not the resampled output or cut envelope, so it remains visible during a silent hold.

RIGHT7 adjusts amplitude (0.25–8×); RIGHT8 adjusts the shared time window (128–65,536 frames, about 2.67 ms–1.365 s at 48 kHz). Both use logarithmic travel. The scopes are read-only overlays; touches pass through to the record underneath. RIGHT5 adjusts their common opacity, RIGHT7 amplitude, and RIGHT8 time zoom. Zooming out preserves minimum/maximum peaks rather than skipping transients. Settings also provides window choices and amplitude adjustment. Zoom changes the display only.

Press MAC or Menu to configure the app. Settings fills the screen with readable grouped cards under INPUT, VINYL, MIXER, DISPLAY and MONITORS. Tap choices or drag numeric cards horizontally; Operator edits the focused setting. Physical top/right parameter mappings retain their performance meanings, and each right-encoder turn shows a brief semi-transparent label/value popup. The popup does not capture touch. Performance parameter/status/fader bars are not drawn on Settings. Master/Phones remain shared controls. Settings persist in the data directory.

When enabled, independent BPM estimates appear compactly beside the two scope titles. The live estimate analyzes incoming PCM; the vinyl estimate analyzes PCM actually delivered for playback, including scratching and cuts. They analyze each stream's positive log-energy changes at 100 Hz, with 4–8 seconds of evidence and confidence gating; they do not derive vinyl BPM by multiplying the input estimate. The current supported range is 60–200 BPM. Silence, insufficient periodicity and many scratch passages display `-- BPM`. Half/double-tempo ambiguity and difficult rhythms remain limitations. This is automatic tempo estimation, not guaranteed beat-grid/phrase analysis. Analysis runs outside audio rendering; the audio thread only accumulates bounded features.

Future optional surface noise, needle/cartridge and wear effects are recorded in [ROADMAP.md](ROADMAP.md).

The display targets the physical 60 Hz refresh using vertical sync, without an extra delay after presentation. Artwork rasterization, waveform geometry and beat analysis run in native code; glyphs are submitted in textured batches. The status file includes measured rendering timing. See [VALIDATION.md](VALIDATION.md) for physical measurements and [SCRATCH_ENGINEERING.md](SCRATCH_ENGINEERING.md) for the scratch-synthesis literature and open sound-quality work.

The fader now mixes the independently clocked live input with vinyl playback. At the centre both branches retain full fader gain; the live branch stays full through the left half, while vinyl rises, and vinyl stays full through the right half, while live falls. Short gain ramps smooth changes; live continues when the vinyl is held, scratched or its motor stopped. TOP1 controls pitch. RIGHT2 sets live-input level; TOP5 sets vinyl trim; RIGHT6 zooms the vinyl view. Vinyl Cut remains a saved Settings gain; it does not stop or seek the record. Use the physical crossfader with SHARP contour for rhythmic cuts. The recorded RAM history remains the selected unmixed input. Shift + Play aligns the vinyl head with the live playback head without changing motor state. POD/Operator continues editing the focused parameter and does not apply tempo nudge.

Existing settings migrate to mixer schema 1: the fader starts at vinyl with pickup, live-input level starts audible, and an old CUT-fader mute does not silently mute the new vinyl branch. New mix and branch-level settings persist. The two BPM estimates analyze incoming capture and the vinyl branch respectively; crossfade position does not turn the vinyl counter into a counter for the mixed signal.

The fader has an A/LIVE–B/VINYL indicator at the lower edge above the physical control, with a moving cap, percentage, centre/endpoint graduations and per-branch fader-gain percentages. A ghost marker and pickup indication distinguish the physical fader from a saved target. The on-screen strip is read-only and cannot change the mix; touches pass through to the record beneath it. Its placement references the panel photograph and nominal 100 mm travel; exact physical alignment still needs owner acceptance. Actual output overload lights CLIP; centre unity is not silently replaced by centre attenuation. Branch levels remain independently adjustable.

Settings offers **CLUB**, **CLASSIC** and **EMBER** palettes. CLUB is the default: dark graphite UI, cyan live input, magenta/violet vinyl, acid-green playhead/selection accents and an ivory record label. The live panel stays left and the vinyl panel stays right. The original source-generated artwork is retained; reference photographs are not distributed.

Mixed output has linked-stereo peak protection with a fixed 64-sample (1.33 ms) delay. It retains unity gain below its 0.999 sample ceiling and reduces overloaded peaks, including reconstruction overshoots, before integer conversion. LIMIT shows gain reduction; CLIP remains an actual output-overflow warning. This does not change the centre-unity fader curve or promise post-DAC true-peak protection.

In **OVERVIEW**, **TOUCH TRAVEL / REAL MM** uses calibrated world angles at the displayed real-size percentage. The record's visual rotation follows the held finger angle, and source travel uses the same angle. The former extra miniature-distance factor has been removed. The optional **DISPLAY** response uses raw pixel angles; it can differ with unequal X/Y pixel densities. Travel mode is saved with calibration, and changing it ends existing record captures safely.

The optional launcher performance-feed patches preserve both source timestamps and unrounded display coordinates. Cutglass uses the latter only for record geometry; UI hit regions retain their integer event positions. Older feeds remain supported. This removes a second coordinate-rounding step without increasing the touchscreen’s sensor resolution or adding prediction/smoothing latency.

Reconstruction now uses a wider-band 64-tap base kernel with ARM64 SIMD acceleration. The signed-rate passband regression stays within 0.133 dB through 20 kHz; this describes the digital filter, not the analog output or cartridge. Speed-scaled phase tables reduce the coefficient cache to about 4.2 MiB in addition to the RAM history. Target CPU probes now fit the tested settled paths near 64× within the render-block duration; switching pickup models at those extreme rates still exceeds it. See MODEL.md for measurement scope and limits.

**Settings → INPUT → AUDIO BUFFER** offers 6, 12 and 20 ms output-buffer requests. The default is 6 ms. A changed value is saved and marked **REOPEN TO APPLY**; it takes effect when the app is reopened. This is separate from sensor/control timing and is not a finger-to-sound latency figure. Larger buffers provide more scheduling margin. An advanced first-launch override is `GR2_OUTPUT_LATENCY_US` (integer microseconds, 6000–40000); saved Settings take precedence after reopening.

The diagnostic status now records the actual ALSA buffer/period sizes and sampled delay/available frames for capture and output. Each timing sample has an explicit validity flag. A buffer's capacity is not its current delay; failed or unavailable queries are marked unknown rather than reported as measured zero delay.

Lifting after a stopped/radial hand movement no longer reuses an older moving derivative. Fresh push-and-release gestures retain signed momentum; missing movement reports progressively reduce its confidence over one to two recent report intervals. This is a cadence-based inference within the touchscreen’s limits, with the same continuous capture and mechanical pickup after release.

Fresh same-direction releases now use a bounded interpolation fallback when the ordinary cubic would invent a backward excursion. Measured endpoints and estimated release momentum are retained, with the existing segment duration and scheduling delay. Deliberate opposing directions remain supported.


Settings → VINYL → VINYL PICKUP switches between **DIGITAL** (default) and **PHONO**. PHONO models a signed velocity pickup with record/replay equalization: slow strokes naturally lose level and change tone, reversing changes pickup polarity, and a stopped record supplies no new pickup signal. Changes crossfade over 50 ms; no reopening is needed. Touch the model or use Operator to compare. Live monitoring, scope source data and saved recordings remain raw. This is a linear RIAA-based approximation, not a measured cartridge or a claim of reference-deck equivalence; see MODEL.md for its limits. Surface noise and wear remain separate future options.


**Settings → VINYL → TOUCH TRACKING** offers **STABILIZED** (default) and **DIRECT**. Stabilization uses the sensor grid reported by the launcher and the calibrated record geometry to reduce stepping in scratch movement. It uses reports already available inside the existing queue, with no larger startup reserve. DIRECT retains the previous movement path. Touch the setting or use Operator to compare; the choice persists. Both source fractions and grid metadata are required for stabilization; older feeds retain direct behavior. Fine movement near the spindle and high-frequency scratch fidelity still need improvement and physical comparison. Live recording and export are unchanged.


**Settings → MIXER → CROSSFADER CONTOUR** selects **BLEND** (the existing default) or **SHARP**. Both keep live left, vinyl right and both branches at 100% in the center. SHARP opens each branch over 1 mm of nominal 100 mm fader travel after its end dead space; **SHARP CUT LAG** adjusts that space from 0 to 5 mm (default 1 mm). Touch the contour to toggle it, or focus it and turn/press Operator. Drag the cut-lag value or turn Operator; slow detents change it by 0.1 mm, with Shift halving the step. The choices persist. The strip shows SHARP and the selected contour's branch-gain percentages. Short gain ramps bound transitions; 1 ms describes the gain ramp, not complete control-to-audio latency. The current ADC endpoint tolerance and noise filtering still apply, so configured millimetres are nominal travel rather than a measured physical cut-in calibration. This application contour follows the distinction between contour and dead space described in [Rane's cut-in/contour guide](https://support.rane.com/en/support/solutions/articles/69000814134-rane-dj-seventy-two-setting-the-adjustable-fader-tension-and-cut-in); it does not reproduce that mixer's measured transfer function or mechanical feel.


Release momentum now follows the latest clear scratch direction instead of fitting a fresh reversal together with the preceding stroke. Encoded sensor bounds help keep a small opposite coordinate wobble from becoming a new release direction. Stopping before lift still releases with zero momentum; fresh motion can retain signed speed and acceleration. Within-cell movement and physical release feel remain uncertain, and this update does not shorten the scratch scheduling delay.


The 32-pixel parameter strip places **PCH, SPD, STP, BRK, LVL** and their values beneath the five top encoders. Both vinyl views gain 48 pixels of visible height without changing calibrated record geometry. Settings occupies the full screen with **INPUT**, **VINYL**, **MIXER**, **DISPLAY** and **MONITORS** pages with readable label/value cards. Crossfade position remains on the performance fader, outside Settings.

**Settings → MONITORS → MONITOR LAYOUT** selects **HORIZONTAL** (default), **VERTICAL LEFT**, **VERTICAL RIGHT**, or **OFF**. Vertical layouts use two adjacent 60-pixel lanes, flush to the chosen screen border and spanning the full 600-pixel height. Their combined width is 120 pixels. Time flows downwards; vinyl has a horizontal center playhead. Parameter text stays at its encoder centers above the lane background, while the nearby vinyl controls and fader readout move clear of the lanes. Adjust time, amplitude and opacity with Settings or the shown encoders. Horizontal keeps live left and vinyl right. Non-horizontal layouts extend the vinyl area down to the transport strip. Monitor and fader overlays never capture a touch. The layout and opacity persist across launches. The live monitor has no playhead; vinyl retains its central head and scrolling source window. Physical touch alignment and gesture feel require separate manual verification.


**Settings → DISPLAY → TRANSPORT BAR** and **FADER BAR** independently show or hide the motor/lag/speed strip and the bottom fader/message strip. Both default to ON and persist independently. Hidden bars release their height to the performance layout; vertical monitors retain their full-height edge placement. The physical fader, Master and Phones remain available when the visual fader strip is hidden. Settings keeps both toggles accessible.


Navigation uses the physical top buttons: **WIN** resets the sole Overview framing, and **MAC** opens/closes **SETTINGS**, returning to Overview. **Shift+MAC** toggles Help. Both view actions fire once on press; held repeats and release do not retrigger. The bottom Settings button remains available, with Shift retaining Save. Removing the screen navigation row frees a further 32 pixels without rescaling record geometry.


Shift-fine encoder movement lands exactly on crossed zero, unity, center-mix and valid endpoint detents, including after touch edits leave an offset between normal steps. The next detent moves away normally. Scope gain and standard scope-window values have corresponding logarithmic detents. Ordinary fine increments and coarse acceleration are retained; grouped relative events match separate fine detents.


**Settings → MONITORS → OPACITY** adjusts the monitors and lower transport, fader and view readouts from invisible to opaque. In performance views RIGHT5 controls opacity; RIGHT7 controls waveform amplitude and RIGHT8 the time span. The compositing applies opacity once to the complete layer, including backgrounds, traces, labels, playhead and lower readouts. TOP5 retains vinyl trim. Monitor/fader contacts fall through to record geometry, so a touch outside the actual record remains outside it; releasing one record contact still preserves the others.


Right-bank adjustments show the actual parameter name and current value in a brief semi-transparent overlay. It updates continuously while turning, remains for 1.4 seconds after the last event, and accepts no touch. Input gain remains on RIGHT1, as requested; the popup identifies its effect. OP, the top row and the physical fader retain their existing roles.

## Vinyl camera

RIGHT6 controls actual-size zoom from 5% to 400%; RIGHT3 and RIGHT4 pan horizontally and vertically. Clockwise moves the image right/down, and Shift provides fine movement with an exact 100% zoom detent. Settings → CAMERA offers the same parameters, record size and reset/100% buttons. Camera edits preserve retained grips and audio position. Record mass and slipmat friction remain Settings-only. TOP5 retains vinyl trim.

## Continuous file playlist

Open the file browser with **Shift + Preset**, or Settings → INPUT → PLAYLIST. Touch files or turn Operator and push to select them; selections are numbered in playlist order. Operator opens folders, ALL HERE adds supported files in the current folder, CLEAR clears the draft selection, and LOAD or Preset loads the selected playlist. Browsing and decoding run in the background. Back/Shift + Preset returns without replacing the active record.

WAV, AIFF, FLAC and MP3 files form one continuous 48 kHz stereo virtual record, allowing scratches across track joins in either direction. FILE performance mode gives Operator a stable role: turn selects a track silently and push cues its start. Settings → INPUT → VINYL SOURCE and Shift + Operator push select LIVE or FILE. FX switches analog/USB live capture. Live input capture and monitoring continue in FILE mode. Source positions/cues are remembered while switching; Shift + Play explicitly returns to live input and aligns its head with the live monitor.

Replacement playlists and distant seeks are prepared before switching, and a held record delays replacement until release. A failed replacement retains the previous record. The raw/groove cache is bounded to 128/256/512 MiB on the total-memory 2/4/8 GiB tiers and is allocated after loading files, then retained for source switching. Live-history capacity is unchanged. The cache worker performs disk I/O, decoding and groove preparation outside rendering; unavailable windows are indicated as loading rather than reading unrelated retained samples. Playlist paths, source choice, selected track and browser folder persist in user data. Runtime positions resume during source switches; reopening starts a loaded playlist from its beginning. FILE startup keeps the vinyl branch silent until ready while the independent live monitor remains available.

See BUILDING.md for the pinned decoder source build and VALIDATION.md for the distinction between synthetic checks, physical integration observations and open listening/gesture acceptance.
