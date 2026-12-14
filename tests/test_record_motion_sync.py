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
        moving=(owner is not None and event[0]=='move' and event[1] in self.scene_contacts
                and self.controllers[owner].contacts.get(event[1],('',))[0]=='disk')
        super().message(msg)
        if moving:self.sync_shared(owner)


class Tests(unittest.TestCase):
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
                        send('panel',['button','SHIFT',True]);button('FIL' if step==45 else 'WIN');send('panel',['button','SHIFT',False])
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
