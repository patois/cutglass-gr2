# SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0
"""Explicit one-time review of conflicting legacy global preferences."""
from settings_scope import ATTRIBUTES,VALUES,snapshot
from geometry import inside

BUTTONS=((220,496,274,48),(530,496,274,48))
class Migration:
    def __init__(self,controllers,selected,accept):
        from settings_ui import value,NAMES
        self.candidates=[snapshot(c) for c in controllers];self.rows=[]
        for key in (*ATTRIBUTES,*VALUES):
            if key in ATTRIBUTES:different=getattr(controllers[0],ATTRIBUTES[key])!=getattr(controllers[1],ATTRIBUTES[key])
            else:different=controllers[0].values[key]!=controllers[1].values[key]
            if different:
                labels=[value(c,key) if key in NAMES else str(getattr(c,ATTRIBUTES[key])) for c in controllers]
                self.rows.append((NAMES.get(key,key.replace('_',' ').upper()),*labels))
        self.choice=selected;self.page=0;self.accept=accept;self.contacts={};self.pressed=set();self.error=''
    def reset(self):self.contacts.clear();self.pressed.clear()
    def message(self,msg):
        kind=msg.get('type')
        if kind=='panel':
            event=msg['event']
            if event[0]=='turn' and event[1]=='OP':self.page=max(0,min((len(self.rows)-1)//6,self.page-int(event[2])))
            elif event[0]=='button':
                _,name,down=event
                if down:
                    if name in self.pressed:return
                    self.pressed.add(name)
                    if name in ('WIN','FIL'):self.choice=('WIN','FIL').index(name)
                elif name in self.pressed:
                    self.pressed.discard(name)
                    if name=='OP_PUSH':self.accept(self.choice)
        elif kind=='touch_contact':
            phase,ident,x,y=msg['event']
            if phase=='down':
                for i,rect in enumerate(BUTTONS):
                    if inside(rect,x,y):self.contacts[ident]=i;break
            elif phase in ('up','cancel'):
                i=self.contacts.pop(ident,None)
                if phase=='up' and i is not None and inside(BUTTONS[i],x,y):self.choice=i;self.accept(i)
    def draw(self,d,t):
        d.text(40,24,'GLOBAL SETTINGS / FIRST UPGRADE',t['text'],2)
        d.text(40,60,'Choose which saved deck supplies the shared setup.',t['accent'],2)
        d.text(40,90,'These are existing values; factory defaults do not change.',t['dim'],1.5)
        d.text(40,117,'Sources, playlists, pitch, EQ and cameras stay per deck.',t['dim'],1.5)
        d.text(40,157,'SETTING',t['dim'],2)
        d.text(490,157,'DECK 1',t['live'],2);d.text(740,157,'DECK 2',t['vinyl'],2)
        for n,(name,a,b) in enumerate(self.rows[self.page*6:self.page*6+6]):
            y=192+n*42
            d.text(40,y,name,t['text'],2)
            d.text(490,y,a,t['live'],2);d.text(740,y,b,t['vinyl'],2)
        d.text(40,462,'OP: REVIEW PAGES '+str(self.page+1)+'/'+str((len(self.rows)+5)//6)+' / WIN-FIL: CHOOSE / PUSH OP: APPLY',t['accent'],1.5)
        for i,(x,y,w,h) in enumerate(BUTTONS):
            d.rect(x,y,w,h,t['active'] if i==self.choice else t['panel'])
            d.text(x+38,y+16,'USE DECK '+str(i+1),t['accent'],2)
        d.text(40,567,self.error or 'Original file backed up on apply. Close the app to leave it unchanged.',t['dim'],1)
