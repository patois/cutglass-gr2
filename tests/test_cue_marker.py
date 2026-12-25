# SPDX-License-Identifier: MIT
from pathlib import Path
import sys,math,unittest
from types import SimpleNamespace
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from controls import Controls
from cue_marker import state,draw,FRAMES_PER_TURN
from test_controls import Audio

class NativeMetadata(Audio):
    def __init__(self):
        super().__init__();self.wave=SimpleNamespace(cue_valid=True,file_mode=0,file_epoch=1,cue_position=500,vinyl_head=500)
    def scopes(self,*args,**kwargs):return None,None,self.wave

class Tests(unittest.TestCase):
    def setUp(self):self.a=NativeMetadata();self.c=Controls(self.a,lambda _:None)
    def finger(self,ident,angle=0,radius=65):
        self.c.contacts[ident]=('disk',SimpleNamespace(angle=angle,grip_radius=radius,suspended=False),0,0)
    def test_locked_grip_places_ring_at_current_finger_after_movement_and_zoom(self):
        from deck_scene import geometries
        from session_controls import SessionControls
        c=self.c;c.radius_lock=True
        router=SessionControls([c,Controls(NativeMetadata(),lambda _:None)],scene_view=2)
        def scene():return geometries(router.controllers,0)[0]
        def touch(phase,ident,radius,stamp):
            point=scene().overview_project(0,-radius)
            router.message(dict(type='touch_contact',event=[phase,ident,*map(round,point)],
                                precise=point,timestamp=stamp))
        touch('down',1,110,1.)
        touch('move',1,75,1.01)
        c.activate('CUE')
        self.assertAlmostEqual(state(c)[1],75)
        self.assertAlmostEqual(c.contacts[1][1].grip_radius,110)
        touch('down',2,90,1.02)
        touch('up',1,75,1.03)
        c.activate('CUE')
        self.assertAlmostEqual(state(c)[1],90)
        self.assertAlmostEqual(c.contacts[2][1].grip_radius,110)
        c.combined_zoom=scene().overview_zoom*1.1
        router.refresh_scene_contacts()
        c.activate('CUE')
        angle,radius=state(c)
        point=scene().overview_project(radius*math.cos(angle),radius*math.sin(angle))
        for x,y in zip(point,c.contacts[2][2:]):self.assertAlmostEqual(x,y)
        self.assertAlmostEqual(c.contacts[2][1].grip_radius,110)

    def test_old_display_sample_cannot_remove_a_new_anchor(self):
        for mode in (0,1):
            self.a.wave.file_mode=mode
            self.c.file_deck=None
            self.finger(1,.4);self.c.activate('CUE')
            source=1 if mode else None
            new=(source,600,.8,78)
            def interleaved(*args,**kwargs):
                self.c.cue_markers[mode]=new
                return None,None,self.a.wave
            self.a.scopes=interleaved
            self.assertIsNone(state(self.c))
            self.assertIs(self.c.cue_markers[mode],new)
            del self.a.scopes
            self.a.wave.cue_position=self.a.wave.vinyl_head=600
            self.assertEqual(state(self.c),(.8,78))
            self.a.wave.cue_position=self.a.wave.vinyl_head=500

    def test_cue_actions_and_display_prefer_metadata_without_waveform_reads(self):
        self.a.wave_info=lambda:self.a.wave
        self.a.scopes=lambda *a,**kw:self.fail('Unexpected sample copy')
        self.finger(1,.5);self.c.activate('CUE')
        self.assertEqual(state(self.c),(.5,65))
        self.assertEqual(self.c.last_cue_action['cue'],500)

    def test_record_sets_cue_once_and_anchors_first_remaining_contact(self):
        self.finger(9,.7,65);self.finger(3,-1,90)
        self.c.button('REC',True);self.c.button('REC',False)
        self.assertEqual(self.a.calls,[(1,1)]);self.assertEqual(state(self.c),(.7,65))
        del self.c.contacts[9];self.c.activate('CUE')
        self.assertAlmostEqual(state(self.c)[0],math.tau-1);self.assertEqual(state(self.c)[1],90)
    def test_forward_reverse_wrap_and_recall_follow_source_not_display_rotation(self):
        self.finger(1,.4);self.c.activate('CUE')
        for turns in (-2.25,-.25,0,.25,2.25):
            self.a.wave.vinyl_head=500+turns*FRAMES_PER_TURN
            self.assertAlmostEqual(state(self.c)[0],(.4+turns*math.tau)%math.tau)
        self.a.wave.vinyl_head=500;self.assertAlmostEqual(state(self.c)[0],.4)
    def test_clear_and_expired_or_replaced_cue_hide_anchor(self):
        self.finger(1);self.c.activate('CUE');self.c.activate('CLEAR CUE');self.assertIsNone(state(self.c))
        for key,value in (('cue_valid',False),('cue_position',123)):
            self.a.wave.cue_valid=True;self.a.wave.cue_position=500;self.c.activate('CUE')
            setattr(self.a.wave,key,value);self.assertIsNone(state(self.c))
    def test_independent_modes_decks_and_cache_reset(self):
        self.finger(1,.2);self.c.activate('CUE');self.a.wave.file_mode=1
        self.c.file_deck=SimpleNamespace(playlist=object());self.finger(1,1.3);self.c.activate('CUE')
        self.a.wave.file_epoch+=1;self.assertAlmostEqual(state(self.c)[0],1.3)
        self.a.wave.file_mode=0;self.assertAlmostEqual(state(self.c)[0],.2)
        self.assertIsNone(state(Controls(NativeMetadata(),lambda _:None)))
        self.a.wave.file_mode=1;self.c.file_deck.playlist=object();self.assertIsNone(state(self.c))
    def test_no_contact_or_ambiguous_spindle_retains_normal_cue_action(self):
        for contact in (False,True):
            if contact:self.finger(1);self.c.contacts[1][1].suspended=True
            self.c.activate('CUE');self.assertIsNone(state(self.c));self.assertEqual(self.a.calls[-1],(1,1))
    def test_recall_cancels_active_grip_and_ignores_its_later_release(self):
        self.a.status=lambda:SimpleNamespace(playing=False,recording=False,cue_valid=True)
        self.finger(1);self.c.grip=SimpleNamespace(pending=object())
        self.c.activate('RECALL')
        self.assertEqual(self.a.calls,[(10,0),(15,1)]);self.assertIsNone(self.c.grip)
        self.assertEqual(self.c.contacts[1],('blocked',))
        self.c.touch(('up',1,500,300),10)
        self.assertEqual(self.a.calls,[(10,0),(15,1)])
    def test_invalid_recall_preserves_an_active_grip(self):
        self.finger(1);self.c.activate('RECALL')
        self.assertEqual(self.a.calls,[(15,1)]);self.assertEqual(self.c.contacts[1][0],'disk')
    def test_feedback_projects_exact_touch_radius(self):
        class Geometry:
            def overview_project(self,x,y):return x*2+10,y*3+20
        class Display:
            def line(self,points,color):self.points=points
        d=Display();draw(d,Geometry(),(math.pi/2,65),(255,255,255))
        self.assertAlmostEqual(sum(x for x,y in d.points[:-1])/16,10)
        self.assertAlmostEqual(sum(y for x,y in d.points[:-1])/16,215)

if __name__=='__main__':unittest.main()
