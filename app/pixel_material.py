# SPDX-License-Identifier: MIT
"""Shared platter materials; prepared once before playback."""
PIXEL_MATERIAL_SIZE=512
PIXEL_MATERIAL_BYTES=2*PIXEL_MATERIAL_SIZE**2*4

def prepare(display):
    if hasattr(display,'pixel_material') or hasattr(display,'theme_materials'):return
    if hasattr(display.audio,'prepare_reference_surface'):
        from theme_art import ART_THEMES,EXTRA_TEXTURE_BYTES,REFERENCE_MATERIAL_BYTES,REFERENCE_MATERIAL_SIZE,load
        display.audio.prepare_reference_surface();display.audio.prepare_pixel_strobes()
        display.theme_materials={}
        for theme in ART_THEMES:
            for i,part in enumerate(('material','material-b'),1):
                display.theme_materials[theme+'/'+str(i)]=display.texture(REFERENCE_MATERIAL_SIZE*3,REFERENCE_MATERIAL_SIZE,load(theme,part),linear=theme!='ARCADE')
        display.renderer_info['theme_texture_bytes']=EXTRA_TEXTURE_BYTES+REFERENCE_MATERIAL_BYTES
        display.renderer_info['theme_material']='per-deck reference atlas'
        return
    pixels=display.audio.pixel_material(PIXEL_MATERIAL_SIZE)
    display.pixel_material=display.texture(PIXEL_MATERIAL_SIZE*2,PIXEL_MATERIAL_SIZE,pixels,linear=False)
    display.audio.prepare_pixel_surface()
    if hasattr(display.audio,'print_material'):
        display.print_material=display.texture(2048,1024,display.audio.print_material(),linear=True)
        display.audio.prepare_print_surface()
        if hasattr(display.audio,'orbital_material'):display.orbital_material=display.texture(2048,1024,display.audio.orbital_material(),linear=True)
    display.audio.prepare_pixel_strobes()
    display.renderer_info['arcade_material']='pixel atlas'
    display.renderer_info['arcade_material_bytes']=PIXEL_MATERIAL_BYTES
    from theme_art import EXTRA_TEXTURE_BYTES
    display.renderer_info['theme_texture_bytes']=EXTRA_TEXTURE_BYTES+PIXEL_MATERIAL_BYTES+2*2048*1024*4

def preview(display,x,y,size,printed=False,tint=None,orbital=False):
    texture=display.orbital_material if orbital and hasattr(display,'orbital_material') else display.print_material if printed else display.pixel_material
    tile=1024 if printed else 512
    display.blit(texture,x,y,size,size,source=(0,0,tile,tile))
    record=size*150.8*1.04/180
    display.blit(texture,x+(size-record)/2,y+(size-record)/2,record,record,color=tint,source=(tile,0,tile,tile))
    display.rect(x+size/2-.5,y+size/2-.5,1,1,(187,203,208))

def reference_preview(display,key,x,y,size,black=False):
    from theme_art import REFERENCE_MATERIAL_SIZE as tile
    texture=display.theme_materials[key]
    display.blit(texture,x,y,size,size,source=(0,0,tile,tile))
    record=size*150.8*1.04/180
    display.blit(texture,x+(size-record)/2,y+(size-record)/2,record,record,source=((2 if black else 1)*tile,0,tile,tile))
