# SPDX-License-Identifier: MIT
from pathlib import Path
import sys
import math
import textwrap
import unittest
from contextlib import nullcontext
from types import SimpleNamespace
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from control_guide import controls,context,draw,CLOSE,SHIFT_LAYER,NAVIGATE,LIVE_CONTROLS,colors
from control_guide import knob,knob_geometry,ring
from controls import Controls,TOP,RIGHT
from session_controls import SessionControls
from geometry import inside
from palette import THEMES
from test_controls import Audio

class Drawing:
    def __init__(self):self.words=[]
    def rect(self,*args):pass
    def opacity(self,amount):return nullcontext()
    def alpha_rect(self,*args):pass
    def line(self,*args):pass
    def text(self,x,y,text,color,scale=2):
        self.words.append(text)
        assert 0<=x and x+len(text)*6*scale<=1024,(x,text,scale)
        assert 0<=y and y+7*scale<=600,(y,text,scale)

class Tests(unittest.TestCase):
    def test_partial_mix_change_keeps_guide_chrome_and_unrelated_detail(self):
        from menu_transition import guide_signature
        self.open()
        c=self.r.current
        c.guide_selected='WIN'
        before=guide_signature(c)
        c.values['mix']=.37
        d=Drawing()
        draw(d,c,previous_frame=before)
        self.assertEqual(d.words,['DECK 1','DECK 2','CROSSFADE / D1 63 / D2 37'])
        before=guide_signature(c)
        c.guide_shift=True
        draw(d,c,previous_frame=before)
        self.assertIn('SHIFT SHOWN',d.words)
        self.assertTrue(any(word.startswith('WIN / ') for word in d.words))
        self.assertNotIn('CLOSE',d.words)

    def test_cached_knobs_preserve_original_integer_draw_commands(self):
        class Commands:
            def __init__(self):self.commands=[];self.calls=0
            def rect(self,x,y,w,h,color):self.commands.append(('rect',tuple(map(int,(x,y,w,h))),color))
            def line(self,points,color):self.commands.append(('line',tuple((int(x),int(y)) for x,y in points),color))
        class Native(Commands):
            def native_rects(self,rows,count,color):
                self.calls+=1
                for r in rows[:count]:self.rect(r.x,r.y,r.w,r.h,color)
            def native_line(self,points,count,color):
                self.calls+=1;self.line(tuple((p.x,p.y) for p in points[:count]),color)
        positions=[(item.rect[0]+item.rect[2]/2,item.rect[1]+23) for item in controls(self.r.current) if item.kind=='encoder']
        for theme in THEMES:
            for deck in (0,1):
                p=colors(theme,deck)
                for x,y in positions:
                    for selected in (False,True):
                        original=Commands()
                        for radius,color in ((19,p['edge']),(16,p['metal']),(12,p['cap'])):
                            for yy in range(-radius,radius+1):
                                width=int(math.sqrt(max(0,radius*radius-yy*yy)))
                                original.rect(x-width,y+yy,width*2+1,1,color)
                        for i in range(12):
                            a=i*math.tau/12
                            original.line(((x+16*math.cos(a),y+16*math.sin(a)),(x+19*math.cos(a),y+19*math.sin(a))),p['background'])
                        original.line(((x,y-6),(x,y-15)),p['accent'] if selected else p['pointer'])
                        if selected:original.line(tuple((x+xx,y+yy) for xx,yy in ring(22)),p['accent'])
                        for target in (Commands(),Native()):
                            knob(target,x,y,selected,p)
                            self.assertEqual(target.commands,original.commands)
                            if isinstance(target,Native):self.assertEqual(target.calls,17 if selected else 16)
                        self.assertIs(knob_geometry(x,y),knob_geometry(x,y))
        self.assertLessEqual(knob_geometry.cache_info().currsize,32)

    def test_modal_panel_map_tracks_the_actual_right_bank(self):
        from control_guide import panel_help
        from cutglass import draw_overlays
        from palette import deck_palette
        c=self.r.current
        for bank in ('DJ EQ','UTILITY'):
            if c.encoder_bank!=bank:
                self.button('PEQ',True);self.button('PEQ',False)
            self.assertEqual(c.encoder_bank,bank)
            for view in (2,3):
                c.change_view(view);c.help=True
                d=Drawing();draw_overlays(d,c,deck_palette(c.theme,0))
                words=' '.join(d.words)
                self.assertIn('FX: CAMERA LINK',words)
                self.assertIn('EQ: TOGGLE EQ / UTILITY',words)
                self.assertNotIn('GAIN/FREE',words)
                if bank=='DJ EQ':
                    self.assertIn('D1 LEFT / D2 RIGHT',words)
                    self.assertIn('HIGH MID LOW TRIM / SHIFT: FINE',words)
                else:
                    self.assertIn('PHONES/CURVE PAN/ZOOM SCOPE OPACITY/SLIP',words)
                    self.assertIn('RIGHT1 UNUSED / PAN Y / FINE',words)
                if view==3:
                    self.assertIn('REC SELECTS FILE',words)
                    self.assertIn('PRESET LOADS / SHIFT+PRESET APPENDS',words)
                    self.assertIn('SAME BOOKMARK AND ACTION',words)
                self.assertEqual(len(panel_help(c)),12)
                self.assertTrue(all(104+len(line)*12<=946 for line in panel_help(c)))

    def setUp(self):
        self.c=[Controls(Audio(),lambda _:None) for _ in range(2)]
        self.r=SessionControls(self.c)
    def button(self,name,down):self.r.message(dict(type='panel',event=['button',name,down],timestamp=10))
    def open(self):
        self.button('SHIFT',True);self.button('MIX',True)
        self.button('SHIFT',False);self.button('MIX',False)
        self.assertTrue(self.r.current.help)
    def tap(self,rect,ident=1,cancel=False,end=None):
        x,y,w,h=rect;point=x+w/2,y+h/2
        for phase,p in (('down',point),('cancel' if cancel else 'up',end or point)):
            self.r.message(dict(type='touch_contact',event=[phase,ident,*p],timestamp=10))
    def item(self,ident):return next(item for item in controls(self.r.current) if item.ident==ident)
    def test_short_file_suggests_manual_tapping(self):
        self.open()
        self.r.current.tempo_hint='TOO SHORT'
        item=self.item('BPM')
        self.assertEqual(item.value,'AUTO TOO SHORT')
        self.assertIn('four seconds',item.detail)
        self.assertIn('USE TAPPED BPM',item.detail)

    def test_missing_tempo_explains_the_waveform_and_yields_to_a_reading(self):
        from tempo_ui import AUTO_HELP
        from control_guide import AUTO_TIPS
        self.open();c=self.r.current
        self.assertEqual(set(AUTO_TIPS),set(AUTO_HELP))
        for hint,detail in AUTO_TIPS.items():
            c.tempo_hint=hint
            self.assertEqual(self.item('BPM').detail,detail)
            self.assertLessEqual(len(textwrap.wrap(detail,56)),4)
        self.assertIn('NO FEED',AUTO_TIPS['CHECK INPUT'])
        self.assertIn('NO BPM',AUTO_TIPS['NO ESTIMATE'])
        c.beat_values=((120.,1.),(122.,1.))
        c.tempo_hint='SCANNING'
        self.assertIn('early estimate',self.item('BPM').detail)
        c.tempo_hint=''
        self.assertIn('USE AUTO',self.item('BPM').detail)

    def test_all_physical_controls_have_typed_shapes_and_context_specific_labels(self):
        expected={'WIN','FIL','MIX','ENV','MOD','EFX','PEQ','MAC','SHIFT','REC','PLAY','PRESET','SETTINGS','PHONES','MASTER','FADER','OP','BPM'}
        expected|={'TOP'+str(i) for i in range(1,6)}|{'RIGHT'+str(i) for i in range(1,9)}
        for view in (0,1,2):
            self.r.choose_view(view)
            for file in (False,True):
                self.r.current.file_info['mode']=file
                items=controls(self.r.current)
                self.assertEqual({item.ident for item in items},expected)
                self.assertEqual(len(items),len(expected))
                self.assertEqual(self.item('WIN').label,'DECK1')
                self.assertEqual(self.item('FIL').label,'DECK2')
                self.assertEqual(self.item('FADER').kind,'fader')
                self.assertEqual(self.item('OP').label,'TRACK' if file else 'LIVE/FILE')
                self.assertEqual(self.item('OP').shifted,'INPUT')
                for item in items:
                    self.assertTrue(item.detail);self.assertTrue(item.shift_detail)
                    x,y,w,h=item.rect;self.assertTrue(0<=x<x+w<=1024 and 0<=y<y+h<=600)
                self.assertIn('FILE' if file else 'LIVE',context(self.r.current))
                self.assertEqual(self.item('WIN').shifted,'UNUSED' if view==2 else 'RESET D1')
                self.assertEqual(self.item('FIL').shifted,'UNUSED' if view==2 else 'RESET D2')
        # Preserve the horizontal row and two-column/four-row physical grouping.
        self.assertEqual([self.item('TOP'+str(i)).kind for i in range(1,6)],['encoder']*len(TOP))
        self.assertEqual([self.item('RIGHT'+str(i)).kind for i in range(1,9)],['encoder']*len(RIGHT))
        for row in range(4):self.assertEqual(self.item('RIGHT'+str(row*2+1)).rect[1],self.item('RIGHT'+str(row*2+2)).rect[1])
    def test_encoder_labels_follow_the_actual_parameter_mapping(self):
        self.r.current.encoder_bank='UTILITY'
        top_labels=dict(pitch='PITCH',bend='BEND',torque='STARTUP',brake='BRAKE',level='VINYL TRIM')
        right_labels={'cue_source':'PHONES SOURCE',None:'FREE','fader_curve':'XFADE CURVE','level':'VINYL TRIM','pan_x':'PAN','zoom':'ZOOM','scope_opacity':'OPACITY','slip':'SLIP','scope_gain':'SCOPE GAIN','scope_time':'SCOPE TIME'}
        self.assertEqual([self.item('TOP'+str(i+1)).label for i in range(len(TOP))],[top_labels[key] for key in TOP])
        self.assertEqual([self.item('RIGHT'+str(i+1)).label for i in range(len(RIGHT))],[right_labels[key] for key in RIGHT])
    def test_utility_bottom_rows_keep_values_and_shift_help_with_their_parameters(self):
        c=self.r.current;c.encoder_bank='UTILITY'
        c.values.update(scope_gain=2.5,scope_time=4800,scope_opacity=.37,slip=.125)
        for view in (0,1,2):
            c.scene_view=view
            for file in (False,True):
                c.file_info['mode']=file
                for shifted in (False,True):
                    c.guide_shift=shifted
                    bottom=[self.item('RIGHT'+str(i)) for i in range(5,9)]
                    self.assertEqual([(i.label,i.value) for i in bottom],
                                     [('SCOPE GAIN','2.50X'),('SCOPE TIME','100.0 MS'),
                                      ('OPACITY','37%'),('SLIP','0.125')])
                    self.assertEqual([i.shifted for i in bottom],['FINE']*4)
                    self.assertIn('Fine overlay opacity',bottom[2].shift_detail)
                    self.assertIn('Half travel',bottom[3].shift_detail)
                    self.assertIn('slipmat friction',bottom[3].detail)
                    draw(Drawing(),c)
        c.encoder_bank='DJ EQ'
        self.assertEqual([self.item('RIGHT'+str(i)).label for i in range(5,9)],
                         ['D1 LOW','D2 LOW','D1 TRIM','D2 TRIM'])

    def test_dismissal_cancels_pending_help_tap_without_navigation(self):
        self.open();c=self.r.current
        self.tap(self.item('TOP1').rect)
        x,y,w,h=self.item('FIL').rect;point=x+w/2,y+h/2
        self.r.message(dict(type='touch_contact',event=['down',10,*point],timestamp=10))
        self.open_toggle_close()
        self.r.message(dict(type='touch_contact',event=['up',10,*point],timestamp=11))
        self.assertEqual(c.guide_selected,'TOP1')
        self.assertEqual(self.r.selected,0);self.assertFalse(self.r.contacts)
    def test_closing_guide_cancels_pending_navigation_and_navigation_owns_its_press_context(self):
        self.open();c=self.r.current
        self.tap(self.item('FIL').rect)
        x,y,w,h=NAVIGATE;point=x+w/2,y+h/2
        self.r.message(dict(type='touch_contact',event=['down',10,*point],timestamp=10))
        self.open_toggle_close()
        self.r.message(dict(type='touch_contact',event=['up',10,*point],timestamp=11))
        self.assertEqual(self.r.selected,0);self.assertFalse(self.r.contacts)
        self.open();self.tap(self.item('FIL').rect)
        self.r.message(dict(type='touch_contact',event=['down',10,*point],timestamp=12))
        self.tap(self.item('MAC').rect,ident=11)
        self.r.message(dict(type='touch_contact',event=['up',10,*point],timestamp=13))
        self.assertEqual((self.r.selected,self.r.scene_view,self.r.current.view),(1,1,0))
        self.assertFalse(self.r.contacts)
    def test_navigation_uses_same_view_actions_and_preserves_shift_and_ownership(self):
        self.r.choose_view(2);self.open();c=self.r.current
        self.tap(self.item('FIL').rect)
        self.assertEqual(self.r.selected,0) # Inspecting is harmless.
        self.tap(SHIFT_LAYER);self.tap(NAVIGATE)
        self.assertEqual((self.r.selected,self.r.scene_view),(0,2))
        self.tap(SHIFT_LAYER);self.tap(NAVIGATE)
        self.assertEqual((self.r.selected,self.r.scene_view),(1,1))
        self.assertFalse(any(c.shift for c in self.c));self.assertFalse(self.r.contacts)
        self.open() if not self.r.current.help else None
        self.r.current.guide_shift=False
        self.tap(self.item('SETTINGS').rect);self.tap(NAVIGATE)
        self.assertEqual(self.r.current.view,2);self.assertFalse(self.r.current.help)
    def test_button_legends_stay_inside_their_own_keys(self):
        class Panel(Drawing):
            def text(self,x,y,text,color,scale=2):
                super().text(x,y,text,color,scale)
                for left,top,width,height in keys:
                    if top<=y<top+height and left<=x+len(text)*3*scale<left+width:
                        assert left<=x and x+len(text)*6*scale<=left+width,text
        c=self.r.current
        for file in (False,True):
            c.file_info['mode']=file
            keys=[item.rect for item in controls(c) if item.kind=='button']
            for c.guide_shift in (False,True):draw(Panel(),c)

    def test_every_control_and_modifier_detail_fits_the_display(self):
        class Detail(Drawing):
            def __init__(self):
                super().__init__();self.body=[];self.preview=[]
            def text(self,x,y,text,color,scale=2):
                super().text(x,y,text,color,scale)
                if x==44 and 282<=y<410:
                    assert x+len(text)*6*scale<=739,text
                    (self.preview if y>=369 else self.body).append(text)
        limit=SimpleNamespace(live_guard_active=True,live_requested_rate=1.485,live_effective_rate=1.)
        for view in (0,1,2):
            self.r.choose_view(view)
            c=self.r.current
            for bank in ('DJ EQ','UTILITY'):
                c.encoder_bank=bank
                for file,chooser in ((False,False),(True,False),(True,True)):
                    c.file_info['mode']=file
                    c.deck_states=() if file else (limit,limit)
                    c.encoder_popup=('', 'source',float('inf')) if chooser else None
                    c.track_action='QUEUE NEXT'
                    for shifted in (False,True):
                        c.guide_shift=shifted
                        for item in controls(c):
                            c.guide_selected=item.ident
                            d=Detail();draw(d,c)
                            expected=item.shift_detail if shifted else item.detail
                            self.assertEqual(d.body,textwrap.wrap(expected,56),item.ident)
                            self.assertEqual(d.preview,[] if shifted else textwrap.wrap('SHIFT: '+item.shift_detail,73),item.ident)
    def test_inspection_shift_preview_cancel_and_close_never_edit_underlying_deck(self):
        self.open();c=self.r.current
        before=dict(c.values);calls=list(c.audio.calls)
        self.tap(self.item('TOP1').rect)
        self.assertEqual(c.guide_selected,'TOP1');self.assertTrue(c.help)
        self.tap(SHIFT_LAYER);self.assertTrue(c.guide_shift);self.assertFalse(c.shift)
        self.tap(self.item('PLAY').rect,cancel=True);self.assertEqual(c.guide_selected,'TOP1')
        self.tap(CLOSE,end=(400,400));self.assertTrue(c.help)
        self.assertEqual(c.values,before);self.assertEqual(c.audio.calls,calls)
        self.tap(CLOSE);self.assertFalse(c.help);self.assertFalse(c.contacts)
    def test_every_drawn_control_is_inspection_only_in_every_context(self):
        for view in (0,1,2):
            self.r.choose_view(view)
            for file in (False,True):
                c=self.r.current;c.file_info['mode']=file;self.open()
                values=[dict(c.values) for c in self.c];calls=[list(c.audio.calls) for c in self.c]
                for item in controls(c):self.tap(item.rect)
                self.assertEqual([c.values for c in self.c],values)
                self.assertEqual([c.audio.calls for c in self.c],calls)
                self.assertEqual(self.r.scene_view,view);self.assertEqual(c.view,0);self.assertTrue(c.help)
                self.assertFalse(any(c.shift for c in self.c));self.assertFalse(self.r.contacts)
                self.tap(CLOSE)
    def test_physical_shift_keeps_selected_detail_and_drawn_shift_only_previews(self):
        self.open();c=self.r.current;self.tap(self.item('TOP1').rect)
        self.button('SHIFT',True);self.assertEqual(c.guide_selected,'TOP1')
        self.assertTrue(c.shift);self.button('SHIFT',False)
        self.tap(self.item('SHIFT').rect)
        self.assertTrue(c.guide_shift);self.assertFalse(c.shift)
        self.tap(self.item('SHIFT').rect);self.assertFalse(c.guide_shift)
    def test_all_palettes_and_deck_accents_have_readable_themed_surfaces(self):
        from palette import THEMES,deck_palette
        def luminance(rgb):
            linear=[v/255/12.92 if v/255<=.04045 else ((v/255+.055)/1.055)**2.4 for v in rgb]
            return sum(a*b for a,b in zip(linear,(.2126,.7152,.0722)))
        def contrast(a,b):
            x,y=sorted((luminance(a),luminance(b)))
            return (y+.05)/(x+.05)
        for theme in THEMES:
            for index in (0,1):
                p=colors(theme,index)
                self.assertEqual(p['detail_accent'],deck_palette(theme,index)['accent'])
                for foreground,background in (('text','background'),('text','button'),('dim','button'),('accent','background'),('accent','active'),('text','active'),('detail_text','panel'),('detail_accent','panel')):
                    self.assertGreaterEqual(contrast(p[foreground],p[background]),4.5,(theme,index,foreground,background))
                c=self.c[index];c.theme=theme
                for shifted in (False,True):c.guide_shift=shifted;draw(Drawing(),c)
        self.assertNotEqual(colors('SILVER',0)['background'],colors('PLUM',0)['background'])
    def test_default_off_previews_all_panel_controls_without_editing_or_navigating(self):
        for view in (0,1,2):
            self.r.choose_view(view);self.open();c=self.r.current;selected=self.r.selected
            self.assertFalse(c.guide_live)
            before=[dict(c.values) for c in self.c];calls=[list(c.audio.calls) for c in self.c]
            for i in range(1,6):self.r.message(dict(type='panel',event=['turn','TOP'+str(i),1],timestamp=10))
            for i in range(1,9):self.r.message(dict(type='panel',event=['turn','RIGHT'+str(i),1],timestamp=10))
            for name in ('WIN','FIL','MIX','ENV','MOD','EFX','PEQ','REC','PLAY','PRESET','SETTINGS','OP_PUSH'):
                self.button(name,True);self.button(name,False)
            for value in (10000,30000,65000):self.r.message(dict(type='analog',values={'2':value}))
            self.assertEqual([c.values for c in self.c],before);self.assertEqual([c.audio.calls for c in self.c],calls)
            self.assertEqual(self.r.scene_view,view);self.assertEqual(self.r.selected,selected)
            self.assertTrue(c.help);self.assertIsNone(c.source_pending)
            self.tap(CLOSE)
    def test_enabled_mode_targets_only_focused_deck_and_reopening_defaults_off(self):
        self.r.choose_view(2);self.r.select(1);self.open();c=self.r.current
        self.tap(LIVE_CONTROLS);self.assertTrue(c.guide_live)
        pitch=self.c[0].values['pitch'];self.r.message(dict(type='panel',event=['turn','TOP1',1],timestamp=10))
        self.assertEqual(self.c[0].values['pitch'],pitch);self.assertGreater(c.values['pitch'],0)
        self.tap(CLOSE);self.open();self.assertFalse(c.guide_live)
        self.r.reset_input();self.assertFalse(c.guide_live)
    def test_enabling_rearms_fader_pickup_and_adc_noise_does_not_steal_inspection(self):
        self.open();c=self.r.current;self.tap(self.item('TOP1').rect)
        for value in (10000,10001,10002):self.r.message(dict(type='analog',values={'2':value}))
        self.assertEqual(c.guide_selected,'TOP1')
        self.r.message(dict(type='analog',values={'2':12000}));self.assertEqual(c.guide_selected,'FADER')
        mix=c.values['mix'];self.tap(LIVE_CONTROLS)
        self.r.message(dict(type='analog',values={'2':14000}));self.assertEqual(c.values['mix'],mix)
        self.r.message(dict(type='analog',values={'2':65535}));self.assertFalse(c.pickup)
        self.r.message(dict(type='analog',values={'2':0}));self.assertEqual(c.values['mix'],0)
    def test_mode_switch_cancels_pending_button_and_preview_cannot_reset_camera(self):
        self.open();c=self.r.current;self.tap(LIVE_CONTROLS)
        self.button('PLAY',True);self.tap(LIVE_CONTROLS);self.button('PLAY',False)
        self.assertNotIn((0,True),c.audio.calls);self.assertFalse(self.r.button_owners)
        self.tap(self.item('WIN').rect);self.tap(SHIFT_LAYER)
        c.geometry.pan_x=20;self.tap(NAVIGATE);self.assertEqual(c.geometry.pan_x,20)
        self.tap(LIVE_CONTROLS);self.tap(NAVIGATE);self.assertNotEqual(c.geometry.pan_x,20)

    def test_context_and_tempo_share_the_visible_strip_without_overlap(self):
        class Strip(Drawing):
            def rect(self,x,y,w,h,color):
                if (x,y,w,h)==(28,213,719,22):self.labels=[]
            def text(self,x,y,text,color,scale=2):
                super().text(x,y,text,color,scale)
                if x<747 and 213<=y<235:self.labels.append((text,x,x+len(text)*6*scale))
        for view in (0,1,2):
            self.r.choose_view(view)
            c=self.r.current
            for bank in ('DJ EQ','UTILITY'):
                c.encoder_bank=bank
                for file in (False,True):
                    c.file_info['mode']=file;c.beat_values=((123.4,1),(234.5,1))
                    d=Strip();draw(d,c);left,right=d.labels
                    self.assertEqual(left[0],context(c))
                    self.assertIn('TAP TEMPO / AUTO',right[0])
                    self.assertIn('234.5' if c.deck_index else '123.4',right[0])
                    self.assertLess(left[2]+9,right[1])
                    self.assertLess(right[2],747)

    def test_deck_label_inks_match_light_surround_and_dark_inset_and_restore_display(self):
        c=self.c[0];c.theme='SILVER'
        class Colored(Drawing):
            def __init__(self):super().__init__();self.inks=[];self.deck_colors=((1,2,3),(4,5,6))
            def text(self,x,y,text,color,scale=2):
                super().text(x,y,text,color,scale)
                self.inks.append((y,self.deck_colors))
        d=Colored();original=d.deck_colors;draw(d,c)
        self.assertIn((219,(colors('SILVER',0)['accent'],colors('SILVER',1)['accent'])),d.inks)
        self.assertIn((253,(colors('SILVER',0)['detail_accent'],colors('SILVER',1)['detail_accent'])),d.inks)
        self.assertEqual(d.deck_colors,original)

    def test_deck2_reset_navigation_also_requires_live_and_resets_only_deck2(self):
        self.open();c=self.r.current;self.c[0].geometry.pan_x=20;self.c[1].geometry.pan_x=-30
        self.tap(self.item('FIL').rect);self.tap(SHIFT_LAYER)
        self.tap(NAVIGATE)
        self.assertEqual(self.r.selected,0);self.assertEqual(self.c[1].geometry.pan_x,-30)
        self.tap(LIVE_CONTROLS);self.tap(NAVIGATE)
        self.assertEqual((self.r.selected,self.r.scene_view),(1,1))
        self.assertEqual(self.c[1].geometry.pan_x,0);self.assertEqual(self.c[0].geometry.pan_x,20)

    def test_actual_encoders_fader_and_shift_mac_remain_live(self):
        self.open();c=self.r.current;self.tap(LIVE_CONTROLS);pitch=c.values['pitch']
        self.r.message(dict(type='panel',event=['turn','TOP1',1],timestamp=11))
        self.assertGreater(c.values['pitch'],pitch);self.assertEqual(c.guide_selected,'TOP1')
        for value in (65535,0):self.r.message(dict(type='analog',values={'2':value}))
        self.assertEqual(c.values['mix'],0);self.assertTrue(c.help)
        self.open_toggle_close()
    def open_toggle_close(self):
        self.button('SHIFT',True);self.button('MIX',True)
        self.assertFalse(self.r.current.help)
        self.button('MIX',False);self.button('SHIFT',False)
    def test_existing_record_hold_can_release_while_new_contacts_only_inspect_help(self):
        from deck_scene import geometries
        self.r.choose_view(2);g=geometries(self.c,0)[0];point=g.overview_project(90,0)
        self.r.message(dict(type='touch_contact',event=['down',10,*point],timestamp=9))
        self.assertEqual(self.r.contact_owners[10],0)
        self.open();self.tap(self.item('TOP1').rect,ident=11)
        self.assertIn(10,self.c[0].contacts)
        self.r.message(dict(type='touch_contact',event=['up',10,*point],timestamp=11))
        self.assertFalse(self.r.contacts)
    def test_guide_render_skips_scene_and_waveform_work_and_input_loss_cancels_touches(self):
        from cutglass import draw as draw_app
        self.open();c=self.r.current
        d=SimpleNamespace(deck_colors=None,palette={},profile={},clear=lambda:None)
        with patch('control_guide.draw') as guide,patch('cutglass.PhysicalArtwork',side_effect=AssertionError('Artwork should not render')):
            draw_app(d,c,None,0)
            guide.assert_called_once_with(d,c)
        rect=self.item('PLAY').rect;x,y,w,h=rect
        self.r.message(dict(type='touch_contact',event=['down',1,x+w/2,y+h/2],timestamp=11))
        self.r.reset_input();self.assertFalse(self.r.contacts);self.assertFalse(c.guide_shift)
        self.r.message(dict(type='touch_contact',event=['up',1,x+w/2,y+h/2],timestamp=12))
        self.assertTrue(c.help)

if __name__=='__main__':unittest.main()
