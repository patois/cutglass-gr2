# SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0
"""Bounded, single-owner publication of detached JSON state snapshots."""
from copy import deepcopy
import json
import os
from pathlib import Path
import stat
import tempfile
import threading
import time


REPORT_REQUEST='work/runtime/diagnostics/status.request'
REPORT_SECONDS=900
DIAGNOSTIC_SLICE=.0005
SCALARS=frozenset((bool,int,float,str,type(None)))


def reporting_requested(root):
    """Only a recent, intentional marker enables periodic local reports."""
    try:info=(root/REPORT_REQUEST).lstat()
    except OSError:return False
    return stat.S_ISREG(info.st_mode) and 0<=time.time()-info.st_mtime<REPORT_SECONDS


def _diagnostic_blocks(value):
    """Batch small status fields while keeping large sections separate."""
    encode=json.JSONEncoder().encode
    yield '{'
    prefix=''
    group={}
    for name,section in value.items():
        separate=name in ('events','archived_peaks','decks','rendering')
        if group and (separate or len(group)==16):
            yield prefix+encode(group)[1:-1]
            prefix=', '
            group.clear()
        if not separate:
            group[name]=section
            continue
        if isinstance(section,(list,tuple)):
            yield prefix+encode(name)+': ['
            for j,row in enumerate(section):
                yield (', ' if j else '')+encode(row)
            yield ']'
        else:yield prefix+encode(name)+': '+encode(section)
        prefix=', '
    if group:yield prefix+encode(group)[1:-1]
    yield '}'


def _preference_blocks(value):
    """Use the native JSON encoder without handing it an entire playlist."""
    encode=json.JSONEncoder().encode
    def fields(mapping,split,parts):
        if not isinstance(mapping,dict) or split not in mapping or not isinstance(mapping[split],list):
            yield encode(mapping)
            return
        yield '{'
        group={}
        for key,entry in mapping.items():
            if key!=split:
                group[key]=entry
                continue
            if group:
                yield encode(group)[1:-1]+', '
                group.clear()
            yield encode(key)+': ['
            yield from parts(entry)
            yield ']'
        if group:yield ', '+encode(group)[1:-1]
        yield '}'
    def paths(items):
        for start in range(0,len(items),32):
            batch=items[start:start+32]
            try:body=', '.join(map(json.encoder.encode_basestring_ascii,batch))
            except TypeError:body=encode(batch)[1:-1]
            yield (', ' if start else '')+body
    def decks(items):
        for i,deck in enumerate(items):
            if i:yield ', '
            yield from fields(deck,'playlist_paths',paths)
    yield from fields(value,'decks',decks)


def atomic_json(path,value):
    """Stream serialization off the caller; leave the last file intact on error."""
    temporary=None
    path.parent.mkdir(parents=True,exist_ok=True)
    try:
        with tempfile.NamedTemporaryFile(mode='w',encoding='utf-8',dir=path.parent,
                                         prefix='.'+path.name+'-',delete=False) as out:
            temporary=Path(out.name)
            try:mode=stat.S_IMODE(path.stat().st_mode)
            except FileNotFoundError:mode=0o644
            os.chmod(temporary,mode)
            # iterencode alone still competes for Python's execution lock.
            # Flush small groups and explicitly yield after a short CPU budget,
            # so diagnostics/status cannot monopolize playback's UI thread.
            blocks=[];yielded=time.perf_counter()
            diagnostic=path.name in ('status.json','slow-frames.json') and isinstance(value,dict) and all(isinstance(k,str) for k in value)
            budget=DIAGNOSTIC_SLICE if diagnostic else .001
            preferences=path.name=='geometry.json' and isinstance(value,dict) and 'decks' in value
            if preferences:stream=_preference_blocks(value)
            elif diagnostic:stream=_diagnostic_blocks(value)
            else:stream=json.JSONEncoder().iterencode(value)
            limit=4 if preferences else 128
            timed=diagnostic or preferences
            for block in stream:
                blocks.append(block)
                if len(blocks)>=limit or (timed and time.perf_counter()-yielded>=budget):
                    out.write(''.join(blocks));blocks.clear()
                    if time.perf_counter()-yielded>=budget:
                        time.sleep(.001);yielded=time.perf_counter()
            if blocks:out.write(''.join(blocks))
            out.flush()
        os.replace(temporary,path)
    finally:
        if temporary is not None:temporary.unlink(missing_ok=True)


def detach_status(value):
    """Status is a JSON tree. Copy containers, sharing immutable scalars."""
    if isinstance(value,dict):return {k:v if type(v) in SCALARS else detach_status(v) for k,v in value.items()}
    if isinstance(value,(tuple,list)):return [v if type(v) in SCALARS else detach_status(v) for v in value]
    return value


class JsonStateWriter:
    """One active job and at most one latest pending snapshot per named file."""
    FILES={'preferences':'geometry.json','status':'status.json','frame_trace':'work/runtime/diagnostics/slow-frames.json'}
    def __init__(self,root,*,write=atomic_json):
        self.root=Path(root);self.write=write;self.condition=threading.Condition()
        self.pending={};self.latest={};self.finished={};self.errors={};self.notifications={}
        self.sequence=0;self.coalesced=0;self.published=0;self.active=None;self.closing=False
        self.reporting=reporting_requested(self.root)
        self.thread=threading.Thread(target=self._run,name='cutglass-state',daemon=True)
        self.thread.start()
    def submit(self,name,value,*,before=None):
        if name not in self.FILES:raise ValueError('Unknown state channel')
        return self._submit(name,deepcopy(value),before)
    def submit_preferences(self,snapshot,*,before=None):
        """Take ownership of a detached session snapshot, including its playlists."""
        return self._submit('preferences',snapshot,before)
    def submit_status(self,value,frames):
        snapshot=detach_status(value)
        window=frames.snapshot()
        def summarize():
            # Sorting the whole frame history can occupy several input
            # dispatches. Cooperate between columns on this worker only.
            start=time.perf_counter()
            def checkpoint():
                nonlocal start
                if time.perf_counter()-start>=DIAGNOSTIC_SLICE:
                    time.sleep(.001)
                    start=time.perf_counter()
            snapshot['rendering'].update(window.summary(checkpoint=checkpoint))
        return self._submit('status',snapshot,summarize)
    def submit_trace(self,value):
        # SlowFrameTrace exclusively creates detached, never-mutated rows.
        # Retaining these rows avoids copying the complete ring on the UI.
        return self._submit('frame_trace',value,None)
    def _submit(self,name,snapshot,before):
        with self.condition:
            if self.closing:raise RuntimeError('State writer is closed')
            self.sequence+=1;generation=self.sequence;self.latest[name]=generation
            if name in self.pending:self.coalesced+=1
            self.pending[name]=(generation,snapshot,before)
            self.condition.notify_all()
            return generation
    def _run(self):
        # Poll off the display thread, including when no writes are queued.
        # An interrupted diagnostic session expires without touching user data.
        next_check=time.monotonic()+1
        deadline=time.monotonic()+REPORT_SECONDS
        while True:
            if self.reporting and time.monotonic()>=next_check:
                self.reporting=time.monotonic()<deadline and reporting_requested(self.root)
                next_check=time.monotonic()+1
            with self.condition:
                ready=self.condition.wait_for(lambda:self.pending or self.closing,
                                              timeout=max(0,next_check-time.monotonic()) if self.reporting else None)
                if not ready:continue
                if not self.pending:return
                name=next(iter(self.pending));generation,value,before=self.pending.pop(name)
                self.active=name
            error=None
            try:
                if before is not None:before()
                self.write(self.root/self.FILES[name],value)
            except Exception as failure:
                error=str(failure) or type(failure).__name__
            # Release detached playlists and callbacks before going idle
            # or taking the submission lock for the next job.
            value=before=None
            with self.condition:
                self.finished[name]=generation;self.active=None
                if error is None:
                    self.published+=1;self.errors.pop(name,None);self.notifications.pop(name,None)
                else:
                    self.errors[name]=(generation,error);self.notifications[name]=error
                self.condition.notify_all()
    def flush(self,name=None,generation=None,timeout=None):
        with self.condition:
            targets={name:generation or self.latest.get(name,0)} if name else dict(self.latest)
            if not self.condition.wait_for(lambda:all(self.finished.get(n,0)>=g for n,g in targets.items()),timeout):
                raise TimeoutError('State publication did not finish')
            for channel,wanted in targets.items():
                failure=self.errors.get(channel)
                if failure is not None and failure[0]>=wanted:raise OSError(failure[1])
    def poll_errors(self):
        with self.condition:
            result=dict(self.notifications);self.notifications.clear();return result
    def snapshot(self):
        with self.condition:
            return dict(active=self.active,pending=list(self.pending),published=self.published,
                        coalesced=self.coalesced,errors={key:value[1] for key,value in self.errors.items()})
    def close(self):
        with self.condition:self.closing=True;self.condition.notify_all()
        self.thread.join()
