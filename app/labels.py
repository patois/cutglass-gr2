# SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0
"""Original theme pressings. Artwork and material follow the saved deck theme."""
import ctypes as C
import math
from theme_art import ART_THEMES,PHOTO_THEMES,load as load_art

# Paper, print, ornament, two pressing materials, and two catalogue titles.
# Colors are art-directed for the whole palette, independently of UI deck colors.
PRESSINGS={
 'SILVER':((226,203,148),(75,67,44),(172,91,56),('BLACK','BLACK'),('DEEP GROOVE','SLOW CURRENT')),
 'CLUB':((235,220,192),(43,27,64),(211,81,75),('VIOLET','BLACK'),('PRISM','AFTERIMAGE')),
 'CLASSIC':((216,186,141),(53,38,27),(125,73,43),('BLACK','IVORY'),('ARCHIVE','LONG PLAYER')),
 'EMBER':((246,211,154),(78,35,29),(176,65,41),('AMBER','RUBY'),('SOLSTICE','CINDER')),
 'ARCTIC':((222,233,226),(32,64,76),(86,135,143),('IVORY','COBALT'),('ISOBAR','POLAR NIGHT')),
 'PLUM':((227,199,191),(61,36,72),(151,86,113),('VIOLET','IVORY'),('BOTANICA','PETAL STUDY')),
 'SIGNAL':((229,224,182),(36,50,43),(119,130,62),('JADE','BLACK'),('TRANSMISSION','RELAY')),
 'DESERT':((235,199,157),(88,46,37),(181,112,69),('AMBER','IVORY'),('DUNE','MIRAGE')),
 'PAPER':((238,231,211),(49,57,65),(151,91,61),('BLACK','RUBY'),('EDITION','MARGINALIA')),
 'NOIR':((234,228,210),(44,49,53),(112,145,163),('BLACK','BLACK'),('NIGHT TRAIN','MOON DIAL')),
}
PRESSINGS.update({
 'DUB':((235,208,149),(37,59,38),(161,92,42),('BLACK','BLACK'),('GARDEN DUB','SUNSET VERSION')),
 'BAUHAUS':((242,235,215),(22,26,29),(183,56,31),('BLACK','BLACK'),('FORM ONE','CIRCLE TWO')),
 'RISOGRAPH':((240,231,207),(29,47,105),(184,63,38),('PRINT BLUE','PRINT RED'),('WAVE PRINT','SWALLOW MOON')),
 'ORBITAL':((22,28,47),(231,223,191),(145,143,174),('MIDNIGHT','NEBULA'),('LUNAR ARC','ECLIPSE')),
 'INDUSTRIAL':((225,213,181),(28,31,31),(200,112,37),('BLACK','BLACK'),('FIELD 01','CALIBRATION 02')),
 'ARCADE':((20,34,41),(235,239,197),(108,223,173),('BLACK','BLACK'),('DAYBREAK','NIGHT CITY')),
})
PRESSINGS['SUGAR']=((255,240,222),(100,30,62),(205,88,133),('ROSE','SUGAR INK'),('SOFT POWER','HARD FEELINGS'))
PRESSINGS['8BIT']=((245,228,193),(28,31,53),(175,62,81),('8BIT RED','8BIT BLUE'),('PLAYER 1','PLAYER 2'))
PRESSINGS['TECHNO']=((234,225,199),(32,34,32),(91,105,106),('BLACK','BLACK'),('LONG PLAYING','SIDE A'))
LABELS=tuple(f'{theme}/{deck}' for theme in PRESSINGS for deck in (1,2))

def paper_radius(record_radius=150.8):
    """One NOIR-sized paper label for every theme; keep small discs clear."""
    return min(50.,record_radius*.5)


def label_key(theme,index=0):return f'{theme}/{index+1}'
def vinyl_color(theme,index=0):return PRESSINGS[theme][3][index]

def pressing_colors(theme,index=0):
    paper,ink,ornament=PRESSINGS[theme][:3]
    if theme=='NOIR':return ((236,223,203),ink,(167,112,80)) if index else ((237,230,211),ink,ornament)
    if theme=='SILVER' and index==1:return (174,191,180),(37,63,60),(63,99,89)
    return paper,ink,ornament

def label_pixels(theme,index,size=216):
    """Distinct graphic languages, with different A/B compositions.

    Use the original 216-unit spindle, hole and printed radius so the existing
    rotation and calibrated world geometry remain unchanged.
    """
    if theme in ART_THEMES+PHOTO_THEMES:
        if size!=216:raise ValueError('Illustrated sleeves use the cached 216-pixel source')
        return load_art(theme,'a' if index==0 else 'b')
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
            if theme=='SUGAR':
                mark=(94<r<96 or 99<r<100) if index==0 else ((top or foot) and (int((xx+108)/9)%2==0) and (int((yy+108)/9)%2==0))
            elif theme=='SILVER':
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
            if theme=='NOIR':mark=(mark and edge) or 95<r<96 or 100<r<101 or (18<yy<19 and abs(xx)<78)
            color=ornament if mark else paper
            grain=(x*13+y*19)%3-1 if theme=='NOIR' else (x*13+y*19)%5-2
            alpha=round(min(255,(104-r)*size/216*255))
            rgb=[max(0,min(255,v+grain)) for v in color]
            pixels[y*size+x]=(alpha<<24)|(rgb[0]<<16)|(rgb[1]<<8)|rgb[2]
    return pixels
