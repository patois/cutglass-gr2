# SPDX-License-Identifier: MIT
"""Original DJ-oriented palettes, shared by performance and Settings views."""
PALETTES={
 'SILVER':dict(ink=(12,20,16),panel=(20,28,23),raised=(30,40,33),active=(40,57,45),text=(231,235,222),dim=(155,173,159),live=(144,198,179),live_second=(173,205,192),vinyl=(209,182,133),vinyl_second=(195,164,119),accent=(144,198,179)),
 'CLUB':dict(ink=(8,10,15),panel=(14,18,26),raised=(24,29,40),active=(35,47,32),text=(234,236,230),dim=(127,140,151),live=(49,219,235),live_second=(130,177,255),vinyl=(255,83,166),vinyl_second=(178,133,255),accent=(183,238,63)),
 'CLASSIC':dict(ink=(11,15,18),panel=(20,25,27),raised=(24,30,33),active=(40,57,55),text=(228,222,204),dim=(125,137,141),live=(93,211,183),live_second=(107,177,220),vinyl=(222,137,89),vinyl_second=(204,185,139),accent=(93,211,183)),
 'EMBER':dict(ink=(15,10,8),panel=(24,18,16),raised=(39,29,23),active=(59,44,26),text=(245,231,207),dim=(157,133,113),live=(239,185,77),live_second=(225,219,144),vinyl=(255,111,75),vinyl_second=(233,155,111),accent=(247,205,107)),
 'ARCTIC':dict(ink=(8, 20, 29),panel=(15, 29, 39),raised=(25, 41, 53),text=(230, 242, 248),dim=(148, 170, 184),live=(99, 218, 245),live_second=(137, 176, 232),vinyl=(255, 183, 94),vinyl_second=(230, 140, 109),active=(24, 56, 68),accent=(99, 218, 245)),
 'PLUM':dict(ink=(18, 13, 26),panel=(28, 21, 38),raised=(43, 31, 53),text=(240, 232, 245),dim=(167, 151, 179),live=(163, 233, 193),live_second=(118, 192, 185),vinyl=(242, 159, 230),vinyl_second=(192, 158, 236),active=(44, 53, 56),accent=(163, 233, 193)),
 'SIGNAL':dict(ink=(12, 15, 16),panel=(21, 27, 27),raised=(32, 40, 38),text=(239, 242, 232),dim=(151, 164, 159),live=(199, 232, 103),live_second=(118, 190, 157),vinyl=(255, 140, 111),vinyl_second=(232, 176, 131),active=(46, 54, 32),accent=(199, 232, 103)),
 'DESERT':dict(ink=(26, 20, 17),panel=(37, 29, 24),raised=(53, 41, 32),text=(245, 228, 203),dim=(183, 156, 132),live=(114, 215, 203),live_second=(126, 176, 183),vinyl=(240, 177, 106),vinyl_second=(221, 142, 116),active=(42, 55, 50),accent=(114, 215, 203)),
 'PAPER':dict(ink=(239, 236, 227),panel=(226, 223, 215),raised=(215, 213, 205),text=(30, 42, 50),dim=(79, 91, 97),live=(0, 99, 128),live_second=(36, 113, 139),vinyl=(157, 54, 30),vinyl_second=(145, 72, 48),active=(196, 211, 209),accent=(0, 99, 128)),
 'NOIR':{'ink': (13, 17, 21), 'panel': (25, 29, 34), 'raised': (36, 41, 47), 'text': (235, 232, 222), 'dim': (161, 171, 178), 'live': (157, 194, 214), 'live_second': (134, 167, 191), 'vinyl': (223, 179, 144), 'vinyl_second': (200, 157, 126), 'active': (36, 44, 52), 'accent': (157, 194, 214)},
}
THEMES=tuple(PALETTES)
NOIR_CHASSIS=dict(finish=2,color=(35,39,44),ink=PALETTES['NOIR']['text'],cap_ink=(231,233,226))

def deck_palette(theme,index=0):
    """Keep deck identity stable across focus, menus and parameter feedback."""
    palette=dict(PALETTES[theme]);palette['accent']=palette['live'] if index==0 else palette['vinyl']
    palette['active']=tint(palette['ink'],palette['accent'],.12 if sum(palette['ink'])>384 else .18)
    return palette

def tint(background,color,amount=.08):
    return tuple(round(base*(1-amount)+ink*amount) for base,ink in zip(background,color))
