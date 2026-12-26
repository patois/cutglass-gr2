# SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0
"""Physical record geometry and shared screen hit regions, in millimetres."""
import math
import struct
from functools import lru_cache
from dataclasses import dataclass

WIDTH,HEIGHT=1024,600
TOP_CENTERS=tuple((i+.5)*WIDTH/5 for i in range(5))
RECORD_DIAMETERS={7:174.6,10:250.8,12:301.6}
FOCUS_FRACTIONS={'INNER':.35,'MIDDLE':.6,'OUTER':.9}
OVERVIEW_CENTER=(512,390)
OVERVIEW_RADIUS=459
ORIENTATIONS=('VERTICAL','HORIZONTAL','LEFT','TOP')
ORIENTATION_LABELS={'VERTICAL':"3 O'CLOCK",'HORIZONTAL':"6 O'CLOCK",'LEFT':"9 O'CLOCK",'TOP':"12 O'CLOCK"}
TOP_HEIGHT=32
OVERVIEW_TOP=34
VINYL_TOP=69
SIZE_BUTTONS=((12,34,68,31),(86,34,68,31),(160,34,68,31))
FOCUS_BUTTONS=((248,34,88,31),(342,34,88,31),(436,34,88,31))
ORIENTATION_BUTTON=(540,34,152,31)
CALIBRATE_BUTTON=(704,34,94,31)
SIDE_TOP,SIDE_STEP,SIDE_HEIGHT=112,41,35

def inside(rect,x,y):
    a,b,w,h=rect
    return a<=x<a+w and b<=y<b+h

def numeric_pair(value):
    # Callers bound both coordinates before doing any floating-point math.
    return (isinstance(value,(tuple,list)) and len(value)==2 and
            type(value[0]) in (float,int) and type(value[1]) in (float,int))

def valid_quantum(value):
    return numeric_pair(value) and 0<value[0]<=64 and 0<value[1]<=64

@lru_cache(maxsize=256)
def overview_transform(width_mm,height_mm,size,zoom,pan_x,pan_y):
    px=WIDTH/width_mm;py=HEIGHT/height_mm
    fit=OVERVIEW_RADIUS/(RECORD_DIAMETERS[size]/2*math.sqrt(px*py))
    sx=px*zoom;sy=py*zoom
    return 512+pan_x*sx,300+(OVERVIEW_CENTER[1]-300)*zoom/fit+pan_y*sy,sx,sy

@lru_cache(maxsize=32)
def _overview_outline(transform,radius,segments):
    cx,cy,sx,sy=struct.unpack('=4d',transform)
    return tuple((cx+(radius*math.cos(a*math.tau/segments))*sx,
                  cy+(radius*math.sin(a*math.tau/segments))*sy) for a in range(segments+1))

@lru_cache(maxsize=32)
def _overview_cell(width_mm,height_mm,size,zoom,pan_x,pan_y):
    # Retain exactly the center/edge arithmetic of unproject_pixel.
    # Cache only camera constants, never a contact or mutable Geometry.
    px=WIDTH/width_mm;py=HEIGHT/height_mm
    metric=math.sqrt(px*py);radius=RECORD_DIAMETERS[size]/2
    fit=OVERVIEW_RADIUS/(radius*metric);lens=zoom/fit
    offset_x=pan_x*px*fit;offset_y=pan_y*py*fit
    def horizontal(x):return (512+(x-512)/lens-offset_x-OVERVIEW_CENTER[0])*metric/px
    def vertical(y):return (300+(y-300)/lens-offset_y-OVERVIEW_CENTER[1])*metric/py
    return horizontal,vertical,metric/(px*lens),metric/(py*lens),4*OVERVIEW_RADIUS/radius

# A reversal often retraces the same sensor cells. Key every camera and
# resolution input by value. Keep timestamps, motion and ownership separate.
@lru_cache(maxsize=1024)
def _overview_sample(width,height,size,zoom,pan_x,pan_y,x,y,qx,qy,factor):
    horizontal,vertical,sx,sy,deadzone=_overview_cell(width,height,size,zoom,pan_x,pan_y)
    return _sample_cell(x,y,(qx,qy),qx*sx,qy*sy,horizontal,vertical,deadzone,OVERVIEW_RADIUS,factor)

def _sample_cell(x,y,quantum,qx,qy,horizontal,vertical,deadzone,limit,factor):
    dx,dy=horizontal(x),vertical(y)
    angle=math.atan2(dy,dx);radius=math.hypot(dx,dy)
    contact=(angle,radius,deadzone,limit)
    if radius<=0 or (abs(dx)<=qx/2 and abs(dy)<=qy/2):return contact,(0,0)
    sigma=factor*math.hypot(dy*qx,dx*qy)/(math.sqrt(12)*radius*radius)
    x0,x1=horizontal(x-quantum[0]/2),horizontal(x+quantum[0]/2)
    y0,y1=vertical(y-quantum[1]/2),vertical(y+quantum[1]/2)
    # Within a single quadrant, atan2 is monotone in each coordinate.
    # Only the two tangent corners can set the angular limit. For a
    # cell crossing an axis keep all four, including the +/-pi seam.
    if x0*x1>0 and y0*y1>0:
        # Both tangent corners stay in the same quadrant as the
        # contact. Wrap only the larger deviation, using the same
        # signed-angle arithmetic as scratch_delta.
        if x0*y0>0:y0,y1=y1,y0
        delta=max(abs(math.atan2(y0,x0)-angle),abs(math.atan2(y1,x1)-angle))
        bound=abs(math.atan2(math.sin(delta),math.cos(delta))*factor)
    else:
        bound=0
        for corner_x,corner_y in ((x0,y0),(x0,y1),(x1,y0),(x1,y1)):
            delta=math.atan2(corner_y,corner_x)-angle
            bound=max(bound,abs(math.atan2(math.sin(delta),math.cos(delta))*factor))
    scale=48000*1.8/math.tau
    return contact,(sigma*scale,bound*scale)

@dataclass
class Geometry:
    width_mm:float=154.0
    height_mm:float=86.0
    size:int=12
    focus:str='OUTER'
    orientation:str='VERTICAL'
    overview_scale:bool=True
    fixed_zoom_travel:bool=True
    zoom:float=1.0
    overview_zoom:float=None
    pan_x:float=0.0
    pan_y:float=0.0
    record_angle:bool=False
    zoom_compensation:bool=None
    def __copy__(self):
        # Frame snapshots hold validated camera fields. Preserve temporary
        # projection attributes without rebuilding the camera during input.
        result=object.__new__(type(self))
        result.__dict__=self.__dict__.copy()
        return result
    @classmethod
    def from_preferences(cls,value):
        saved=dict(value) if isinstance(value,dict) else {}
        # Older saved choices used only overview_scale; retain their meaning.
        if 'overview_scale' in saved and 'fixed_zoom_travel' not in saved:
            saved['fixed_zoom_travel']=False
        for key in ('zoom','overview_zoom'):
            if type(saved.get(key)) in (int,float) and math.isfinite(saved[key]) and saved[key]>1:saved[key]=1.
        return cls(**saved)
    def __post_init__(self):
        if not (math.isfinite(self.width_mm) and 100<=self.width_mm<=220 and math.isfinite(self.height_mm) and 50<=self.height_mm<=150):raise ValueError('Invalid panel dimensions')
        if self.overview_zoom is None:self.overview_zoom=self.zoom*self.overview_fit
        if not (math.isfinite(self.overview_zoom) and .01<=self.overview_zoom<=16):raise ValueError('Invalid overview size')
        if not (math.isfinite(self.zoom) and .01<=self.zoom<=16 and math.isfinite(self.pan_x) and abs(self.pan_x)<=360 and math.isfinite(self.pan_y) and abs(self.pan_y)<=360):raise ValueError('Invalid vinyl camera')
        if type(self.record_angle) is not bool:raise ValueError('Invalid record-angle mode')
        if self.zoom_compensation is not None and type(self.zoom_compensation) is not bool:raise ValueError('Invalid zoom compensation')
        if type(self.fixed_zoom_travel) is not bool:raise ValueError('Invalid fixed travel mode')
        if type(self.overview_scale) is not bool:raise ValueError('Invalid overview travel mode')
        # Retired pixel-angle preferences migrate to calibrated STANDARD travel.
        self.overview_scale=True
        if self.size not in RECORD_DIAMETERS or self.focus not in FOCUS_FRACTIONS or self.orientation not in ORIENTATIONS:raise ValueError('Invalid record geometry')
    @property
    def diameter(self):return RECORD_DIAMETERS[self.size]
    @property
    def radius(self):return self.diameter/2
    @property
    def px(self):return WIDTH/self.width_mm
    @property
    def py(self):return HEIGHT/self.height_mm
    @property
    def fader_track(self):return 32,min(720,32+100*self.px)
    @property
    def center(self):
        distance=self.radius*FOCUS_FRACTIONS[self.focus]
        if self.orientation=='VERTICAL':return 780/self.px-distance,300/self.py
        if self.orientation=='LEFT':return 244/self.px+distance,300/self.py
        if self.orientation=='TOP':return 512/self.px,250/self.py+distance
        return 512/self.px,325/self.py-distance
    @property
    def cache_key(self):return self.width_mm,self.height_mm,self.size,self.focus,self.orientation,self.zoom,self.overview_zoom,self.pan_x,self.pan_y
    @property
    def overview_fit(self):return OVERVIEW_RADIUS/(self.radius*math.sqrt(self.px*self.py))
    def actual_zoom(self,view):return self.overview_zoom if view==0 else self.zoom
    def project_pixel(self,x,y,view=1):
        factor=self.overview_fit if view==0 else 1
        zoom=self.overview_zoom/factor if view==0 else self.zoom
        return 512+((x+self.pan_x*self.px*factor)-512)*zoom,300+((y+self.pan_y*self.py*factor)-300)*zoom
    def unproject_pixel(self,x,y,view=1):
        factor=self.overview_fit if view==0 else 1
        zoom=self.overview_zoom/factor if view==0 else self.zoom
        return 512+(x-512)/zoom-self.pan_x*self.px*factor,300+(y-300)/zoom-self.pan_y*self.py*factor
    def point(self,x,y):
        cx,cy=self.center;x,y=self.unproject_pixel(x,y)
        return x/self.px-cx,y/self.py-cy
    def project(self,x_mm,y_mm):
        cx,cy=self.center
        return self.project_pixel((cx+x_mm)*self.px,(cy+y_mm)*self.py)
    def overview_project(self,x_mm,y_mm):
        cx,cy,sx,sy=overview_transform(self.width_mm,self.height_mm,self.size,self.overview_zoom,self.pan_x,self.pan_y)
        return cx+x_mm*sx,cy+y_mm*sy
    def overview_outline(self,radius,segments):
        transform=overview_transform(self.width_mm,self.height_mm,self.size,self.overview_zoom,self.pan_x,self.pan_y)
        return _overview_outline(struct.pack('=4d',*transform),radius,segments)
    def polar(self,x,y):
        a,b=self.point(x,y)
        return math.atan2(b,a),math.hypot(a,b)
    @property
    def compensates_zoom(self):
        # None retains the exact meaning of every legacy saved travel choice.
        return self.zoom_compensation if self.zoom_compensation is not None else self.fixed_zoom_travel and not self.record_angle
    @property
    def scratch_response(self):
        return 'SPINDLE GUARD' if self.record_angle else 'STANDARD'
    @scratch_response.setter
    def scratch_response(self,value):
        if value not in SCRATCH_RESPONSES:raise ValueError('Invalid scratch response')
        compensation=self.compensates_zoom
        self.record_angle=value=='SPINDLE GUARD'
        self.overview_scale=True
        self.fixed_zoom_travel=False
        self.zoom_compensation=compensation
    @property
    def travel_mode(self):
        return 'RECORD ANGLE' if self.record_angle else 'FIXED 100%' if self.fixed_zoom_travel else 'REAL MM'
    @travel_mode.setter
    def travel_mode(self,value):
        if value not in TRAVEL_MODES:raise ValueError('Invalid travel mode')
        self.zoom_compensation=None
        self.record_angle=value=='RECORD ANGLE'
        if self.record_angle:return  # Preserve the old mode's flags while trying the new mode.
        self.fixed_zoom_travel=value=='FIXED 100%';self.overview_scale=True
    def scratch_delta(self,previous,angle,view):
        delta=math.atan2(math.sin(angle-previous),math.cos(angle-previous))
        factor=self.actual_zoom(view) if self.compensates_zoom else 1
        return delta*factor
    def touch_noise(self,x,y,view,quantum):
        return self.touch_sample(x,y,view,quantum)[1]
    def touch_sample(self,x,y,view,quantum):
        """Return contact geometry and the encoded cell's source-frame uncertainty.

        Independent uniform rounding is a model of quantization. Reuse the
        exact center for motion and the variance calculation. Each of the
        two x and two y cell edges needs just one inverse transform.
        """
        if not valid_quantum(quantum):
            return self.contact(x,y,view),(0,0)
        return self.quantized_sample(x,y,view,quantum)
    def quantized_sample(self,x,y,view,quantum):
        """Project one cell after valid_quantum has checked the report."""
        qx,qy=quantum
        factor=self.actual_zoom(view) if self.compensates_zoom else 1
        if view==0:
            return _overview_sample(self.width_mm,self.height_mm,self.size,self.overview_zoom,
                                    self.pan_x,self.pan_y,x,y,qx,qy,factor)
        px,py=self.px,self.py
        cx,cy=self.center;zoom=self.zoom
        pan_x=self.pan_x*px;pan_y=self.pan_y*py
        def horizontal(x):return (512+(x-512)/zoom-pan_x)/px-cx
        def vertical(y):return (300+(y-300)/zoom-pan_y)/py-cy
        qx/=px*zoom;qy/=py*zoom
        deadzone,limit=4,self.radius
        return _sample_cell(x,y,quantum,qx,qy,horizontal,vertical,deadzone,limit,factor)

    def contact(self,x,y,view):
        if view==0:
            horizontal,vertical,_,_,deadzone=_overview_cell(
                self.width_mm,self.height_mm,self.size,self.overview_zoom,self.pan_x,self.pan_y)
            dx,dy=horizontal(x),vertical(y)
            return math.atan2(dy,dx),math.hypot(dx,dy),deadzone,OVERVIEW_RADIUS
        angle,radius=self.polar(x,y)
        return angle,radius,4,self.radius

TRAVEL_MODES=('REAL MM','FIXED 100%','RECORD ANGLE')
SCRATCH_RESPONSES=('STANDARD','SPINDLE GUARD')

SETTINGS_PAGES=('INPUT','VINYL','MIXER','DISPLAY','MONITORS','CAMERA','FILES','TOOLS','AUDIO','WORKFLOW','MONITORS','SCREEN SAVER','ADVANCED VINYL','ADVANCED AUDIO','ABOUT')
SETTINGS_TABS=tuple((20,100+i*62,180,52) for i in range(8))
SETTINGS_AREAS=((410,14,174,42),(602,14,174,42),(794,14,174,42))
GLOBAL_PAGES=(3,4,5,6,8,9,7,14,11,13)
DECK_PAGES=(0,1,2,10,12)
SETTINGS_KEYS=(('source','input_gain','source_to_live','live_guard'),
               ('vinyl_advanced','cartridge','scratch_response','zoom_compensation','pitch_range','size','copy_vinyl'),
               ('level','eq_trim'),
               ('screen_saver_settings','theme','black_vinyl','transport_bar','fader_bar','record_lines','marker_style','scratch_guide','encoder_overlay','button_popups','fader_cut_cue','visual_quality','marker_position','popup_time','scope_opacity'),
               ('monitors','beats','link_scope_gain','link_scope_window'),
               ('visuals_linked','camera_family','invert_pan','camera_both_zoom','camera_both_pan_x','camera_both_pan_y','camera_both_reset','camera_both_actual'),
               ('playback_policy','track_action'),
               ('calibration','screen_brightness','led_brightness','reset_all'),
               ('audio_advanced','latency','eq_type','fader_curve','cut_lag','cue_device','cue_source','cue_profile'),
               ('end_warning','warning_lead','ask_load'),
               ('scope_time','scope_gain'),
               ('screen_saver','screen_saver_type','screen_saver_leds'),
               ('tracking','hand_follow','radius_lock','mass','slip'),
               ('scratch_prediction','hf_limiter'),
               ())  # ABOUT has no editable cards.
SETTINGS_PARENTS={11:3,12:1,13:8}
SETTINGS_SUBPAGES=dict(screen_saver_settings=11,vinyl_advanced=12,audio_advanced=13)
SETTINGS_SUBPAGE_BAR=(224,58,772,28)
def settings_parent(page):return SETTINGS_PARENTS.get(page,page)
def settings_pages(page):return tuple(p for p in (GLOBAL_PAGES if page in GLOBAL_PAGES else DECK_PAGES) if p not in SETTINGS_PARENTS)
def settings_tabs(page):return tuple(zip(settings_pages(page),SETTINGS_TABS))
def settings_keys(c):
    if c.settings_page!=5 or c.visuals_linked:return SETTINGS_KEYS[c.settings_page]
    return SETTINGS_KEYS[5][:3]+tuple('camera_'+deck+'_'+field for field in ('zoom','pan_x','pan_y','reset','actual') for deck in ('d1','d2'))

def settings_rows(page,controller=None):
    if page in (1,3,8):
        keys=SETTINGS_KEYS[page][1:]
        step,height=(64,58) if page==3 else (110,104) if page==8 else (150,128)
        return ((SETTINGS_KEYS[page][0],SETTINGS_SUBPAGE_BAR),)+tuple((key,(224+(i%2)*396,90+(i//2)*step,376,height)) for i,key in enumerate(keys))
    if page==5:
        linked=controller is None or controller.visuals_linked
        rows=[(key,(224+i*262,90,248,66)) for i,key in enumerate(SETTINGS_KEYS[5][:3])]
        for row,field in enumerate(('zoom','pan_x','pan_y','reset','actual')):
            for col,deck in enumerate(('both',) if linked else ('d1','d2')):
                rows.append(('camera_'+deck+'_'+field,(224+col*396,170+row*74,772 if linked else 376,68)))
        return tuple(rows)
    count=len(SETTINGS_KEYS[page]);step,height=(64,58) if count>12 else (74,68) if count>10 else (88,82) if count>8 else (110,104) if count>6 else (150,128)
    return tuple((key,(224+(i%2)*396,90+(i//2)*step,376,height)) for i,key in enumerate(SETTINGS_KEYS[page]))

def settings_help_rect(page,key,picker=False,controller=None):
    """Center help in the Settings card area, leaving category navigation clear."""
    w,h=520,286
    if picker:return (252,145,w,h)
    rows=[rect for _,rect in settings_rows(page,controller)]
    left=min(x for x,y,rw,rh in rows);right=max(996,max(x+rw for x,y,rw,rh in rows))
    top=min(y for x,y,rw,rh in rows);bottom=max(y+rh for x,y,rw,rh in rows)
    return ((left+right-w)/2,(top+bottom-h)/2,w,h)

MONITOR_LAYOUTS=('HORIZONTAL','HORIZONTAL STACKED','VERTICAL LEFT','VERTICAL RIGHT','VERTICAL L/R','OFF')
def lower_bars_top(fader_bar=True,transport_bar=True):
    return 600-(39 if fader_bar else 0)-(31 if transport_bar else 0)
def monitor_rects(layout,fader_bar=True,transport_bar=True):
    if layout=='OFF':return ()
    if layout=='HORIZONTAL STACKED':
        y=lower_bars_top(fader_bar,transport_bar)-78
        return ((264,y,496,39),(264,y+39,496,38))
    if layout=='HORIZONTAL':
        y=lower_bars_top(fader_bar,transport_bar)-78
        return ((8,y,496,77),(520,y,496,77))
    x=0 if layout=='VERTICAL LEFT' else 904
    bottom=performance_bottom(layout,fader_bar,transport_bar)
    if layout=='VERTICAL L/R':return ((0,OVERVIEW_TOP,60,bottom-OVERVIEW_TOP),(964,OVERVIEW_TOP,60,bottom-OVERVIEW_TOP))
    return ((x,OVERVIEW_TOP,60,bottom-OVERVIEW_TOP),(x+60,OVERVIEW_TOP,60,bottom-OVERVIEW_TOP))
def performance_bounds(layout):
    return (120,1024) if layout=='VERTICAL LEFT' else (0,904) if layout=='VERTICAL RIGHT' else (60,964) if layout=='VERTICAL L/R' else (0,1024)
def physical_control_rect(rect,layout):
    x,y,w,h=rect
    return (x+performance_bounds(layout)[0],y,w,h)
def performance_bottom(layout,fader_bar=True,transport_bar=True):
    bottom=lower_bars_top(fader_bar,transport_bar)
    return bottom-78 if layout in ('HORIZONTAL','HORIZONTAL STACKED') else bottom

LOAD_CONFIRM_BUTTONS=((314,326,160,50),(550,326,160,50))
