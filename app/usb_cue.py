# SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0
"""USB-host playback discovery and cue control, outside audio/input/UI work.

Persist the USB device path and identity, never an unstable ALSA card number.
The launcher remains the sole physical knob reader and mixer writer.
"""
import json
import os
from pathlib import Path
import re
import threading
import time

SOURCES=('MAIN','DECK 1','DECK 2')
PROFILES=('FAST','ROBUST')
KEYS=('cue_device','cue_source','cue_profile')

def discover(sys_root=Path('/sys'),proc_root=Path('/proc/asound')):
    found=[]
    try:cards=tuple((sys_root/'class/sound').glob('card[0-9]*'))
    except OSError:return found
    for card in cards:
        try:
            index=int(card.name[4:]);interface=(card/'device').resolve();usb=interface
            while usb!=usb.parent and not (usb/'idVendor').exists():usb=usb.parent
            if not (usb/'idVendor').exists():continue
            vendor=(usb/'idVendor').read_text().strip();product=(usb/'idProduct').read_text().strip()
            serial=(usb/'serial').read_text().strip() if (usb/'serial').exists() else ''
            name=(usb/'product').read_text().strip() if (usb/'product').exists() else 'USB AUDIO'
            card_id=(proc_root/f'card{index}'/'id').read_text().strip()
            if not re.fullmatch(r'[A-Za-z0-9_-]+',card_id):continue
            before=len(found)
            for pcm in sorted((card/'device'/'sound'/card.name).glob('pcmC*D*p')):
                match=re.fullmatch(r'pcmC[0-9]+D([0-9]+)p',pcm.name)
                if not match:continue
                number=match[1]
                identity='|'.join((usb.name,vendor,product,serial,number))
                found.append(dict(id=identity,label=f'{name} / USB {usb.name} / {number}',pcm=f'plughw:CARD={card_id},DEV={number}'))
            if len(found)==before and (vendor,product)==('1935','102a'):
                identity='|'.join((usb.name,vendor,product,serial,'0'))
                attachment=(usb/'devnum').read_text().strip()
                found.append(dict(id=identity,label=f'{name} / USB {usb.name} / REPAIR',pcm='',repair=usb.name,attachment=attachment))
        except (OSError,ValueError):continue
    return sorted(found,key=lambda d:d['id'])

def choices(c):
    result=[dict(id='',label='OFF',pcm='')]+list(c.cue_devices)
    if c.cue_device and not any(d['id']==c.cue_device for d in result):
        result.append(dict(id=c.cue_device,label='DISCONNECTED / '+c.cue_device.split('|')[0],pcm=''))
    return result

def change(c,key,delta):
    if key=='cue_source':c.cue_source=SOURCES[(SOURCES.index(c.cue_source)+int(delta))%len(SOURCES)]
    elif key=='cue_profile':c.cue_profile=PROFILES[(PROFILES.index(c.cue_profile)+int(delta))%2]
    elif key=='cue_device':
        options=choices(c);index=next(i for i,d in enumerate(options) if d['id']==c.cue_device)
        c.cue_device=options[(index+int(delta))%len(options)]['id']
    else:return
    c.focus=key;c.preferences_dirty=True;c.action('geometry')

def restore(c,prefs):
    profile=prefs.get('cue_profile');c.cue_profile=profile if profile in PROFILES else 'FAST'
    source=prefs.get('cue_source');c.cue_source=source if source in SOURCES else 'MAIN'
    device=prefs.get('cue_device','')
    c.cue_device=device if isinstance(device,str) and len(device)<512 and not any(ord(ch)<32 for ch in device) else ''

def phones_gain(path):
    # Launcher state changes only with controls: unchanged mtime is valid.
    # Its session directory disappears on supervisor close. No mixer writes.
    try:
        raw=json.loads(path.read_text())['raw']['phones']
        if type(raw) is not int or not 0<=raw<=65535:return 0.
        return (raw/65535.)**3
    except (OSError,ValueError,TypeError,KeyError):return 0.

def repair_tonverk(connection,sys_root=Path('/sys')):
    """Rebind this selected, PCM-less Tonverk only, audio control before MIDI.

    This is a volatile binding-order workaround, not a module/OS update.
    Called at most once per attachment and never for an unselected device.
    """
    if not re.fullmatch(r'[0-9]+-[0-9]+(?:[.][0-9]+)*',connection):raise ValueError('Invalid USB connection')
    bus=sys_root/'bus/usb';usb=bus/'devices'/connection;driver=bus/'drivers/snd-usb-audio'
    if ((usb/'idVendor').read_text().strip(),(usb/'idProduct').read_text().strip())!=('1935','102a'):
        raise ValueError('USB identity changed; no rebind')
    interfaces=sorted((bus/'devices').glob(connection+':*'))
    control=[];owned=[]
    for interface in interfaces:
        link=interface/'driver'
        if not link.exists() or link.resolve()!=driver.resolve():continue
        owned.append(interface)
        signature=tuple((interface/name).read_text().strip().lower() for name in ('bInterfaceClass','bInterfaceSubClass','bInterfaceProtocol'))
        if signature==('01','01','20'):control.append(interface)
        # Never disrupt an existing audio PCM or any other interface owner.
        for card in (interface/'sound').glob('card*'):
            if tuple(card.glob('pcmC*D*p')) or tuple(card.glob('pcmC*D*c')):raise ValueError('USB audio already available; no rebind')
    if len(control)!=1 or len(owned)<2:raise ValueError('Unsupported USB audio interface layout')
    try:
        for interface in reversed(owned):
            if (interface/'driver').exists():(driver/'unbind').write_text(interface.name)
        (driver/'bind').write_text(control[0].name)
        for interface in owned:
            signature=tuple((interface/name).read_text().strip().lower() for name in ('bInterfaceClass','bInterfaceSubClass'))
            if signature==('01','01') and not (interface/'driver').exists():(driver/'bind').write_text(interface.name)
    except BaseException:
        # Restore remaining original bindings on failure where possible.
        for interface in owned:
            if not (interface/'driver').exists():
                try:(driver/'bind').write_text(interface.name)
                except OSError:pass
        raise

class CueControl:
    def __init__(self,audio):
        self.changed=threading.Event()
        self.audio=audio;self._request=('', 'MAIN','FAST');self.snapshot=dict(devices=[],status='OFF',selected='',source='MAIN');self.stopping=threading.Event()
        config=os.environ.get('ALSA_CONFIG_PATH');self.volume=Path(config).parent/'state.json' if config else None
        self.thread=threading.Thread(target=self.run,name='cutglass-usb-discovery',daemon=True);self.thread.start()
    @property
    def request(self):return self._request
    @request.setter
    def request(self,value):
        if value!=self._request:
            self._request=value
            self.changed.set()
    def run(self):
        devices=[];next_scan=0;last=None;attempted=set();repair_error=False
        while True:
            # Clear before reading the stop flag and route. A later change
            # then interrupts either wait, even during USB discovery.
            self.changed.clear()
            if self.stopping.is_set():break
            now=time.monotonic()
            if now>=next_scan:devices=discover();next_scan=now+1
            selected,source,profile=self.request;device=next((d for d in devices if d['id']==selected),None)
            repair_error=False
            if device and device.get('repair'):
                attachment=(device['id'],device['attachment'])
                if attachment not in attempted:
                    attempted.add(attachment)
                    try:repair_tonverk(device['repair'])
                    except (OSError,ValueError):pass
                    devices=discover();device=next((d for d in devices if d['id']==selected),None)
                repair_error=bool(device and device.get('repair'))
            pcm=device['pcm'] if device else ''
            gain=phones_gain(self.volume) if pcm and self.volume else 0.
            config=(PROFILES.index(profile),pcm,SOURCES.index(source),gain)
            try:
                if config!=last:
                    self.audio.set_cue_profile(config[0]);self.audio.set_cue(*config[1:]);last=config
                status=self.audio.cue_status()
                label='OFF' if not selected else 'DISCONNECTED' if not device else 'DRIVER REPAIR NEEDED' if repair_error else 'OUTPUT ERROR' if status['error'] else 'ACTIVE' if status['active'] else 'CONNECTING'
                if pcm and gain==0:label+=' / PHONES MUTED'
                self.snapshot=dict(devices=devices,status=label,selected=selected,source=source,**status)
            except (OSError,ValueError):self.snapshot=dict(devices=devices,status='OUTPUT ERROR',selected=selected,source=source)
            # With no output, only discovery or a route edit can bring
            # Phones back. Read the current volume before enabling a PCM.
            self.changed.wait(.025 if pcm else max(.025,next_scan-time.monotonic()))
    def sync(self,c,controllers):
        self.request=(c.cue_device,c.cue_source,c.cue_profile)
        snapshot=self.snapshot
        for controller in controllers:controller.cue_devices=snapshot['devices'];controller.cue_status=snapshot['status']
        return snapshot
    def close(self):
        self.stopping.set();self.changed.set();self.thread.join();self.audio.set_cue('',0,0.)
