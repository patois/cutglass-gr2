# SPDX-License-Identifier: MIT
"""Original theme pressings. Artwork and material follow the saved deck theme."""
import ctypes as C
import math

# Paper, print, ornament, two pressing materials, and two catalogue titles.
# Colors are art-directed for the whole palette, independently of UI deck colors.
PRESSINGS={
 'SILVER':((232,220,186),(65,61,46),(151,96,63),('BLACK','BLACK'),('DEEP GROOVE','SLOW CURRENT')),
 'CLUB':((235,220,192),(43,27,64),(211,81,75),('AMETHYST','BLACK'),('PRISM','AFTERIMAGE')),
 'CLASSIC':((216,186,141),(53,38,27),(125,73,43),('BLACK','BONE'),('ARCHIVE','LONG PLAYER')),
 'EMBER':((246,211,154),(78,35,29),(176,65,41),('HONEY','GARNET'),('SOLSTICE','CINDER')),
 'ARCTIC':((222,233,226),(32,64,76),(86,135,143),('BONE','SAPPHIRE'),('ISOBAR','POLAR NIGHT')),
 'PLUM':((227,199,191),(61,36,72),(151,86,113),('AMETHYST','BONE'),('BOTANICA','PETAL STUDY')),
 'SIGNAL':((229,224,182),(36,50,43),(119,130,62),('MOSS','BLACK'),('TRANSMISSION','RELAY')),
 'DESERT':((235,199,157),(88,46,37),(181,112,69),('HONEY','BONE'),('DUNE','MIRAGE')),
 'PAPER':((238,231,211),(49,57,65),(151,91,61),('BLACK','RUBY'),('EDITION','MARGINALIA')),
 'NOIR':((234,228,210),(44,49,53),(112,145,163),('BLACK','BLACK'),('NIGHT TRAIN','MOON DIAL')),
 'PAPER II':((240,232,212),(45,57,58),(57,104,107),('BLACK','BLACK'),('WARM EDITION','TERRACOTTA')),
}
LABELS=tuple(f'{theme}/{deck}' for theme in PRESSINGS for deck in (1,2))

def label_key(theme,index=0):return f'{theme}/{index+1}'
def vinyl_color(theme,index=0):return PRESSINGS[theme][3][index]

def pressing_colors(theme,index=0):
    paper,ink,ornament=PRESSINGS[theme][:3]
    if theme=='PAPER':return paper,ink,ornament
    if theme=='SILVER' and index==1:return (193,208,195),(37,63,56),(66,101,87)
    if theme=='NOIR' and index==1:return (236,223,203),ink,(167,112,80)
    if theme=='PAPER II' and index==1:return (241,227,207),ink,(157,84,59)
    if theme=='SILVER':return paper,ink,ornament
    # Warm paper stock unifies the family; the edge print retains each theme.
    paper=tuple(round(v*.42+base*.58) for v,base in zip(paper,(239,231,212)))
    if index:paper=tuple(v-3 for v in paper)
    return paper,ink,ornament

def label_pixels(theme,index,size=216):
    """Distinct graphic languages, with different A/B compositions.

    Use the original 216-unit spindle, hole and printed radius so the existing
    rotation and calibrated world geometry remain unchanged.
    """
    paper,ink,ornament=pressing_colors(theme,index)
    pixels=(C.c_uint32*(size*size))()
    for y in range(size):
        yy=(y+.5)*216/size-108
        for x in range(size):
            xx=(x+.5)*216/size-108;r=math.hypot(xx,yy)
            if r<=7 or r>104:continue
            # Ornament stays clear of the main typography and spindle.
            a=math.atan2(yy,xx);edge=r>85;top=yy< -74;foot=yy>66
            mark=False
            if theme=='SILVER':
                mark=94<r<96 or 98<r<99 or -48<yy< -4
            elif theme=='CLUB':
                mark=(edge and int((a+math.pi)*(8 if index==0 else 13)/math.tau)%2==0) if index==0 else ((top or foot) and abs((xx+yy*.7)%24-12)<4)
            elif theme=='CLASSIC':
                mark=(92<r<95 or 99<r<101) if index==0 else (edge and (abs(xx)<3 or abs(yy)<3 or 96<r<98))
            elif theme=='EMBER':
                mark=(top or foot) and (abs((xx+(abs(yy) if index==0 else -abs(xx)*.6))%28-14)<5)
            elif theme=='ARCTIC':
                mark=(edge and abs((a*6/math.pi)%1-.5)<.055) if index==0 else ((top or foot) and abs((yy+xx*.36)%18-9)<2)
            elif theme=='PLUM':
                mark=(edge and r>92+4*math.cos((5 if index==0 else 9)*a)) if index==0 else ((top or foot) and ((xx%26-13)**2+(yy%26-13)**2)<35)
            elif theme=='SIGNAL':
                mark=((top or foot) and (int((xx+108)/10)%3==0)) if index==0 else (edge and int((a+math.pi)*16/math.tau)%4 in (0,1))
            elif theme=='DESERT':
                mark=(top or foot) and abs((yy+7*math.sin(xx/(22 if index==0 else 11)))%19-9.5)<3
            elif theme=='PAPER':
                mark=(edge and (abs(xx)>92 or abs(yy)>92)) if index==0 else ((top or foot) and (abs(xx%24-12)<1 or abs(yy%24-12)<1))
            elif theme=='NOIR':
                mark=(edge and (96<r<98 or (abs(math.sin(12*a))<.08 and r>89))) if index==0 else ((top or foot) and abs((xx-yy)%22-11)<2)
            if theme!='PAPER':
                # Restrained edge ornaments and fine rules leave the type clear.
                mark=(mark and edge) or 95<r<96 or 100<r<101 or (18<yy<19 and abs(xx)<78)
                if theme=='SILVER':mark=mark or -48<yy< -4
            color=ornament if mark else paper
            grain=(x*13+y*19)%5-2 if theme=='PAPER' else (x*13+y*19)%3-1
            alpha=round(min(255,(104-r)*size/216*255))
            rgb=[max(0,min(255,v+grain)) for v in color]
            pixels[y*size+x]=(alpha<<24)|(rgb[0]<<16)|(rgb[1]<<8)|rgb[2]
    return pixels
