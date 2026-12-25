# SPDX-License-Identifier: MIT
"""Compare captured-motion routing with the preceding full-sync behavior."""
import math
from pathlib import Path
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from controls import Controls
from session_controls import SessionControls
from deck_scene import geometries,record_hit
from test_controls import Audio


class FullSyncRouter(SessionControls):
    def message(self,msg):
        event=msg.get('event',())
        owner=self.contact_owners.get(event[1]) if msg.get('type')=='touch_contact' and len(event)>1 else None
        captured=owner is not None and event[1] in self.scene_contacts
        super().message(msg)
        if captured:self.sync_shared(owner)
        elif msg.get('type')=='touch_contact' and event[1] in self.scene_contacts:
            self.sync_shared(self.contact_owners[event[1]])


class Tests(unittest.TestCase):
    def test_cached_contact_matches_fresh_projection_through_camera_and_spindle(self):
        class Trace(Audio):
            def drag(self,*args,**kwargs):self.calls.append((args,kwargs))
        for guard in (True,False):
            for lock in (True,False):
                a,b=[Controls(Trace(),lambda _:None) for _ in range(2)]
                for c in (a,b):
                    c.geometry.record_angle=guard;c.radius_lock=lock
                for i in range(130):
                    if i in (27,45,95):
                        for c in (a,b):
                            c.geometry.pan_x+=2
                            c.geometry.overview_zoom*=.95
                            if i==45:c.reanchor_camera_contacts()
                    phase='down' if i==0 else 'up' if i==129 else 'move'
                    radius=0 if i==49 else 90*math.cos(i*.083)
                    angle=i*.23
                    point=a.geometry.overview_project(radius*math.cos(angle),radius*math.sin(angle))
                    if i:b.contacts[1][1].projection_key=None
                    for c in (a,b):
                        c.touch((phase,1,*map(round,point)),10+i*.009,
                                point if i%4 else None,(1,1),geometry=c.geometry,record_only=True)
                    self.assertEqual(a.audio.calls,b.audio.calls)
                self.assertEqual(a.last_release,b.last_release)

    def test_tapping_an_inactive_record_does_not_republish_its_settings(self):
        from unittest.mock import patch
        controllers=[Controls(Audio(),lambda _:None) for _ in range(2)]
        router=SessionControls(controllers);router.choose_view(2)
        point=geometries(controllers,0)[1].overview_project(90,0)
        with patch.object(router,'sync_shared',wraps=router.sync_shared) as sync:
            for i,phase in enumerate(('down','move','up','down','cancel')):
                router.message(dict(type='touch_contact',event=[phase,7,*point],timestamp=10+i*.01))
            sync.assert_not_called()
        self.assertIn((10,1),controllers[1].audio.calls)
        self.assertIn((10,0),controllers[1].audio.calls)
        self.assertFalse(router.contacts)
        self.assertFalse(router.scene_contacts)
        self.assertEqual(router.selected,0)

    def test_motion_and_shared_edits_match_full_sync_with_five_contacts(self):
        for linked in (False,True):
            with self.subTest(linked=linked):
                routers=[]
                for cls in (SessionControls,FullSyncRouter):
                    controllers=[Controls(Audio(),lambda _:None) for _ in range(2)]
                    router=cls(controllers);router.choose_view(2)
                    for c in controllers:c.encoder_bank='UTILITY'
                    routers.append(router)
                stamp=10.;points={};owners={1:0,2:0,3:1,4:1,5:1}
                def send(kind,event,point=None):
                    nonlocal stamp
                    stamp+=.008
                    for r in routers:
                        msg=dict(type=kind,event=list(event),timestamp=stamp)
                        if point is not None:msg.update(precise=list(point),quantum=[1023/799,599/479])
                        r.message(msg)
                def button(name):
                    send('panel',['button',name,True]);send('panel',['button',name,False])
                def touch(phase,ident,angle):
                    g=geometries(routers[0].controllers,routers[0].selected)[owners[ident]]
                    point=g.overview_project(100*math.cos(angle),100*math.sin(angle))
                    self.assertTrue(record_hit(g,*point),(stamp,ident,point,g.__dict__))
                    send('touch_contact',[phase,ident,*map(round,point)],point);points[ident]=point
                def compare():
                    a,b=routers
                    self.assertEqual(a.selected,b.selected);self.assertEqual(a.contact_owners,b.contact_owners)
                    self.assertEqual({i:g.cache_key for i,g in a.scene_contacts.items()},
                                     {i:g.cache_key for i,g in b.scene_contacts.items()})
                    for x,y in zip(a.controllers,b.controllers):
                        self.assertEqual(x.audio.calls,y.audio.calls);self.assertEqual(x.values,y.values)
                        self.assertEqual(x.geometry.__dict__,y.geometry.__dict__)
                        for key in (*a.SHARED,'previous','applied','pickup','combined_zoom','combined_pan_x','combined_pan_y'):
                            self.assertEqual(getattr(x,key),getattr(y,key),key)
                        self.assertEqual({i:c[0] for i,c in x.contacts.items()},{i:c[0] for i,c in y.contacts.items()})
                        for ident,c in x.contacts.items():
                            if c[0]=='disk':
                                other=y.contacts[ident][1]
                                self.assertEqual(list(c[1].samples),list(other.samples))
                                self.assertEqual(c[1].travel,other.travel)
                if linked:button('EFX')
                for ident in owners:touch('down',ident,-1.3)
                self.assertEqual(len(routers[0].contacts),5)
                for step in range(160):
                    for ident in tuple(points):touch('move',ident,-1.3+.3*math.sin(step*.12+ident*.1))
                    if step in (25,70):send('panel',['turn','RIGHT3',1])
                    if step in (40,90):send('panel',['turn','RIGHT4',1])
                    if step in (45,95):
                        send('panel',['button','MIX',True]);button('FIL' if step==45 else 'WIN');send('panel',['button','MIX',False])
                    if step==60:
                        send('touch_contact',['down',99,100,20])
                        send('touch_contact',['move',99,100,10])
                        send('touch_contact',['up',99,100,10])
                    if step in (50,100):
                        for value in (32768,32000,24000,16000,8000,24,65476):
                            for r in routers:r.message(dict(type='analog',values={'2':value},timestamp=stamp))
                    if step in (110,130):
                        ident=1 if step==110 else 3
                        send('touch_contact',['up' if ident==1 else 'cancel',ident,*map(round,points.pop(ident))])
                    compare()
                for ident,point in points.items():send('touch_contact',['up',ident,*map(round,point)])
                compare();self.assertFalse(routers[0].contacts)
                for c in routers[0].controllers:
                    motion=[value for key,value in c.audio.calls if key==11]
                    self.assertGreater(len(motion),100)
                    self.assertTrue(any(v>0 for v in motion));self.assertTrue(any(v<0 for v in motion))
                for r in routers:
                    events=[(e['timestamp'],e['event']) for e in r.input_trace]
                    if r is routers[0]:expected=events
                    else:self.assertEqual(events,expected)
