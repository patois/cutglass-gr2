# SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0
"""Full-screen, asynchronous directory browser with ordered multi-selection."""
from contextlib import contextmanager
from dataclasses import dataclass
import errno
import heapq
import os
from pathlib import Path
from types import MappingProxyType
import threading
from playlist import EXTENSIONS

AUDIO_SUFFIXES=tuple(EXTENSIONS)
ROWS=6
ROW_RECTS=tuple((24,108+i*62,976,56) for i in range(ROWS))
ACTIONS=((24,518,144,50,'PARENT'),(180,518,180,50,'SELECT ALL'),(372,518,216,50,'CLEAR SELECTION'),(600,518,196,50,'LOAD'),(808,518,192,50,'CLOSE'))

HEADER_ACTIONS=((182,10,104,42,'FILES'),(292,10,154,42,'BOOKMARKS'),(610,10,216,42,'BOOKMARK'),(452,10,132,42,'SEARCH'))
ALL_ACTIONS=(*ACTIONS,*HEADER_ACTIONS)
CANCEL_SEARCH=(*HEADER_ACTIONS[2][:4],'CANCEL SEARCH')
BOOKMARK_ACTIONS=((260,518,240,50,'OPEN'),(524,518,240,50,'DELETE BOOKMARK'))

class Bookmarks:
    """Shared, ordered folder shortcuts; persistence belongs to session preferences."""
    def __init__(self,paths=(),*,root='/media'):
        self.root=Path(root).resolve();self.lock=threading.Lock();self.version=0;self.paths=()
        if isinstance(paths,(list,tuple)):
            self.paths=tuple(dict.fromkeys(q for p in paths if isinstance(p,str) and Path(p).is_absolute() and (q:=self.safe_path(p)) is not None))
    def safe_path(self,path):
        try:
            p=Path(path).resolve()
            return p if p.is_relative_to(self.root) else None
        except (OSError,ValueError,RuntimeError):return None
    def snapshot(self):
        with self.lock:return self.version,self.paths
    def value(self):return [str(p) for p in self.snapshot()[1]]
    def add(self,path):
        path=self.safe_path(path)
        try:available=path is not None and path.is_dir()
        except OSError:available=False
        if not available:return False
        with self.lock:
            if path in self.paths:return False
            self.paths=(*self.paths,path);self.version+=1;return True
    def remove(self,path):
        # Match the saved path first: a missing drive or changed symlink must
        # not make its bookmark impossible to remove.
        with self.lock:
            candidate=Path(path)
            if candidate not in self.paths:candidate=self.safe_path(path)
            if candidate not in self.paths:return False
            self.paths=tuple(p for p in self.paths if p!=candidate);self.version+=1;return True

@dataclass(frozen=True)
class Entry:
    path:Path
    directory:bool
    parent:bool=False
    @property
    def name(self):return '..' if self.parent else self.path.name or str(self.path)

def _drain(batch):
    # Release each temporary key during the merge, avoiding a long final
    # cleanup of every filename while the display waits for Python.
    while batch:
        yield batch.pop()

def _sort_entries(entries,pause):
    # list.sort holds the interpreter lock during comparisons. Keep those
    # spans short even when a drive has thousands of tracks in one folder.
    size=256
    if len(entries)<=size:
        entries.sort(key=lambda e:(not e.directory,e.name.casefold()))
        return entries
    batches=[]
    for start in range(0,len(entries),size):
        # Original index preserves scan order for equal case-folded names.
        batch=[(not e.directory,e.name.casefold(),i)
               for i,e in enumerate(entries[start:start+size],start)]
        batch.sort(reverse=True)
        batches.append(_drain(batch))
        if pause():return None
    ordered=[]
    for _,_,index in heapq.merge(*batches):
        ordered.append(entries[index])
        if len(ordered)%size==0 and pause():return None
    return ordered

@contextmanager
def scan_folder(path, *, with_stat=False):
    # The browser stores canonical absolute paths. Pin each component so
    # replacing a saved folder or ancestor with a link cannot redirect a scan.
    flags=os.O_DIRECTORY|os.O_NOFOLLOW
    search=flags|getattr(os,'O_PATH',os.O_RDONLY)
    fd=None
    try:
        for i,part in enumerate(path.parts):
            child=os.open(part,flags if i==len(path.parts)-1 else search,dir_fd=fd)
            if fd is not None:os.close(fd)
            fd=child
        with os.scandir(fd) as iterator:
            yield (iterator,os.fstat(fd)) if with_stat else iterator
    finally:
        if fd is not None:os.close(fd)

# Each unit is one US key width. Wider keys stagger the letter rows.
def keyboard_keys(shift):
    rows = (
        ('~!@#$%^&*()_+' if shift else '`1234567890-=', [('BACK', 2)]),
        ('QWERTYUIOP{}|' if shift else 'QWERTYUIOP[]\\', []),
        ('ASDFGHJKL:"' if shift else "ASDFGHJKL;'", [('ENTER', 2.5)]),
        ('ZXCVBNM<>?' if shift else 'ZXCVBNM,./', [('SHIFT', 3)]),
    )
    keys = []
    for row, (letters, tail) in enumerate(rows):
        units = (0, 1, 1.5, 0)[row]
        items = [('SHIFT', 2)] if row == 3 else []
        items.extend((ch, 1) for ch in letters)
        items.extend(tail)
        for key, width in items:
            keys.append((20 + int(units*66), 148 + row*86, int(width*66)-6, 78, key))
            units += width
    return (*keys, (20,492,180,84,'CANCEL'), (208,492,150,84,'CLEAR'),
            (366,492,396,84,'SPACE'), (770,492,234,84,'SEARCH'))

KEYBOARDS = (keyboard_keys(False), keyboard_keys(True))
QUERY_LIMIT = 80

def draw_keyboard(d, s, theme):
    d.rect(0,0,1024,600,theme['ink'])
    d.text(24,18,'SEARCH',theme['text'],3)
    d.text(166,12,'THIS FOLDER AND SUBFOLDERS',theme['dim'],1.5)
    d.text(166,32,str(s['path']).upper()[-73:],theme['text'],1.5)
    d.rect(20,60,984,68,theme['panel'])
    draft = s['draft']
    if draft:
        visible = draft[-51:]
        d.text(38,84,visible,theme['text'],3)
        d.rect(39+18*len(visible),79,3,31,theme['accent'])
    else:
        d.text(38,86,'TYPE A NAME OR PART OF A NAME',theme['dim'],2)
    for x,y,w,h,key in s['actions']:
        active = key == 'SHIFT' and s['symbols'] or key in ('SEARCH','ENTER') and draft.strip()
        color = 'raised' if key in s['pressed'] else 'active' if active else 'panel'
        d.rect(x,y,w,h,theme[color])
        size = 3 if len(key)==1 or key=='SEARCH' else 2
        d.text(x+(w-len(key)*6*size)//2,y+(h-7*size)//2,key,theme['text'],size)
        if key in s['pressed'] or active:d.rect(x,y+h-4,w,4,theme['accent'])

def search_audio(root, query, cancelled):
    """Walk real directories across mounted media, one pinned scan at a time."""
    pending = [root]
    matches = []
    needle = query.casefold()
    skipped = False
    visited = set()
    while pending:
        if cancelled():return None
        folder = pending.pop()
        try:
            with scan_folder(folder, with_stat=True) as (iterator, info):
                identity=(info.st_dev,info.st_ino)
                if identity in visited:continue
                visited.add(identity)
                for i,item in enumerate(iterator):
                    if i and i%128==0 and cancelled():return None
                    if item.name.startswith('.'):continue
                    try:
                        if item.is_dir(follow_symlinks=False):
                            pending.append(folder/item.name)
                        elif (item.name.lower().endswith(AUDIO_SUFFIXES)
                              and needle in item.name.casefold()
                              and item.is_file(follow_symlinks=False)):
                            matches.append(Entry(folder/item.name,False))
                    except OSError:skipped = True
        except OSError:
            if folder == root:return [], 'MEDIA UNAVAILABLE'
            skipped = True
    ordered = _sort_entries(matches,cancelled)
    if ordered is None:return None
    return ordered, 'SOME ITEMS COULD NOT BE READ' if skipped else ''


class FileBrowser:
    def __init__(self,path=None,*,root='/media',bookmarks=None):
        self.root=Path(root).resolve();self.path=self.safe_path(path) or self.root
        self.query='';self.draft=None;self.symbols=False
        self.held={};self.bookmarks=bookmarks if bookmarks is not None else Bookmarks(root=self.root)
        self.favourites=False;self.bookmark_version=-1;self.bookmark_focus=None
        self.entries=(self.parent_entry(),);self.cursor=0;self.offset=0;self.selected=[];self.selection=MappingProxyType({});self.ordered=();self.error='';self.loading=False
        self.lock=threading.Lock();self.event=threading.Event();self.stop=threading.Event();self.sequence=0
        self.thread=threading.Thread(target=self._scan_loop,daemon=True);self.thread.start()
    def safe_path(self,path):
        try:
            value=Path(path).resolve() if path is not None else self.root
            return value if value.is_relative_to(self.root) else None
        except (OSError,ValueError,RuntimeError):return None
    def parent_entry(self,path=None):
        # The loading row only needs the stored canonical path. Resolving
        # each ancestor here would block input on storage every time Files
        # reopens. The worker pins every component before reading the folder.
        if path is None:
            parent=self.path.parent if self.path!=self.root else self.root
        else:
            parent=path.parent
            if self.safe_path(parent)!=parent:parent=self.root
        return Entry(parent,True,True)
    def press(self,token,target=None):
        with self.lock:
            if target is None:self.held.pop(token,None)
            else:self.held[token]=target
    def clear_pressed(self):
        with self.lock:self.held.clear()
    def _queue_folder(self,path):
        # Called under the browser lock with an already resolved folder.
        # Leave storage access to scan_folder, including after a row has
        # been replaced by a link since the last scan.
        self.path=path if path.is_relative_to(self.root) and '..' not in path.parts else self.root
        self.query='';self.draft=None
        self.sequence+=1;self.favourites=False;self.loading=True;self.error=''
        self.entries=(self.parent_entry(),);self.cursor=self.offset=0
        self.event.set()
    def leave(self):
        with self.lock:
            self.draft=None
            if self.query:
                self.sequence+=1;self.event.clear()
                self.query='';self.loading=False
                self.entries=();self.offset=self.cursor=0
    def edit_search(self):
        with self.lock:
            self.draft=self.query
            self.symbols=False
    def key(self,key):
        with self.lock:
            if self.draft is None:return
            if key=='CANCEL':self.draft=None
            elif key in ('SEARCH','ENTER'):
                query=self.draft.strip()
                if not query:return
                self.query=query;self.draft=None;self.favourites=False
                self.sequence+=1;self.loading=True;self.error=''
                self.entries=(Entry(self.path,True,True),)
                self.cursor=self.offset=0
                self.event.set()
            elif key=='SHIFT':self.symbols=not self.symbols
            elif key=='BACK':self.draft=self.draft[:-1]
            elif key=='CLEAR':self.draft=''
            elif len(self.draft)<QUERY_LIMIT and (len(key)==1 or key=='SPACE'):
                self.draft+=' ' if key=='SPACE' else key
                self.symbols=False
    def open(self,path=None):
        if path is not None:path=self.safe_path(path) or self.root
        with self.lock:
            self._queue_folder(self.path if path is None else path)
    def _refresh_favourites(self):
        version,paths=self.bookmarks.snapshot()
        if self.favourites and version!=self.bookmark_version:
            current=self.entries[self.cursor].path if 0<=self.cursor<len(self.entries) else None
            self.entries=tuple(Entry(p,True) for p in paths);self.bookmark_version=version
            self.cursor=paths.index(current) if current in paths else min(self.cursor,max(0,len(paths)-1))
            self.offset=min(self.offset,self.cursor)
            if self.bookmark_focus not in paths:self.bookmark_focus=self.entries[self.cursor].path if 0<=self.cursor<len(self.entries) else None
    def show_favourites(self):
        with self.lock:
            self.query='';self.draft=None
            self.sequence+=1;self.favourites=True;self.loading=False;self.error='';self.held.clear()
            self.entries=();self.cursor=self.offset=0;self.bookmark_version=-1;self.bookmark_focus=None
            self._refresh_favourites()
    def bookmark(self,*,remove=False):
        with self.lock:
            self._refresh_favourites()
            path=self.entries[self.cursor].path if self.favourites and 0<=self.cursor<len(self.entries) else self.path
        changed=self.bookmarks.remove(path) if remove else self.bookmarks.add(path)
        with self.lock:
            self.error='' if remove or changed or path in self.bookmarks.snapshot()[1] else 'FOLDER UNAVAILABLE / CONNECT DRIVE TO BOOKMARK'
            self._refresh_favourites()
        return changed
    def copy_navigation_from(self,other):
        state=other.snapshot()
        if self.safe_path(state['path'])!=state['path']:return False
        with self.lock:
            self.sequence+=1;self.held.clear()
            self.query=state['query'];self.draft=state['draft'];self.symbols=state['symbols']
            self.path=state['path'];self.entries=state['entries'];self.favourites=state['favourites']
            self.bookmark_version=self.bookmarks.snapshot()[0] if self.bookmarks is other.bookmarks else -1
            self.cursor=state['cursor'];self.offset=state['offset'];self.bookmark_focus=state['bookmark']
            self.selected=list(state['selected']);self._index_selection()
            self.error=state['error'];self.loading=state['loading']
            if self.loading:self.event.set()
        return True
    def close(self):self.stop.set();self.event.set();self.thread.join(timeout=1)
    def saved_path(self):
        with self.lock:return self.path
    def snapshot(self):
        with self.lock:
            self._refresh_favourites()
            _,paths=self.bookmarks.snapshot()
            if self.favourites and 0<=self.cursor<len(self.entries):self.bookmark_focus=self.entries[self.cursor].path
            actions=visible_actions(self.favourites,self.query,self.loading)
            index=self.cursor-len(self.entries)
            action=actions[index][4] if 0<=index<len(actions) else None
            if self.draft is not None:
                actions=KEYBOARDS[self.symbols];action=None
            current=self.entries[self.cursor] if self.draft is None and 0<=self.cursor<len(self.entries) else None
            return dict(query=self.query,draft=self.draft,symbols=self.symbols,current=current,
                        pressed=frozenset(self.held.values()),root=self.root,path=self.path,
                        entries=self.entries,cursor=self.cursor,offset=self.offset,
                        selected=self.ordered,selection=self.selection,loading=self.loading,
                        error=self.error,favourites=self.favourites,
                        bookmark=self.bookmark_focus if self.favourites else None,
                        bookmarked=self.path in paths,bookmark_count=len(paths),
                        actions=actions,action=action)
    def move(self,delta):
        with self.lock:
            self._refresh_favourites()
            # A drag moves the visible rows immediately. Operator navigation
            # instead keeps the viewport still until focus reaches its edge.
            self.offset=max(0,min(len(self.entries)-ROWS,self.offset+int(delta)))
            end=max(0,min(len(self.entries),self.offset+ROWS)-1)
            self.cursor=max(self.offset,min(end,self.cursor+int(delta)))
            if self.favourites and self.entries:self.bookmark_focus=self.entries[self.cursor].path
    def navigate(self,delta):
        with self.lock:
            self._refresh_favourites()
            if self.draft is not None:return
            self.cursor=max(0,min(len(self.entries)+len(visible_actions(self.favourites,self.query,self.loading))-1,self.cursor+int(delta)))
            if self.cursor<len(self.entries):
                self.offset=max(0,min(self.offset,self.cursor))
                if self.cursor>=self.offset+ROWS:self.offset=self.cursor-ROWS+1
                if self.favourites:self.bookmark_focus=self.entries[self.cursor].path
    def _index_selection(self):
        self.selection=MappingProxyType({path:i+1 for i,path in enumerate(self.selected)});self.ordered=tuple(self.selected)
    def set_selection(self,paths):
        selected=list(dict.fromkeys(q for p in paths if (q:=self.safe_path(p)) is not None))
        with self.lock:self.selected=selected;self._index_selection()
    def toggle(self,path):
        original=path
        path=self.safe_path(path)
        if path is None or self.query and path!=original:return
        with self.lock:
            if path in self.selection:self.selected.remove(path)
            else:self.selected.append(path)
            self._index_selection()
    def current(self):
        with self.lock:
            self._refresh_favourites()
            return self.entries[self.cursor] if 0<=self.cursor<len(self.entries) else None
    def activate(self,entry=None,*,remove=False):
        entry=entry or self.current()
        if not entry:return False
        with self.lock:
            self._refresh_favourites()
            if self.cursor>=len(self.entries) or self.entries[self.cursor]!=entry:
                try:self.cursor=self.entries.index(entry)
                except ValueError:return False
            favourites=self.favourites
            if favourites:self.bookmark_focus=entry.path
            elif entry.directory:
                self._queue_folder(entry.path)
                return False
        if favourites:
            if remove:
                changed=self.bookmarks.remove(entry.path)
                with self.lock:self.error='';self._refresh_favourites()
                return changed
            path=self.safe_path(entry.path)
            try:available=path is not None and path.is_dir()
            except OSError:available=False
            if not available:
                with self.lock:self.error='BOOKMARK UNAVAILABLE / CONNECT DRIVE OR DELETE BOOKMARK'
                return False
            with self.lock:self._queue_folder(path)
        else:self.toggle(entry.path)
        return False
    def action(self,name):
        if name=='PARENT':
            with self.lock:
                parent=self.entries[0] if self.entries and self.entries[0].parent else self.parent_entry()
                self._queue_folder(self.path if self.favourites else parent.path)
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
            self.event.wait()
            if self.stop.is_set():break
            with self.lock:
                self.event.clear()
                if self.favourites:continue
                sequence=self.sequence;path=self.path;query=self.query
            if query:
                result=search_audio(path,query,lambda:self.stop.wait(.0001) or sequence!=self.sequence)
                if result is not None:
                    entries,error=result
                    self._publish(sequence,Entry(path,True,True),entries,error)
                    del entries,result
                continue
            entries=[];seen=set()
            try:
                with scan_folder(path) as iterator:
                    for index,entry in enumerate(iterator):
                        # A warm filesystem may supply hundreds of names
                        # without releasing the interpreter to the display.
                        if index and index%128==0:self.stop.wait(.0001)
                        if self.stop.is_set():return
                        if sequence!=self.sequence:break
                        if entry.name.startswith('.'):continue
                        try:
                            audio=entry.name.lower().endswith(AUDIO_SUFFIXES)
                            if entry.is_symlink():
                                target=self.safe_path(path/entry.name)
                                if target is None:continue
                                directory=entry.is_dir()
                            else:
                                directory=entry.is_dir(follow_symlinks=False)
                                if not directory and not audio:continue
                                target=path/entry.name
                            if target in seen:continue
                            if directory or (audio and entry.is_file()):
                                seen.add(target);entries.append(Entry(target,directory))
                        except OSError:continue
                if sequence!=self.sequence:continue
                seen.clear()
                entries=_sort_entries(entries,lambda:self.stop.wait(.0001) or sequence!=self.sequence)
                if entries is None:continue
                if self.safe_path(path)!=path:raise OSError('FOLDER CHANGED / CHOOSE PARENT AND OPEN AGAIN')
                error=''
            except OSError as err:
                entries=[]
                if err.errno in (errno.ENOENT,errno.ENODEV,errno.EIO,errno.ESTALE):
                    error='FOLDER UNAVAILABLE / CHECK DRIVE OR CHOOSE PARENT'
                elif err.errno in (errno.ENOTDIR,errno.ELOOP):
                    error='FOLDER CHANGED / CHOOSE PARENT AND OPEN AGAIN'
                elif err.errno in (errno.EACCES,errno.EPERM):
                    error='ACCESS DENIED / CHOOSE PARENT'
                else:error=str(err)
            finally:del seen
            if self.stop.is_set():return
            if sequence!=self.sequence:continue
            self._publish(sequence,self.parent_entry(path),entries,error)
            del entries

    def _publish(self,sequence,parent,entries,error):
        entries.insert(0,parent)
        published=tuple(entries)
        with self.lock:
            if sequence==self.sequence and not self.favourites:
                # Keep Operator focus on the same action as rows arrive.
                if self.cursor>=len(self.entries):
                    self.cursor+=len(published)-len(self.entries)
                    # CANCEL SEARCH disappears on completion. Focus SEARCH,
                    # invalidating any pending push on the former button.
                    self.cursor=min(self.cursor,len(published)+len(visible_actions(False,self.query))-1)
                self.entries=published;self.error=error;self.loading=False

def visible_actions(bookmarks,query='',loading=False):
    if bookmarks:return (*BOOKMARK_ACTIONS,*HEADER_ACTIONS[:2],HEADER_ACTIONS[-1])
    if query:
        actions=(*ACTIONS,*HEADER_ACTIONS[:2],HEADER_ACTIONS[-1])
        return (*actions,CANCEL_SEARCH) if loading else actions
    return ALL_ACTIONS

def action_label(name,state,shift):
    if name=='LOAD':return ('APPEND' if shift else 'LOAD')+' '+str(len(state['selected']))
    if name=='BOOKMARK':return 'REMOVE BOOKMARK' if shift else 'ADD BOOKMARK'
    return name

def entry_label(entry,favourites):
    # Preserve the extension and mix/take suffix of similarly named tracks.
    # Uppercasing can expand a character into multiple glyphs.
    if favourites:return str(entry.path).upper()[-71:]
    text=entry.name.upper()
    return text if len(text)<=71 else text[:43]+'...'+text[-25:]

def browser_hint(state,shift):
    """Describe the next Operator push using the same snapshot as the rows."""
    if state['error']:return state['error'].upper()[:110]
    if state['action']=='CANCEL SEARCH':return 'PUSH TO STOP SEARCH AND RETURN TO FILES'
    if state['action']=='SEARCH':return 'PUSH TO SEARCH THIS FOLDER AND SUBFOLDERS'
    if state.get('query'):
        if state['action']=='FILES' or state['action']=='PARENT' or shift and not state['action']:return 'RETURN TO FILES'
        if state['loading']:return 'SEARCHING THIS FOLDER AND SUBFOLDERS...'
        if len(state['entries'])==1:return 'NO MATCHES / TAP SEARCH TO EDIT'
        if state['current'] and state['current'].parent:return 'RETURN TO FILES'
    if state['loading']:return 'READING FOLDER...'
    action=state['action'];favourites=state['favourites']
    if action=='FILES':return 'PUSH TO RETURN TO FILES' if favourites else 'FILES OPEN'
    if action=='BOOKMARK':
        if shift:return 'PUSH TO REVIEW REMOVAL' if state['bookmarked'] else 'FOLDER NOT BOOKMARKED'
        return 'FOLDER ALREADY BOOKMARKED' if state['bookmarked'] else 'PUSH TO BOOKMARK THIS FOLDER'
    if favourites:
        if not state['entries']:return 'NO BOOKMARKS / CHOOSE FILES TO ADD ONE'
        if action=='DELETE BOOKMARK' or shift and action!='OPEN':
            return 'PUSH TO REVIEW REMOVAL / FILES STAY ON DISK'
        if action=='BOOKMARKS':return 'BOOKMARKS SHARED BY BOTH DECKS'
        return 'PUSH TO OPEN FOLDER / SELECTION STAYS'
    if action=='BOOKMARKS':return 'PUSH TO OPEN BOOKMARKS'
    count=len(state['selected'])
    if action=='LOAD':
        if not count:return 'SELECT AT LEAST ONE FILE FIRST'
        return 'PUSH TO APPEND TO PLAYLIST' if shift else 'PUSH TO REPLACE PLAYLIST / SHIFT TO APPEND'
    parent='AT TOP FOLDER' if state.get('root')==state['path'] else 'PUSH TO GO UP A FOLDER'
    if shift or action=='PARENT':return parent
    if action=='SELECT ALL':return 'PUSH TO ADD UNSELECTED FILES IN THIS FOLDER'
    if action=='CLEAR SELECTION':return 'PUSH TO CLEAR SELECTION / PLAYLIST STAYS'
    if action=='CLOSE':return 'PUSH TO CLOSE AND DISCARD SELECTION'
    entries=state['entries'];cursor=state['cursor']
    if not 0<=cursor<len(entries):return ''
    entry=entries[cursor]
    if entry.parent and len(entries)==1:return 'NO SUPPORTED AUDIO FILES / CHECK DRIVE' if state.get('root')==state['path'] else 'NO SUPPORTED AUDIO FILES / PUSH TO GO UP'
    if entry.directory:return parent if entry.parent else 'PUSH TO OPEN FOLDER'
    number=state['selection'].get(entry.path)
    if number:return f'PUSH TO DESELECT {number:03d} / PRESET TO LOAD'
    return f'PUSH TO SELECT AS {count+1:03d}'


def draw_browser(d,browser,theme,*,shift=False,order_label=None,state=None):
    # SDL software geometry drops the last row/column of some atlas glyphs,
    # including the entire underscore. Use integer source rectangles for this
    # page only. Restore geometry before the next scene or overlay.
    geometry=getattr(d,'geometry_text',None)
    if geometry and getattr(d,'renderer_info',{}).get('name')=='software':
        d.geometry_text=None
        try:return _draw_browser(d,browser,theme,shift,order_label,state)
        finally:d.geometry_text=geometry
    return _draw_browser(d,browser,theme,shift,order_label,state)

def _draw_browser(d,browser,theme,shift,order_label,state):
    s=browser.snapshot() if state is None else state;ink=theme['ink'];text=theme['text'];dim=theme['dim'];accent=theme['accent'];panel=theme['panel']
    if s.get('draft') is not None:return draw_keyboard(d,s,theme)
    query=s.get('query')
    d.rect(0,0,1024,600,ink);d.text(24,22,'BROWSER',text,3)
    d.rect(176,6,414,50,theme['raised'])
    folder=str(s['path']).upper()[-115:]
    if query:
        folder=folder[-max(12,86-len(query)):]+' / '+query
    d.text(24,62,folder,dim,1.5 if len(folder)<=78 else 1)
    hint='TURN OPERATOR TO MOVE / PUSH TO OPEN / SHIFT+PUSH TO REMOVE' if s['favourites'] else 'TURN OPERATOR TO MOVE / PRESET TO LOAD / SHIFT+PRESET TO APPEND'
    d.text(24,82,hint,dim,1.5)
    if order_label is not None:d.text(620,82,'SHIFT+MAC  '+order_label,dim,1.5)
    count=len(s['selected']);label=str(s['bookmark_count'])+(' BOOKMARK' if s['bookmark_count']==1 else ' BOOKMARKS') if s['favourites'] else str(count)+' SELECTED';d.text(1000-len(label)*12,66,label,accent,2)
    if s['favourites'] and not s['entries']:d.text(40,150,'NO BOOKMARKS / CHOOSE FILES THEN ADD BOOKMARK',dim,2)
    for i,rect in enumerate(ROW_RECTS):
        index=s['offset']+i
        if index>=len(s['entries']):break
        entry=s['entries'][index];x,y,w,h=rect;active=index==s['cursor'] or s['favourites'] and entry.path==s['bookmark'];chosen=s['selection'].get(entry.path)
        d.rect(x,y,w,h,theme['raised'] if entry.path in s['pressed'] else theme['active'] if active else panel)
        prefix='BMK' if s['favourites'] else 'UP ' if entry.parent else 'DIR' if entry.directory else f'{chosen:03d}' if chosen else ' + '
        if index==s['cursor']:d.rect(x,y,5,h,accent)
        if entry.path in s['pressed']:d.rect(x,y,w,3,accent)
        d.text(x+14,y+18,prefix,accent if chosen or entry.directory else dim,2)
        if query and not entry.parent:
            d.text(x+78,y+7,entry_label(entry,False),text,2)
            location=str(entry.path.parent).upper()
            d.text(x+78,y+33,location[-98:],dim,1.5)
        else:d.text(x+78,y+18,entry_label(entry,s['favourites']),text,2)
    if s['entries'] and not s['action']:
        position=f'{s["cursor"]+1} / {len(s["entries"])}'
        if query:position=f'{len(s["entries"])-1} FOUND' if not s['loading'] else ''
        d.text(24,487,position,dim,1.5 if len(position)<=14 else 1)
    footer=browser_hint(s,shift)
    if footer:d.text(170,485,footer,text,2 if len(footer)<=69 else 1)
    for x,y,w,h,name in s['actions']:
        selected=(name=='SEARCH' and query) or (name=='FILES' and not query and not s['favourites']) or (name=='BOOKMARKS' and s['favourites'])
        d.rect(x,y,w,h,theme['raised'] if name in s['pressed'] else theme['active'] if selected or name=='LOAD' and count else panel)
        if selected:d.rect(x,y+h-3,w,3,accent)
        if s['action']==name or name in s['pressed']:
            d.line([(x,y),(x+w-1,y),(x+w-1,y+h-1),(x,y+h-1),(x,y)],accent)
            d.rect(x,y,w,3,accent)
        label=action_label(name,s,shift)
        d.text(x+(w-len(label)*12)/2,y+(13 if name in ('FILES','BOOKMARKS','BOOKMARK','SEARCH','CANCEL SEARCH') else 18),label,dim if name in ('OPEN','DELETE BOOKMARK') and s['bookmark'] is None else accent if name in ('LOAD','CANCEL SEARCH') else text,2)
