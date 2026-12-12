# Cutglass

An original live stereo sampler for the GR-2, drawn as a close view of a vinyl deck with a live stereo scope along the bottom. Record up to 120 seconds from analog or USB input, finish recording to loop it, hold the record to stop it, and rotate your finger around its spindle to scratch forwards or backwards. One full turn moves 1.8 seconds of audio, matching 33⅓ RPM. The record and scope fit the native 1024×600 display.

The direct-drive model has 33⅓/45 RPM, ±8% pitch, quartz reset, adjustable startup and braking, and a driven platter separate from record motion. Release momentum is estimated from recent angular velocity and acceleration; stale movement cannot trigger a fling. Multiple platter contacts keep the record held until the last contact leaves, with the oldest remaining contact driving motion. At least five contacts are tracked independently. Cancellation releases the corresponding contact; input loss clears every held action.

The model is work in progress. No physical acceptance is claimed for this application. Scratch realism, latency, motor response, audio routing, touch alignment, five-contact operation, physical mappings, volume and reopening require physical GR-2 validation before release. It is not affiliated with Technics or Tasty Chips.

## Performance controls

| Control | Action |
| --- | --- |
| TOP1–TOP5 | Pitch, 33/45 RPM, startup time, brake time, record level |
| Right row 1 | Input gain / input monitor level |
| Right row 2 | Startup time / brake time |
| Right row 3 | Record level / cut amount |
| Right row 4 | Scope gain / scope time |
| Fader | Pitch −8% to +8%, with pickup after another control changes pitch |
| Operator turn | Edit last-touched parameter; direction normalized separately |
| Operator push | Quartz reset to zero pitch |
| WIN / FIL / MIX / ENV | Start/Stop / Record/Finish / 33 RPM / 45 RPM |
| MOD / FX / EQ / MAC | Quartz / Input source / Monitor / Help |
| Play / Record | Start/Stop motor / Record/Finish sample |
| Preset / Menu | Load saved loop / Save loop |
| Shift | Half encoder travel, no acceleration |

Panel buttons fire on release. The press-time Shift state is retained. Launcher recovery combinations suppress conflicting Play/Preset actions. The launcher retains exclusive panel/touch/ADC ownership and shared Master/Phones volume; output uses ALSA `default`. No other encoder push actions are assumed. The right-bank layout uses the documented logical row-major convention; physical confirmation is pending.

Touch the top parameter cards and drag vertically to edit. Touch the on-screen buttons for the corresponding actions. Help shows the control map. Source changes preserve the recorded loop and are refused during recording. Saving replaces `data/loop.wav` atomically; installation updates preserve this directory. Loading expects stereo 48 kHz signed 16-bit WAV, at most 120 seconds. Record starts a fresh sample, replacing the in-memory loop. Saved audio is never included in source exports.

Startup defaults to a 0.7-second buildup at 33⅓ RPM, informed by the [SL-1200MK2 operating instructions](https://steampoweredradio.com/pdf/technics/manuals/Technics%20SL-1200MK2%20Turntable%20Operating%20Instructions.pdf). The torque and slip coupling are behavioral approximations, not measured electrical or mechanical identification of a particular deck. Brake time defaults to 0.3 seconds as an application choice.

See [BUILDING.md](BUILDING.md) for native builds, installation and source exports. The optional checked launcher patch adds source-frame touch timestamps for motion estimation. Older launchers work with arrival-time fallback, which is not suitable evidence of accurate scratch timing.
