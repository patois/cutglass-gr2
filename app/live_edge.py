# SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0
"""Read-only LIVE limit feedback; speed percentages use 33 1/3 RPM as 1x."""
def feedback(state):
    if not getattr(state,'live_guard_active',False):return None
    requested=(state.live_requested_rate-1)*100;actual=(state.live_effective_rate-1)*100
    if abs(actual)<.005:actual=0.
    return 'LIVE LIMIT',f'REQ {requested:+.2f}% / ACT {actual:+.2f}%'
