# SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0
"""Bounded, pixel-preserving menu and encoder-legend render targets."""
import ctypes as C
from copy import copy
import threading
from display import Rect


def settings_snapshot(c):
    c.settings_help_key()
    result=copy(c)
    result.values=dict(c.values);result.geometry=copy(c.geometry)
    result.contacts=dict(c.contacts);result.file_info=dict(c.file_info)
    result.cue_devices=[dict(device) for device in c.cue_devices]
    result.deck_states=tuple(copy(state) for state in getattr(c,'deck_states',()))
    decks=[]
    for deck in getattr(c,'theme_decks',(c,)):
        # Inserting result into its own deck list keeps every discarded
        # frame alive until cyclic collection, including its file snapshot.
        frozen=copy(result if deck is c else deck)
        if deck is not c:
            frozen.geometry=copy(deck.geometry)
            frozen.values=dict(deck.values)
        decks.append(frozen)
    result.theme_decks=tuple(decks)
    if c.lights is not None:
        result.lights=copy(c.lights)
        result.lights.values=dict(c.lights.values);result.lights.errors=dict(c.lights.errors)
        result.lights.changes=copy(c.lights.changes)
    return result


def settings_key(c,palette):
    from geometry import settings_rows,SETTINGS_PAGES
    from settings_ui import value
    # Keep the live crossfader graph on SDL's window drawing path.
    if c.settings_page==8 or c.marker_picker is not None or c.settings_help_key() is not None:return None
    cards=tuple((key,rect,'OPEN RULER' if key=='calibration' else value(c,key)) for key,rect in settings_rows(c.settings_page,c))
    lights=c.lights
    extra=()
    if c.settings_page==0:
        from live_edge import feedback
        states=getattr(c,'deck_states',());index=getattr(c,'deck_index',0)
        extra=feedback(states[index]) if len(states)>index else None
    if SETTINGS_PAGES[c.settings_page]=='ABOUT':
        extra=(getattr(c,'last_deck_stats',None),getattr(c,'main_stats',None))
    if c.settings_page==11:
        extra=(getattr(lights,'saver_supported',False),getattr(lights,'saver_error',None))
    previews=tuple((deck.theme,deck.black_vinyl,deck.vinyl_color) for deck in getattr(c,'theme_decks',(c,))) if c.settings_page==3 else ()
    # All pressing previews use a fixed studio light phase.
    return ('settings',getattr(c,'deck_index',0),c.settings_page,c.settings_level,c.focus,
            getattr(c,'global_scope',False),c.theme,c.vinyl_color,c.marker_position,
            tuple(palette.items()),cards,previews,
            extra)


def browser_key(state,palette,shift,policy):
    from file_browser import ROWS
    entries=state['entries'];offset=state['offset']
    visible=tuple((entry,state['selection'].get(entry.path)) for entry in entries[offset:offset+ROWS])
    return ('browser',tuple(palette.items()),shift,policy,state['path'],len(entries),
            state['cursor'],offset,len(state['selected']),state['loading'],state['error'],
            state['favourites'],state['bookmark'],state['bookmarked'],state['bookmark_count'],
            state.get('query'),state.get('draft'),state.get('symbols'),state['pressed'],state['actions'],state['action'],visible)


class MenuCache:
    BYTES=1024*600*4
    def __init__(self,display,state_lock=None):
        self.display=display;self.texture=None;self.key=None;self.hits=0;self.misses=0
        self.state_lock=state_lock or threading.RLock()
        if display.renderer_info['flags']&8:
            texture=display.s.SDL_CreateTexture(display.renderer,0x16362004,2,1024,600)
            if texture:
                self.texture=texture;display.textures.append(texture)
                display.s.SDL_SetTextureBlendMode(texture,0)
        display.renderer_info['menu_cache_bytes']=self.BYTES if self.texture else 0
    def invalidate(self):self.key=None
    def draw(self,key,paint):
        d=self.display
        if not self.texture or key is None or d.clip_region is not None:
            self.key=None;paint();return
        if key!=self.key:
            self.key=None;d.flush()
            if d.profile is not None:self.misses+=1
            previous=d.s.SDL_GetRenderTarget(d.renderer)
            old_clip=Rect();clipped=d.s.SDL_RenderIsClipEnabled(d.renderer)
            d.s.SDL_RenderGetClipRect(d.renderer,C.byref(old_clip))
            if d.s.SDL_SetRenderTarget(d.renderer,self.texture):
                self.texture=None;paint();return
            try:
                d.s.SDL_RenderSetClipRect(d.renderer,None)
                d.clear();paint();d.flush()
            except BaseException:
                d.discard_pending();raise
            finally:
                d.s.SDL_SetRenderTarget(d.renderer,previous)
                d.s.SDL_RenderSetClipRect(d.renderer,C.byref(old_clip) if clipped else None)
            self.key=key
        elif d.profile is not None:self.hits+=1
        d.flush()
        if d.s.SDL_RenderCopy(d.renderer,self.texture,None,None):
            self.key=None;self.texture=None;paint()
        if d.profile is not None:d.profile.update(menu_cache_hits=self.hits,menu_cache_misses=self.misses)


class OverlayCache:
    """Retain one stable transparent panel before applying its live opacity.

    Keep the window coordinate system for identical SDL rasterization. Only
    the panel bounds are copied; transparent canvas pixels never reach it.
    """
    BYTES=1024*600*4
    def __init__(self,display,*,name="encoder",opaque=False):
        self.name=name;self.opaque=opaque
        self.display=display;self.texture=None;self.key=None;self.hits=0;self.misses=0
        if display.renderer_info['flags']&8:
            texture=display.s.SDL_CreateTexture(display.renderer,0x16362004,2,1024,600)
            if texture:
                self.texture=texture;display.textures.append(texture)
                display.s.SDL_SetTextureBlendMode(texture,1)
        display.renderer_info[name+'_cache_bytes']=self.BYTES if self.texture else 0
    def draw(self,key,bounds,opacity,paint):
        d=self.display
        # At full opacity the existing direct path avoids intermediate-alpha
        # rounding; clip-local callers also retain their exact prior path.
        if not self.texture or (opacity>=1 and not self.opaque) or d.clip_region is not None:
            with d.opacity_region(opacity,bounds):paint()
            return
        key=(key,bounds)
        if key!=self.key:
            self.key=None;d.flush()
            if d.profile is not None:self.misses+=1
            previous=d.s.SDL_GetRenderTarget(d.renderer)
            if d.s.SDL_SetRenderTarget(d.renderer,self.texture):
                self.texture=None
                with d.opacity_region(opacity,bounds):paint()
                return
            try:
                d.color((0,0,0),0);d.s.SDL_RenderClear(d.renderer)
                paint();d.flush()
            except BaseException:
                d.discard_pending();raise
            finally:d.s.SDL_SetRenderTarget(d.renderer,previous)
            self.key=key
        elif d.profile is not None:self.hits+=1
        d.flush()
        d.s.SDL_SetTextureAlphaMod(self.texture,round(max(0,min(1,opacity))*255))
        area=Rect(*bounds)
        if d.s.SDL_RenderCopy(d.renderer,self.texture,C.byref(area),C.byref(area)):
            self.key=None;self.texture=None
            with d.opacity_region(opacity,bounds):paint()
        if d.profile is not None:d.profile.update({self.name+'_cache_hits':self.hits,self.name+'_cache_misses':self.misses})
