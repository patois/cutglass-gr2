# SPDX-License-Identifier: MIT
from pathlib import Path
import math
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from geometry import Geometry,TOP_CENTERS,RECORD_DIAMETERS,OVERVIEW_RADIUS,OVERVIEW_CENTER
from controls import Controls,TOP
class Audio:
    def __init__(self):self.calls=[]
    def set(self,key,value):self.calls.append((key,value))
    def drag(self,frames,seconds,velocity,*,source_time=None):self.calls.append((11,frames))
class Tests(unittest.TestCase):
    def test_retraced_cell_cache_keys_camera_quantum_and_travel(self):
        from geometry import _overview_sample
        _overview_sample.cache_clear()
        g=Geometry(overview_zoom=.3,zoom_compensation=True)
        quantum=[1.,1.]
        def sample():return g.touch_sample(670.,373.,0,quantum)
        first=sample()
        self.assertIs(sample(),first)
        for key,value in (('width_mm',150.),('height_mm',80.),('size',10),
                          ('overview_zoom',.5),('pan_x',11.),('pan_y',-7.),('zoom_compensation',False)):
            old=getattr(g,key)
            setattr(g,key,value)
            self.assertNotEqual(sample(),first,key)
            setattr(g,key,old)
            self.assertIs(sample(),first)
        for index in (0,1):
            quantum[index]=2.
            self.assertNotEqual(sample(),first)
            quantum[index]=1.
        for i in range(1100):g.touch_sample(i/2,360.,0,quantum)
        self.assertEqual(_overview_sample.cache_info().currsize,1024)
        self.assertEqual(sample(),first)

    def test_cached_outline_retains_exact_projected_points_and_camera_changes(self):
        for size in (7,10,12):
            for zoom in (.1,.7,2):
                g=Geometry(size=size,overview_zoom=zoom,pan_x=13.7,pan_y=-8.2)
                for radius,segments in ((165,96),(167,128)):
                    expected=tuple(g.overview_project(radius*math.cos(a*math.tau/segments),radius*math.sin(a*math.tau/segments)) for a in range(segments+1))
                    result=g.overview_outline(radius,segments)
                    self.assertEqual(result,expected)
                    self.assertIs(g.overview_outline(radius,segments),result)
                    g.pan_x+=1;self.assertNotEqual(g.overview_outline(radius,segments),result)

    def test_camera_overview_and_physical_share_inverse_across_record_sizes(self):
        for size in (7,10,12):
            for orientation in ('VERTICAL','HORIZONTAL','LEFT','TOP'):
                for zoom in (.25,1,4):
                    g=Geometry(size=size,orientation=orientation,zoom=zoom,pan_x=13.7,pan_y=-8.2)
                    for angle in (-2.4,-.3,1.2):
                        world=(g.radius*.7*math.cos(angle),g.radius*.7*math.sin(angle))
                        physical=g.contact(*g.project(*world),1)
                        overview=g.contact(*g.overview_project(*world),0)
                        self.assertAlmostEqual(physical[0],angle)
                        self.assertAlmostEqual(overview[0],angle)
                        self.assertAlmostEqual(physical[1],g.radius*.7)
                        self.assertAlmostEqual(overview[1],OVERVIEW_RADIUS*.7)

    def test_camera_projection_inverse_and_zoom_travel(self):
        for zoom in (.25,.5,1,2,4):
            g=Geometry(zoom=zoom,pan_x=13.7,pan_y=-8.2)
            for point in ((0,0),(75,30),(-100,55)):
                back=g.point(*g.project(*point))
                self.assertAlmostEqual(back[0],point[0]);self.assertAlmostEqual(back[1],point[1])
            start=g.project(100,0);end=(start[0],start[1]+10*g.py)
            self.assertAlmostEqual(g.polar(*end)[0]-g.polar(*start)[0],math.atan(10/(zoom*100)))
            self.assertEqual(g.radius,150.8)
    def test_zoom_scales_encoded_cell_variance_in_world_coordinates(self):
        values=[]
        for zoom in (1,2):
            g=Geometry(zoom=zoom,fixed_zoom_travel=False);point=g.project(100,0)
            values.append(g.touch_noise(*point,1,(1.28,1.25))[0])
        self.assertAlmostEqual(values[0],2*values[1])
    def test_exact_mm_arc_is_radius_dependent(self):
        g=Geometry();frames=[]
        for radius in (50,100):
            a=g.project(0,radius);b=g.project(radius*math.sin(.1),radius*math.cos(.1))
            angle1,_=g.polar(*a);angle2,_=g.polar(*b)
            self.assertAlmostEqual(abs(angle2-angle1),.1)
            # The same 10 mm arc has half the angle at twice the radius.
            b=g.project(radius*math.sin(10/radius),radius*math.cos(10/radius))
            angle2,_=g.polar(*b);frames.append(abs(angle2-angle1)*48000*1.8/math.tau)
        self.assertAlmostEqual(frames[0],frames[1]*2)
    def test_overview_inner_outer_equal_arc_and_release_speed(self):
        results=[]
        for radius in (50,100):
            g=Geometry(overview_zoom=1);cx,cy=g.overview_project(0,0)
            g.pan_x=(256-cx)/g.px;g.pan_y=(300-cy)/g.py
            a=Audio();c=Controls(a,lambda _:None,g)
            def point(t):
                theta=100*t/radius
                return g.overview_project(radius*math.cos(theta),radius*math.sin(theta))
            c.touch(['down',1,*point(0)],10)
            self.assertEqual(c.contacts[1][0],'disk')
            for i in range(1,7):c.touch(['move',1,*point(i*.012)],10+i*.012)
            displacement=sum(value for key,value in a.calls if key==11)
            self.assertAlmostEqual(displacement,100*.072/radius*48000*1.8/math.tau)
            c.touch(['up',1,*point(.072)],10.072)
            self.assertEqual(a.calls[-1][0],13)
            speed=a.calls[-1][1]
            self.assertAlmostEqual(speed,100/radius*1.8/math.tau,places=7)
            results.append((displacement,speed))
        self.assertAlmostEqual(results[0][0],2*results[1][0])
        self.assertAlmostEqual(results[0][1],2*results[1][1])
    def test_horizontal_and_vertical_physical_scale(self):
        g=Geometry(width_mm=154,height_mm=86)
        a=g.project(0,0);b=g.project(10,10)
        self.assertAlmostEqual(b[0]-a[0],10*1024/154)
        self.assertAlmostEqual(b[1]-a[1],10*600/86)
        self.assertNotEqual(b[0]-a[0],b[1]-a[1])
    def test_riaa_dimensions_and_visible_contact(self):
        for size,diameter in ((7,174.6),(10,250.8),(12,301.6)):
            g=Geometry(size=size,orientation='HORIZONTAL');self.assertEqual(g.diameter,diameter)
            _,radius=g.polar(512,325);self.assertAlmostEqual(radius,g.radius*.9)
    def test_real_touch_uses_mm_not_miniature_radius(self):
        for focus,radius in (('INNER',50),('OUTER',140)):
            a=Audio();c=Controls(a,lambda _:None,Geometry(focus=focus,orientation='HORIZONTAL'));c.view=1
            x,y=c.geometry.project(0,radius);c.touch(['down',1,x,y],10)
            x,y=c.geometry.project(10,radius);c.touch(['move',1,x,y],10.01)
            self.assertAlmostEqual(a.calls[-1][1],-math.atan(10/radius)*48000*1.8/math.tau)
    def test_top_five_cards_use_entire_display(self):
        a=Audio();c=Controls(a,lambda _:None)
        for i,x in enumerate(TOP_CENTERS):
            c.touch(['down',i,x,16]);self.assertEqual(c.focus,TOP[i])
    def test_tab_change_blocks_existing_contacts_until_release(self):
        a=Audio();c=Controls(a,lambda _:None)
        c.touch(['down',1,500,325],10);c.touch(['down',2,480,325],10)
        c.change_view(1);calls=list(a.calls)
        c.touch(['move',1,500,350],10.01);c.touch(['up',1,500,350],10.02)
        self.assertEqual(a.calls,calls);self.assertIn(2,c.contacts)
    def test_vertical_layout_matches_mm_geometry(self):
        g=Geometry(orientation='VERTICAL');angle,radius=g.polar(780,300)
        self.assertAlmostEqual(angle,0);self.assertAlmostEqual(radius,g.radius*.9)
        a=g.project(radius,0);b=g.project(radius,10)
        aa,_=g.polar(*a);ab,_=g.polar(*b)
        self.assertAlmostEqual(ab-aa,math.atan(10/radius))
    def test_contact_angle_and_radial_motion(self):
        g=Geometry()
        for angle in (0,math.pi/2,math.pi,-math.pi/2):
            a=g.project(80*math.cos(angle),80*math.sin(angle))
            b=g.project(90*math.cos(angle),90*math.sin(angle))
            self.assertAlmostEqual(g.polar(*b)[0]-g.polar(*a)[0],0)
        for orientation,x,y,sign in (('VERTICAL',780,300,1),('LEFT',244,300,-1)):
            g=Geometry(orientation=orientation)
            self.assertGreater((g.polar(x,y+10)[0]-g.polar(x,y)[0])*sign,0)
    def test_old_menu_area_is_scratchable(self):
        a=Audio();c=Controls(a,lambda _:None);c.view=1
        c.geometry=Geometry(focus='INNER')
        c.touch(['down',1,900,300],10)
        self.assertEqual(c.contacts[1][0],'disk')
        c.touch(['move',1,900,320],10.012)
        self.assertGreater(a.calls[-1][1],0)
    def test_life_size_both_views_match_independent_physical_arc(self):
        for size in (7,10,12):
            g=Geometry(size=size,width_mm=160,height_mm=80,zoom=1,overview_zoom=1)
            for view,project in ((0,g.overview_project),(1,g.project)):
                origin=project(0,0);ruler=project(50,20)
                self.assertAlmostEqual((ruler[0]-origin[0])/g.px,50)
                self.assertAlmostEqual((ruler[1]-origin[1])/g.py,20)
                for fraction in (.35,.6,.9):
                    for start in (0,.4,math.pi/2,3.05,-2):
                        for delta in (-.22,.22):
                            radius=g.radius*fraction;distance=0
                            for step in range(1000):
                                a=start+delta*step/1000;b=start+delta*(step+1)/1000
                                pa=project(radius*math.cos(a),radius*math.sin(a));pb=project(radius*math.cos(b),radius*math.sin(b))
                                distance+=math.hypot((pb[0]-pa[0])/g.px,(pb[1]-pa[1])/g.py)
                            expected=math.copysign(distance/radius,delta)
                            self.assertAlmostEqual(g.scratch_delta(start,start+delta,view),expected,places=8)
    def test_single_overview_actual_size_zoom_has_exact_neutral(self):
        c=Controls(Audio(),lambda _:None)
        default=c.geometry.overview_fit;self.assertAlmostEqual(c.zoom_value,default)
        c.set('zoom',.5);self.assertEqual(c.zoom_value,.5)
        c.change_view(1);self.assertEqual(c.view,0);self.assertEqual(c.zoom_value,.5)
        c.set('zoom',1.25);c.change_view(2);self.assertEqual(c.zoom_value,1);c.change_view(0)
        c.set('zoom',.998);c.change_view(2);c.settings_category(5);c.focus='camera_both_zoom';c.settings_level='EDIT';c.shift=True;c.turn('OP',-1,10)
        self.assertEqual(c.zoom_value,1);c.turn('OP',-1,10.1);self.assertEqual(c.zoom_value,1)
        c.reset_camera();self.assertAlmostEqual(c.zoom_value,default);self.assertEqual(c.geometry.zoom,1)
    def test_actual_size_inverse_zoom_changes_equal_screen_strokes(self):
        g=Geometry(fixed_zoom_travel=False)
        for view in (0,1):
            for zoom in (.5,1,2):
                g.zoom=g.overview_zoom=zoom
                project=g.overview_project if view==0 else g.project
                x,y=project(100,0)
                a=g.contact(x,y,view)[0];b=g.contact(x,y+10*g.py,view)[0]
                self.assertAlmostEqual(g.scratch_delta(a,b,view),math.atan(10/(zoom*100)))
    def test_scaled_travel_adds_across_reports_and_preserves_radial_hold(self):
        g=Geometry(width_mm=220,height_mm=50,fixed_zoom_travel=False)
        for start in (-3,-1,0,1,3):
            delta=1.2
            whole=g.scratch_delta(start,start+delta,0)
            pieces=sum(g.scratch_delta(start+i*delta/100,start+(i+1)*delta/100,0) for i in range(100))
            self.assertAlmostEqual(whole,pieces,delta=1e-9)
        for radius in (80,150,300):
            angle=g.contact(*g.overview_project(radius*.6,-radius*.8),0)[0]
            self.assertAlmostEqual(g.scratch_delta(math.atan2(-.8,.6),angle,0),0)
        g.overview_scale=False  # Even a stale in-memory flag cannot restore pixel-angle travel.
        self.assertAlmostEqual(g.scratch_delta(3.1,-3.1,0),math.atan2(math.sin(-6.2),math.cos(-6.2)))

    def test_scaled_controls_release_uses_same_physical_units(self):
        g=Geometry(width_mm=153.6,height_mm=90,fixed_zoom_travel=False);a=Audio();c=Controls(a,lambda _:None,g)
        radius=g.radius*.6;start=-1.;rate=1.5
        def point(angle):return g.overview_project(radius*math.cos(angle),radius*math.sin(angle))
        c.touch(['down',1,*point(start)],10)
        for i in range(1,7):c.touch(['move',1,*point(start+rate*.012*i)],10+.012*i)
        scale=1
        self.assertAlmostEqual(sum(value for key,value in a.calls if key==11),rate*.072*scale*48000*1.8/math.tau)
        c.touch(['up',1,*point(start+rate*.072)],10.072)
        self.assertEqual(a.calls[-1][0],13)
        self.assertAlmostEqual(a.calls[-1][1],rate*scale/(math.tau/1.8),places=6)
    def test_response_setting_and_operator_preserve_contact_safety(self):
        c=Controls(Audio(),lambda _:None);c.change_view(0)
        point=c.geometry.overview_project(50,0)
        c.touch(['down',1,*point],10);self.assertEqual(c.contacts[1][0],'disk')
        c.setting('scratch_response');self.assertEqual(c.geometry.scratch_response,'SPINDLE GUARD')
        self.assertEqual(c.contacts[1][0],'blocked')
        c.settings_level='EDIT';c.view=2;c.focus='scratch_response';c.turn('OP',-1,11)
        self.assertEqual(c.geometry.scratch_response,'STANDARD')

    def test_encoded_cell_uncertainty_tracks_radius_and_calibration(self):
        quantum=(1023/799,599/479);g=Geometry();scale=48000*1.8/math.tau
        for radius in (30,60,120):
            x,y=g.project(radius,0);sigma,half=g.touch_noise(x,y,1,quantum)
            expected=scale*(quantum[1]/g.py)/(math.sqrt(12)*radius)
            self.assertAlmostEqual(sigma,expected);self.assertGreaterEqual(half,sigma*math.sqrt(3))
        for view in (0,1):
            for angle in (-3,-1,0,1,3):
                point=(512+200*math.cos(angle),390+200*math.sin(angle)) if view==0 else g.project(100*math.cos(angle),100*math.sin(angle))
                sigma,half=g.touch_noise(*point,view,quantum);self.assertGreater(sigma,0)
                base=g.contact(*point,view)[0]
                for i in range(11):
                    for j in range(11):
                        corner=g.contact(point[0]+(i/10-.5)*quantum[0],point[1]+(j/10-.5)*quantum[1],view)[0]
                        delta=abs(g.scratch_delta(base,corner,view))*scale
                        self.assertLessEqual(delta,half+1e-8)
        self.assertEqual(g.touch_noise(*g.project(0,0),1,quantum),(0,0))
        for grid in (None,[0,1],[1],['1',1],[False,1],[1,10**400],[float('nan'),1],[float('inf'),1]):self.assertEqual(g.touch_noise(780,300,1,grid),(0,0))
    def test_invalid_calibration_is_rejected(self):
        for width in (0,float('nan'),1000):
            with self.assertRaises(ValueError):Geometry(width_mm=width)
    def test_cached_overview_projection_matches_inverse_and_refreshes_for_each_camera_field(self):
        g=Geometry()
        for size in (7,10,12):
            g.size=size
            for width,height,zoom,pan_x,pan_y in ((154,86,.08,0,0),(180,105,.5,90,-70),(100,150,4,-350,350)):
                g.width_mm=width;g.height_mm=height;g.overview_zoom=zoom;g.pan_x=pan_x;g.pan_y=pan_y
                for x,y in ((0,0),(-190,-170),(263,190),(100,-50)):
                    fit=g.overview_fit
                    expected=g.project_pixel(512+x*g.px*fit,390+y*g.py*fit,0)
                    for actual,wanted in zip(g.overview_project(x,y),expected):self.assertAlmostEqual(actual,wanted,places=9)

    def test_noise_transform_reuse_is_exact_across_cameras_and_cell_bounds(self):
        import random
        rng=random.Random(48319)
        def reference(self,x,y,view,quantum):
            """Source-frame variance scale and bound from an encoded touch cell.

            Uniform independent axis rounding is a model, not sensor accuracy.
            Corner angles bound the mapped convex cell when it excludes spindle.
            """
            if not isinstance(quantum,(tuple,list)) or len(quantum)!=2 or not all(type(v) in (float,int) and math.isfinite(v) and 0<v<=64 for v in quantum):return 0,0
            angle,radius,_,_=self.contact(x,y,view)
            qx,qy=quantum
            if view==0:
                bx,by=self.unproject_pixel(x,y,0);metric=math.sqrt(self.px*self.py)
                lens=self.overview_zoom/self.overview_fit
                dx=(bx-OVERVIEW_CENTER[0])*metric/self.px;dy=(by-OVERVIEW_CENTER[1])*metric/self.py
                qx*=metric/(self.px*lens);qy*=metric/(self.py*lens)
                factor=1 if self.overview_scale else self.px*self.py/((self.px*math.cos(angle))**2+(self.py*math.sin(angle))**2)
            else:
                dx,dy=self.point(x,y);qx/=self.px*self.zoom;qy/=self.py*self.zoom;factor=1
            if radius<=0 or (abs(dx)<=qx/2 and abs(dy)<=qy/2):return 0,0
            if self.fixed_zoom_travel:factor=self.overview_zoom if view==0 else self.zoom
            sigma=factor*math.hypot(dy*qx,dx*qy)/(math.sqrt(12)*radius*radius)
            bound=0
            for ox in (-quantum[0]/2,quantum[0]/2):
                for oy in (-quantum[1]/2,quantum[1]/2):
                    corner=self.contact(x+ox,y+oy,view)[0]
                    bound=max(bound,abs(self.scratch_delta(angle,corner,view)))
            scale=48000*1.8/math.tau
            return sigma*scale,bound*scale
        # Sweep each axis and the negative-x angle seam. Keep all four
        # corners as an independent reference, even in a single quadrant.
        from geometry import _overview_cell
        _overview_cell.cache_clear()
        g=Geometry(width_mm=149.3,height_mm=91.4,pan_x=11.5,pan_y=-37.25)
        for i in range(48):
            g.overview_zoom=.1+i/80
            for view in (0,1):
                cx,cy=g.overview_project(0,0) if view==0 else g.project(0,0)
                for x in (-117.,-1.,-.01,0.,.01,1.,117.):
                    for y in (-83.,-1.,-.01,0.,.01,1.,83.):
                        quantum=(2.,1.5)
                        self.assertEqual(g.touch_noise(cx+x,cy+y,view,quantum),
                                         reference(g,cx+x,cy+y,view,quantum))
        self.assertEqual(_overview_cell.cache_info().currsize,32)
        for i in range(1200):
            g=Geometry(width_mm=rng.uniform(100,220),height_mm=rng.uniform(50,150),
                size=(7,10,12)[i%3],focus=('INNER','MIDDLE','OUTER')[i%3],
                orientation=('VERTICAL','HORIZONTAL','LEFT','TOP')[i%4],
                zoom=rng.uniform(.01,16),overview_zoom=rng.uniform(.01,16),
                pan_x=rng.uniform(-360,360),pan_y=rng.uniform(-360,360),
                overview_scale=bool(i%2),fixed_zoom_travel=bool((i//2)%2))
            for view in (0,1):
                for x,y in ((rng.uniform(-100,1124),rng.uniform(-100,700)),
                            g.overview_project(0,0) if view==0 else g.project(0,0)):
                    quantum=(rng.uniform(.01,64),rng.uniform(.01,64))
                    actual,noise=g.touch_sample(x,y,view,quantum)
                    self.assertEqual(actual,g.contact(x,y,view))
                    self.assertEqual(noise,reference(g,x,y,view,quantum))
            # Reuse the instance after every transform/travel field changes.
            g.pan_x=-g.pan_x;g.pan_y=-g.pan_y;g.zoom=.01;g.overview_zoom=16
            for view in (0,1):self.assertEqual(g.touch_noise(512,390,view,(1.28,1.25)),reference(g,512,390,view,(1.28,1.25)))

    def test_cached_contact_matches_pixel_inverse_exactly(self):
        for size in (7,10,12):
            g=Geometry(size=size,width_mm=162.4,height_mm=87.1)
            for zoom in (.01,.2,.99,1.,2.317,16.):
                g.overview_zoom=zoom
                for pan in (-252.7,0.,113.93):
                    g.pan_x,g.pan_y=pan,pan*.81
                    for x,y in ((0,0),(512,390),(1023,599),(.375,211.123),g.overview_project(0,0)):
                        bx,by=g.unproject_pixel(x,y,0)
                        metric=math.sqrt(g.px*g.py)
                        dx=(bx-OVERVIEW_CENTER[0])*metric/g.px
                        dy=(by-OVERVIEW_CENTER[1])*metric/g.py
                        expected=math.atan2(dy,dx),math.hypot(dx,dy),4*OVERVIEW_RADIUS/g.radius,OVERVIEW_RADIUS
                        self.assertEqual(g.contact(x,y,0),expected)

if __name__=='__main__':unittest.main()
