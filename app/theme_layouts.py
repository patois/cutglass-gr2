# SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0
"""Measured artwork coordinates from the original approved reference images.

Per-deck rectangles are deliberate: the references have different case, label
and control proportions. Label measurements describe source extraction; displayed
paper uses the shared NOIR sizing rule. World calibration and record/touch
rotation are kept.
"""
REFERENCE_LAYOUTS = {'DUB': [{'crop': (38, 142, 752, 528),
          'center': (354.45, 400.59),
          'outer_radius': 251.21,
          'label_source': (354.45, 400.59, 95.0),
          'label_world': 62.77616,
          'box': (-209.1107, -170.87672, 496.92289, 348.90331),
          'buttons': ((186.70953, -74.39967, 65.41937, 42.29131),
                      (187.37033, -22.85713, 64.75857, 43.61291)),
          'thumb_source': (688, 537, 29, 15),
          'thumb': (220.41041, 90.13996, 19.16325, 9.91203),
          'slot_source': (695, 495, 19, 107),
          'slot': (225.03603, 62.38629, 12.55523, 70.70578),
          'overlay': (0, 0, 0, 0)},
         {'crop': (848, 142, 756, 528),
          'center': (1163.21, 402.4),
          'outer_radius': 252.32,
          'label_source': (1163.21, 402.4, 93.0),
          'label_world': 61.18421,
          'box': (-207.375, -171.31579, 497.36842, 347.36842),
          'buttons': ((195.25658, -63.42105, 64.47368, 38.81579),
                      (195.25658, -19.34211, 64.47368, 40.13158)),
          'thumb_source': (1511, 540, 27, 12),
          'thumb': (228.80921, 90.52632, 17.76316, 7.89474),
          'slot_source': (1518, 495, 19, 107),
          'slot': (233.41447, 60.92105, 12.5, 70.39474),
          'overlay': (1319, 142, 270, 167)}],
 'BAUHAUS': [{'crop': (55, 147, 717, 542),
              'center': (345.82, 408.26),
              'outer_radius': 250.17,
              'label_source': (345.82, 408.26, 88.0),
              'label_world': 58.39229,
              'box': (-192.97326, -173.35876, 475.76448, 359.64344),
              'buttons': ((186.57665, -69.84515, 72.32682, 43.79422),
                          (186.57665, -21.40608, 72.32682, 43.79422)),
              'thumb_source': (684, 552, 27, 15),
              'thumb': (224.39893, 95.3785, 17.91582, 9.95323),
              'slot_source': (692, 508, 19, 105),
              'slot': (229.70732, 66.18236, 12.60743, 69.67262),
              'overlay': (0, 0, 0, 0)},
             {'crop': (864, 147, 723, 542),
              'center': (1164.44, 408.31),
              'outer_radius': 251.08,
              'label_source': (1164.44, 408.31, 89.0),
              'label_world': 58.8418,
              'box': (-198.63406, -172.7635, 478.00701, 358.33997),
              'buttons': ((186.81281, -59.04676, 71.40354, 40.99092),
                          (186.81281, -13.42783, 72.06468, 39.66863)),
              'thumb_source': (1502, 552, 27, 15),
              'thumb': (223.17572, 94.99976, 17.85088, 9.91716),
              'slot_source': (1510, 508, 19, 105),
              'slot': (228.46487, 65.90943, 12.56173, 69.42011),
              'overlay': (1315, 148, 268, 169),
              'repair_grid': (1421, 1422, 263, 264, 1577, 340)}],
 'RISOGRAPH': [{'crop': (70, 144, 680, 552),
                'center': (358.2, 404.53),
                'outer_radius': 247.58,
                'label_source': (358.2, 404.53, 88.0),
                'label_world': 59.00315,
                'box': (-193.23532, -174.68285, 455.93344, 370.11067),
                'buttons': ((180.22781, -72.09783, 65.70805, 45.59334),
                            (180.22781, -17.11762, 65.70805, 46.26383)),
                'thumb_source': (676, 549, 28, 15),
                'thumb': (213.08183, 96.86574, 18.77373, 10.05736),
                'slot_source': (682, 508, 22, 93),
                'slot': (217.10477, 69.37564, 14.75079, 62.3556),
                'overlay': (0, 0, 0, 0)},
               {'crop': (886, 144, 682, 552),
                'center': (1178.22, 404.95),
                'outer_radius': 248.33,
                'label_source': (1178.22, 404.95, 89.0),
                'label_world': 59.49342,
                'box': (-195.33894, -174.43603, 455.89337, 368.99287),
                'buttons': ((179.67012, -72.16083, 66.17807, 45.45564),
                            (179.67012, -17.34668, 66.17807, 46.12411)),
                'thumb_source': (1496, 549, 28, 15),
                'thumb': (212.42492, 96.29243, 18.71703, 10.02698),
                'slot_source': (1502, 508, 22, 93),
                'slot': (216.43571, 68.88535, 14.70624, 62.16728),
                'overlay': (1315, 136, 253, 176)}],
 'ORBITAL': [{'crop': (55, 146, 731, 523),
              'center': (369.63, 397.75),
              'outer_radius': 248.37,
              'label_source': (369.63, 397.75, 93.0),
              'label_world': 62.15727,
              'box': (-210.28538, -168.25905, 488.56947, 349.55107),
              'buttons': ((191.39759, -86.05105, 62.82562, 46.11668),
                          (191.39759, -31.24572, 62.82562, 46.11668)),
              'thumb_source': (709, 523, 25, 13),
              'thumb': (226.82055, 83.7118, 16.70894, 8.68865),
              'slot_source': (716, 482, 20, 112),
              'slot': (231.49905, 56.30914, 13.36715, 74.85606),
              'overlay': (0, 0, 0, 0)},
             {'crop': (858, 146, 731, 523),
              'center': (1172.33, 397.74),
              'outer_radius': 248.37,
              'label_source': (1172.33, 397.74, 94.0),
              'label_world': 62.82562,
              'box': (-210.08487, -168.25237, 488.56947, 349.55107),
              'buttons': ((190.92974, -86.04437, 63.49398, 46.11668),
                          (191.5981, -31.23904, 62.82562, 46.11668)),
              'thumb_source': (1512, 523, 26, 13),
              'thumb': (227.02106, 83.71848, 17.3773, 8.68865),
              'slot_source': (1519, 482, 20, 112),
              'slot': (231.69956, 56.31582, 13.36715, 74.85606),
              'overlay': (0, 0, 0, 0)}],
 'INDUSTRIAL': [{'crop': (73, 161, 717, 510),
                 'center': (398.61, 410.04),
                 'outer_radius': 240.07,
                 'label_source': (398.61, 410.04, 94.0),
                 'label_world': 64.99771,
                 'box': (-225.14792, -172.20244, 495.7804, 352.64714),
                 'buttons': ((174.51885, -78.85467, 77.44408, 49.09401),
                             (174.51885, -22.846, 78.13554, 47.71108)),
                 'thumb_source': (705, 551, 29, 18),
                 'thumb': (211.85796, 97.4689, 20.05248, 12.44637),
                 'slot_source': (711, 506, 22, 111),
                 'slot': (216.00675, 66.35298, 15.21223, 76.75261),
                 'overlay': (0, 0, 0, 0)},
                {'crop': (847, 161, 721, 510),
                 'center': (1171.14, 410.36),
                 'outer_radius': 241.01,
                 'label_source': (1171.14, 410.36, 97.0),
                 'label_world': 66.81051,
                 'box': (-223.25729, -171.75121, 496.6018, 351.27173),
                 'buttons': ((179.67205, -78.76752, 77.8308, 48.90254),
                             (179.67205, -22.9773, 77.8308, 47.525)),
                 'thumb_source': (1487, 551, 29, 15),
                 'thumb': (217.55429, 96.86835, 19.97427, 10.33152),
                 'slot_source': (1493, 506, 22, 111),
                 'slot': (221.6869, 65.87378, 15.1529, 76.45326),
                 'overlay': (1314, 149, 236, 160)}],
 'ARCADE': [{'crop': (44, 132, 735, 545),
             'center': (346.68, 402.16),
             'outer_radius': 249.57,
             'label_source': (349.0, 408.0, 110.0),
             'label_world': 73.16585,
             'box': (-201.3258, -179.69532, 488.88088, 362.50351),
             'buttons': ((175.81087, -89.23573, 84.47329, 51.88124),
                         (175.81087, -32.69848, 84.47329, 51.21609)),
             'thumb_source': (678, 537, 35, 21),
             'thumb': (220.37553, 89.68802, 23.28004, 13.96803),
             'slot_source': (685, 493, 29, 111),
             'slot': (225.03153, 60.42169, 19.28918, 73.83099),
             'overlay': (0, 0, 0, 0)},
            {'crop': (851, 132, 751, 545),
             'center': (1150.87, 403.03),
             'outer_radius': 249.53,
             'label_source': (1151.0, 408.0, 111.0),
             'label_world': 73.84282,
             'box': (-199.48872, -180.30289, 499.60325, 362.56162),
             'buttons': ((187.02192, -71.86703, 85.15209, 45.9023),
                         (187.02192, -25.29948, 85.15209, 48.5633)),
             'thumb_source': (1498, 537, 35, 21),
             'thumb': (230.92847, 89.12363, 23.28377, 13.97026),
             'slot_source': (1505, 493, 29, 111),
             'slot': (235.58522, 59.8526, 19.29227, 73.84282),
             'overlay': (1328, 148, 255, 152)}]}

REFERENCE_LAYOUTS['SUGAR']=[{'crop': (28, 124, 780, 626),
  'center': (369.5, 419),
  'outer_radius': 284,
  'label_source': (369.5, 419, 112.5),
  'label_world': 65.75704225352112,
  'box': (-199.60915492957747, -172.42957746478874, 455.9154929577465, 365.90140845070425),
  'buttons': ((168.63028169014083, -80.0774647887324, 68.38732394366197, 40.91549295774648),
              (168.63028169014083, -29.225352112676056, 68.38732394366197, 40.91549295774648)),
  'thumb_source': (720, 542, 34, 23),
  'thumb': (204.86971830985917, 71.8943661971831, 19.87323943661972, 13.443661971830986),
  'slot_source': (726, 488, 21, 146),
  'slot': (208.3767605633803, 40.33098591549296, 12.274647887323944, 85.33802816901408),
  'overlay': (0, 0, 0, 0),
  'same_source_underlay': True},
 {'crop': (834, 124, 780, 626),
  'center': (1157, 419),
  'outer_radius': 286,
  'label_source': (1157, 419, 112.5),
  'label_world': 65.2972027972028,
  'box': (-187.47552447552448, -171.2237762237762, 452.72727272727275, 363.34265734265733),
  'buttons': ((175.86713286713285, -79.51748251748252, 67.9090909090909, 40.62937062937063),
              (175.86713286713285, -29.02097902097902, 67.9090909090909, 40.62937062937063)),
  'thumb_source': (1530, 542, 34, 23),
  'thumb': (216.4965034965035, 71.39160839160839, 19.734265734265733, 13.34965034965035),
  'slot_source': (1535, 488, 21, 146),
  'slot': (219.3986013986014, 40.04895104895105, 12.188811188811188, 84.74125874125875),
  'overlay': (0, 0, 0, 0),
  'same_source_underlay': True}]

REFERENCE_LAYOUTS['8BIT']=[{'crop': (20, 111, 790, 647),
  'center': (359.5, 419.5),
  'outer_radius': 289.5,
  'label_source': (359.5, 419.5, 123),
  'label_world': 70.52849740932642,
  'box': (-194.67012089810015, -176.89464594127804, 452.9879101899827, 370.9913644214162),
  'buttons': ((170.013816925734, -83.4300518134715, 68.8082901554404, 44.725388601036265),
              (170.013816925734, -32.39723661485319, 68.8082901554404, 44.725388601036265)),
  'thumb_source': (704, 539, 48, 33),
  'thumb': (197.53713298791018, 68.5215889464594, 27.523316062176164, 18.922279792746114),
  'slot_source': (712, 483, 35, 164),
  'slot': (202.12435233160622, 36.41105354058722, 20.06908462867012, 94.03799654576856),
  'overlay': (0, 0, 0, 0),
  'same_source_underlay': True},
 {'crop': (826, 111, 790, 647),
  'center': (1158.5, 419.5),
  'outer_radius': 289.5,
  'label_source': (1158.5, 419.5, 123),
  'label_world': 70.52849740932642,
  'box': (-190.65630397236615, -176.89464594127804, 452.9879101899827, 370.9913644214162),
  'buttons': ((174.60103626943004, -83.4300518134715, 69.38169257340242, 44.725388601036265),
              (174.60103626943004, -32.39723661485319, 69.38169257340242, 44.725388601036265)),
  'thumb_source': (1510, 539, 48, 33),
  'thumb': (201.5509499136442, 68.5215889464594, 27.523316062176164, 18.922279792746114),
  'slot_source': (1518, 483, 35, 164),
  'slot': (206.13816925734022, 36.41105354058722, 20.06908462867012, 94.03799654576856),
  'overlay': (0, 0, 0, 0),
  'same_source_underlay': True}]

# One right-hand-reference housing/spindle anchor and hardware layout for SUGAR.
# Retain the original material/label source coordinates independently: moving
# the housing anchor must never crop or miscenter the rotating record artwork.
_sugar=REFERENCE_LAYOUTS['SUGAR']
_sugar_case=_sugar[1]['box'];_sugar_radius=_sugar[1]['outer_radius']
_sugar_slot=_sugar[1]['slot'];_sugar_thumb=_sugar[1]['thumb']
_sugar_label=_sugar[1]['label_world']
_sugar_buttons=tuple((180.,y,w,h) for x,y,w,h in _sugar[1]['buttons'])
for _record in _sugar:
    _scale=166/_record['outer_radius'];_cx,_cy=_record['center']
    _record['material_source_geometry']=(*_record['center'],_record['outer_radius'])
    _record['button_sources']=tuple((round(_cx+x/_scale),round(_cy+y/_scale),round(w/_scale),round(h/_scale)) for x,y,w,h in _record['buttons'])
    _record['control_underlay']='sugar-case-underlay-v2.png'
    _record['box']=_sugar_case;_record['outer_radius']=_sugar_radius
    _left,_top,_,_=_record['crop'];_scale=166/_sugar_radius
    _record['center']=(_left-_sugar_case[0]/_scale,_top-_sugar_case[1]/_scale)
    _record['buttons']=_sugar_buttons;_record['slot']=_sugar_slot
    _record['thumb']=_sugar_thumb;_record['label_world']=_sugar_label

# TECHNO keeps a single image-native housing and one physical anchor for both
# decks. Uniform source scale is derived from the canonical 166mm platter rim.
_techno_scale=166/435
_techno=dict(crop=(82,48,1248,960),center=(614.,520.),outer_radius=435.,
    label_source=(614.,520.,50/_techno_scale),label_world=50.,
    box=(-(614-82)*_techno_scale,-(520-48)*_techno_scale,1248*_techno_scale,960*_techno_scale),
    buttons=((176.,-92.,78.,34.),(176.,-42.,78.,34.)),
    thumb_source=(1183,714,53,24),thumb=((1183-614)*_techno_scale,(714-520)*_techno_scale,53*_techno_scale,24*_techno_scale),
    slot_source=(1189,618,41,216),slot=((1189-614)*_techno_scale,(618-520)*_techno_scale,41*_techno_scale,216*_techno_scale),overlay=(0,0,0,0))
REFERENCE_LAYOUTS['TECHNO']=[dict(_techno),dict(_techno)]

def layout(theme,index=0):
    pair=REFERENCE_LAYOUTS.get(theme)
    return pair[index] if pair else None

def geometry_layout(g):
    return layout(getattr(g,'art_theme',''),getattr(g,'art_index',0))

THEME_LAYOUT_IDS={(theme,index):n*2+index for n,theme in enumerate(REFERENCE_LAYOUTS) for index in (0,1)}

# Retained palettes share their original housing geometry and one control ID.
from palette import PALETTES
LEGACY_THEMES=tuple(theme for theme in PALETTES if theme not in REFERENCE_LAYOUTS)
for offset,theme in enumerate(LEGACY_THEMES,len(REFERENCE_LAYOUTS)*2):
    for side in (0,1):THEME_LAYOUT_IDS[theme,side]=offset
