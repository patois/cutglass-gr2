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
    def test_local_reader_distinguishes_idle_data_disconnect_and_closed_descriptor(self):
        from controls import ready_reader
        import ctypes as C
        import errno
        _,_,feed,server=self.setup_feed()
        stream=feed.socket
        with patch.object(sys,'platform','linux'):
            read=ready_reader(stream)
            with patch.object(C,'PyDLL',side_effect=OSError):
                self.assertIsNone(ready_reader(stream))
        with socket.socket(socket.AF_INET,socket.SOCK_STREAM) as other:
            self.assertIsNone(ready_reader(other))
        self.assertIsNotNone(read)
        self.assertIsNone(read(stream))
        server.sendall(b'first\x00report')
        first=read(stream)
        server.sendall(b'new')
        self.assertEqual(read(stream),b'new')
        self.assertEqual(first,b'first\x00report')
        self.assertIsNone(read(stream))
        server.close()
        self.assertEqual(read(stream),b'')
        stream.close()
        with self.assertRaises(OSError) as exc:read(stream)
        self.assertEqual(exc.exception.errno,errno.EBADF)

    def test_local_reader_handles_interruption_and_resets_on_io_failure(self):
        from controls import ready_reader
        from unittest.mock import Mock
        import ctypes as C
        import errno
        _,router,feed,server=self.setup_feed()
        library=Mock()
        library.recv.return_value=-1
        with patch.object(sys,'platform','linux'),patch.object(C,'PyDLL',return_value=library) as loader:
            feed.read_ready=ready_reader(feed.socket)
            loader.assert_called_once_with(None,use_errno=True)
        server.sendall(b'{"seq":1}\n')
        with patch.object(C,'get_errno',return_value=errno.EINTR),patch.object(router,'message') as dispatch:
            feed.poll()
            dispatch.assert_called_once_with({'seq':1})
        self.assertEqual(library.recv.call_args.args[-1],socket.MSG_DONTWAIT)
        with patch.object(C,'get_errno',return_value=errno.EIO),patch.object(router,'reset_input') as reset:
            with self.assertRaisesRegex(RuntimeError,'disconnected'):feed.poll()
            reset.assert_called_once()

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
    def test_pending_report_keeps_its_time_when_a_new_finger_joins(self):
        with patch('time.monotonic',return_value=100) as now:
            c,r,feed,s=self.setup_feed()
            def send(phase,ident,angle,stamp):
                x,y=c.geometry.overview_project(45*math.cos(angle),45*math.sin(angle))
                s.sendall((json.dumps(dict(type='touch_contact',event=[phase,ident,x,y],timestamp=stamp))+'\n').encode())
                feed.poll()
            send('down',1,0,10);send('down',2,2,10)
            send('move',1,.04,10.008)
            now.return_value=100.001
            send('down',3,3,10.009)
            self.assertFalse(any(k==11 for k,v in c.audio.calls))
            now.return_value=100.003
            feed.poll()
            self.assertEqual(c.audio.source_time,10.008)
            self.assertAlmostEqual(c.audio.interval,.008)
            self.assertAlmostEqual(sum(v for k,v in c.audio.calls if k==11),.02*86400/math.tau)
            self.assertIsNone(c.grip.pending)
            self.assertEqual(len(c.record_members()),3)

    def test_bad_packet_releases_held_record_and_next_press_still_works(self):
        c,r,feed,s=self.setup_feed()
        x,y=c.geometry.overview_project(45,0)
        def down(ident):
            return json.dumps(dict(type='touch_contact',event=['down',ident,x,y],timestamp=10)).encode()+b'\n'
        for bad in (b'{"type":"analog","values":'+b'['*2000+b']'*2000+b'}',b'{"type":"analog","values":[]}',
                    b'{"type":"analog","values":{"2":1e999}}',
                    b'{"type":"touch_contact","event":["lost",1,0,90]}',
                    b'{"type":"touch_contact","event":["move",1,NaN,90]}',
                    b'{"type":"touch_contact","event":["move",1,0,90],"timestamp":'+b'9'*400+b'}'):
            with self.subTest(packet=bad[:36]):
                s.sendall(down(1));feed.poll()
                self.assertIn(1,c.contacts);c.audio.calls.clear()
                s.sendall(bad+b'\n'+down(2));feed.poll()
                self.assertEqual(list(c.contacts),[2])
                self.assertEqual(list(r.contact_owners),[2])
                self.assertEqual([v for k,v in c.audio.calls if k==10],[0,1])
                self.assertFalse(any(k==11 for k,v in c.audio.calls))
                r.reset_input()

    def test_blocked_lighting_preserves_partial_line_and_coalesces_new_state(self):
        c,r,feed,s=self.setup_feed()
        sent=bytearray()
        stream=feed.socket
        class Writer:
            room=7
            def recv(self,count):return stream.recv(count)
            def send(self,data):
                if not self.room:raise BlockingIOError
                count=min(self.room,len(data))
                sent.extend(data[:count]);self.room-=count
                return count
        writer=Writer()
        with patch.object(feed,'socket',writer):
            r.lights.saver_supported=True
            feed.update_leds()
            tail=feed.output
            self.assertTrue(tail)
            self.assertEqual(len(sent),7)
            for i in range(1000):
                r.lights.change('screen_brightness',.5+i%2*.2)
                feed.update_leds()
            self.assertIs(feed.output,tail)
            self.assertEqual(r.lights.sent,1)
            s.sendall(b'{"type":"panel","event":["button","SHIFT",true],"timestamp":10}\n')
            feed.poll()
            self.assertTrue(c.shift)
            self.assertIs(feed.output,tail)
            writer.room=5
            feed.update_leds()
            self.assertEqual(feed.output,tail[5:])
            writer.room=65536
            feed.update_leds()
            self.assertFalse(feed.output)
            self.assertTrue(sent.endswith(b'\n'))
            messages=list(map(json.loads,sent.splitlines()))
            self.assertEqual([m['values'] for m in messages if m['type']=='brightness'],[{},dict(screen_brightness=.7)])
            self.assertEqual([m['values']['SHIFT'] for m in messages if m['type']=='leds'],[False,True])

    def test_settings_and_guide_send_distinct_launcher_led_messages(self):
        c,r,feed,s=self.setup_feed();feed.poll();s.recv(65536)
        def tap(name):
            for down in (True,False):r.message(dict(type='panel',event=['button',name,down],timestamp=10))
            feed.poll();return next(m['values'] for m in (json.loads(line) for line in s.recv(65536).splitlines()) if m['type']=='leds')
        leds=tap('SETTINGS');self.assertTrue(leds['SETTINGS']);self.assertFalse(leds['MAC'])
        r.message(dict(type='panel',event=['button','SHIFT',True]));leds=tap('MIX');self.assertTrue(leds['MIX']);self.assertFalse(leds['MAC']);self.assertFalse(leds['SETTINGS'])
        leds=tap('MIX');self.assertFalse(leds['MIX']);self.assertFalse(leds['MAC']);self.assertFalse(leds['SETTINGS'])

    def test_touch_and_due_grip_precede_panel_read_and_leds_reflect_same_batch(self):
        c,r,feed,s=self.setup_feed()
        order=[]
        panel=c.audio.status
        def read():
            order.append('panel')
            return panel()
        with patch.object(c.audio,'panel_status',read,create=True),patch.object(r,'flush_grips',lambda:order.append('flush')):
            x,y=c.geometry.overview_project(45,0)
            messages=[dict(type='touch_contact',event=['down',1,x,y],timestamp=10),
                      dict(type='panel',event=['button','SHIFT',True],timestamp=10.01)]
            s.sendall(b''.join(json.dumps(m).encode()+b'\n' for m in messages))
            self.assertTrue(feed.poll(limit=1))
            self.assertIn(1,c.contacts)
            self.assertEqual(order,[])
            self.assertEqual(feed.lights_seconds,0.)
            self.assertFalse(feed.poll(limit=1))
            self.assertEqual(order,['flush','panel'])
            s.settimeout(.2)
            values=next(m['values'] for m in map(json.loads,s.recv(65536).splitlines()) if m['type']=='leds')
            self.assertTrue(values['SHIFT'])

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

    def test_compact_decoder_requires_one_complete_message_and_keeps_source_times(self):
        _,router,feed,server=self.setup_feed()
        received=[]
        rows=[dict(type='touch_contact',event=['move',i%5,100+i,312],precise=[100.5+i,312.25],
                   quantum=[.25,.25],timestamp=10000.+i*.001) for i in range(110)]
        rows[10]['label']='白'
        wire=[];expected=[]
        for i,row in enumerate(rows):
            encoded=json.dumps(row,ensure_ascii=False,separators=(',',':')).encode()
            if i%11==0:
                for junk in (b'{}',b'false',b'\x00',b'\xc2\xa0',b'\xff'):
                    wire.append(encoded+junk);expected.append('reset')
            wire.append((b' ' if i%7==0 else b'')+encoded+(b' \t\r' if i%3==0 else b''))
            expected.append(row)
        data=b'\n'.join(wire)+b'\n'
        split=data.index('白'.encode())+1
        with patch.object(router,'message',received.append),patch.object(router,'reset_input',lambda:received.append('reset')):
            for packet in (data[:split],data[split:]):
                for start in range(0,len(packet),6000):
                    server.sendall(packet[start:start+6000])
                    while feed.poll(32):pass
        self.assertEqual(received,expected)

    def test_profile_separates_nonblocking_reads_decode_and_dispatch_only_during_tests(self):
        _,router,feed,server=self.setup_feed()
        stream=feed.socket;decode=feed.decode_object
        clock=[0];received=[]
        class Reader:
            def recv(self,n):
                clock[0]+=1
                return stream.recv(n)
        def unpack(line):
            clock[0]+=2
            return decode(line)
        def dispatch(msg):
            clock[0]+=4;received.append(msg['seq'])
        def lights():clock[0]+=8
        with patch.object(feed,'socket',Reader()),patch.object(feed,'decode_object',unpack), \
                patch.object(router,'message',dispatch),patch.object(feed,'update_leds',lights), \
                patch('controls.time.perf_counter',side_effect=lambda:clock[0]):
            server.sendall(b'{"seq":1}\n{"seq":2}\n{"seq":')
            self.assertTrue(feed.poll(1))
            self.assertEqual((feed.message_count,feed.read_seconds,feed.decode_seconds,
                              feed.handler_seconds,feed.lights_seconds),(1,1,2,4,0))
            feed.poll(32)
            self.assertEqual((feed.message_count,feed.read_seconds,feed.decode_seconds,
                              feed.handler_seconds,feed.lights_seconds),(1,1,2,4,8))
            feed.poll(32,readable=False)
            self.assertEqual((feed.message_count,feed.read_seconds,feed.decode_seconds,
                              feed.handler_seconds,feed.lights_seconds),(0,0,0,0,8))
            router.input_trace=None
            server.sendall(b'3}\n')
            with patch('controls.time.perf_counter',side_effect=AssertionError('profiling outside test')):
                feed.poll(32)
        self.assertEqual(received,[1,2,3])

    def test_reads_and_decode_outside_frame_lock_dispatch_and_loss_inside(self):
        import threading
        from unittest.mock import Mock
        _,router,feed,server=self.setup_feed()
        lock=threading.Lock()
        received=[]
        def locked(value):
            self.assertTrue(lock.locked())
            received.append(value)
        def outside(fn,*args):
            self.assertFalse(lock.locked())
            return fn(*args)
        stream=feed.socket
        proxy=Mock(wraps=stream)
        proxy.recv.side_effect=lambda n:outside(stream.recv,n)
        decode=json.loads;compact=feed.decode_object
        with patch.object(feed,'decode_object',lambda line:outside(compact,line)), \
                patch.object(feed,'socket',proxy),patch('controls.json.loads',lambda line:outside(decode,line)), \
                patch.object(router,'message',locked),patch.object(router,'reset_input',lambda:locked('loss')), \
                patch.object(router,'flush_grips',lambda:locked('flush')),patch.object(feed,'update_leds',lambda:locked('LED')):
            feed.poll(event_lock=lock,readable=False)
            proxy.recv.assert_not_called()
            self.assertEqual(received,['flush','LED'])
            received.clear()
            server.sendall(b'{"seq":1}\nnull\n{bad}\n{"seq":2}\n{"seq":')
            self.assertTrue(feed.poll(2,event_lock=lock))
            self.assertEqual(received,[{'seq':1},'loss'])
            self.assertFalse(feed.poll(2,event_lock=lock))
            self.assertEqual(received[-4:],['loss',{'seq':2},'flush','LED'])
            server.sendall(b'3}\n')
            feed.poll(event_lock=lock)
            self.assertEqual(received[-3:],[{'seq':3},'flush','LED'])
            server.close()
            with self.assertRaises(RuntimeError):feed.poll(event_lock=lock)
            self.assertEqual(received[-1],'loss')
        self.assertFalse(lock.locked())
