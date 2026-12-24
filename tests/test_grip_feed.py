# SPDX-License-Identifier: MIT
"""Launcher stream fragmentation, report coalescing, hold loss and LED outputs."""
import json,math,os,socket,sys,unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from controls import Controls,Feed
from geometry import Geometry
from session_controls import SessionControls
from test_controls import Audio

class Tests(unittest.TestCase):
    def setup_feed(self):
        c=Controls(Audio(),lambda _:None,Geometry(overview_zoom=.3,record_angle=True));other=Controls(Audio(),lambda _:None)
        r=SessionControls((c,other));server,client=socket.socketpair()
        with patch.dict(os.environ,GR2_LAUNCHER_INPUT_FD=str(client.detach())):feed=Feed(r)
        self.addCleanup(server.close);self.addCleanup(feed.socket.close)
        return c,r,feed,server
    def test_fragmented_same_report_is_one_audio_interval_and_idle_partner_flushes(self):
        with patch('time.monotonic',return_value=100) as now:
            c,r,feed,s=self.setup_feed()
            def send(phase,ident,angle,stamp):
                x,y=c.geometry.overview_project(45*math.cos(angle),45*math.sin(angle))
                s.sendall((json.dumps(dict(type='touch_contact',event=[phase,ident,x,y],timestamp=stamp))+'\n').encode());feed.poll()
            send('down',1,0,10);send('down',2,2,10);c.audio.calls.clear()
            send('move',1,.04,10.008);self.assertFalse(any(k==11 for k,v in c.audio.calls));self.assertLessEqual(r.grip_wait(),.0021)
            now.return_value=100.001
            send('move',2,2.04,10.008)
            commands=[v for k,v in c.audio.calls if k==11];self.assertEqual(len(commands),1)
            self.assertAlmostEqual(commands[0],.04*86400/math.tau,places=7);self.assertAlmostEqual(c.audio.interval,.008)
            self.assertEqual(c.audio.source_time,10.008)
            send('move',1,.08,10.016);self.assertEqual(len([v for k,v in c.audio.calls if k==11]),1)
            now.return_value=100.0031;feed.poll()
            self.assertEqual(len([v for k,v in c.audio.calls if k==11]),2)
            self.assertAlmostEqual([v for k,v in c.audio.calls if k==11][-1],.02*86400/math.tau)
            self.assertEqual(c.audio.source_time,10.016)
            send('move',1,.12,10.024);self.assertIsNotNone(c.grip.pending)
            s.close()
            with self.assertRaises(RuntimeError):feed.poll()
            self.assertIsNone(c.grip);self.assertFalse(c.contacts);self.assertEqual(c.audio.calls[-1],(10,0))
    def test_settings_and_guide_send_distinct_launcher_led_messages(self):
        c,r,feed,s=self.setup_feed();feed.poll();s.recv(65536)
        def tap(name):
            for down in (True,False):r.message(dict(type='panel',event=['button',name,down],timestamp=10))
            feed.poll();return next(m['values'] for m in (json.loads(line) for line in s.recv(65536).splitlines()) if m['type']=='leds')
        leds=tap('SETTINGS');self.assertTrue(leds['SETTINGS']);self.assertFalse(leds['MAC'])
        r.message(dict(type='panel',event=['button','SHIFT',True]));leds=tap('MIX');self.assertTrue(leds['MIX']);self.assertFalse(leds['MAC']);self.assertFalse(leds['SETTINGS'])
        leds=tap('MIX');self.assertFalse(leds['MIX']);self.assertFalse(leds['MAC']);self.assertFalse(leds['SETTINGS'])

    def test_burst_drains_without_new_socket_activity_and_retains_partial_line(self):
        _,router,feed,server=self.setup_feed()
        messages=[dict(timestamp=10+i*.001,event=['move',i%5,i,123]) for i in range(99)]
        wire=b''.join(json.dumps(msg).encode()+b'\n' for msg in messages)
        received=[]
        with patch.object(router,'message',received.append):
            server.sendall(wire[:-5])
            for n in (32,64,96):
                self.assertTrue(feed.poll(limit=32))
                self.assertEqual(received,messages[:n])
            self.assertFalse(feed.poll(limit=32))
            self.assertEqual(received,messages[:-1])
            server.sendall(wire[-5:])
            self.assertFalse(feed.poll(limit=32))
            self.assertEqual(received,messages)
