# Runtime and validation requirements

See the [technical reference](../../REFERENCE.md) for user-visible behavior
and the [diagnostic procedures](diagnostics.md) for measurements.

## Audio and source ownership

- Keep one native two-deck session and one main ALSA output owner. Prepare
  display assets before session start. Close file and beat workers before the
  session. Never close borrowed native deck handles individually.
- Preserve capture fanout, independent gains and histories, aggregate memory
  budget and pre-crossfader deck taps. Reject reciprocal LIVE dependencies
  atomically on every adoption path, including preset restore. A real FILE
  head may break the audible dependency while both backgrounds capture.
- Keep capture independent of playback. SOURCE TO LIVE defaults off per deck.
  Jump only on a valid changed route with fresh reconstruction support after
  release. In FILE update the LIVE bookmark. A newer valid request supersedes
  the old one. Disabling cancels it. Invalid requests leave pending state alone.
- Keep selection drafts separate from active routes. Preserve press-time
  confirmation and held-record deferral. Freeze ordered file paths during
  confirmation. A failed replacement retains the previous record and motor.
  Keep decoding and publication off rendering. Bound cancellation and audio
  locks. Validate epochs per cell, including reverse cache prepends.
- Preserve launcher Master/Phones routing. USB cue failure must never block
  main output or capture. Make disconnected devices explicit. See
  [USB cue](../../USB_HEADPHONE_CUE.md) for output and input limits.

## Scratch and monitors

Same-deck fingers form one rigid grip with independent anchors and
radius-squared contributions. Preserve source timestamps and safe centre
holds. Changing grip membership adds no travel and keeps the interpolation
latch. Never multiply duration or speed by finger count or infer pressure.
Keep marker visibility independent of contact protection. Preserve saved
response migrations and defer held compensation changes until the next grab.

Anchor peak groups to the source timeline. Use individual samples at close
zoom and fractional time-axis coverage without alpha seams. Preserve signed
movement, both channels’ transients and asymmetric int16 clipping. Apply
gain and zoom immediately. Keep partial live bins and source/retention
invalidation correct. Bound UI storage and native copy locks. Keep waveform
work out of audio callbacks. Test translated pixels forward, backward and
stopped. Legacy screen-aligned APIs remain comparison references.

## Performance checks

Use SDL’s existing context and ownership. Keep CPU fallback and reference
comparisons. Bound mesh and texture memory and avoid per-frame uploads.
Compare reconstructed indexed attributes with expanded data and inspect
actual window and render-target pixels. Fewer vertices alone prove no FPS gain.

Share status and routes only within a frame. Poll LEDs from fresh native
transport/cue fields. Skip projection for empty contacts while preserving held
rim, nudge and pitch refreshes. Profile polling, status construction, drawing
and presentation. Keep slow-frame diagnostics bounded, asynchronous and free
of file names and paths.

Prioritize steady motion near 60 FPS and uninterrupted audio. Compare the
same workload, saved camera, scheme, quality, layout and opacity on the
physical GR-2. Separate startup, concurrent analysis and settled playback.
Report frame tails, audio counter deltas and limits of each sample. Cache
publication time alone does not establish total startup time.
