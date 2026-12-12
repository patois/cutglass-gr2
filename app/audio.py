# SPDX-License-Identifier: MIT
import os
import ctypes as C
from pathlib import Path

class Status(C.Structure):
    _fields_=[('position',C.c_double),('velocity',C.c_double),('seconds',C.c_double),('rotation',C.c_double),('motor_velocity',C.c_double)]+[(k,C.c_uint64) for k in ('captured','played','xruns')]+[(k,C.c_int) for k in ('recording','playing','held')]+[('error',C.c_char*256)]

class Audio:
    def __init__(self,source='analog'):
        self.source=source
        self.lib=C.CDLL(str(Path(__file__).with_name('libcutglass.so')))
        for name,args,result in [('deck_source',[C.c_void_p,C.c_char_p],None),('deck_sample',[C.c_void_p,C.c_void_p,C.c_int,C.c_int],C.c_int),('deck_open',[C.c_char_p],C.c_void_p),('deck_close',[C.c_void_p],None),('deck_set',[C.c_void_p,C.c_int,C.c_double],None),('deck_status',[C.c_void_p,C.POINTER(Status),C.c_void_p],None)]:
            fn=getattr(self.lib,name);fn.argtypes=args;fn.restype=result
        self.handle=self.lib.deck_open(os.environ.get('GR2_USB_CAPTURE_DEVICE' if source=='usb' else 'GR2_ANALOG_CAPTURE_DEVICE','plughw:UAC2Gadget' if source=='usb' else 'hw:audioinjectorpi').encode())
        if not self.handle:raise RuntimeError('Cannot open audio engine')
        self.state=Status();self.history=(C.c_int16*8192)()
    def set(self,key,value):self.lib.deck_set(self.handle,key,value)
    def status(self,history=False):
        state=Status()
        self.lib.deck_status(self.handle,C.byref(state),self.history if history else None)
        return state
    def close(self):
        if self.handle:self.lib.deck_close(self.handle);self.handle=None

    def switch(self,source):
        self.lib.deck_source(self.handle,os.environ.get('GR2_USB_CAPTURE_DEVICE' if source=='usb' else 'GR2_ANALOG_CAPTURE_DEVICE','plughw:UAC2Gadget' if source=='usb' else 'hw:audioinjectorpi').encode());self.source=source
    def save(self,path):
        import wave
        data=(C.c_int16*(48000*120*2))()
        count=self.lib.deck_sample(self.handle,data,48000*120,0)
        if count<=0:raise ValueError('Record a sample first')
        tmp=path.with_suffix('.tmp')
        with wave.open(str(tmp),'wb') as out:
            out.setnchannels(2);out.setsampwidth(2);out.setframerate(48000);out.writeframes(C.string_at(data,count*4))
        tmp.replace(path)
    def load(self,path):
        import wave
        with wave.open(str(path),'rb') as inp:
            if (inp.getnchannels(),inp.getsampwidth(),inp.getframerate())!=(2,2,48000):raise ValueError('Requires stereo 48 kHz 16-bit WAV')
            if inp.getnframes()>48000*120:raise ValueError('Sample exceeds 120 seconds')
            data=inp.readframes(inp.getnframes())
        buf=C.create_string_buffer(data)
        self.lib.deck_sample(self.handle,buf,len(data)//4,1)
