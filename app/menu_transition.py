# SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0
"""Bounded menu motion and SDL composition; settled performance stays direct."""
import ctypes as C
from collections import namedtuple
import threading
from types import MappingProxyType
import time
from copy import copy
from display import Rect
from record_angle import contact_feedback

SETTINGS=2
FILES=3
GUIDE=4
MENUS=(SETTINGS,FILES,GUIDE)
SIZE={SETTINGS:(1024,0),FILES:(0,-600),GUIDE:(-1024,0)}
ENTER_SECONDS=.20
EXIT_SECONDS=.18

def ease(t):
    # Monotone slide: zero velocity/acceleration at both ends, no overshoot.
    return max(0.,min(1.,t*t*t*(10+t*(-15+6*t))))


def panel(c):
    return GUIDE if c.view==0 and getattr(c,'help',False) else c.view

class MenuMotion:
    def __init__(self,view=0,*,enabled=True):
        self.target=view;self.positions={v:float(v!=view) for v in MENUS}
        self.tweens={};self.order=list(MENUS);self.blocked=set();self.enabled=enabled
        self.shade=float(view in MENUS);self.shade_tween=None
        self.lock=threading.RLock()
    def _sample(self,now):
        if not self.tweens and self.shade_tween is None:return
        for view,(start,end,stamp,duration) in tuple(self.tweens.items()):
            t=max(0.,min(1.,(now-stamp)/duration))
            eased=ease(t)
            self.positions[view]=start+(end-start)*eased
            if t>=1:self.positions[view]=end;del self.tweens[view]
        if self.shade_tween is not None:
            start,end,stamp,duration=self.shade_tween
            t=max(0.,min(1.,(now-stamp)/duration))
            self.shade=start+(end-start)*ease(t)
            if t>=1:self.shade=end;self.shade_tween=None
    def sync(self,view,now=None):
        with self.lock:
            if view==self.target and not self.tweens and self.shade_tween is None:return
            now=time.monotonic() if now is None else now
            self._sample(now)
            if view==self.target:return
            self.target=view
            shade=float(view in MENUS)
            if not self.enabled:self.shade=shade;self.shade_tween=None
            elif self.shade!=shade and (self.shade_tween is None or self.shade_tween[1]!=shade):
                self.shade_tween=(self.shade,shade,now,ENTER_SECONDS if shade else EXIT_SECONDS)
            for panel in MENUS:
                end=float(panel!=view);start=self.positions[panel]
                if not self.enabled:self.positions[panel]=end;continue
                if start!=end:self.tweens[panel]=(start,end,now,ENTER_SECONDS if end==0 else EXIT_SECONDS)
            if view in MENUS:self.order.remove(view);self.order.append(view)
    def snapshot(self,now=None,*,only_moving=False):
        with self.lock:
            if only_moving and not self.tweens and self.shade_tween is None:return None
            self._sample(time.monotonic() if now is None else now)
            return self.target,tuple((v,self.positions[v]) for v in self.order),bool(self.tweens or self.shade_tween),self.shade
    def gate(self,event,existing=(),now=None):
        with self.lock:
            if not self.blocked and not self.tweens and self.shade_tween is None:return False
            self._sample(time.monotonic() if now is None else now)
            phase,ident,*_=event
            if ident in self.blocked:
                if phase in ('up','cancel'):self.blocked.discard(ident)
                return True
            # Ask about a single held finger only during motion. Ordinary
            # scratch reports never need to merge the two contact maps.
            if not self.tweens and self.shade_tween is None:return False
            if phase=='down' or not (existing(ident) if callable(existing) else ident in existing):
                if phase=='down':self.blocked.add(ident)
                return True
            return False
    def reset(self):
        with self.lock:
            self.tweens.clear();self.blocked.clear();self.shade_tween=None
            self.shade=float(self.target in MENUS)
            self.positions={v:float(v!=self.target) for v in MENUS}
    def disable(self):
        with self.lock:self.enabled=False;self.reset()


def guide_window_copy(d):
    """Reuse the SDL-owned GLES context. No readback or extra texture."""
    if d.renderer_info.get('name')!='opengles2':return None
    s=d.s;p=C.c_void_p
    try:
        s.SDL_GetRendererOutputSize.argtypes=[p,p,p]
        s.SDL_GL_GetProcAddress.argtypes=[C.c_char_p]
        s.SDL_GL_GetProcAddress.restype=p
        s.SDL_RenderFlush.argtypes=[p]
        s.SDL_GL_BindTexture.argtypes=[p,p,p]
        width=C.c_int();height=C.c_int()
        if s.SDL_GetRendererOutputSize(d.renderer,C.byref(width),C.byref(height)):return None
        if (width.value,height.value)!=(1024,600):return None
        snapshot=s.SDL_GL_GetProcAddress(b'glCopyTexSubImage2D')
        error=s.SDL_GL_GetProcAddress(b'glGetError')
        if not snapshot or not error:return None
    except AttributeError:return None
    copy_pixels=C.CFUNCTYPE(None,*([C.c_int]*8))(snapshot)
    get_error=C.CFUNCTYPE(C.c_uint)(error)
    def capture(texture):
        d.flush()
        if s.SDL_GetRenderTarget(d.renderer) or s.SDL_RenderFlush(d.renderer):return False
        # SDL owns the texture binding cache. Keep its binding current.
        if s.SDL_GL_BindTexture(texture,None,None):return False
        copy_pixels(0x0DE1,0,0,0,0,0,1024,600)
        return get_error()==0
    return capture


class MenuPresentation:
    BYTES=len(MENUS)*1024*600*4
    def __init__(self,display,motion):
        self.d=display;self.motion=motion;self.textures={}
        self.ready=set();self.saved={};self.guide_key=None;self.files_key=None
        self.state_lock=getattr(getattr(display,'menu_cache',None),'state_lock',threading.RLock())
        self.capture=guide_window_copy(display)
        self.spare_key=None;self.spare_slot=FILES;self.rgba=set()
        self.window_guide=False
        self.frame_panel=0;self.frame_transition=False
        if display.renderer_info['flags']&8:
            for key in MENUS:
                # A GLES window copy writes RGBA bytes (SDL ABGR8888).
                texture=None
                if self.capture:
                    texture=display.s.SDL_CreateTexture(display.renderer,0x16762004,2,1024,600)
                    if texture:self.rgba.add(key)
                    elif key==GUIDE:self.capture=None
                if not texture:texture=display.s.SDL_CreateTexture(display.renderer,0x16362004,2,1024,600)
                if not texture:break
                self.textures[key]=texture;display.textures.append(texture)
                display.s.SDL_SetTextureBlendMode(texture,0)
        self.available=len(self.textures)==len(MENUS)
        display.renderer_info['menu_transition_bytes']=len(self.textures)*1024*600*4
        display.renderer_info.update(guide_transition_cache_hits=0,guide_transition_cache_misses=0)
        if self.available:motion.enabled=True
        else:motion.disable()
    def prepare_guide(self,c,*,unpublished=False):
        """Prime the existing left slide target before audio and input start."""
        if not self.available:return
        start=time.perf_counter() if getattr(self.d,'profile',{}) is not None else None
        from control_guide import draw
        preview=copy(c)
        preview.view=0;preview.help=True;preview.guide_live=False
        # Shift+MIX opens on press. Prime the layer shown while the
        # chord is down. A quick release still invalidates the signature.
        preview.shift=True;preview.guide_shift=False
        key=guide_signature(preview)
        if self._paint(GUIDE,lambda:draw(self.d,preview)):
            self.guide_key=key
            # Before presenting the decks, cache the unshifted window separately
            # from the Shift slide. Both menus can reclaim their targets.
            if (unpublished and self.capture and self.spare_slot in self.rgba and
                    self.spare_slot not in self.ready and not self.d.s.SDL_GetRenderTarget(self.d.renderer)):
                preview.shift=False
                self.spare_key=None
                if self.spare_slot==FILES:self.files_key=None
                draw(self.d,preview)
                if self.capture(self.textures[self.spare_slot]):self.spare_key=guide_signature(preview)
            if start is not None:self.d.renderer_info['guide_prepare_ms']=(time.perf_counter()-start)*1000

    def _paint(self,key,paint):
        d=self.d;d.flush();previous=d.s.SDL_GetRenderTarget(d.renderer)
        if key==FILES:self.files_key=None
        old_clip=Rect();clipped=d.s.SDL_RenderIsClipEnabled(d.renderer)
        d.s.SDL_RenderGetClipRect(d.renderer,C.byref(old_clip))
        if key==self.spare_slot:self.spare_key=None
        if d.s.SDL_SetRenderTarget(d.renderer,self.textures[key]):return False
        self.ready.discard(key)
        try:
            if key==GUIDE:
                self.window_guide=False
                # Match the window's integer line rasterization on software SDL.
                if d.s.SDL_RenderSetLogicalSize(d.renderer,1024,600):return False
            d.s.SDL_RenderSetClipRect(d.renderer,None);paint();d.flush()
        except BaseException:
            d.discard_pending();raise
        finally:
            d.s.SDL_SetRenderTarget(d.renderer,previous)
            d.s.SDL_RenderSetClipRect(d.renderer,C.byref(old_clip) if clipped else None)
        self.ready.add(key);return True
    def _copy(self,key,x=0,y=0):
        d=self.d;d.flush();rect=Rect(x,y,1024,600)
        if key==GUIDE and self.window_guide:
            # Framebuffer rows are bottom-up. SDL target rows are top-down.
            return not d.s.SDL_RenderCopyEx(d.renderer,self.textures[key],None,C.byref(rect),0,None,2)
        return not d.s.SDL_RenderCopy(d.renderer,self.textures[key],None,C.byref(rect))
    def _backdrop(self,c,paint,shade):
        if shade>=1:
            self.d.palette['background']=(0,0,0);self.d.clear()
        else:
            paint(c)
            if shade>0:self.d.alpha_rect(0,0,1024,600,(0,0,0),round(shade*255))
    def _reserve_menu(self,view,positions):
        # Keep the second Guide image in a fully hidden target. During a
        # crossfade both menus may need pixels, so let _paint evict it.
        if self.spare_key is None or view!=self.spare_slot:return
        other=SETTINGS if view==FILES else FILES
        if other not in self.rgba or dict(positions)[other]<1:return
        self.ready.discard(other)
        self.files_key=None
        self.textures[view],self.textures[other]=self.textures[other],self.textures[view]
        self.spare_slot=other
    def _swap_guide(self):
        # Always recheck the signature after a swap.
        if self.spare_key is None:return
        slot=self.spare_slot
        if slot==FILES:self.files_key=None
        self.textures[GUIDE],self.textures[slot]=self.textures[slot],self.textures[GUIDE]
        self.guide_key,self.spare_key=self.spare_key,self.guide_key if GUIDE in self.ready else None
        self.window_guide=not self.window_guide
        self.ready.add(GUIDE)
    def _guide_update(self,c,key,paint,window):
        previous=self.guide_key
        if (GUIDE not in self.ready or self.window_guide!=window or
            not isinstance(previous,GuideFrame) or not isinstance(key,GuideFrame) or
            previous.theme!=key.theme or previous.deck!=key.deck or
            len(previous.items)!=len(key.items) or getattr(c,'settings_migration',None) is not None):
            return lambda:paint(c)
        from control_guide import draw
        def update():
            # A texture target retains its pixels. The window back buffer
            # does not, so seed it from the last successful capture.
            if window and not self._copy(GUIDE):return paint(c)
            draw(self.d,c,previous_frame=previous)
        return update

    def draw(self,c,paint,performance,freeze=copy,guide_key=None,*,direct=False):
        # Select the panel and latch its layout in the same input critical
        # section. An event after this point belongs to the next frame.
        with self.state_lock:
            view=panel(c)
            self.frame_panel=view;self.frame_transition=False
            compose=False
            layout=self.motion.snapshot(only_moving=view not in MENUS) if self.available else None
            if layout is not None:
                target,positions,moving,shade=layout
                compose=target==view and (moving or view in MENUS)
                self.frame_transition=compose and moving
            if not compose and not direct:return False
            frame=freeze(c) if view in MENUS else copy(c)
            if (view not in MENUS or self.frame_transition) and hasattr(frame,'monitor_decks'):
                # Both deck faces and their guides use the same contact
                # sample even when input advances during an SDL call.
                left,right=frame.monitor_decks
                frame.deck_feedback=contact_feedback(left),contact_feedback(right)
                if hasattr(frame,'deck_index'):
                    # The header and both projected decks must agree even
                    # when a camera, theme or pitch edit arrives mid-draw.
                    # Never put frame in its own tuple: that would retain
                    # snapshots until the next cyclic collection.
                    pair=deck_frame(left),deck_frame(right)
                    frame.monitor_decks=frame.theme_decks=pair
                    focused=pair[frame.deck_index]
                    frame.geometry=focused.geometry
                    frame.values=focused.values
                    frame.contacts=focused.contacts
        if compose and self._compose(frame,view,positions,moving,shade,paint,performance,guide_key):
            return True
        if not direct:return False
        paint(frame)
        return True

    def _compose(self,c,view,positions,moving,shade,paint,performance,guide_key):
        self._reserve_menu(view,positions)
        # The guide is opaque and its signature includes all visible values.
        # Keep the existing slide target valid through inspection and exit.
        if view==GUIDE and not moving and guide_key and self.capture:
            # GLES fractional glyphs can round differently on a target.
            # Paint changes directly, then reuse the exact window pixels.
            key=guide_key(c)
            if not self.window_guide:self._swap_guide()
            if self.window_guide and key is not None and key==self.guide_key:
                if not self._copy(GUIDE):return self._fail()
                if getattr(self.d,'profile',{}) is not None:self.d.renderer_info['guide_transition_cache_hits']+=1
                return True
            update=self._guide_update(c,key,paint,True)
            self.ready.discard(GUIDE)
            try:update()
            finally:self.window_guide=False
            self.saved[view]=c
            if getattr(self.d,'profile',{}) is not None:self.d.renderer_info['guide_transition_cache_misses']+=1
            if self.capture(self.textures[GUIDE]):
                self.ready.add(GUIDE);self.window_guide=True;self.guide_key=key
            else:self.capture=None;self.spare_key=None
            return True
        software_guide=view==GUIDE and guide_key and self.d.renderer_info.get('name')=='software'
        if view in MENUS and not moving and not software_guide:
            paint(c);self.saved[view]=c;self.ready.discard(view)
            return True
        if view in MENUS:
            if moving:self._backdrop(c,performance,shade)
            key=guide_key(c) if view==GUIDE and guide_key is not None else None
            files=files_signature(c) if view==FILES else None
            if view==GUIDE and self.window_guide and key!=self.guide_key:self._swap_guide()
            reuse=view in self.ready and (
                (view==GUIDE and key is not None and key==self.guide_key) or
                (view==FILES and files is not None and files==self.files_key))
            if not reuse:
                update=self._guide_update(c,key,paint,False) if view==GUIDE else lambda:paint(c)
                if not self._paint(view,update):return self._fail()
                if view==FILES:self.files_key=files
                if view==GUIDE:
                    self.guide_key=key
                    if getattr(self.d,'profile',{}) is not None:self.d.renderer_info['guide_transition_cache_misses']+=1
            elif view==GUIDE:
                if getattr(self.d,'profile',{}) is not None:self.d.renderer_info['guide_transition_cache_hits']+=1
            self.saved[view]=c
        else:self._backdrop(c,paint,shade)
        for layer,fraction in positions:
            if fraction>=1:continue
            if layer not in self.ready:
                if layer not in self.saved:continue
                # Settled menus draw to the window. Check the last displayed
                # browser just once on exit, while the entry texture still
                # holds the previous rows. Other panels may have reclaimed it.
                saved=self.saved[layer]
                files=files_signature(saved) if layer==FILES else None
                if files is not None and files==self.files_key:
                    self.ready.add(FILES)
                elif not self._paint(layer,lambda:paint(saved)):return self._fail()
                if layer==FILES:self.files_key=files
                if layer==GUIDE:
                    self.guide_key=guide_key(self.saved[layer]) if guide_key is not None else None
                    if getattr(self.d,'profile',{}) is not None:self.d.renderer_info['guide_transition_cache_misses']+=1
            x,y=SIZE[layer]
            if not self._copy(layer,round(x*fraction),round(y*fraction)):return self._fail()
        return True
    def _fail(self):
        self.available=False;self.motion.disable();return False


def deck_frame(c):
    deck=copy(c)
    deck.geometry=copy(c.geometry)
    deck.values=c.values.copy()
    deck.contacts=c.contacts.copy()
    return deck


def performance_copy(c):
    result=copy(c);result.view=0;result.help=False;result.menu_backdrop=True
    return result


def menu_snapshot(c):
    from menu_cache import settings_snapshot
    result=settings_snapshot(c)
    result.menu_frozen=True
    if c.view==3 and c.browser is not None:
        state=c.browser.snapshot()
        # FileBrowser publishes a new immutable index on each edit. Retain
        # that version for the slide even if the draft changes underneath.
        selection=state['selection']
        if not isinstance(selection,MappingProxyType):selection=dict(selection)
        state=dict(state,selection=selection,entries=tuple(state['entries']),selected=tuple(state['selected']))
        result.browser=copy(c.browser)
        result.browser.snapshot=lambda:state
    return result


def files_signature(c):
    # Only the frozen browser has the same rows at lookup and paint time.
    # The deck label is drawn over the cached menu. Other overlays can
    # change independently, including expiry partway through a slide.
    if not getattr(c,'menu_frozen',False) or c.browser is None:return None
    if (c.contacts or c.help or c.calibrating or c.load_question is not None or
            c.encoder_popup or c.button_popup or c.quick_setting_popup or
            getattr(c,'settings_migration',None) is not None):return None
    from menu_cache import browser_key
    from palette import deck_palette
    from settings_ui import value
    index=getattr(c,'deck_index',None)
    return index,browser_key(c.browser.snapshot(),deck_palette(c.theme,index or 0),
                             c.shift,value(c,'playback_policy'))


GuideFrame=namedtuple('GuideFrame','theme deck selected live shifted mix context items')

def guide_signature(c):
    from control_guide import controls,context
    return GuideFrame(c.theme,c.deck_index,c.guide_selected,c.guide_live,bool(c.shift or c.guide_shift),c.values['mix'],context(c),tuple(controls(c)))
