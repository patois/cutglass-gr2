# Later sound character options

Owner request, 2026-12-12: add optional vinyl surface crackle, needle/cartridge character and record wear in a later phase.

These are future creative effects, separate from fixing unintended playback crackles. Keep them disabled by default and independently controllable. First establish clean scratching and reliable capture/playback. Do not mask defects with simulated surface noise. Cartridge, stylus and wear behavior need their own reference research and validation before claiming physical accuracy.

# Later visual themes

Owner request, 2026-12-12: provide more visually pleasing color schemes. Explore coordinated, selectable palettes for the deck, waveform channels, highlights and low-light use while retaining readable labels, useful contrast and clear playhead feedback. Treat these as a later visual design pass.

# Later two-deck mode

Owner request, 2026-12-12: consider two vinyl decks, each recording a different source (analog input and USB input), with simultaneous playback and a mixer/crossfader.

A physical probe has already observed simultaneous analog and USB capture with both hardware pointers advancing. This supports concurrent capture feasibility; it does not yet verify source independence with two known different test signals, two simultaneous scratch/DSP paths, sustained performance, or routing acceptance. Before implementation, measure those conditions on the physical instrument, budget two ring buffers from total installed RAM, and preserve shared Master/Phones volume. Two software decks can be mixed to a stereo output; do not imply two independent stereo physical output pairs without separate evidence. Prioritize clean single-deck scratching and responsive rendering first.
