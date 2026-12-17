# SPDX-License-Identifier: MIT
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from screen_saver_visuals import Life,SaverVisuals,bounce
from screen_saver import TYPES,DIM_LEDS
from saver_lighting import SaverLighting
from controls import Controls
from settings_scope import snapshot,hydrate
from test_controls import Audio

class Drawing:
    def __init__(self):self.rects=[];self.blits=[];self.saver_records=object();self.saver_reflection=object()
    def rect(self,*args):self.rects.append(args)
    def blit(self,*args,**kwargs):self.blits.append((args,kwargs))

class Tests(unittest.TestCase):
    def test_types_and_led_choices_are_shared_validated_preferences(self):
        c=Controls(Audio(),lambda _:None)
        self.assertEqual(TYPES,('BLANK','BOUNCING VINYL','GAME OF LIFE'))
        self.assertEqual(DIM_LEDS,('DISABLED','OFF','LOW INTENSITY','MEDIUM INTENSITY'))
        for kind in TYPES:
            for leds in DIM_LEDS:
                c.restore(dict(screen_saver_type=kind,screen_saver_leds=leds))
                other=Controls(Audio(),lambda _:None);other.restore(hydrate({},snapshot(c)))
                self.assertEqual((other.screen_saver_type,other.screen_saver_leds),(kind,leds))
        c.restore(dict(screen_saver_type='unknown',screen_saver_leds=True))
        self.assertEqual((c.screen_saver_type,c.screen_saver_leds),('BLANK','DISABLED'))
        for key,choices in (('screen_saver_type',TYPES),('screen_saver_leds',DIM_LEDS)):
            c.change_view(2)
            for choice in choices:
                self.assertEqual(getattr(c,key),choice);c.setting(key)
            self.assertEqual(getattr(c,key),choices[0])
            c.edit_setting('OP',key,-1,None);self.assertEqual(getattr(c,key),choices[-1])
    def test_life_conway_survival_birth_oscillation_and_toroidal_glider(self):
        life=Life(8,8,seed=1);life.cells=frozenset((3+8*2,3+8*3,3+8*4));life.history.clear();life.history.append(life.cells)
        self.assertFalse(life.step());self.assertEqual(life.cells,frozenset((2+8*3,3+8*3,4+8*3)))
        self.assertTrue(life.step());self.assertEqual(life.cells,frozenset((3+8*2,3+8*3,3+8*4)))
        glider={(7,6),(0,7),(6,0),(7,0),(0,0)};life.cells=frozenset(x+y*8 for x,y in glider);life.history.clear()
        for _ in range(4):life.step()
        self.assertEqual(life.cells,frozenset((x+1)%8+((y+1)%8)*8 for x,y in glider))
    def test_bounce_has_continuous_edges_bounded_position_and_faster_speed(self):
        self.assertAlmostEqual(bounce(400,66,1,800)-bounce(400,66,0,800),66)
        hit=400/66
        self.assertAlmostEqual(bounce(400,66,hit-.01,800),bounce(400,66,hit+.01,800))
        for elapsed in range(0,20000,17):self.assertTrue(0<=bounce(400,66,elapsed,800)<=800)
    def test_blank_and_vinyl_reuse_existing_pixels_without_allocating_textures(self):
        c=Controls(Audio(),lambda _:None);v=SaverVisuals();d=Drawing()
        for kind in ('BLANK',):
            c.screen_saver_type=kind;v.draw(d,c,0);self.assertEqual(d.rects[-1],(0,0,1024,600,(0,0,0)));self.assertFalse(d.blits)
        c.screen_saver_type='BOUNCING VINYL'
        with patch('screen_saver_visuals.random.randrange',return_value=0):v.draw(d,c,10);v.draw(d,c,12)
        args,kw=d.blits[-2];self.assertIs(args[0],d.saver_records);self.assertEqual(args[3:5],(224,224))
        self.assertEqual(v.position,(532,272));self.assertEqual(kw['angle'],36)
        light,light_kw=d.blits[-1];self.assertIs(light[0],d.saver_reflection)
        self.assertEqual(light[1:5],args[1:5]);self.assertLess(abs(light_kw['angle']),2.6)
        self.assertNotEqual(light_kw['angle'],kw['angle'])
        self.assertEqual(kw['source'],(0,0,512,512))
        v.reset();self.assertEqual(v.state(),dict(type=None))
    def test_life_is_bounded_reseeds_repetition_and_never_catches_up_in_bursts(self):
        c=Controls(Audio(),lambda _:None);c.screen_saver_type='GAME OF LIFE';v=SaverVisuals();d=Drawing();v.draw(d,c,0)
        v.life.cells=frozenset((3+128*3,4+128*3,3+128*4,4+128*4));v.life.history.clear();v.life.history.append(v.life.cells)
        v.draw(d,c,.25);self.assertEqual(v.life.generation,1);self.assertEqual(v.restart_at,3.25)
        v.draw(d,c,3.24);self.assertEqual(v.life.generation,1)
        v.draw(d,c,3.25);self.assertEqual((v.life.generation,v.life.reseeds),(0,2))
        v.draw(d,c,10);self.assertEqual(v.life.generation,1)
        for x,y,w,h,color in d.rects:
            self.assertTrue(0<=x and 0<=y and x+w<=1024 and y+h<=600)
    def test_lighting_protocol_leases_switches_and_ignores_stale_replies(self):
        client=SaverLighting();self.assertEqual(client.commands(False,'DISABLED',0,True,now=0),())
        self.assertEqual(client.commands(True,'OFF',0,False,now=1),());self.assertIn('Update launcher',client.error)
        first=client.commands(True,'OFF',0,True,now=2)[0]
        self.assertEqual(first['type'],'screen_saver');self.assertNotIn('display_off',first);self.assertEqual(first['dim_leds'],'OFF')
        self.assertFalse(client.commands(True,'OFF',0,True,now=2.5))
        second=client.commands(True,'OFF',0,True,now=3)[0]
        client.receive(dict(id=first['id'],active=True),now=3);self.assertFalse(client.active)
        client.receive(dict(id=second['id'],active=True,values=dict(screen_brightness=0)),now=3);self.assertTrue(client.active)
        wake=client.commands(False,'OFF',3,True,now=3.1)[0];self.assertFalse(wake['active'])
        client.receive(dict(id=wake['id'],active=False),now=3.2);self.assertFalse(client.active)
        self.assertFalse(client.commands(False,'DISABLED',3,True,now=10))

    def test_vinyl_selects_all_three_designs_independently_of_decks_and_light(self):
        from saver_art import light_angle
        c=Controls(Audio(),lambda _:None);c.screen_saver_type='BOUNCING VINYL';v=SaverVisuals();d=Drawing()
        with patch('screen_saver_visuals.random.randrange',side_effect=(2,0)) as choose:
            v.draw(d,c,0,session=1);first_source=d.blits[-2][1]['source']
            self.assertEqual(v.state()['design'],3)
            c.theme='NOIR';c.black_vinyl=True
            v.draw(d,c,1,session=1);self.assertEqual(v.state()['angle_degrees'],198)
            self.assertEqual(v.state()['design'],3);self.assertEqual(choose.call_count,1)
            v.draw(d,c,60/33,session=1);self.assertAlmostEqual((v.angle+180)%360-180,0,places=8)
            v.draw(d,c,10,session=2);self.assertEqual(v.state()['design'],1);self.assertEqual(choose.call_count,2)
            choose.assert_called_with(3)
            self.assertNotEqual(d.blits[-2][1]['source'],first_source)
        for step in range(1000):
            t=step*.1;self.assertLessEqual(abs(light_angle(t)),2.6)
            self.assertLessEqual(abs(light_angle(t+.1)-light_angle(t)),.055)

    def test_leds_off_label_is_distinct_from_disabled_and_preserves_saved_enum(self):
        from settings_ui import value
        c=Controls(Audio(),lambda _:None)
        self.assertEqual(value(c,'screen_saver_leds'),'DISABLED')
        c.screen_saver_leds='OFF';self.assertEqual(value(c,'screen_saver_leds'),'LEDS OFF')
        restored=Controls(Audio(),lambda _:None);restored.restore(hydrate({},snapshot(c)))
        self.assertEqual(restored.screen_saver_leds,'OFF');self.assertEqual(value(restored,'screen_saver_leds'),'LEDS OFF')
