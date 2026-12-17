# SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0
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
# Additional, independently illustrated deck styles; legacy entries stay intact.
PALETTES.update({
 'DUB':dict(ink=(15,20,15),panel=(25,32,24),raised=(37,44,32),active=(48,58,35),text=(240,232,204),dim=(175,181,149),live=(156,211,162),live_second=(128,185,143),vinyl=(235,190,108),vinyl_second=(210,161,96),accent=(156,211,162)),
 'BAUHAUS':dict(ink=(16,20,19),panel=(27,32,29),raised=(39,45,41),active=(40,55,47),text=(236,235,219),dim=(167,179,174),live=(144,198,179),live_second=(121,174,155),vinyl=(225,185,139),vinyl_second=(202,158,124),accent=(144,198,179)),
 'RISOGRAPH':dict(ink=(16,20,23),panel=(27,32,36),raised=(39,45,49),active=(40,55,53),text=(236,235,219),dim=(167,179,174),live=(144,198,184),live_second=(121,174,172),vinyl=(225,185,139),vinyl_second=(202,158,124),accent=(144,198,184)),
 'ORBITAL':dict(ink=(10,14,30),panel=(18,24,44),raised=(30,36,59),active=(39,45,68),text=(237,231,216),dim=(167,172,198),live=(169,202,237),live_second=(137,164,217),vinyl=(230,185,141),vinyl_second=(204,158,138),accent=(169,202,237)),
 'INDUSTRIAL':dict(ink=(17,19,21),panel=(29,32,33),raised=(42,45,45),active=(54,48,37),text=(233,230,209),dim=(176,179,164),live=(239,174,94),live_second=(207,153,99),vinyl=(193,211,192),vinyl_second=(159,186,171),accent=(239,174,94)),
 'ARCADE':dict(ink=(11,17,25),panel=(22,30,39),raised=(32,43,51),active=(35,57,57),text=(231,244,227),dim=(154,181,177),live=(117,235,185),live_second=(95,196,163),vinyl=(255,169,132),vinyl_second=(217,144,122),accent=(117,235,185)),
})

PALETTES['SUGAR']=dict(ink=(48,11,30),panel=(71,19,42),raised=(91,30,55),active=(113,40,67),text=(255,225,236),dim=(211,157,179),live=(255,184,210),live_second=(222,137,173),vinyl=(240,159,192),vinyl_second=(199,117,157),accent=(255,184,210))
PALETTES['8BIT']=dict(ink=(10,15,32),panel=(20,28,47),raised=(32,42,63),active=(53,46,68),text=(249,236,209),dim=(163,180,210),live=(246,157,166),live_second=(213,117,138),vinyl=(150,196,251),vinyl_second=(105,148,218),accent=(246,157,166))
# Retained material indices are an ABI; the photo-based scheme does not renumber them.
RETAINED_THEMES=tuple(PALETTES)
PALETTES['TECHNO']=dict(ink=(9,12,13),panel=(21,26,27),raised=(35,41,41),active=(44,54,41),text=(239,236,220),dim=(155,170,165),live=(183,218,162),live_second=(144,195,170),vinyl=(231,201,146),vinyl_second=(211,188,144),accent=(198,224,112))
THEMES=tuple(PALETTES)
NOIR_CHASSIS=dict(finish=2,color=(35,39,44),ink=PALETTES['NOIR']['text'],cap_ink=(231,233,226))

def deck_palette(theme,index=0):
    """Keep deck identity stable across focus, menus and parameter feedback."""
    palette=dict(PALETTES[theme]);palette['accent']=palette['live'] if index==0 else palette['vinyl']
    palette['active']=tint(palette['ink'],palette['accent'],.12 if sum(palette['ink'])>384 else .18)
    return palette

def tint(background,color,amount=.08):
    return tuple(round(base*(1-amount)+ink*amount) for base,ink in zip(background,color))
