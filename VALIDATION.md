# Validation status

Development checkpoint, not a physical acceptance or fidelity claim.

Source checks cover independent five-contact ownership, cancellation/input-loss reset, reserved transport chords, encoder direction/fine arithmetic, and fader pickup with slow movement. Motion tests exercise forward/backward releases, acceleration, angular wrap, stale-motion rejection and bounded jitter. Native engine checks verify the implemented motor ramp, nominal pitch/RPM arithmetic, stationary hold, exact reverse scratch displacement, release-direction continuity, brake convergence and ring overwrite boundaries. These prove software invariants only; they do not prove equivalence to a Technics deck or instrument behavior.

Physical acceptance is outstanding and deferred at the owner's request: display fit/touch alignment, five simultaneous gestures and handoff, audio input/output and long-run stability, measured latency, release momentum and motor feel, both encoder directions/fine mode, fader pickup/endpoints, shared volume, dialogs, saved capture persistence, return and reopening. No hardware results are claimed for Cutglass.

Continuous-history checks cover total-memory tier selection without querying free pages, capture advancing during stationary hold, signed scratch release without resetting the capture head, chronological snapshot export across ring wrap, explicit oldest/live limits, and cue placement without clearing recorded audio. These are deterministic software checks, not audio timing or physical acceptance measurements.
