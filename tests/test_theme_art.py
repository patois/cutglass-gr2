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
from theme_art import ART_THEMES,EXTRA_TEXTURE_BYTES,load

class Tests(unittest.TestCase):
    def test_artwork_storage_is_bounded_and_sleeves_keep_the_original_hole(self):
        self.assertLess(EXTRA_TEXTURE_BYTES,31*1024**2)
        self.assertNotEqual(bytes(load('RISOGRAPH','skin')),bytes(load('RISOGRAPH','skin-b')))
        seen=set()
        for theme in ART_THEMES:
            self.assertEqual(len(load(theme,'skin')),1024*600)
            self.assertNotEqual(bytes(load(theme,'skin')),bytes(load(theme,'skin-b')))
            for part,size in (('fwd',(124,90)),('rev',(124,90)),('lamp',(96,96)),('thumb',(144,88)),('rail',(80,240))):
                self.assertEqual(len(load(theme,part)),size[0]*size[1])
            for side in ('a','b'):
                pixels=load(theme,side)
                self.assertEqual(len(pixels),216*216)
                self.assertEqual(pixels[108*216+108],0)
                self.assertEqual(pixels[0],0)
                self.assertNotEqual(pixels[108*216+170]>>24,0)
                digest=hashlib.sha256(bytes(pixels)).hexdigest()
                self.assertNotIn(digest,seen);seen.add(digest)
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
