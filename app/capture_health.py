# SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0
"""Observe real capture progress separately from allocated history capacity."""
class CaptureHealth:
    def __init__(self):self.previous={}
    def update(self,streams,now):
        health={}
        for name in ('analog','usb'):
            stream=streams[name];frames=stream['frames'];active=bool(stream['active'])
            prior=self.previous.get(name)
            if prior is None or frames!=prior[0] or active!=prior[1]:last=now
            else:last=prior[2]
            self.previous[name]=(frames,active,last)
            age=max(0,now-last)
            health[name]=dict(waiting=not active or age>=1.5,data_age_seconds=age,frames=frames,error=stream['error'])
        return health

def waiting_source(c):
    if c.file_info['mode'] or c.source not in ('analog','usb'):return ''
    return c.source.upper() if getattr(c,'capture_health',{}).get(c.source,{}).get('waiting',False) else ''
