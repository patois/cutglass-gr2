# SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0
"""TECHNO grooves shared by every scheme, with one full-resolution support mat."""
import ctypes as C
import time
from loading import report as boot_progress

SUPPORT_SIZE=2048

def support_pixels(lib):
    """Original neutral mat/rim pixels, generated in the builder."""
    n=SUPPORT_SIZE
    atlas=(C.c_uint32*(n*n*2))()
    fn=lib.deck_neutral_record_atlas
    fn.argtypes=[C.c_void_p,C.c_int,C.c_double];fn.restype=C.c_int
    if not fn(atlas,n,3.600001):raise RuntimeError('Cannot prepare support platter')
    pixels=(C.c_uint32*(n*n))()
    for y in range(n):C.memmove(C.addressof(pixels)+y*n*4,C.addressof(atlas)+y*n*8,n*4)
    # Isolated white texels for the existing colored lamp-reflection mesh.
    for y in range(n-4,n):
        for x in range(n-4,n):pixels[y*n+x]=0xffffffff
    return pixels

def vinyl_tint(key,black=False):
    """Retain the original scheme/side color and the shared black override."""
    from labels import vinyl_color
    from vinyl_colors import VINYL_COLORS
    theme,side=key.split('/')
    return None if black or theme=='TECHNO' else VINYL_COLORS[vinyl_color(theme,int(side)-1)]

class SharedVinyl:
    shared=True
    pixel=False
    def __init__(self,display):
        self.display=display
        from saver_art import prepare as prepare_saver
        from startup_cache import pixels as cached_pixels
        from lamp_light import prepare as prepare_lamps
        prepare_saver(display)
        if hasattr(display.audio.lib,'deck_record_quads'):
            from display import Vertex
            display.record_buffer=(Vertex*12)()
            # The fixed 12 vertices require no lock, I/O or SDL work.
            fn=C.PYFUNCTYPE(C.c_int,C.c_void_p,C.c_int,*([C.c_double]*7+[C.c_int]*4))
            display.record_quads=fn(('deck_record_quads',display.audio.lib))
        boot_progress(.45,'LOADING THE SHARED VINYL')
        self.texture=display.texture(SUPPORT_SIZE,SUPPORT_SIZE,
            cached_pixels('support-platter',SUPPORT_SIZE,SUPPORT_SIZE,lambda:support_pixels(display.audio.lib)),linear=True)
        prepare_lamps(display)
        display.renderer_info.update(shared_techno_vinyl=True,pressing_atlas_bytes=SUPPORT_SIZE**2*4,
            theme_material='shared TECHNO grooves and independent reflection',
            gpu_vinyl='SDL textured quads',curvature_review=False)
    def draw(self,g,key,angle,black=False,full=False,overview=True):
        from techno_art import record
        d=self.display;started=time.perf_counter() if getattr(d,'profile',None) is not None else None
        record(d,g,key,angle,overview,performance=not full,tint=vinyl_tint(key,black))
        if started is not None:d.profile['surface_submit_ms']=d.profile.get('surface_submit_ms',0)+(time.perf_counter()-started)*1000
    def preview(self,key,x,y,size,elapsed,black=False):
        from saver_art import SIZE,light_angle
        d=self.display;index=(0,2)[int(key[-1])-1]
        span=size*(150.8*SIZE/(SIZE-4))/180
        left=x+(size-span)/2;top=y+(size-span)/2
        tint=vinyl_tint(key,black)
        texture=d.saver_shared_vinyl_color if tint is not None else d.saver_shared_vinyl
        d.blit(texture,left,top,span,span,source=(index*SIZE,0,SIZE,SIZE),color=tint)
        d.blit(d.saver_studio,left,top,span,span,angle=light_angle(elapsed))

def prepare(display):
    if hasattr(display,'pressings'):return
    from palette import THEMES
    display.pressings=SharedVinyl(display)
    display.theme_materials={f'{theme}/{side}':display.pressings.texture for theme in THEMES for side in (1,2)}
