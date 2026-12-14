# SPDX-License-Identifier: MIT
"""Exercise production motion calls against a native argument/GIL probe."""
import ctypes as C
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from audio import Audio,input_motion_functions

class Probe(C.Structure):
    _fields_=[('magic',C.c_uint64),('count',C.c_int),('gil',C.c_int),('kind',C.c_int),('values',C.c_double*6)]

lib=C.CDLL(sys.argv[1]);lib.input_probe_size.argtypes=[];lib.input_probe_size.restype=C.c_size_t
assert lib.input_probe_size()==C.sizeof(Probe)
p=Probe();p.magic=0x9fe5310212abc678
ptr=C.addressof(p)
# A releasing foreign call must actually fail the GIL check: verify the probe.
lib.deck_stream_motion.argtypes=[C.c_void_p]+[C.c_double]*5;lib.deck_stream_motion.restype=None
lib.deck_stream_motion(ptr,1,.008,-1,0,0)
assert p.count==1 and p.gil==0 and p.kind==1,(p.count,p.gil,p.kind)
a=Audio.__new__(Audio);a.lib=lib;a.handle=ptr
a._input_motion,a._input_platter=input_motion_functions(lib)
for i in range(128):
    values=(-12345.25+i*193.125,.002+i*.0001,-3.125+i*.05,.125+i*.001,.375+i*.002)
    a.drag(*values)
    assert p.count==2+i*3 and p.gil==1 and p.kind==1
    assert tuple(p.values)==(*values,0)
    a.drag(*values[:3])
    assert p.count==3+i*3 and p.gil==1 and p.kind==1
    assert tuple(p.values)==(*values[:3],0,0,0)
    a.platter_drag(*values[:3])
    assert p.count==4+i*3 and p.gil==1 and p.kind==2
    assert tuple(p.values)==(*values[:3],0,0,0)
from unittest.mock import patch
for source,expected in ((100,.25),(101,0),(None,0),(float('nan'),0)):
    count=p.count
    with patch('audio.time.monotonic',return_value=100.25):a.drag(1,.008,-1,2,3,source_time=source)
    assert p.count==count+1 and p.gil==1 and p.kind==1
    assert tuple(p.values)==(1,.008,-1,2,3,expected)
print('PASS: native input pointer/double ABI, signed/default arguments and source age, exact call counts and retained GIL; releasing-call negative control')
