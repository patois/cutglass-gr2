# SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0
"""One precomputed performance light field. No audio or render-loop work."""
import math
import struct

def studio(size=512):
    pixels=bytearray(size*size*4)
    def ease(x):
        x=min(1.,max(0.,x))
        return x*x*(3-2*x)
    def bell(x):
        return math.exp(-x*x)
    for y in range(size):
        v=(y+.5-size/2)/(size/2-2)
        for x in range(size):
            u=(x+.5-size/2)/(size/2-2)
            r=math.hypot(u,v)
            if r<=.36 or r>=1:continue
            # A broad strip of cool light and a dimmer return across the spindle.
            a=math.atan2(v,u)-.88
            side=math.cos(a)
            slope=math.sin(a)
            path=slope+.07*(r-.65)
            shoulder=bell(path/.37)
            key=bell((path-.046)/(.065+.026*(1-r)))
            bounce=bell((path+.102)/.11)
            strength=(.76+.24*side)*(.76+.24*r)
            # Quiet run-in and run-out zones, varied groove pitch and narrow
            # spaces separating bands. All radial features share one centre.
            ridges=math.sin(math.tau*(53*r+.32*math.sin(13*r)))
            detail=math.sin(math.tau*71*r)
            recorded=ease((r-.416)/.025)*ease((.97-r)/.019)
            land=sum(bell((r-gap)/width) for gap,width in ((.554,.006),(.738,.005),(.86,.006)))
            grooves=(.52+.48*recorded)*(1+.19*ridges+.075*detail-.51*land)
            spec=(19*shoulder+54*key+23*bounce)*strength*grooves
            # A much weaker warm fill and bevel catch.
            fill=bell((math.sin(a-1.42))/.31)*(9-4*math.cos(a-1.42))*(1+.26*ridges)
            edge=(13+23*shoulder)*bell((r-.99)/.004)
            core=(7+10*shoulder)*bell((r-.406)/.005)
            total=(spec+fill+edge+core+1.6*recorded*(1+.7*ridges))*ease((r-.36)/.018)*ease((1-r)/.008)
            alpha=max(0,min(255,round(total)))
            warmth=fill/max(.01,spec+fill)
            rgb=round(202+40*warmth)<<16|round(220-6*warmth)<<8|round(235-44*warmth)
            struct.pack_into('<I',pixels,4*(y*size+x),alpha<<24|rgb)
    return pixels
