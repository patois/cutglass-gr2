# SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0
# Adapted from Audio Station's pulse worker, copyright 2026 Audio Station contributors.
"""Source-clock drum evidence for the Cutglass LIVE sampler only.

The native worker does the per-hop work, including all lag searches. The
sampler compares a maximum of twelve hypotheses at each half-second poll.
No playback, display or model scheduling lives here.
"""
from collections import deque,namedtuple
import ctypes as C
import math
from tempo_lock import TempoLock


def pulse_family(a,b):
    if not a or not b:return False
    ratio=max(a,b)/min(a,b)
    return abs(ratio-1)<.025 or abs(ratio-2)<.05


# Matches deck_tempo_live_metrics in live_pulse.h. Index 0 of correlation
# is half a beat, index 7 is four beats. Preserve the unmodified spectrum
# even when model refinement would otherwise hide another metrical level.
Drum=namedtuple('Drum','correlation occupancy backbeat accents alignment')
Window=namedtuple('Window','at sound hit previous_hit same strokes dense bpm confidence candidates drums')


def pulse_window(measure,handle,rows,native):
    count=len(native['candidates'])
    summary=(C.c_double*7)()
    metrics=(C.c_double*(15*count))()
    if not measure(handle,rows,count,summary,metrics):return None
    drums={}
    for i,(bpm,_,_) in enumerate(native['candidates']):
        data=metrics[i*15:i*15+15]
        drums[bpm]=Drum(tuple(data[:8]),data[8],bool(data[9]),tuple(data[10:14]),data[14])
    return Window(*summary,native['bpm'],native['confidence'],tuple(native['candidates']),drums)


class LiveMatcher:
    """Choose a supported beat level before smoothing the displayed number."""
    def __init__(self):
        self.votes=TempoLock()
        self.choice=self.agreed=self.last_grid=0.
        self.level=self.level_since=self.level_seen=0.
        self.opposing_since=None
        self.latest=None
        self.ignore_through=-1.
        self.window=None

    def measurement(self,bpm):
        direct=self.window.drums.get(bpm)
        if direct:return direct
        # A previous vote can drift a fraction of a BPM between snapshots.
        return next((row for b,row in self.window.drums.items() if abs(b-bpm)<.02*bpm),None)

    def drum_grid(self,now,rows,bpm,quality):
        if not rows:return None
        current=self.measurement(bpm) if bpm else None
        baseline=current.occupancy if current else 0.
        choices=[(baseline,bpm,quality)] if baseline>=.66 and quality>=.32 else []
        peak=max(s for _,_,s in rows)
        for b,q,s in rows:
            if bpm and abs(bpm-b)<=.025*bpm:continue
            if s<peak*.08:continue
            # A weak spectral peak needs a dominant sequence as well as a grid.
            if q<.32 and (q<.16 or not peak or s<peak*.65):continue
            score=self.window.drums[b].occupancy
            if score>=max(.72 if q<.32 else .66,baseline+.1):
                choices.append((score,b,max(.4,q)))
        if not choices:return None
        _,value,confidence=max(choices)
        if abs(self.choice-value)>.02*value or now-self.last_grid>1.25:
            self.choice=value
            self.agreed=now
        self.last_grid=now
        return value,confidence,now-self.agreed>=.45

    def backbeat_grid(self,rows):
        if not rows:return None
        peak=max(s for _,_,s in rows)
        for fast,q,s in sorted(rows,reverse=True):
            if fast<140 or q<.24 or s<.08*peak:continue
            for b,c,w in rows:
                if abs(2*b-fast)<.02*fast and c>=.25 and w>=.06*peak and self.window.drums[b].backbeat:
                    return b,c
        return None

    def fast_pulse(self,now,rows,main,peak):
        """Check for low and midrange attacks between half-time beats."""
        # Syncopation can make a dotted note or a whole bar the
        # strongest spectral peak. Compare all credible octave pairs.
        # A fast pulse needs repeating low/mid attacks on its eighths
        # and quarters. Busy hats alone cannot pass this test.
        window=min(now,5.)
        attacks=self.window.strokes
        for b,q,s in sorted(rows,reverse=True):
            # A reliable subdivision can have much less energy than
            # the backbeat. Keep it when the spacing test can decide.
            supported=q>=.30 and b>main and (pulse_family(main,b) or abs(b/main-4)<.10)
            if q<.1 or s<.025*peak:continue
            # A missing quarter note is common. Do not select a slower
            # subdivision of the main peak on sparse evidence alone.
            slots=window*b/60
            if attacks<(1. if b<main else .8)*slots:continue
            if not any(abs(2*v-b)<.02*b and c>=.16 for v,c,_ in rows):continue
            # A new kick on each quarter can precede a change in the
            # dominant spectral peak. Require agreement at both odd
            # spacings. Dense rolls need the accent checks below.
            if q>=.35 and attacks<=2.1*slots and self.regular_quarters(b):return b,q
            if s<(.035 if supported else .10)*peak:continue
            if (s>=.35*peak and self.correlation(b,4)>.25
                    and self.correlation(b,4)>1.65*self.correlation(b,2)
                    and self.repeats(b,(1.5,2.5),.13)):
                return b,q
            if q<.16 or q<.35 and min(abs(b/main-2),abs(b/main-4))>.05:continue
            if self.subdivided(b,quality=q):return b,q
            # A busy break can obscure the quarter notes themselves.
            # When the faster spectral peak is clear, compare its
            # eighths to the evidence for the half-time backbeat.
            if (q>=.65 and s>=.5*peak and attacks>=1.3*window*b/60
                    and self.correlation(b,.5)>max(.08,.70*self.correlation(b,2))):
                return b,q
            if q>=.65 and s>=.5*peak and self.correlation(b,1)>max(.25,.55*self.correlation(b,2)):
                return b,q
            if q>=.45 and s>=.5*peak and self.subdivided(b,strong=True):
                return b,q
            if (supported and self.correlation(b,.5)>.09 or q>=.35 and s>=.5*peak) and self.breakbeat(b):
                return b,q
        return None

    def accent_grid(self,now,rows):
        """Resolve an octave pair in dense material by its strong strokes.

        A loud mix can have several low/mid rises between every two beats.
        Counting all of them equally hides the backbeat. Fit the faster
        proposed pulse, take one peak per slot and compare its two halves.
        A real fast break normally has drums on both sets of slots.
        """
        if not rows:return None
        top=max(rows,key=lambda row:row[2])
        main,_,peak=top
        fast_pulse=self.fast_pulse(now,rows,main,peak)
        if fast_pulse:return fast_pulse
        fast,fq,_=next((row for row in rows if abs(row[0]-2*main)<.02*row[0] and
                        row[1]>=.16 and row[2]>=.2*peak),top)
        pair=next(((b,q,s) for b,q,s in rows if abs(2*b-fast)<.02*fast
                   and q>=.16 and s>=.015*peak),None)
        if not pair:return None
        weak_mean,weak_full,strong_mean,strong_full=self.window.drums[fast].accents
        if fq>=.32 and weak_mean>=.69 and min(weak_full,strong_full)>=.55:return fast,fq
        if strong_mean<.77 or strong_full<.67 or weak_mean>.60*strong_mean:return None
        b,q,score=pair
        if weak_full>.25 and not (q>=.9*fq and score>=.3*peak and strong_full-weak_full>=.45):
            return None
        return b,q

    @staticmethod
    def prior(bpm):
        # A soft tempo prior only breaks ties in an octave family. The
        # broad centre is flat. Beyond it, add evidence gradually in
        # octaves. Direct pulses and measured drum grids bypass it.
        distance=max(0.,abs(math.log2(bpm/108.))-.42)
        return 1/(1+(distance/.33)**2)

    def alternative(self,now,rows):
        if not rows:return None
        main,strength,peak=max(rows,key=lambda row:row[2])
        if strength<.32 or not peak:return None
        # A sparse pattern is best judged by the drum grid, even before
        # enough attacks have arrived to verify a genuinely slow pulse.
        if self.window.dense<min(now,7.5)*main/60*1.3:return None
        best=(.16+.84*strength)*self.prior(main)*1.12
        answer=None
        for b,q,s in rows:
            if abs(2*min(b,main)/max(b,main)-1)>.02:continue
            if q<.06 or s<.004*peak:continue
            score=(.16+.84*q)*(.64+.36*math.sqrt(s/peak))*self.prior(b)
            if score>best:best,answer=score,(b,q)
        return answer

    def correlation(self,bpm,beats):
        drum=self.measurement(bpm)
        return drum.correlation[int(2*beats)-1] if drum else 0.

    def repeats(self,bpm,intervals=(1,2,4),threshold=.15):
        return any(self.correlation(bpm,n)>threshold for n in intervals)

    def regular_quarters(self,bpm):
        quarter=self.correlation(bpm,1)
        if quarter<=.36:return False
        backbeat=self.correlation(bpm,2)
        return quarter>.72*backbeat and self.correlation(bpm,3)>max(.25,.65*backbeat)

    def breakbeat(self,bpm):
        # A displaced kick can repeat three beats later, or answer
        # half a beat away. Require evidence between the half-time
        # beats so a regular slow kick and hats cannot force fast time.
        off=max(self.correlation(bpm,n) for n in (.5,1.5,2.5,3.5))
        if off<.09:return False
        backbeat=self.correlation(bpm,2)
        # Syncopated kicks and snares often answer each other at
        # both half- and one-and-a-half-beat intervals.
        if min(self.correlation(bpm,.5),self.correlation(bpm,1.5))>max(.09,.45*backbeat):
            return True
        odd=max(self.correlation(bpm,1),self.correlation(bpm,3))
        if odd>max(.16,.7*backbeat):return True
        bar=self.correlation(bpm,4)
        return off>.11 and bar>.14 and backbeat<.55*bar

    def subdivided(self,bpm,quality=.35,*,strong=False):
        # A weak spectral peak needs a stronger percussion match at both
        # spacings. A clear peak can retain the pulse over a sparse fill.
        if strong:eighth,quarter=.08,.14
        elif quality<.35:eighth,quarter=.23,.23
        else:eighth,quarter=.16,.17
        return self.correlation(bpm,.5)>eighth and self.correlation(bpm,1)>quarter

    def retained_level(self,now,rows,top,accent):
        """Return the established grid and whether it is coasting."""
        elapsed=now-self.level_seen
        if self.level_seen-self.level_since<.95 or elapsed>8:return None,False
        main,quality,peak=top
        # A repeating bar, a dotted accent, or a gap in the
        # spectral peaks may briefly hide the established pulse.
        # If both eighths and quarters still sound, let that
        # pulse survive a fill without extending its lifetime.
        supported=next(((b,q,s) for b,q,s in rows if abs(self.level-b)<.02*b),None)
        related=pulse_family(main,self.level) or abs(self.level/main-4)<.10
        if supported and not related and quality<.45 and self.repeats(self.level,(1,3)):
            if supported[1]<.32 and elapsed<3:return (self.level,.35),True
            related=supported[1]>=quality
        if (elapsed<=4 and supported and supported[1]>=.32 and supported[2]>=.12*peak
                and related):
            return supported[:2],False
        if (supported or related or accent and pulse_family(self.level,accent[0])) and self.subdivided(self.level):
            if not supported or supported[1]<.32 or supported[2]<.04*peak:
                return (self.level,.35),True
            return supported[:2],False
        return None,False

    def model_level(self,now,rows,main,peak):
        """A model prediction needs a compatible live spectral peak."""
        model,quality,when=self.latest or (None,0.,0.)
        learned=None
        if model and quality>=.55 and now-when<=30:
            for b,q,s in rows:
                if abs(b-model)>.02*b:continue
                if not (pulse_family(main,b) or abs(b/main-4)<.10):continue
                if quality>=.80:
                    if q>=.27 or (q>=.06 and s>=.004*peak and self.prior(b)>2*self.prior(main)):
                        learned=(b,q)
                elif q>=.35 and s>=.20*peak:learned=(b,q)
        return learned

    def beat_level(self,now,rows,pulse):
        """Stabilize only a supported pulse family, never an old song."""
        accent=self.accent_grid(now,rows)
        answer=accent
        if not accent or not self.level or abs(accent[0]-self.level)<.02*self.level:
            self.opposing_since=None
        elif self.opposing_since is None:self.opposing_since=now
        if rows:
            top=max(rows,key=lambda row:row[2])
            current,coasting=self.retained_level(now,rows,top,accent)
            if coasting:return current[0],current[1],False
            learned=self.model_level(now,rows,top[0],top[2])
            if (current and learned and current[0]>1.9*learned[0] and current[1]>=.45
                    and (not accent or self.opposing_since is None or now-self.opposing_since<3)):
                # The model can hear the backbeat at half tempo for an
                # entire section. A settled fast pulse needs contrary
                # drum evidence as well, while still prominent itself.
                learned=None
            if accent and abs(accent[0]-2*top[0])<.02*accent[0] and top[1]>=.4:
                # Dense fills can mimic fast drums for several seconds.
                # When the sequence strongly favors the established pulse,
                # require regular kicks or a stronger sequence to double it.
                # Without model support let sustained contrary accents win.
                brief=current and abs(current[0]-top[0])<.02*top[0] and (
                    self.opposing_since is not None and now-self.opposing_since<4)
                confirmed=learned and abs(learned[0]-top[0])<.02*top[0]
                fast=max((s for b,_,s in rows if abs(b-accent[0])<.02*b),default=0.)
                if (brief or confirmed) and fast<.25*top[2] and not self.regular_quarters(accent[0]):
                    accent=answer=None
            if learned and not (accent and accent[0]>1.9*learned[0]):
                answer=learned
            elif current and (not accent or (accent[0]<current[0]
                    and self.opposing_since is not None and now-self.opposing_since<3)):
                # One displaced kick is common in a fast break. Sustained
                # contrary accents still get a chance to change the level.
                answer=current
            if not answer:answer=self.alternative(now,rows)
        if answer:
            b,q=answer
            if abs(self.level-b)>.02*b or now-self.level_seen>8:self.level_since=now
            self.level,self.level_seen=b,now
            stable=now-self.level_since>=.45
            if (stable and self.latest and self.latest[0] and self.latest[2]<=self.level_since
                    and abs(b-2*self.latest[0])<.025*b):
                # Old half-time inference must not reclaim a new fast
                # drum grid as soon as the first fill comes along.
                self.forget_prediction()
            return b,max(.40,q),stable
        # A fill can obscure the accents. Keep the last confirmed level
        # for a few beats only while that same grid is still measurable.
        elapsed=now-self.level_seen
        stable=self.level_seen-self.level_since
        if stable<.45 or elapsed>16 or pulse and not pulse_family(self.level,pulse):return None
        candidate=next(((b,q) for b,q,_ in rows if abs(self.level-b)<.02*b and q>=.06),None)
        if candidate and (elapsed<=4 or self.repeats(self.level)):
            b,q=candidate
            # A normal live vote at our tempo refreshes the lock. A
            # harmonic or a fill can borrow it, never prolong it.
            if pulse and abs(b-pulse)<.02*b and q>=.32:self.level_seen=now
            return b,max(.35,q),False
        if not pulse and self.window.strokes and now-self.window.hit<.75:
            if self.repeats(self.level):return self.level,.35,False
            # Keep a settled, model-confirmed beat through an active
            # break with no competing pulse, for at most eight seconds.
            if (stable>=8 and elapsed<8 and self.latest and self.latest[0]
                    and self.latest[1]>=.8 and now-self.latest[2]<=30
                    and abs(self.latest[0]-self.level)<.02*self.level):
                return self.level,.35,False
        return None

    def forget_prediction(self):
        if self.latest:self.ignore_through=self.latest[2]
        self.latest=None
        self.votes.reset()

    def estimate(self,evidence,window):
        self.window=window
        now=window.at
        rows=window.candidates
        direct=evidence.get('direct_pulse')
        model=evidence.get('live_model')
        # A partial capture hop can move the relative stamp of the same
        # model window by less than 10 ms across successive polls.
        self.latest=model if model and model[2]>self.ignore_through+.01 else None
        pulse,strength=window.bpm,window.confidence
        matched=False
        if self.latest and self.latest[0] and not direct and evidence.get('model_quality',0)>=.45:
            bpm,quality,when=self.latest
            maximum=max((s for _,_,s in rows),default=0.)
            supported=any(q>=.32 and s>=maximum*.18 and abs(b-bpm)<.025*bpm for b,q,s in rows)
            if evidence.get('bpm') and (supported or pulse_family(pulse,bpm) or now-when<1.):
                pulse,strength=evidence['bpm'],evidence['confidence']
                matched=True
        # Preserve Cutglass's accumulated spectral evidence as a fallback.
        # A learned tempo is never allowed to outlive its current support.
        value,confidence=self.votes.observe(evidence,now,'source')
        # Keep both observations current. When a snare is missing for a
        # beat, the uninterrupted kick pattern should still be confirmed.
        grid=None if direct else self.drum_grid(now,rows,pulse,strength)
        backbeat=None if direct else self.backbeat_grid(rows)
        if backbeat:
            b,q=backbeat
            if abs(self.level-b)>.02*b:self.level_since=now
            self.level,self.level_seen=b,now
            self.opposing_since=None
            return b,max(.4,q),now-self.level_since>=.45
        if (grid and grid[2] and self.level>1.9*grid[0] and self.level_seen-self.level_since>=2
                and now-self.level_seen<8):
            # A snare-only passage can form an unusually clean half-time grid.
            top=max(rows,key=lambda row:row[2])
            if (abs(top[0]-self.level)<.02*self.level and top[1]>=.45
                    and self.subdivided(top[0],strong=True)):
                return top[0],top[1],False
        if direct or grid and grid[2]:
            self.opposing_since=None
            self.level=self.level_since=self.level_seen=0.
        else:
            level=self.beat_level(now,rows,pulse)
            if level:return level
        if grid and (grid[2] or not matched):
            changed=not pulse or abs(grid[0]-pulse)>.025*pulse
            if grid[2] and matched and changed:self.forget_prediction()
            if grid[2] or changed:return grid
        if pulse and (matched or direct):
            if value and abs(value-pulse)>max(.8,.025*pulse):self.votes.reset()
            return pulse,strength,matched
        if value and any(abs(b-value)<max(1.,.02*value) and q>=.32 for b,q,_ in rows):
            return value,confidence,False
        return pulse or 0.,strength,False


class LiveTempoLock(TempoLock):
    """Apply changes on fresh attacks, and age the display on wall time.

    Only independent source measurements can confirm the tempo. Under
    pressure the existing sampler calls update(None, ...), preserving the
    finite Cutglass display hold without advancing this decision.
    """
    def reset(self):
        super().reset()
        self.matcher=LiveMatcher()
        self.recent=deque(maxlen=12)
        self.measured=self.hit=self.since=self.boundary=-1.
        self.pending=None
        self.agreements=0

    def share_display(self,leader,key):
        """Keep the hold deadline on a shared input, without borrowing votes."""
        if self.key!=key:
            self.reset()
            self.key=key
        self.value,self.confidence=leader.value,leader.confidence
        self.locked,self.last_good=leader.locked,leader.last_good
        self.last_time=leader.last_time

    def observe(self,result,now,key):
        window=result.get('live_window')
        if window is None:return super().observe(result,now,key)
        previous=self.value if self.locked and 0<=now-self.last_good<30 else None
        held=self.update(None,0.,now,key)
        at=window.at
        if at<=self.measured:return held
        self.measured=at
        if (not window.previous_hit or at-window.previous_hit>=4 or at-window.hit>=1.8
                or at-window.sound>=1.8):
            self.pending=None
            return held
        bpm,confidence,matched=self.matcher.estimate(result,window)
        if window.hit<=self.hit:return held
        self.hit=window.hit
        if not (40<=bpm<=240 and .32<=confidence<=1):
            self.pending=None
            return held
        if self.locked and abs(self.value-bpm)<max(1.2,.018*bpm):
            self.pending=None
            self.agreements+=1
            self.last_good=now
            self.confidence=.9*self.confidence+.1*confidence
            # Keep the decimal display quiet. Follow actual drift even when
            # it is too small to be treated as a different musical tempo.
            self.recent.append((at,bpm))
            while self.recent and at-self.recent[0][0]>3:self.recent.popleft()
            values=sorted(x for _,x in self.recent)
            target=values[len(values)//2]
            if abs(target-self.value)>.08:self.value+=.25*(target-self.value)
            return self.value,self.confidence

        # Before the fifth low/mid stroke the drum grid cannot distinguish
        # a slow kick from a much faster, louder offbeat hat. Do not publish
        # the faster choice until the grid can vote or enough history exists.
        if (not self.locked and at<8 and window.dense<5 and not result.get('direct_pulse')
                and any(abs(2*b-bpm)<.02*bpm and q>=.25 for b,q,_ in window.candidates)):
            self.pending=None
            return held
        pending=self.pending
        if (pending is None or at-pending[1]>1.35 or
                abs(pending[0]-bpm)>max(1.5,.018*bpm)):
            pending=(bpm,at,at,0)
        _,_,first,count=pending
        self.pending=(bpm,at,first,count+1)
        # A first estimate is not marked provisional on the Cutglass badge.
        # Let the next distinct vote correct an early half/double reading.
        required=2
        if (previous and not self.locked and at>=15.99 and abs(previous-bpm)<.018*bpm
                and any(abs(b-bpm)<.02*bpm and q>=.32 for b,q,_ in window.candidates)):
            # After a long gesture the capture window may have rolled over.
            # A full fresh window agreeing with the unexpired display can
            # replace it immediately. Never reuse the old analyzer's votes.
            required=1
        if self.locked:
            ratio=max(bpm,self.value)/min(bpm,self.value)
            octave=abs(ratio-2)<.06
            old=self.matcher.measurement(self.value)
            fit=old.alignment if old else 0.
            if window.same<.45:self.boundary=at
            changed=self.boundary>=0 and at-self.boundary<4 and fit<.35
            # A brief fill can change accent spacing as abruptly as a new
            # track. Do not waive octave confirmation at that boundary.
            settled=self.agreements>=3 and at-self.since>=1.5 and (octave or not changed)
            if matched and not octave and not settled:required=1
            elif not matched:required=5 if ratio>1.25 else 3 if ratio>1.12 else 2
            if settled:
                wait=(7. if octave else 3.)*window.same**2*(.55+.45*fit)
                if octave:
                    wait=max(4.5,wait)
                    # Half as many kicks can still align perfectly with
                    # the old grid. After a clear change in spacing, use
                    # the newly occupied slots to distinguish the two.
                    fresh=self.matcher.measurement(bpm)
                    if (fresh and fresh.occupancy>=.9 and (not old or old.occupancy<.25)
                            and self.boundary>=0 and abs(self.boundary-first)<2):
                        wait=4.5
                    # A second change in spacing can signal the end of a
                    # short fill. Recovered strokes on the held grid are a
                    # reason to wait, even when continuity briefly falls.
                    if (old and old.occupancy>=.65 and fit>=.7 and window.bpm
                            and abs(window.bpm-self.value)<.02*self.value):
                        wait=max(wait,6.)
                if confidence<.55:wait*=1.25
                if at-first<wait:return held
        if count+1<required or required>1 and at-first<.4:return held
        self.value,self.confidence,self.locked=bpm,confidence,True
        self.last_good=now
        self.pending=None
        self.since=at
        self.boundary=-1.
        self.agreements=1
        self.recent.clear()
        return bpm,confidence
