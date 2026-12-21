# SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0
"""Keep display and audio workers away from the first available CPU on Linux."""
import os
from pathlib import Path
import threading
import time

WORKERS={'cutglass-out':'output','cutglass-ain':'analog','cutglass-uin':'usb'}

def background_file_cpu():
    """Use the analysis CPU for file work, preserving constrained/opt-out hosts."""
    if os.environ.get('GR2_CPU_SEPARATION')=='0' or not hasattr(os,'sched_getaffinity'):return None
    try:
        allowed=sorted(os.sched_getaffinity(0))
        if len(allowed)<4:return None
        os.sched_setaffinity(0,{allowed[0]})
        return allowed[0]
    except (OSError,ValueError):return None

class ProcessingLayout:
    def __init__(self,task_root=Path('/proc/self/task')):
        self.task_root=task_root;self.main=threading.get_native_id();self.allowed=set();self.before={};self.display=None
        self.analysis=None
        self.info=dict(enabled=False,available_cpus=[],display_cpu=None,analysis_cpu=None,worker_cpus={},error='')
        if os.environ.get('GR2_CPU_SEPARATION')=='0' or not hasattr(os,'sched_getaffinity'):return
        try:
            self.allowed=set(os.sched_getaffinity(0));cpus=sorted(self.allowed);self.info['available_cpus']=cpus
            if len(cpus)<4:return
            self.analysis=cpus[0];self.display=cpus[2];self.output=cpus[3];self.capture=cpus[1]
            for tid in self.tasks():
                try:self.before[tid]=set(os.sched_getaffinity(tid))
                except ProcessLookupError:continue
            os.sched_setaffinity(self.main,{self.display})
        except (OSError,ValueError) as error:self.fallback(str(error))
    def prioritize_display(self):
        # Only the SDL owner, after audio and input have started. Keep normal
        # scheduling policy so FIFO audio always preempts display work.
        if self.display is None or not self.info['enabled']:return
        try:
            current=os.getpriority(os.PRIO_PROCESS,self.main)
            if current>-8:os.setpriority(os.PRIO_PROCESS,self.main,-8)
            self.info['display_nice']=os.getpriority(os.PRIO_PROCESS,self.main)
        except (AttributeError,OSError):
            self.info['display_nice']=None
    def tasks(self):
        names={}
        for path in self.task_root.iterdir():
            try:names[int(path.name)]=(path/'comm').read_text().strip()
            except (OSError,ValueError):continue
        return names
    def fallback(self,error):
        self.analysis=None
        self.info.update(enabled=False,display_cpu=None,analysis_cpu=None,worker_cpus={},error=error)
        if not self.allowed:self.display=None;return
        try:names=self.tasks()
        except OSError:names={self.main:''}
        for tid,name in names.items():
            try:
                current=set(os.sched_getaffinity(tid))
                if tid==self.main or name in WORKERS or current=={self.display}:
                    os.sched_setaffinity(tid,self.before.get(tid,self.allowed))
            except OSError:pass
        self.display=None
    def start_workers(self):
        if self.display is None:return
        try:
            # Keep startup-created audio/input threads on the full allowed set.
            # Display resources are already prepared; no drawing occurs here.
            for tid in self.tasks():
                try:
                    if tid not in self.before and set(os.sched_getaffinity(tid))=={self.display}:os.sched_setaffinity(tid,self.allowed)
                except ProcessLookupError:continue
            os.sched_setaffinity(self.main,self.allowed)
        except (OSError,ValueError) as error:self.fallback(str(error))
    def finish(self):
        if self.display is None:return self.info
        try:
            deadline=time.monotonic()+.25
            while True:
                names=self.tasks();workers={name:tid for tid,name in names.items() if name in WORKERS}
                if len(workers)==len(WORKERS):break
                if time.monotonic()>=deadline:
                    self.fallback('Audio worker names unavailable');return self.info
                time.sleep(.002)
            for name,tid in workers.items():
                target=self.output if WORKERS[name]=='output' else self.capture
                os.sched_setaffinity(tid,{target})
                if set(os.sched_getaffinity(tid))!={target}:raise OSError('Audio CPU placement not applied')
            # Threads born while the display was pinned inherit its narrow mask.
            # Restore background and input workers to the original allowed CPUs.
            for tid,name in names.items():
                if tid!=self.main and tid not in self.before and name not in WORKERS:
                    try:
                        if set(os.sched_getaffinity(tid))=={self.display}:os.sched_setaffinity(tid,self.allowed)
                    except ProcessLookupError:continue
            os.sched_setaffinity(self.main,{self.display})
            self.info.update(enabled=True,display_cpu=self.display,analysis_cpu=self.analysis,
                worker_cpus={WORKERS[name]:self.output if WORKERS[name]=='output' else self.capture for name in workers})
        except (OSError,ValueError) as error:self.fallback(str(error))
        return self.info
