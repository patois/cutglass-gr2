# SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0
"""Pack image-created pressed relief into retained chassis' unused center."""
from theme_art import load


def prepare(display,pixels,theme):
    if not hasattr(display,'legacy_press_gain'):display.legacy_press_gain=load('ORBITAL','press-gain')
    gain=display.legacy_press_gain;spec=[]
    for index,y in enumerate((100,155)):
        left=round(374*1024/453);top=round(y*600/360);width=round(62*1024/453);height=75
        world=(left*453/1024-190,top*360/600-170,width*453/1024,height*360/600)
        spec.extend(world)
        spec.extend(((left+.5)/1024,(top+.5)/600,(left+width-.5)/1024,(top+height-.5)/600))
        px,py=358,204+index*80
        for row in range(height):
            for col in range(width):
                color=pixels[(top+row)*1024+left+col]
                g=gain[min(71,round(row*71/(height-1)))*112+min(111,round(col*111/(width-1)))]&255
                channels=[min(255,round(((color>>shift)&255)*g/128)) for shift in (16,8,0)]
                pixels[(py+row)*1024+px+col]=(color&0xff000000)|(channels[0]<<16)|(channels[1]<<8)|channels[2]
        spec.extend(((px+.5)/1024,(py+.5)/600,(px+width-.5)/1024,(py+height-.5)/600))
    display.audio.prepare_theme_chassis();display.audio.prepare_theme_controls(theme,0,spec)
    display.legacy_controls_ready=True
    return pixels
