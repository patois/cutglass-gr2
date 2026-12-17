# SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0
"""Bounded, immutable input evidence with cheap diagnostic snapshots."""
from collections import deque
import json

_ENCODER=json.JSONEncoder(separators=(',',':'))


class InputTrace:
    __slots__=('_events',)

    def __init__(self,capacity=4096):
        if type(capacity) is not int or capacity<1:raise ValueError('Positive input history capacity required')
        self._events=deque(maxlen=capacity)

    def append(self,event):
        # Encode one small event while it is received. Retain immutable bytes,
        # rather than thousands of mutable dictionaries/lists for GC to scan.
        self._events.append(_ENCODER.encode(event).encode('ascii'))

    def __len__(self):return len(self._events)

    def __iter__(self):
        return (json.loads(event) for event in tuple(self._events))

    def encoded(self):return b'['+b','.join(self._events)+b']'


def write_metadata(path,metadata,trace):
    if not isinstance(metadata,dict) or 'input_events' in metadata:
        raise ValueError('Diagnostic header must exclude input_events')
    header=_ENCODER.encode(metadata).encode('ascii')
    events=trace.encoded()
    with path.open('wb') as stream:
        stream.write(header[:-1])
        if metadata:stream.write(b',')
        stream.write(b'"input_events":')
        stream.write(events)
        stream.write(b'}')
