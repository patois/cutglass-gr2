# SPDX-License-Identifier: MIT
"""Full-screen, asynchronous directory browser with ordered multi-selection."""
from dataclasses import dataclass
import os
from pathlib import Path
import threading
from playlist import EXTENSIONS

ROWS=6
ROW_RECTS=tuple((24,108+i*62,976,56) for i in range(ROWS))
ACTIONS=((24,518,144,50,'PARENT'),(180,518,180,50,'SELECT ALL'),(372,518,216,50,'CLEAR SELECTION'),(600,518,196,50,'LOAD'),(808,518,192,50,'CLOSE'))

@dataclass(frozen=True)
class Entry:
    path:Path
    directory:bool
    @property
    def name(self):return self.path.name or str(self.path)

class FileBrowser:
    def __init__(self,path=None,*,root='/media'):
        self.root=Path(root).resolve();self.path=self.safe_path(path) or self.root
        self.held={}
        self.entries=();self.cursor=0;self.offset=0;self.selected=[];self.selection={};self.ordered=();self.error='';self.loading=False
        self.lock=threading.Lock();self.event=threading.Event();self.stop=threading.Event();self.sequence=0
        self.thread=threading.Thread(target=self._scan_loop,daemon=True);self.thread.start()
    def safe_path(self,path):
        try:
            value=Path(path).resolve() if path is not None else self.root
            return value if value.is_relative_to(self.root) else None
        except (OSError,ValueError,RuntimeError):return None
    def press(self,token,target=None):
        with self.lock:
            if target is None:self.held.pop(token,None)
            else:self.held[token]=target
    def clear_pressed(self):
        with self.lock:self.held.clear()
    def open(self,path=None):
        with self.lock:
            if path is not None:self.path=self.safe_path(path) or self.root
            self.sequence+=1;self.loading=True;self.error='';self.entries=();self.cursor=self.offset=0
        self.event.set()
    def copy_navigation_from(self,other):
        state=other.snapshot()
        if self.safe_path(state['path'])!=state['path']:return False
        with self.lock:
            self.sequence+=1;self.held.clear()
            self.path=state['path'];self.entries=state['entries']
            self.cursor=state['cursor'];self.offset=state['offset']
            self.selected=list(state['selected']);self._index_selection()
            self.error=state['error'];self.loading=state['loading']
        if state['loading']:self.event.set()
        return True
    def close(self):self.stop.set();self.event.set();self.thread.join(timeout=1)
    def snapshot(self):
        with self.lock:return dict(pressed=frozenset(self.held.values()),root=self.root,path=self.path,entries=self.entries,cursor=self.cursor,offset=self.offset,selected=self.ordered,selection=self.selection,loading=self.loading,error=self.error,action=ACTIONS[self.cursor-len(self.entries)][4] if len(self.entries)<=self.cursor<len(self.entries)+len(ACTIONS) else None)
    def move(self,delta):
        with self.lock:
            self.cursor=max(0,min(max(0,len(self.entries)-1),self.cursor+int(delta)))
            self.offset=max(0,min(self.offset,self.cursor))
            if self.cursor>=self.offset+ROWS:self.offset=self.cursor-ROWS+1
    def navigate(self,delta):
        with self.lock:
            self.cursor=max(0,min(len(self.entries)+len(ACTIONS)-1,self.cursor+int(delta)))
            if self.cursor<len(self.entries):
                self.offset=max(0,min(self.offset,self.cursor))
                if self.cursor>=self.offset+ROWS:self.offset=self.cursor-ROWS+1
    def _index_selection(self):
        self.selection={path:i+1 for i,path in enumerate(self.selected)};self.ordered=tuple(self.selected)
    def set_selection(self,paths):
        with self.lock:self.selected=list(dict.fromkeys(q for p in paths if (q:=self.safe_path(p)) is not None));self._index_selection()
    def toggle(self,path):
        path=self.safe_path(path)
        if path is None:return
        with self.lock:
            if path in self.selection:self.selected.remove(path)
            else:self.selected.append(path)
            self._index_selection()
    def current(self):
        with self.lock:return self.entries[self.cursor] if 0<=self.cursor<len(self.entries) else None
    def activate(self,entry=None):
        entry=entry or self.current()
        if entry:
            with self.lock:
                if entry in self.entries:self.cursor=self.entries.index(entry)
            if entry.directory:self.open(entry.path)
            else:self.toggle(entry.path)
    def action(self,name):
        if name=='PARENT':
            with self.lock:path=self.path.parent
            self.open(path)
        elif name in ('SELECT ALL','ALL HERE'):
            with self.lock:
                self.selected.extend(e.path for e in self.entries if not e.directory and e.path not in self.selection)
                self._index_selection()
        elif name in ('CLEAR SELECTION','CLEAR PLAYLIST','CLEAR'):
            with self.lock:self.selected=[];self._index_selection()
    def _scan_loop(self):
        try:os.setpriority(os.PRIO_PROCESS,threading.get_native_id(),10)
        except (AttributeError,OSError):pass
        while not self.stop.is_set():
            self.event.wait();self.event.clear()
            if self.stop.is_set():break
            with self.lock:sequence=self.sequence;path=self.path
            try:
                entries=[]
                with os.scandir(path) as iterator:
                    for entry in iterator:
                        if self.stop.is_set():return
                        if entry.name.startswith('.') or self.safe_path(entry.path) is None:continue
                        try:
                            directory=entry.is_dir()
                            if directory or (entry.is_file() and Path(entry.name).suffix.lower() in EXTENSIONS):entries.append(Entry(self.safe_path(entry.path),directory))
                        except OSError:continue
                entries.sort(key=lambda e:(not e.directory,e.name.casefold()))
                error=''
            except OSError as err:entries=[];error=str(err)
            with self.lock:
                if sequence==self.sequence:self.entries=tuple(entries);self.error=error;self.loading=False

def draw_browser(d,browser,theme,*,shift=False):
    s=browser.snapshot();ink=theme['ink'];text=theme['text'];dim=theme['dim'];accent=theme['accent'];panel=theme['panel']
    d.rect(0,0,1024,600,ink);d.text(24,22,'VINYL / FILE PLAYLIST',text,3)
    d.text(24,62,str(s['path']).upper()[-115:],dim,1)
    d.text(24,82,'OP: SELECT / PUSH: OPEN / SHIFT+PUSH: PARENT / PRESET: LOAD',dim,1)
    count=len(s['selected']);label=str(count)+' SELECTED';d.text(1000-len(label)*12,66,label,accent,2)
    if s['loading']:d.text(40,150,'READING FOLDER...',dim,2)
    elif s['error']:d.text(40,150,s['error'].upper()[:76],theme['vinyl'],2)
    elif not s['entries']:d.text(40,150,'NO SUPPORTED AUDIO FILES / OPEN A FOLDER',dim,2)
    for i,rect in enumerate(ROW_RECTS):
        index=s['offset']+i
        if index>=len(s['entries']):break
        entry=s['entries'][index];x,y,w,h=rect;active=index==s['cursor'];chosen=s['selection'].get(entry.path)
        d.rect(x,y,w,h,theme['raised'] if entry.path in s['pressed'] else theme['active'] if active else panel)
        prefix='DIR' if entry.directory else f'{chosen:03d}' if chosen else ' + '
        if entry.path in s['pressed']:d.rect(x,y,w,3,accent)
        d.text(x+14,y+18,prefix,accent if chosen or entry.directory else dim,2)
        d.text(x+78,y+18,entry.name.upper()[:71],text,2)
    if s['entries']:
        d.text(24,489,f'{min(s["cursor"]+1,len(s["entries"]))} / {len(s["entries"])}',dim,1)
    d.text(170,489,'SELECTION ORDER = CONTINUOUS RECORD ORDER',dim,1)
    for x,y,w,h,name in ACTIONS:
        d.rect(x,y,w,h,theme['raised'] if name in s['pressed'] else theme['active'] if name=='LOAD' and count else panel)
        if s['action']==name or name in s['pressed']:
            d.line([(x,y),(x+w-1,y),(x+w-1,y+h-1),(x,y+h-1),(x,y)],accent)
            d.rect(x,y,w,3,accent)
        label=('APPEND' if shift else 'LOAD')+' '+str(count) if name=='LOAD' else name
        d.text(x+(w-len(label)*12)/2,y+18,label,accent if name=='LOAD' else text,2)
