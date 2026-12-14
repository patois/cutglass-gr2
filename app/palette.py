# SPDX-License-Identifier: MIT
"""Original DJ-oriented palettes, shared by performance and Settings views."""
PALETTES={
 'SILVER':dict(ink=(12,20,16),panel=(20,28,23),raised=(30,40,33),active=(40,57,45),text=(231,235,222),dim=(155,173,159),live=(144,198,179),live_second=(173,205,192),vinyl=(209,182,133),vinyl_second=(195,164,119),accent=(144,198,179)),
 'CLUB':dict(ink=(8,10,15),panel=(14,18,26),raised=(24,29,40),active=(35,47,32),text=(234,236,230),dim=(127,140,151),live=(112,214,218),live_second=(153,190,218),vinyl=(231,151,191),vinyl_second=(188,161,216),accent=(112,214,218)),
 'CLASSIC':dict(ink=(11,15,18),panel=(20,25,27),raised=(24,30,33),active=(40,57,55),text=(228,222,204),dim=(125,137,141),live=(147,207,181),live_second=(135,183,187),vinyl=(226,178,132),vinyl_second=(209,187,152),accent=(147,207,181)),
 'EMBER':dict(ink=(15,10,8),panel=(24,18,16),raised=(39,29,23),active=(59,44,26),text=(245,231,207),dim=(157,133,113),live=(231,190,116),live_second=(221,210,164),vinyl=(239,151,117),vinyl_second=(218,168,132),accent=(231,190,116)),
 'ARCTIC':dict(ink=(8, 20, 29),panel=(15, 29, 39),raised=(25, 41, 53),text=(230, 242, 248),dim=(148, 170, 184),live=(143, 210, 224),live_second=(155, 181, 207),vinyl=(232, 191, 140),vinyl_second=(213, 163, 138),active=(24, 56, 68),accent=(99, 218, 245)),
 'PLUM':dict(ink=(18, 13, 26),panel=(28, 21, 38),raised=(43, 31, 53),text=(240, 232, 245),dim=(167, 151, 179),live=(167, 213, 190),live_second=(140, 185, 176),vinyl=(225, 175, 207),vinyl_second=(190, 166, 212),active=(44, 53, 56),accent=(163, 233, 193)),
 'SIGNAL':dict(ink=(12, 15, 16),panel=(21, 27, 27),raised=(32, 40, 38),text=(239, 242, 232),dim=(151, 164, 159),live=(201, 218, 141),live_second=(153, 191, 165),vinyl=(235, 169, 138),vinyl_second=(219, 185, 153),active=(46, 54, 32),accent=(199, 232, 103)),
 'DESERT':dict(ink=(26, 20, 17),panel=(37, 29, 24),raised=(53, 41, 32),text=(245, 228, 203),dim=(183, 156, 132),live=(155, 207, 194),live_second=(146, 179, 179),vinyl=(230, 185, 133),vinyl_second=(210, 163, 139),active=(42, 55, 50),accent=(114, 215, 203)),
 'PAPER':dict(ink=(239, 236, 227),panel=(226, 223, 215),raised=(215, 213, 205),text=(30, 42, 50),dim=(79, 91, 97),live=(0, 99, 128),live_second=(36, 113, 139),vinyl=(157, 54, 30),vinyl_second=(145, 72, 48),active=(196, 211, 209),accent=(0, 99, 128)),
 'NOIR':dict(ink=(13,17,21),panel=(25,29,34),raised=(36,41,47),text=(235,232,222),dim=(161,171,178),live=(157,194,214),live_second=(134,167,191),vinyl=(223,179,144),vinyl_second=(200,157,126),active=(36,44,52),accent=(157,194,214)),
 'PAPER II':dict(ink=(22,23,21),panel=(34,35,31),raised=(46,47,41),text=(239,233,217),dim=(180,178,162),live=(153,207,198),live_second=(135,180,175),vinyl=(231,177,148),vinyl_second=(205,154,132),active=(45,56,49),accent=(153,207,198)),
}
THEMES=tuple(PALETTES)

# Startup-baked chassis finishes. PAPER deliberately retains its original path.
CHASSIS={name:dict(finish=2,color=tuple(v+10 for v in p['panel']),ink=p['text'],cap_ink=(231,233,226))
         for name,p in PALETTES.items()}
CHASSIS['SILVER']=dict(finish=1,color=(203,207,202),ink=(36,44,40),cap_ink=(40,48,47))
CHASSIS['PAPER']=dict(finish=0,color=PALETTES['PAPER']['panel'],ink=PALETTES['PAPER']['text'],cap_ink=(40,48,47))
CHASSIS['PAPER II']=dict(finish=2,color=(226,219,202),ink=(42,48,45),cap_ink=(40,48,47))

def deck_palette(theme,index=0):
    """Keep deck identity stable across focus, menus and parameter feedback."""
    palette=dict(PALETTES[theme]);palette['accent']=palette['live'] if index==0 else palette['vinyl']
    palette['active']=tint(palette['ink'],palette['accent'],.12 if sum(palette['ink'])>384 else .18)
    return palette

def tint(background,color,amount=.08):
    return tuple(round(base*(1-amount)+ink*amount) for base,ink in zip(background,color))
