# Starting point and diagnostic baseline

Item 17 now has an explicit machine-readable profile in
[profiles/starting-point.json](profiles/starting-point.json), an offline
comparison/preparation tool and a learning path in the
[manual](docs/manual/MANUAL.md#recommended-starting-point). Its choices retain
the existing clean defaults. They are provisional: the evidence does not yet
select a physically accepted sound/feel profile. No startup migration or update
applies this profile automatically. Advanced choices remain available.

## Prepare without overwriting user preferences

Use an offline schema 4 `geometry.json` from a closed application. Older schemas
must first be opened/saved with the current app. Run in the source checkout:

```sh
python3 tools/performance-profile.py --input /path/to/geometry.json
python3 tools/performance-profile.py --input /path/to/geometry.json --output /path/to/starting-point-candidate.json
```

The first command reports differing field names only. The second exclusively
creates a new candidate and refuses an existing output, symlink or input path.
It does not contact the instrument or modify an installed session. Review the
candidate; use the manual's named Settings cards to apply the choices. Do not
copy it over a running app's autosaved preferences. No operational user-data
backup is created by this workflow.

The patch deliberately changes both decks' sound/travel/model parameters,
pitch/RPM, size, trim, capture gain and flat EQ, plus named global learning/audio/
file-policy choices. It preserves all fields outside that patch: routes, cue
output/device/profile, calibration, cameras, theme, playlists, track selection,
bookmarks, saved positions/metadata and session crossfade. It does not erase
recordings. Because a different record size changes geometry, review that choice
between gestures and reframe with RESET VIEW if needed. Existing app reset is
broader: it changes calibration, views, sources and brightness too. Prefer the
scoped profile to resetting everything during sound comparisons.

## Where the choices live

The main VINYL page has pickup, response, zoom-independent travel, pitch range,
size and copy. Its ADVANCED VINYL child holds tracking, hand-follow, radius lock,
mass and slip. GLOBAL / AUDIO / ADVANCED AUDIO holds prediction and HF limiter.
MIXER has vinyl trim and post-EQ DJ trim. Old VINYL CUT attenuation folds into
vinyl trim on restore. Retired pixel-angle preferences migrate to STANDARD with
their compensation choice retained. GLOBAL / FILES has one PLAYBACK POLICY
editor for all order/repeat pairs; the baseline is FORWARD (once).

## Compare and recover a known baseline

1. Record runtime identity, all departures from the profile, source passage,
   pitch/RPM, gains and camera/radius. Use the same clean material at matched
   level. DIGITAL, flat EQ and no prediction/limiter provide the starting
   comparison; they are not a promise of perfect delivered audio.
2. Use a short repeatable sequence: forward/back slow arcs, reversal, stop then
   lift, moving release, cue recall; then the same under two-deck mixing/loading.
   Compare DIRECT/STABILIZED and pickup choices one at a time. Keep reference
   turntable observations and delivered-output timing separate from app PCM.
3. Note clicks, pitch behavior, response consistency and counters together.
   Requested 6 ms buffering is not touch-to-output latency. An xrun-free test
   alone cannot accept sound or responsiveness. Use 12/20 ms only as a labelled
   reopen-and-compare experiment if required; retain the result in your notes.
4. Return each edited field to the profile, using its diff report to confirm an
   offline saved snapshot. Leave personal routing, artwork and calibration alone.
   A broad RESET ALL SETTINGS is unnecessary for this scoped comparison.

Remaining acceptance: synchronized physical touch/output delay under loading,
independent delivered-output listening, reference platter/gesture comparison,
owner preference for the resulting baseline and an ordinary-workflow learning
trial. No software check is recorded as those observations.
