# SPDX-License-Identifier: MIT
from pathlib import Path
import hashlib
import importlib.util
import struct
import sys
import tempfile
import unittest
import zlib
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from theme_art import ART_THEMES,EXTRA_TEXTURE_BYTES,REFERENCE_MATERIAL_BYTES,REFERENCE_MATERIAL_SIZE,PRESSED_CONTROL_BYTES,LIGHTING_BYTES,load

class Tests(unittest.TestCase):
    def test_sugar_preserves_approved_pitch_lettering_in_shared_columns(self):
        from theme_layouts import layout
        path=Path(__file__).resolve().parents[1]/'tools/prepare-theme-art.py'
        spec=importlib.util.spec_from_file_location('sugar_source',path)
        module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
        width,height,source=module.png(path.parents[1]/'app/theme_art/reference/sugar-case-underlay-v2.png')
        left_pixels=load('SUGAR','skin')
        for side in (1,):
            record=layout('SUGAR',side);left,top,cw,ch=record['crop'];sx,sy,_,_=record['slot_source']
            pixels=load('SUGAR','skin-b' if side else 'skin');checked=0
            for y in range(round((sy-30-top)*600/ch),round((sy-10-top)*600/ch),2):
                for x in range(round((sx-60-left)*1024/cw),round((sx+35-left)*1024/cw),2):
                    fx=left+(x+.5)*cw/1024-.5;fy=top+(y+.5)*ch/600-.5
                    x0,y0=int(fx),int(fy);dx,dy=fx-x0,fy-y0
                    expected=[round(sum(source[(yy*width+xx)*4+c]*wx*wy for yy,wy in ((y0,1-dy),(y0+1,dy)) for xx,wx in ((x0,1-dx),(x0+1,dx)))) for c in range(3)]
                    actual=pixels[y*1024+x]
                    self.assertEqual(actual,left_pixels[y*1024+x])
                    self.assertTrue(all(abs(((actual>>shift)&255)-value)<=1 for shift,value in zip((16,8,0),expected)))
                    checked+=1
            self.assertGreater(checked,100)

    def test_sugar_shares_original_cap_art_without_changing_the_held_design(self):
        for part in ('fwd','rev','fwd-down','rev-down'):
            self.assertEqual(bytes(load('SUGAR',part)),bytes(load('SUGAR',part+'-b')))

    def test_each_record_material_is_a_complete_disc(self):
        import math
        tile=REFERENCE_MATERIAL_SIZE;width=tile*3
        for theme in ART_THEMES:
            for side in ('material','material-b'):
                pixels=load(theme,side)
                for color in (1,2):
                    for radius in (.10,.35,.60,.85,.96):
                        for n in range(120):
                            a=n*math.tau/120
                            x=round((.5+radius*math.cos(a)/2.08)*tile-.5)
                            y=round((.5+radius*math.sin(a)/2.08)*tile-.5)
                            self.assertGreater(pixels[y*width+color*tile+x]>>24,245,(theme,side,color,radius,n))

    def test_artwork_storage_is_bounded_and_sleeves_keep_the_original_hole(self):
        self.assertLess(EXTRA_TEXTURE_BYTES,41*1024**2)
        from marker_assets import TEXTURE_BYTES
        self.assertLessEqual(EXTRA_TEXTURE_BYTES+REFERENCE_MATERIAL_BYTES+PRESSED_CONTROL_BYTES+LIGHTING_BYTES+TEXTURE_BYTES,69244928)
        self.assertNotEqual(bytes(load('RISOGRAPH','skin')),bytes(load('RISOGRAPH','skin-b')))
        seen=set()
        for theme in ART_THEMES:
            self.assertEqual(len(load(theme,'skin')),1024*600)
            self.assertNotEqual(bytes(load(theme,'skin')),bytes(load(theme,'skin-b')))
            for part,size in (('fwd',(112,72)),('thumb',(128,64)),):
                self.assertEqual(len(load(theme,part)),size[0]*size[1])
            for side in ('a','b'):
                pixels=load(theme,side)
                self.assertEqual(len(pixels),216*216)
                self.assertEqual(pixels[108*216+108],0)
                self.assertEqual(pixels[0],0)
                self.assertNotEqual(pixels[108*216+170]>>24,0)
                digest=hashlib.sha256(bytes(pixels)).hexdigest()
                self.assertNotIn(digest,seen);seen.add(digest)
    def test_each_deck_has_its_own_reference_pressing_and_neutral_black_override(self):
        seen=set();tile=REFERENCE_MATERIAL_SIZE;width=tile*3
        for theme in ART_THEMES:
            for part in ('material','material-b'):
                pixels=load(theme,part);self.assertEqual(len(pixels),width*tile)
                digest=hashlib.sha256(bytes(pixels)).hexdigest();self.assertNotIn(digest,seen);seen.add(digest)
                self.assertEqual(pixels[0],0)
                self.assertEqual(pixels[tile//2*width+tile//2]>>24,255)
                self.assertEqual(pixels[tile//2*width+tile+tile//2]>>24,255)
                for y,x in ((80,80),(tile//2,tile//2),(tile//2,60)):
                    color=pixels[y*width+tile*2+x]
                    self.assertEqual((color>>16)&255,(color>>8)&255)
                    self.assertEqual(color&255,(color>>8)&255)
    def test_8bit_rotating_body_has_no_baked_directional_glare(self):
        import math
        tile=REFERENCE_MATERIAL_SIZE;width=tile*3
        for side in ('material','material-b'):
            pixels=load('8BIT',side)
            for radius in (.60,.72,.84,.93):
                values=[]
                for i in range(120):
                    angle=i*math.tau/120
                    x=round((.5+radius*math.cos(angle)/2.08)*tile-.5)
                    y=round((.5+radius*math.sin(angle)/2.08)*tile-.5)
                    p=pixels[y*width+tile+x]
                    self.assertEqual((p>>16)&255,(p>>8)&255)
                    self.assertEqual(p&255,(p>>8)&255)
                    values.append(p&255)
                self.assertLessEqual(max(values)-min(values),40)
        # Colored directional illumination lives in its separate two slots.
        from theme_art import LIGHTING_SLOTS,LIGHTING_SIZE
        light=load('RISOGRAPH','lighting')
        for name in ('8BIT/1','8BIT/2'):
            slot=LIGHTING_SLOTS[name];offset=slot//2*248*LIGHTING_SIZE+slot%2*248
            colors=[light[offset+y*LIGHTING_SIZE+x]&0xffffff for y in range(32,216,8) for x in range(32,216,8)]
            self.assertGreater(len(set(colors)),100)

    def test_reference_material_draw_has_one_surface_pass_and_no_render_time_preparation(self):
        from artwork import PhysicalArtwork
        from test_record_surface import Assets
        from geometry import Geometry
        d=Assets();g=Geometry();art=PhysicalArtwork(d,g)
        d.theme_materials={theme+'/'+str(i):object() for theme in ART_THEMES for i in (1,2)}
        calls=[]
        d.audio.pixel_strobe_vertices=d.audio.strobe_vertices
        d.audio.reference_surface_vertices=lambda geometry,black,overview:(calls.append(black) or object(),222)
        for theme in ART_THEMES:
            for i in (1,2):
                d.record_labels[theme+'/'+str(i)]=object();d.calls.clear()
                with patch('artwork.load_art',side_effect=AssertionError('render-time artwork load')):
                    art.draw(d,g,.3,.5,overview=True,base=True,label=theme+'/'+str(i),vinyl_color='BLACK')
                self.assertEqual(len([v for v in d.calls if v[0]=='surface']),1)
                from labels import PRESSINGS
                self.assertEqual(calls[-1],PRESSINGS[theme][3][i-1]!='BLACK')
    def test_button_press_retains_its_footprint_and_recesses_the_same_material(self):
        for theme in ART_THEMES:
            for side in ('','-b'):
                for name in ('fwd','rev'):
                    normal=load(theme,name+side);down=load(theme,name+'-down'+side)
                    self.assertEqual(len(normal),112*72);self.assertEqual(len(down),112*72)
                    self.assertNotEqual(bytes(normal),bytes(down))
                    self.assertEqual([v>>24 for v in normal],[v>>24 for v in down])
                    for y in range(72):
                        for x in range(112):
                            if x<6 or x>=106 or y<6 or y>=66:self.assertEqual(normal[y*112+x],down[y*112+x])
                    rgb=lambda v:sum((v>>k)&255 for k in (0,8,16))
                    for y in range(18,50):
                        for x in range(36,76):self.assertEqual(down[y*112+x]&0xffffff,normal[y*112+x]&0xffffff)
    def test_risograph_hand_and_adjacent_print_keep_reference_pixels(self):
        from theme_layouts import layout
        path=Path(__file__).resolve().parents[1]/'tools/prepare-theme-art.py'
        spec=importlib.util.spec_from_file_location('reference_pixel_source',path)
        module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
        width,height,source=module.png(path.parents[1]/'app/theme_art/reference/risograph.png')
        for side,roi in ((0,(90,500,400,687)),(1,(910,500,1300,687))):
            record=layout('RISOGRAPH',side);left,top,cw,ch=record['crop'];cx,cy=record['center']
            skin=load('RISOGRAPH','skin-b' if side else 'skin');checked=0
            xlo,ylo,xhi,yhi=roi
            for y in range(round((ylo-top)*600/ch),round((yhi-top)*600/ch),2):
                for x in range(round((xlo-left)*1024/cw),round((xhi-left)*1024/cw),2):
                    sx=left+(x+.5)*cw/1024-.5;sy=top+(y+.5)*ch/600-.5
                    if (sx-cx)**2+(sy-cy)**2<=(record['outer_radius']+2)**2:continue
                    x0,y0=int(sx),int(sy);fx,fy=sx-x0,sy-y0;actual=skin[y*1024+x]
                    for channel,shift in ((0,16),(1,8),(2,0)):
                        a=source[(y0*width+x0)*4+channel]*(1-fx)+source[(y0*width+x0+1)*4+channel]*fx
                        b=source[((y0+1)*width+x0)*4+channel]*(1-fx)+source[((y0+1)*width+x0+1)*4+channel]*fx
                        self.assertLessEqual(abs(((actual>>shift)&255)-int(a*(1-fy)+b*fy+.5)),1,(side,x,y,channel))
                    checked+=1
            self.assertGreater(checked,1000)
    def test_bauhaus_grid_remains_continuous_outside_the_platter(self):
        from theme_layouts import layout
        rec=layout('BAUHAUS',1);left,top,w,h=rec['crop'];pixels=load('BAUHAUS','skin-b')
        for source_y in (340,380,408,440,500):
            x=round((1421.5-left)*1024/w-.5);y=round((source_y-top)*600/h-.5)
            brightness=lambda v:max((v>>16)&255,(v>>8)&255,v&255)
            self.assertLess(min(brightness(pixels[y*1024+xx]) for xx in range(x-2,x+3)),80)
            self.assertGreater(brightness(pixels[y*1024+x+12]),160)
    def test_bauhaus_right_rule_and_blue_boundary_clear_the_controls(self):
        from theme_layouts import layout
        rec=layout('BAUHAUS',1);left,top,w,h=rec['crop'];pixels=load('BAUHAUS','skin-b')
        def color(x,y):
            px=round((x-left)*1024/w-.5);py=round((y-top)*600/h-.5);v=pixels[py*1024+px]
            return ((v>>16)&255,(v>>8)&255,v&255)
        self.assertLess(min(max(color(1500,y)) for y in range(261,267)),80)
        self.assertGreater(min(color(1500,315)),190)
        self.assertGreater(min(color(914,290)),160)
        self.assertGreater(color(914,240)[2],color(914,240)[0]+50)
        left_rule=(263-layout('BAUHAUS',0)['center'][1])*166/layout('BAUHAUS',0)['outer_radius']
        right_rule=(263-rec['center'][1])*166/rec['outer_radius']
        self.assertLess(abs(left_rule-right_rule),.5)

    def test_moving_detail_and_fixed_light_share_the_original_surface_batch(self):
        from artwork import PhysicalArtwork
        from test_record_surface import Assets
        from geometry import Geometry
        d=Assets();g=Geometry();art=PhysicalArtwork(d,g)
        d.theme_materials={key:object() for key in ('RISOGRAPH/1','ORBITAL/1','8BIT/1','8BIT/2')};d.reference_lighting=object();d.audio.pixel_strobe_vertices=d.audio.strobe_vertices;angles=[];slots=[]
        def material(geometry,black,overview,angle=0,light_slot=-1):angles.append(angle);slots.append(light_slot);return object(),9246 if light_slot>=0 else 222
        d.audio.reference_surface_vertices=material
        for key,color in (('RISOGRAPH/1','PRINT BLUE'),('ORBITAL/1','MIDNIGHT'),('8BIT/1','PIXEL RED'),('8BIT/2','PIXEL BLUE')):
            d.record_labels[key]=object()
            for angle in (.3,-.6):
                d.calls.clear();art.draw(d,g,angle,.7,overview=True,base=True,label=key,vinyl_color=color)
                self.assertEqual(angles[-1],angle);self.assertEqual(len([v for v in d.calls if v[0]=='surface']),1);self.assertEqual(slots[-1],{'RISOGRAPH/1':0,'ORBITAL/1':2,'8BIT/1':6,'8BIT/2':7}[key])
            before=len(slots);d.calls.clear();art.draw(d,g,.9,.7,overview=True,base=True,label=key,vinyl_color='BLACK')
            self.assertEqual(angles[-1],0);self.assertEqual(slots[-1],-1);self.assertEqual(len(slots),before+1)
    def test_quality_draw_keeps_fast_mesh_and_full_risograph_orbital_relief(self):
        from artwork import PhysicalArtwork
        from test_record_surface import Assets
        from geometry import Geometry
        d=Assets();g=Geometry();art=PhysicalArtwork(d,g);d.audio.pixel_strobe_vertices=d.audio.strobe_vertices;calls=[]
        d.reference_lighting=True;d.audio.reference_fast_native=True;d.theme_materials={key:object() for key in ('RISOGRAPH/1','ORBITAL/1','8BIT/1','8BIT/2')}
        def material(*args,**kwargs):calls.append(kwargs);return object(),9246
        d.audio.reference_surface_vertices=material
        for key,color in (('RISOGRAPH/1','PRINT BLUE'),('ORBITAL/1','MIDNIGHT'),('8BIT/1','PIXEL RED'),('8BIT/2','PIXEL BLUE')):
            d.record_labels[key]=object()
            for mode in ('PERFORMANCE','FULL'):
                art.draw(d,g,.5,0,label=key,vinyl_color=color,visual_quality=mode)
                self.assertEqual(bool(calls[-1].get('relief')),mode=='FULL')
                self.assertEqual(bool(calls[-1].get('performance')),mode=='PERFORMANCE')
            art.draw(d,g,.5,0,label=key,vinyl_color='BLACK',visual_quality='FULL')
            self.assertFalse(calls[-1].get('relief',False))

    def test_invalid_or_oversized_startup_cache_is_rejected(self):
        with tempfile.TemporaryDirectory() as td,patch.dict('os.environ',CUTGLASS_THEME_ART_PATH=td):
            target=Path(td)/'dub-a.argb.z'
            for raw in (b'',bytes(216*216*4+1)):
                target.write_bytes(zlib.compress(raw))
                with self.assertRaises(ValueError):load('DUB','a')
            target.write_bytes(zlib.compress(bytes(216*216*4))+b'trailing')
            with self.assertRaises(ValueError):load('DUB','a')
    def test_draw_uses_prepared_textures_and_the_existing_surface_pass(self):
        from artwork import PhysicalArtwork
        from test_record_surface import Assets
        from geometry import Geometry
        d=Assets();g=Geometry();art=PhysicalArtwork(d,g)
        for theme in ART_THEMES:
            texture=object();d.record_labels[theme+'/1']=texture
            before=sum(call[0]=='surface' for call in d.calls)
            with patch('artwork.load_art',side_effect=AssertionError('render-time artwork load')):
                art.draw(d,g,.3,.5,overview=True,base=True,label=theme+'/1')
            self.assertEqual(sum(call[0]=='surface' for call in d.calls),before+1)
            self.assertEqual(len(d.created),1)  # Existing record atlas only.

class PngTests(unittest.TestCase):
    def test_rgb_asset_decoder_checks_crc_and_truncation(self):
        path=Path(__file__).resolve().parents[1]/'tools/prepare-theme-art.py'
        spec=importlib.util.spec_from_file_location('prepare_theme_art',path);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
        def chunk(name,data):return struct.pack('>I',len(data))+name+data+struct.pack('>I',zlib.crc32(name+data)&0xffffffff)
        image=b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',1,1,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(b'\0\x12\x34\x56'))+chunk(b'IEND',b'')
        with tempfile.TemporaryDirectory() as td:
            target=Path(td)/'image.png';target.write_bytes(image)
            self.assertEqual(module.png(target),(1,1,bytearray(b'\x12\x34\x56\xff')))
            for corrupt in (image[:-3],image[:40]+bytes([image[40]^1])+image[41:]):
                target.write_bytes(corrupt)
                with self.assertRaises(ValueError):module.png(target)

if __name__=='__main__':unittest.main()
