# SPDX-License-Identifier: MIT
"""History capacity depends on installed total memory, never current free RAM."""
import os
RATE=48000
CHANNELS=2
SAMPLE_BYTES=4
HISTORY_PLANES=2  # Raw program + pre-emphasized groove velocity, both float stereo.

def history_policy(total_bytes=None):
    if total_bytes is None:total_bytes=os.sysconf('SC_PHYS_PAGES')*os.sysconf('SC_PAGE_SIZE')
    # Kernel reservations put MemTotal below the physical 2/4/8 GiB tiers.
    gib=total_bytes/(1024**3)
    tier=8 if gib>=6 else 4 if gib>=3 else 2
    seconds=21*60*(tier//2)
    return dict(total_bytes=int(total_bytes),tier_gib=tier,seconds=seconds,
                frames=seconds*RATE,raw_buffer_bytes=seconds*RATE*CHANNELS*SAMPLE_BYTES,
                buffer_bytes=seconds*RATE*CHANNELS*SAMPLE_BYTES*HISTORY_PLANES)


def file_cache_policy(total_bytes=None):
    """Additional bounded raw/groove cache, allocated only for file playback."""
    live=history_policy(total_bytes)
    budget=live['tier_gib']*1024**3//16
    frames=budget//(CHANNELS*SAMPLE_BYTES*HISTORY_PLANES)
    return dict(total_bytes=live['total_bytes'],tier_gib=live['tier_gib'],
                buffer_bytes=budget,frames=frames,seconds=frames/RATE)
