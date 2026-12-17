# SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0
"""Saved presentation durations; source-route confirmation timing is separate."""
CHOICES=('SHORT','MEDIUM','LONG')
SECONDS={'brief':(.6,1.1,2.),'feedback':(.8,1.4,2.5),'detail':(1.2,2.,3.5),'error':(2.,3.,5.),'track':(3.,5.,8.)}
def duration(c,kind='feedback'):
 mode=getattr(c,'popup_time','MEDIUM');return SECONDS[kind][CHOICES.index(mode) if mode in CHOICES else 1]
def select(value):return value if value in CHOICES else 'MEDIUM'
