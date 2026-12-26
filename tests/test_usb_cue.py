# SPDX-License-Identifier: MIT
from pathlib import Path
import json
import os
import sys
import tempfile
import time
import threading
import unittest
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from usb_cue import discover,choices,phones_gain,CueControl
from controls import Controls
from settings_scope import hydrate,snapshot
from settings_ui import value,HINTS,help_limits
from geometry import settings_rows,settings_help_rect
from session_controls import SessionControls
from test_controls import Audio

class Tests(unittest.TestCase):
    def test_device_discovery_tracks_usb_path_and_identity_not_card_number(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);sysroot=root/'sys';proc=root/'proc'
            usb=sysroot/'devices/usb1/1-1.3';interface=usb/'1-1.3:1.0';card=interface/'sound/card5'
            card.mkdir(parents=True);(card/'pcmC5D0p').mkdir();(card/'pcmC5D0c').mkdir()
            for name,text in dict(idVendor='1935',idProduct='0001',serial='unique',product='Test phones').items():(usb/name).write_text(text)
            sound=sysroot/'class/sound';sound.mkdir(parents=True);(sound/'card5').mkdir();(sound/'card5/device').symlink_to(interface)
            (proc/'card5').mkdir(parents=True);(proc/'card5/id').write_text('USBPhones')
            devices=discover(sysroot,proc);self.assertEqual(len(devices),1)
            self.assertEqual(devices[0]['pcm'],'plughw:CARD=USBPhones,DEV=0');self.assertIn('USB 1-1.3',devices[0]['label'])
            self.assertEqual(devices[0]['id'],'1-1.3|1935|0001|unique|0')
            (proc/'card5/id').write_text('USBPhones_1');self.assertEqual(discover(sysroot,proc)[0]['id'],devices[0]['id'])
            (proc/'card5/id').write_text('not a safe pcm');self.assertEqual(discover(sysroot,proc),[])
    def test_phones_gain_tracks_launcher_cubic_taper_and_fails_silent(self):
        with tempfile.TemporaryDirectory() as folder:
            p=Path(folder)/'state.json'
            self.assertEqual(phones_gain(p),0)
            for raw in (0,32768,65535):
                p.write_text(json.dumps(dict(raw=dict(phones=raw))));self.assertAlmostEqual(phones_gain(p),(raw/65535)**3)
            for raw in (True,-1,65536,'65535'):
                p.write_text(json.dumps(dict(raw=dict(phones=raw))));self.assertEqual(phones_gain(p),0)
            p.write_text('{');self.assertEqual(phones_gain(p),0)
            p.write_text(json.dumps(dict(raw=dict(phones=65535))));os.utime(p,(10,10));self.assertEqual(phones_gain(p),1.)
            p.unlink();self.assertEqual(phones_gain(p),0)
    def test_cue_settings_restore_share_and_preserve_missing_device(self):
        decks=[Controls(Audio(),lambda _:None) for _ in range(2)];router=SessionControls(decks)
        c=router.current;c.cue_devices=[dict(id='usb-a',label='Test / USB 1-1.3',pcm='test')]
        c.setting('cue_device');c.setting('cue_source');router.sync_shared(0)
        self.assertEqual((decks[1].cue_device,decks[1].cue_source),('usb-a','DECK 1'))
        other=Controls(Audio(),lambda _:None);other.restore(hydrate({},snapshot(c)))
        self.assertEqual((other.cue_device,other.cue_source),('usb-a','DECK 1'))
        self.assertIn('DISCONNECTED',value(other,'cue_device'));self.assertEqual(choices(other)[0]['id'],'')
        other.restore(dict(cue_source='bad',cue_device=12));self.assertEqual((other.cue_device,other.cue_source),('','MAIN'))
    def test_utility_right1_is_discrete_global_cue_shift_is_unassigned(self):
        actions=[];c=Controls(Audio(),actions.append);trim=c.values['level'];source=c.source
        c.turn('RIGHT1',1,10);self.assertEqual(c.cue_source,'DECK 1')
        c.turn('RIGHT1',1,10.0001);self.assertEqual(c.cue_source,'DECK 2')
        c.turn('RIGHT1',-1,10.0002);self.assertEqual(c.cue_source,'DECK 1')
        self.assertEqual((c.values['level'],c.source),(trim,source));self.assertEqual(c.encoder_popup[1],'cue_source')
        c.shift=True;actions.clear();c.turn('RIGHT1',1,11);self.assertEqual(actions,[]);self.assertEqual(c.cue_source,'DECK 1')
        c.shift=False;c.turn('TOP5',1,12);self.assertGreater(c.values['level'],trim)
    def test_idle_cue_waits_for_discovery_and_wakes_on_route_edits(self):
        class Backend:
            def __init__(self):self.calls=[];self.polled=threading.Event()
            def set_cue_profile(self,profile):pass
            def set_cue(self,*args):self.calls.append(args)
            def cue_status(self):
                self.polled.set()
                return dict(active=bool(self.calls[-1][0]),error=0)
        audio=Backend()
        with patch.dict(os.environ,ALSA_CONFIG_PATH='/fixture/alsa.conf'),patch(
                'usb_cue.discover',return_value=[dict(id='usb',pcm='test')]),patch(
                'usb_cue.phones_gain',return_value=.25) as gain:
            cue=CueControl(audio)
            try:
                self.assertTrue(audio.polled.wait(.5))
                audio.polled.clear()
                for _ in range(10):cue.request=('', 'MAIN','FAST')
                self.assertFalse(audio.polled.wait(.09))
                cue.request=('absent','MAIN','FAST')
                self.assertTrue(audio.polled.wait(.5))
                gain.assert_not_called()
                audio.polled.clear()
                cue.request=('usb','MAIN','FAST')
                self.assertTrue(audio.polled.wait(.5))
                self.assertEqual(audio.calls[-1],('test',0,.25))
                gain.return_value=.5
                deadline=time.monotonic()+.5
                while audio.calls[-1][-1]!=.5 and time.monotonic()<deadline:time.sleep(.005)
                self.assertEqual(audio.calls[-1],('test',0,.5))
                cue.request=('', 'MAIN','FAST')
                deadline=time.monotonic()+.5
                while audio.calls[-1][0] and time.monotonic()<deadline:time.sleep(.005)
                self.assertEqual(audio.calls[-1],('',0,0.))
                count=gain.call_count
                time.sleep(.09)
                self.assertEqual(gain.call_count,count)
            finally:cue.close()
            self.assertFalse(cue.thread.is_alive())

    def test_controller_only_opens_discovered_device_and_stops_before_audio_owner(self):
        class Backend:
            def __init__(self):self.calls=[]
            def set_cue_profile(self,profile):self.profile=profile
            def set_cue(self,*args):self.calls.append(args)
            def cue_status(self):return dict(active=1,error=0,frames=128)
        audio=Backend()
        with patch('usb_cue.discover',return_value=[dict(id='usb',label='USB',pcm='plughw:CARD=Phones,DEV=0')]):
            cue=CueControl(audio)
            try:
                cue.request=('missing','DECK 1','FAST');time.sleep(.06)
                self.assertEqual(audio.calls[-1][0],'');self.assertEqual(cue.snapshot['status'],'DISCONNECTED')
                cue.request=('usb','DECK 2','FAST');time.sleep(.06)
                self.assertEqual(audio.calls[-1][:2],('plughw:CARD=Phones,DEV=0',2))
            finally:cue.close()
        self.assertEqual(audio.calls[-1],('',0,0.))
    def test_buffer_profile_is_saved_global_discrete_and_warns_about_source_independent_delay(self):
        c=Controls(Audio(),lambda _:None)
        self.assertEqual(c.cue_profile,'FAST')
        c.setting('cue_profile');self.assertEqual(c.cue_profile,'ROBUST')
        saved=snapshot(c);other=Controls(Audio(),lambda _:None);other.restore(hydrate({},saved))
        self.assertEqual(other.cue_profile,'ROBUST')
        c.edit_setting('OP','cue_profile',-1,10);self.assertEqual(c.cue_profile,'FAST')
        for invalid in (None,False,1,'bad'):
            other.restore(dict(cue_profile=invalid));self.assertEqual(other.cue_profile,'FAST')
        self.assertIn('LIVE and FILE',HINTS['cue_profile'])
        self.assertIn('not synchronized',HINTS['cue_profile'])
        self.assertEqual(value(c,'cue_profile'),'FAST')
        for key,rect in settings_rows(8,c):
            x,y,w,h=rect;self.assertLessEqual(y+h,524);self.assertLessEqual(x+w,1024)
    def test_tonverk_binding_plan_is_narrow_ordered_and_rejects_existing_pcm(self):
        from usb_cue import repair_tonverk
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);bus=root/'bus/usb';devices=bus/'devices';devices.mkdir(parents=True)
            driver=bus/'drivers/snd-usb-audio';driver.mkdir(parents=True)
            usb=devices/'1-1.2';usb.mkdir();(usb/'idVendor').write_text('1935');(usb/'idProduct').write_text('102a')
            interfaces=[]
            for i in range(1,6):
                path=devices/f'1-1.2:1.{i}';path.mkdir();interfaces.append(path);(path/'driver').symlink_to(driver)
                signature=('01','01','20') if i==3 else ('01','01','00') if i==1 else ('01','02','20')
                for name,text in zip(('bInterfaceClass','bInterfaceSubClass','bInterfaceProtocol'),signature):(path/name).write_text(text)
            calls=[]
            def write(path,text,*args,**kwargs):
                calls.append((path.name,text));interface=devices/text
                if path.name=='unbind':(interface/'driver').unlink()
                else:
                    (interface/'driver').symlink_to(driver)
                    if text.endswith('.3'):
                        for sibling in interfaces[3:]:
                            if not (sibling/'driver').exists():(sibling/'driver').symlink_to(driver)
                    if text.endswith('.1') and not (interfaces[1]/'driver').exists():(interfaces[1]/'driver').symlink_to(driver)
                return len(text)
            with patch.object(Path,'write_text',write):repair_tonverk('1-1.2',root)
            self.assertEqual(calls[:5],[('unbind',p.name) for p in reversed(interfaces)])
            self.assertEqual(calls[5:],[('bind','1-1.2:1.3'),('bind','1-1.2:1.1')])
            pcm=interfaces[2]/'sound/card5/pcmC5D0p';pcm.mkdir(parents=True)
            with self.assertRaisesRegex(ValueError,'already available'):repair_tonverk('1-1.2',root)
            with self.assertRaises(ValueError):repair_tonverk('../1-1.2',root)
            (usb/'idVendor').write_text('0000')
            with self.assertRaisesRegex(ValueError,'identity changed'):repair_tonverk('1-1.2',root)
