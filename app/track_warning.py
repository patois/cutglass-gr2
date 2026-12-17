# SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0
"""Visual track-boundary readout in source time; never changes transport."""
import math

def track_warning(info,enabled,lead,*,playing=False,held=False,velocity=0,now=0):
    if not enabled or not info.get('mode') or not info.get('track_end'):return None
    position=info['position'];end=info['track_end'];has_next=info.get('has_next',False)
    if not all(math.isfinite(x) for x in (position,end,lead,velocity,now)):return None
    limit=end if has_next else info.get('last_position',end-2)
    remaining=max(0,(limit-position)/48000)
    seconds=math.ceil(remaining)
    text=f'{seconds//60}:{seconds%60:02d}' if seconds<3600 else f'{seconds//3600}H{seconds//60%60:02d}' if seconds<86400 else f'{seconds//86400}D{seconds//3600%24:02d}' if seconds<86400*1000 else '>999D'
    finished=not has_next and position>=limit
    forward=velocity>0 or (finished and velocity==0)
    warning=playing and not held and forward and not info.get('loading') and remaining<=lead
    return dict(tag='LOOP' if info.get('repeat')=='SINGLE' else 'NEXT' if has_next else 'END',text=text,remaining=remaining,warning=bool(warning),pulse=bool(warning and now%1<.5))
