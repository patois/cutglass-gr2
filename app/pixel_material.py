# SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0
"""Shared platter materials; prepared once before playback."""
PIXEL_MATERIAL_SIZE=512
PIXEL_MATERIAL_BYTES=2*PIXEL_MATERIAL_SIZE**2*4

def prepare(display):
    if hasattr(display,'pixel_material') or hasattr(display,'theme_materials'):return
    from visual_review import REQUESTED
    if not REQUESTED and hasattr(getattr(display.audio,'lib',None),'deck_pressing_surface_vertices'):
        from shared_vinyl import prepare as prepare_pressings
        prepare_pressings(display);display.audio.prepare_pixel_strobes();return
    if hasattr(display.audio,'prepare_reference_surface'):
        from theme_art import ART_THEMES,EXTRA_TEXTURE_BYTES,REFERENCE_MATERIAL_BYTES,REFERENCE_MATERIAL_SIZE,LIGHTING_SLOTS,LIGHTING_BYTES,load
        display.audio.prepare_reference_surface();display.audio.prepare_pixel_strobes()
        light=load('RISOGRAPH','lighting')
        supported=bool(getattr(display,'geometry_text',None)) and display.renderer_info.get('name')!='software'
        if supported:
            display.audio.prepare_reference_lighting(light);display.reference_lighting=True
        display.theme_materials={}
        for theme in ART_THEMES:
            for i,part in enumerate(('material','material-b'),1):
                pixels=load(theme,part);key=theme+'/'+str(i)
                if not supported and key in LIGHTING_SLOTS:display.audio.apply_reference_lighting(pixels,light,LIGHTING_SLOTS[key])
                display.theme_materials[key]=display.texture(REFERENCE_MATERIAL_SIZE*3,REFERENCE_MATERIAL_SIZE,pixels,linear=theme not in ('ARCADE','8BIT'))
        from marker_assets import TEXTURE_BYTES
        display.renderer_info['theme_texture_bytes']=EXTRA_TEXTURE_BYTES+REFERENCE_MATERIAL_BYTES+LIGHTING_BYTES+TEXTURE_BYTES
        display.renderer_info['theme_material']='single-batch moving surface / fixed light' if supported else 'static reference fallback'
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

def reference_preview(display,key,x,y,size,black=False,performance=False):
    from theme_art import REFERENCE_MATERIAL_SIZE as tile,LIGHTING_SLOTS
    texture=display.theme_materials[key]
    if getattr(getattr(display,'pressings',None),'shared',False):
        # A stable light phase keeps the cached Settings card pixel-exact.
        display.pressings.preview(key,x,y,size,0.,black=black);return
    if hasattr(display,'pressings'):
        vertices,count=display.pressings.preview(x,y,size,key,black,not performance)
        if not display.textured_vertices(texture,vertices,count):raise RuntimeError('Cannot draw approved pressing preview')
        return
    if hasattr(display,'visual_review'):
        vertices,count=display.visual_review.preview(x,y,size,key,black,not performance)
        if not display.textured_vertices(texture,vertices,count):raise RuntimeError('Cannot draw visual review preview')
        return
    if key in LIGHTING_SLOTS and hasattr(display,'reference_lighting') and not black:
        options={'performance':True} if performance and hasattr(display.audio,'reference_fast_native') else {}
        vertices,count=display.audio.reference_preview_vertices(x,y,size,LIGHTING_SLOTS[key],**options)
        if not display.textured_vertices(texture,vertices,count):raise RuntimeError('Cannot draw reference preview')
        return
    display.blit(texture,x,y,size,size,source=(0,0,tile,tile))
    record=size*150.8*1.04/180
    display.blit(texture,x+(size-record)/2,y+(size-record)/2,record,record,source=((2 if black else 1)*tile,0,tile,tile))
