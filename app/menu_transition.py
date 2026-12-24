# SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0
"""Bounded menu motion and SDL composition; settled performance stays direct."""
import ctypes as C
import threading
from types import MappingProxyType
import time
from copy import copy
from display import Rect

GUIDE=4
MENUS=(2,3,GUIDE)
SIZE={2:(1024,0),3:(0,-600),GUIDE:(-1024,0)}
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
    def snapshot(self,now=None):
        with self.lock:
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


class MenuPresentation:
    BYTES=len(MENUS)*1024*600*4
    def __init__(self,display,motion):
        self.d=display;self.motion=motion;self.textures={}
        self.ready=set();self.saved={};self.guide_key=None
        self.state_lock=getattr(getattr(display,'menu_cache',None),'state_lock',threading.RLock())
        if display.renderer_info['flags']&8:
            for key in MENUS:
                texture=display.s.SDL_CreateTexture(display.renderer,0x16362004,2,1024,600)
                if not texture:break
                self.textures[key]=texture;display.textures.append(texture)
                display.s.SDL_SetTextureBlendMode(texture,0)
        self.available=len(self.textures)==len(MENUS)
        display.renderer_info['menu_transition_bytes']=len(self.textures)*1024*600*4
        display.renderer_info.update(guide_transition_cache_hits=0,guide_transition_cache_misses=0)
        if self.available:motion.enabled=True
        else:motion.disable()
    def _paint(self,key,paint):
        d=self.d;d.flush();previous=d.s.SDL_GetRenderTarget(d.renderer)
        old_clip=Rect();clipped=d.s.SDL_RenderIsClipEnabled(d.renderer)
        d.s.SDL_RenderGetClipRect(d.renderer,C.byref(old_clip))
        if d.s.SDL_SetRenderTarget(d.renderer,self.textures[key]):return False
        try:
            d.s.SDL_RenderSetClipRect(d.renderer,None);paint();d.flush()
        except BaseException:
            d.discard_pending();raise
        finally:
            d.s.SDL_SetRenderTarget(d.renderer,previous)
            d.s.SDL_RenderSetClipRect(d.renderer,C.byref(old_clip) if clipped else None)
        self.ready.add(key);return True
    def _copy(self,key,x=0,y=0):
        d=self.d;d.flush();rect=Rect(x,y,1024,600)
        return not d.s.SDL_RenderCopy(d.renderer,self.textures[key],None,C.byref(rect))
    def _backdrop(self,c,paint,shade):
        if shade>=1:
            self.d.palette['background']=(0,0,0);self.d.clear()
        else:
            paint(c)
            if shade>0:self.d.alpha_rect(0,0,1024,600,(0,0,0),round(shade*255))
    def draw(self,c,paint,performance,freeze=copy,guide_key=None):
        if not self.available:return False
        with self.state_lock:
            target,positions,moving,shade=self.motion.snapshot()
            view=panel(c)
            if target!=view:return False
            if view not in MENUS and not moving:return False
            c=freeze(c) if view in MENUS else copy(c)
        if view in MENUS and not moving:
            paint(c);self.saved[view]=c;self.ready.discard(view)
            return True
        if view in MENUS:
            self._backdrop(c,performance,shade)
            key=guide_key(c) if view==GUIDE and guide_key is not None else None
            if view!=GUIDE or view not in self.ready or key is None or key!=self.guide_key:
                if not self._paint(view,lambda:paint(c)):return self._fail()
                if view==GUIDE:
                    self.guide_key=key;self.d.renderer_info['guide_transition_cache_misses']+=1
            elif view==GUIDE:self.d.renderer_info['guide_transition_cache_hits']+=1
            self.saved[view]=c
        else:self._backdrop(c,paint,shade)
        for layer,fraction in positions:
            if fraction>=1:continue
            if layer not in self.ready:
                if layer not in self.saved:continue
                if not self._paint(layer,lambda layer=layer:paint(self.saved[layer])):return self._fail()
                if layer==GUIDE:
                    self.guide_key=guide_key(self.saved[layer]) if guide_key is not None else None
                    self.d.renderer_info['guide_transition_cache_misses']+=1
            x,y=SIZE[layer]
            if not self._copy(layer,round(x*fraction),round(y*fraction)):return self._fail()
        return True
    def _fail(self):
        self.available=False;self.motion.disable();return False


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


def guide_signature(c):
    from control_guide import controls,context
    return (c.theme,c.deck_index,c.guide_selected,c.guide_live,bool(c.shift or c.guide_shift),c.values['mix'],context(c),tuple(controls(c)))
