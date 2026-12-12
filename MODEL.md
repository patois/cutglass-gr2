# Physical model and evidence boundaries

The default target is the **Technics SL-1200MK2**, not a later high-torque model. This implementation averages the mechanics and speed servo; it does not recreate proprietary IC internals or claim measured identity with a reference deck.

## Published constraints

The [Technics service manual](https://www.deepsonic.ch/deep/docs_manuals/technics_sl-1200mk2_sl-1210mk2_service_manual_b.pdf) describes quartz direct drive, a brushless DC motor, a 332 mm / 2 kg platter, 33⅓ and 45 RPM, 1.5 kg·cm starting torque, approximately 0.7 seconds buildup to 33⅓ RPM, and electronic braking. The block diagram identifies AN6680 control and AN6675 drive functions. Those facts guide the model; the control gains below are not extracted IC component values. The [operating instructions](https://steampoweredradio.com/pdf/technics/manuals/Technics%20SL-1200MK2%20Turntable%20Operating%20Instructions.pdf) provide the user-facing pitch and speed specifications.

Record outside diameters use the [RIAA dimensional characteristics](https://www.bostonaudiosociety.org/pdf/RIAA%20Bulletins%20E1%20%26%20E4_1978%20LP%20dimensional%20standards.pdf): 174.6, 250.8 and 301.6 mm. Names such as “12 inch” are nominal.

## Averaged mechanics

The model tracks independent platter and record angular velocities. Torque transferred through the slipmat acts equally and oppositely on them. While a finger owns the record, its source-time trajectory controls record displacement directly; the platter still receives the friction reaction. After release the record retains estimated hand velocity and converges through friction. After electronic braking finishes, motor drive turns off so manually spinning the record can back-drive the platter.

Platter inertia is initially approximated as a uniform 2 kg disc of 166 mm radius, `I = m R² / 2`. The real die-cast platter's mass distribution is not published here and needs measurement. Record inertia uses an annulus with the selected radius and a 3.63 mm center-hole radius. The 12-inch starting mass is 140 g; other sizes default to equal area density. Mass is adjustable from 35 to 250 g using RIGHT3.

The speed controller is a torque-limited PI abstraction (`Kp=0.8`, `Ki=2.0` in SI units) with anti-windup. The default torque limit is `1.5 × 9.80665 × 0.01 = 0.14709975 N·m`. STARTUP changes that limit relative to the 0.7-second setting; nondefault values are custom behavior, not a claim about a stock motor. BRAKE changes the electronic braking envelope; its 0.3-second default is an application choice rather than a published factory braking measurement.

Slipmat torque uses an effective radius `2 R / 3`, corresponding to uniform pressure on a disc. The initial kinetic friction coefficient is 0.16 and static limit is 1.25 times that. These are adjustable engineering starting assumptions, not measured Technics/felt coefficients. RIGHT4 adjusts the kinetic coefficient. Bearing drag is modeled by a small smooth Coulomb term and viscous term, also unmeasured assumptions. The touch API does not expose calibrated finger force; it cannot measure downforce or continuously change normal force from pressure.

Tests bound drive torque, check buildup against the published approximate timing, exercise hand-hold/slip and signed releases, and verify that unpowered friction does not create energy or angular momentum. The default model reaches 99% of nominal speed in approximately 0.711 seconds. Passing that constraint is insufficient to identify the original motor response, cartridge, slipmat or pressure-dependent scratching. Reference-deck spin-up, braking, drag and release measurements remain necessary for tighter fidelity claims. No artificial random wow/flutter is added merely to match a specification bound.

## Screen geometry and sound quality

The physical-size tab converts calibrated X/Y pixel distances into millimetres before computing angle about a world-space spindle. Four clock-position cameras change the visible slice, not its scale. The overview intentionally remains a miniature and uses its original angular mapping. The owner's ruler check confirmed the displayed 50 mm horizontal and 20 mm vertical calibration marks on the physical GR-2.

Scratch trajectories use a bounded source-interval queue and cubic Hermite segments with recent velocity estimates. The queue adds 12 ms of scheduling reserve beyond the segment interpolation itself. When a segment has no successor, it reaches its measured endpoint with zero tangent; an explicit release can supply its signed release tangent. This avoids chopping a nonzero endpoint velocity to zero on the following sample. Extremely late events can still produce a perceptible pause; buffering trades latency against jitter tolerance and needs further physical comparison.

A physical diagnostic captured no clipping in the sampled output but repeated within-gesture speed discontinuities. After the queue and live-edge changes, the owner reported improved crackle on the physical instrument. This is improvement feedback, not final sound-quality acceptance or a reference-deck match. The synthetic jitter regression has a maximum one-sample speed step of approximately 0.00726 nominal-speed units, rather than abrupt multi-unit steps.

Near retained-history limits, sound fades before unavailable samples. At the live edge forward playback waits for a recording reserve at normal speed; faster-than-capture playback cannot continuously invent future material. Reverse motion can leave that boundary. The play head is not jumped to live as a recovery mechanism.

The visual design references the [SL-1200MK2 silver chassis and platter](https://www.carlsbadrepaircenter.com/turntable_repair.php). Artwork is original procedural geometry; reference photographs are not bundled. The 332 mm platter and four strobe rows stay independent of selected vinyl size. Platter marks follow motor rotation while the record marker follows the audio play head.

## Turntablism design references

[DJ Shortkut’s demonstration](https://www.wired.com/video/watch/levels-of-turntable-easy-to-complex) distinguishes record motion and fader articulation, and shows hand placement, push/release/drag, tears and cuts. [Hansen’s KTH thesis](https://www.speech.kth.se/publications/pdfs/hansen_k.pdf) studies gesture timing, record speed, sample position and record/fader coordination. The [LCME TTM guide](https://lcme.uwl.ac.uk/media/tmpfvcmu/ttm-guide-may-2021.pdf) represents record displacement against time separately from fader cuts. These inform the controls and test scenarios; reading them does not establish equivalence to a professional performance setup.

In physical millimetres, the instantaneous angular mapping is `dθ = (x·dy − y·dx)/(x²+y²)` about the spindle, integrated using wrapped endpoint angles. Tangential motion rotates the record, radial motion contributes no rotation, and the same tangential distance causes a larger angle at smaller radius. Global hand angle therefore matters without an arbitrary sensitivity preset for each side. The overview remains a miniature; only the calibrated physical-size view maps screen distance to record millimetres.

The optional fader CUT assignment has a 2% cut-in (about 2 mm on the nominal 100 mm physical fader) and a short native gain ramp. This models an application scratch mixer control, not a feature of the SL-1200MK2 itself. Touch pressure is unavailable, so downforce, finger friction, stylus skipping and detailed cartridge response are not identified by this model. Their absence must not be hidden behind authenticity claims.

SIGUSR2 requests a short diagnostic snapshot without changing transport. A bounded four-second RAM tap records delivered, pre-Master PCM together with read position, velocity, gain, and raw interpolated ring samples; recent source input events accompany it. Files are created only on request under `/tmp/cutglass-diagnostics`. This is a software signal trace, not a post-DAC capture or an end-to-end finger-to-sound latency measurement. Diagnostic recordings contain user audio and must not be included in source commits or redistribution.
