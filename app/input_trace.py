# SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0
"""Bounded, immutable input evidence with cheap diagnostic snapshots."""
from collections import deque
import json
import marshal
import time

_ENCODER=json.JSONEncoder(separators=(',',':'))


class InputTrace:
    __slots__=('_events',)

    def __init__(self,capacity=4096):
        if type(capacity) is not int or capacity<1:raise ValueError('Positive input history capacity required')
        self._events=deque(maxlen=capacity)

    def append(self,event):
        # Binary floats avoid decimal formatting on the input thread. Only
        # marshal our own detached events and never load external binary data.
        try:record=marshal.dumps(event,2)
        except (ValueError,TypeError):
            # Preserve JSON semantics for container subclasses.
            record=marshal.dumps(json.loads(_ENCODER.encode(event)),2)
        self._events.append(record)

    def __len__(self):return len(self._events)

    def __iter__(self):
        return (marshal.loads(record) for record in tuple(self._events))

    def encoded(self):
        # The diagnostics worker formats one detached history. Yield during
        # long traces so scratch input and SDL can keep running.
        rows=[];start=time.perf_counter()
        for i,event in enumerate(self,1):
            rows.append(_ENCODER.encode(event).encode('ascii'))
            if i%16==0 and time.perf_counter()-start>=.0005:
                time.sleep(.001)
                start=time.perf_counter()
        return b'['+b','.join(rows)+b']'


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
