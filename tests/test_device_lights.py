# SPDX-License-Identifier: MIT
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from device_lights import DeviceLights,LIGHT_RANGES
from controls import Controls
from session_controls import SessionControls
from geometry import SETTINGS_PAGES
from settings_ui import value
from test_controls import Audio

class Tests(unittest.TestCase):
    def reply(self,lights,values,errors=None,ident=None):
        lights.receive(dict(id=lights.sent if ident is None else ident,values=values,errors=errors or {}))
    def test_device_levels_are_queried_without_inventing_or_applying_a_default(self):
        lights=DeviceLights()
        self.assertEqual(lights.commands(),(dict(type='brightness',id=1,values={}),))
        self.reply(lights,dict(screen_brightness=71/255,led_brightness=.062745))
        self.assertFalse(lights.saved);self.assertEqual(lights.commands(),())
        self.assertAlmostEqual(lights.values['screen_brightness'],71/255)
    def test_saved_settings_wait_for_capabilities_and_old_replies_cannot_undo_new_edits(self):
        lights=DeviceLights();lights.restore(dict(screen_brightness=.2,led_brightness=float('nan')))
        lights.commands();self.reply(lights,dict(screen_brightness=.3))
        self.assertEqual(lights.commands()[0]['values'],dict(screen_brightness=.2))
        lights.change('screen_brightness',.7)
        self.reply(lights,dict(screen_brightness=.2));self.assertEqual(lights.values['screen_brightness'],.7)
        lights.commands();self.reply(lights,dict(screen_brightness=.2),ident=2)
        self.assertEqual(lights.values['screen_brightness'],.7)
        self.reply(lights,dict(screen_brightness=.698));self.assertEqual(lights.saved,dict(screen_brightness=.698))
        lights.change('screen_brightness',.5);lights.commands()
        self.reply(lights,dict(screen_brightness=.698),dict(screen_brightness='Write failed'))
        self.assertEqual(lights.values['screen_brightness'],.698);self.assertFalse(lights.saved)
    def test_brightness_is_global_settings_only_and_never_sent_to_the_audio_engine(self):
        controllers=[Controls(Audio(),lambda _:None) for _ in range(2)];router=SessionControls(controllers)
        c=router.current;c.change_view(2);c.settings_category(SETTINGS_PAGES.index('TOOLS'))
        c.focus='screen_brightness';c.settings_level='EDIT'
        self.assertEqual(value(c,c.focus),'NOT AVAILABLE')
        self.assertFalse(router.lights.pending)
        router.lights.commands();router.message(dict(type='brightness',id=1,values=dict(screen_brightness=.3,led_brightness=.1)))
        for control in controllers:control.audio.calls.clear()
        c.turn('OP',-1,11);router.sync_shared(0)
        self.assertGreater(c.values['screen_brightness'],.3)
        self.assertEqual(controllers[1].values['screen_brightness'],c.values['screen_brightness'])
        self.assertTrue(router.lights.pending)
        self.assertTrue(all(not control.audio.calls for control in controllers))
        c.change_view(0);self.assertEqual(c.focus,'pitch')
        pending=dict(router.lights.pending);c.focus='screen_brightness';c.turn('OP',-1,12)
        self.assertEqual(router.lights.pending,pending)

    def test_failed_capability_query_does_not_lock_out_edits_and_retries_are_bounded(self):
        lights=DeviceLights();lights.commands(now=0)
        self.reply(lights,dict(screen_brightness=.3),dict(led_brightness='Temporary read failure'))
        self.assertEqual(lights.commands(now=1),())
        self.assertEqual(lights.commands(now=2)[0]['values'],{})
        self.assertTrue(lights.change('led_brightness',.4))
        self.assertEqual(lights.commands(now=2.1)[0]['values'],dict(led_brightness=.4))
        self.reply(lights,dict(screen_brightness=.3,led_brightness=.4))
        self.assertFalse(lights.errors);self.assertEqual(lights.saved['led_brightness'],.4)
        self.reply(lights,dict(screen_brightness=.3),dict(led_brightness='Temporary read failure'))
        self.assertEqual(lights.values['led_brightness'],.4)
        self.assertTrue(lights.change('led_brightness',.5))

    def test_lost_reply_is_requeried_and_missing_saved_capability_is_not_written(self):
        lights=DeviceLights();lights.restore(dict(led_brightness=.8));lights.commands(now=0)
        self.assertEqual(lights.commands(now=1),());self.assertEqual(lights.commands(now=2)[0]['values'],{})
        self.reply(lights,dict(screen_brightness=.3))
        self.assertFalse(lights.pending);self.assertIn('led_brightness',lights.errors)
        lights.commands(now=4);self.reply(lights,dict(screen_brightness=.3,led_brightness=.2))
        self.assertEqual(lights.commands(now=4.1)[0]['values'],dict(led_brightness=.8))

    def test_existing_feed_queries_and_delivers_brightness_without_changing_led_protocol(self):
        import json,os,socket
        from unittest.mock import patch
        from controls import Feed
        router=SessionControls([Controls(Audio(),lambda _:None) for _ in range(2)])
        server,client=socket.socketpair()
        with patch.dict(os.environ,GR2_LAUNCHER_INPUT_FD=str(client.detach())):feed=Feed(router)
        try:
            feed.poll();messages=[json.loads(line) for line in server.recv(65536).splitlines()]
            self.assertTrue(any(m['type']=='leds' for m in messages))
            request=next(m for m in messages if m['type']=='brightness');self.assertEqual(request['values'],{})
            server.sendall((json.dumps(dict(type='brightness',id=request['id'],values=dict(screen_brightness=.3)))+'\n').encode())
            feed.poll();self.assertEqual(router.current.values['screen_brightness'],.3)
            router.current.change_view(2);router.current.set('screen_brightness',.8)
            feed.poll();messages=[json.loads(line) for line in server.recv(65536).splitlines()]
            request=next(m for m in messages if m['type']=='brightness')
            self.assertEqual(request['values'],dict(screen_brightness=.8))
        finally:feed.socket.close();server.close()
