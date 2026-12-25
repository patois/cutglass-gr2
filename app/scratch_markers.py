# SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0
"""Scratch-marker choices and shared performance/Settings rendering."""
import math

MARKER_POSITIONS=('OUTER','INNER','LABEL')
MARKER_STYLES=('LINE','STRIPE','ARROW','DOT','TAPE')
MARKER_CARDS=tuple((40+i*192,150,176,276) for i in range(5))
MARKER_BACK=(20,530,184,44)
MARKER_HINTS=(('FINE INDEX STRIP','RUBY TIP'),
              ('ROUNDED CUE STRIP','INSET INDEX LINE'),
              ('DIRECTIONAL ARROW','RUBY HEAD MARK'),
              ('ROUND CUE STICKER','RUBY CENTER'),
              ('TORN PAPER TAB','PRINTED INDEX'))


def marker_radii(radius,label_radius,position):
    if position=='LABEL':return max(5,label_radius*.45),label_radius*.88
    if position=='INNER':
        inner=max(label_radius+3,radius*.44)
        return inner,min(radius*.73,inner+radius*.22)
    return radius*.76,radius*.96


def draw_scratch_markers(display,geometry,angle,count,style='LINE',overview=True,pixel=False,position='OUTER',label_radius=None):
    if not count:return
    inner,outer=marker_radii(geometry.radius,min(50,geometry.radius*.5) if label_radius is None else label_radius,position)
    from marker_assets import draw as draw_art
    project=geometry.overview_project if overview else geometry.project
    if draw_art(display,project,geometry.radius,inner,outer,angle,count,style,overview=geometry if overview else None):return
    if style=='LINE':
        # Keep a one-pixel line and the original angular phase at every position.
        project=geometry.overview_project if overview else geometry.project
        for marker in range(count):
            a=angle-math.pi/2+marker*math.tau/count
            display.line([project(inner*math.cos(a),inner*math.sin(a)),
                          project(outer*math.cos(a),outer*math.sin(a))],(231,241,230) if pixel else (137,137,123))
        return
    project=geometry.overview_project if overview else geometry.project
    cx,cy=project(0,0);zoom=geometry.actual_zoom(0 if overview else 1)
    fn=getattr(display.audio,'positioned_scratch_marker_vertices',display.audio.scratch_marker_vertices)
    bounds=(inner,outer) if hasattr(display.audio,'positioned_scratch_marker_vertices') else ()
    vertices,length=fn(cx,cy,geometry.px*zoom,geometry.py*zoom,geometry.radius,angle,count,style,*bounds)
    display.colored_vertices(vertices,length)


def draw_marker_preview(display,controller,style,x,y,size=128):
    """Use the actual cached pressing and the same marker mesh as performance."""
    from labels import label_key
    from vinyl_colors import VINYL_COLORS
    key=label_key(controller.theme,getattr(controller,'deck_index',0))
    from labels import paper_radius
    label_radius=paper_radius()
    photographic=controller.theme=='TECHNO' and hasattr(display,'saver_records')
    if photographic:
        from techno_art import preview
        preview(display,getattr(controller,'deck_index',0),x,y,size)
    elif key in getattr(display,'theme_materials',{}):
        from pixel_material import reference_preview
        from labels import vinyl_color
        reference_preview(display,key,x,y,size,black=controller.vinyl_color=='BLACK' and vinyl_color(controller.theme,getattr(controller,'deck_index',0))!='BLACK')
    elif controller.theme=='ARCADE' and hasattr(display,'pixel_material'):
        from pixel_material import preview
        preview(display,x,y,size)
    elif controller.theme in ('DUB','BAUHAUS','RISOGRAPH','ORBITAL','INDUSTRIAL') and hasattr(display,'print_material'):
        from pixel_material import preview
        preview(display,x,y,size,printed=True,tint=(255,255,255) if controller.theme=='ORBITAL' and controller.vinyl_color!='BLACK' else VINYL_COLORS.get(controller.vinyl_color) or (30,32,34),orbital=controller.theme=='ORBITAL' and controller.vinyl_color!='BLACK')
    elif hasattr(display,'vinyl_preview_base'):
        display.blit(display.vinyl_preview_base,x,y,size,size)
        color=VINYL_COLORS[controller.vinyl_color]
        if color is not None:display.blit(display.vinyl_preview_tint,x,y,size,size,color=color)
    texture=getattr(display,'record_labels',{}).get(label_key(controller.theme,getattr(controller,'deck_index',0)))
    if texture is not None and not photographic:
        label_size=size*paper_radius()/180*108/104
        display.blit(texture,x+(size-label_size)/2,y+(size-label_size)/2,label_size,label_size)
    from marker_assets import draw as draw_art
    inner,outer=marker_radii(150.8,label_radius,getattr(controller,'marker_position','OUTER'))
    project=lambda wx,wy:(x+size/2+wx*size/360,y+size/2+wy*size/360)
    if draw_art(display,project,150.8,inner,outer,0,1,style):return
    if hasattr(display,'audio') and hasattr(display.audio,'scratch_marker_vertices'):
        fn=getattr(display.audio,'positioned_scratch_marker_vertices',display.audio.scratch_marker_vertices)
        bounds=marker_radii(150.8,label_radius,getattr(controller,'marker_position','OUTER')) if hasattr(display.audio,'positioned_scratch_marker_vertices') else ()
        vertices,count=fn(x+size/2,y+size/2,size/360,size/360,150.8,0,1,style,*bounds)
        display.colored_vertices(vertices,count)


def draw_marker_picker(display,controller,palette):
    d,c,t=display,controller,palette
    d.text(20,20,'SCRATCH MARKER',t['text'],3)
    d.rect(948,18,48,36,t['panel']);d.text(966,28,'?',t['accent'],2)
    d.text(20,62,'GLOBAL / TOUCH A STYLE TO APPLY',t['accent'],2)
    d.text(20,97,'MARKER COUNT '+str(c.values['record_lines'])+' / 0 HIDES MARKERS / STYLE DOES NOT MOVE THE CUE',t['dim'],1)
    for i,(name,(x,y,w,h),hints) in enumerate(zip(MARKER_STYLES,MARKER_CARDS,MARKER_HINTS)):
        focused=i==c.marker_picker
        d.rect(x,y,w,h,t['raised'] if focused else t['panel'])
        d.rect(x,y,w,3,t['accent'] if focused else t['raised'])
        draw_marker_preview(d,c,name,x+24,y+22)
        d.text(x+(w-len(name)*12)/2,y+174,name,t['text'],2)
        for row,line in enumerate(hints):d.text(x+12,y+205+row*14,line,t['dim'],1)
        tag='CURRENT' if name==c.marker_style else 'PREVIEW' if focused else ''
        if tag:d.text(x+(w-len(tag)*6)/2,y+250,tag,t['accent'],1)
    x,y,w,h=MARKER_BACK;d.rect(x,y,w,h,t['panel']);d.text(x+18,y+15,'BACK / CANCEL',t['text'],2)
    d.text(230,540,'OP: SELECT / PUSH: APPLY / SHIFT+PUSH: CANCEL',t['accent'],1)
    d.text(230,560,'PREVIEW SHOWS ONE MARKER / COUNT AND ROTATION STAY INDEPENDENT',t['dim'],1)
