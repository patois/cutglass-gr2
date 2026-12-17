# SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0
"""Copy the per-deck vinyl setup choices without copying performance state."""
from pickup_names import normalize as normalize_pickup,code as pickup_code
KEYS=('cartridge','tracking','hand_follow','mass','slip','scratch_response','zoom_compensation','radius_lock','pitch_range')
FLAGS=('overview_scale','fixed_zoom_travel','record_angle','zoom_compensation')
def capture_config(c):
    return dict(radius_lock=c.radius_lock,cartridge=c.cartridge,tracking=c.tracking,hand_follow=c.hand_follow,pitch_range=c.pitch_range,
        mass=c.values['mass'],slip=c.values['slip'],geometry={k:getattr(c.geometry,k) for k in FLAGS})
def config_busy(c):return any(v[0] in ('disk','rim','nudge','pitch_touch') for v in c.contacts.values())
def apply_config(c,config):
    """The caller holds the event lock and checks that recipient contacts ended."""
    if config_busy(c):raise ValueError('Recipient deck is held')
    incoming=normalize_pickup(config['cartridge'])
    if c.cartridge!=incoming:c.cartridge=incoming;c.audio.set(20,pickup_code(incoming))
    if c.tracking!=config['tracking']:c.tracking=config['tracking'];c.audio.set(21,c.tracking)
    if c.hand_follow!=config.get('hand_follow','CURRENT'):c.hand_follow=config.get('hand_follow','CURRENT');c.audio.set(41,c.hand_follow=='OBSERVER')
    for key,code in (('mass',16),('slip',17)):
        if c.values[key]!=config[key]:c.values[key]=config[key];c.audio.set(code,config[key])
    for key,value in config['geometry'].items():setattr(c.geometry,key,value)
    if c.pitch_range!=config['pitch_range']:
        focus=c.focus;c.set_pitch_range(config['pitch_range']);c.focus=focus
    c.radius_lock=config['radius_lock']
    c.preferences_dirty=True

def review_config(target,config):
    from settings_ui import value,NAMES
    from geometry import Geometry
    geometry=Geometry(**target.geometry.__dict__)
    for key,v in config['geometry'].items():setattr(geometry,key,v)
    incoming=dict(radius_lock='ON' if config['radius_lock'] else 'OFF',cartridge=normalize_pickup(config['cartridge']),hand_follow=config.get('hand_follow','CURRENT'),tracking='STABILIZED' if config['tracking'] else 'DIRECT',
        mass=f'{config["mass"]*1000:.1f}G',slip=f'{config["slip"]:.3f}',scratch_response=geometry.scratch_response,zoom_compensation='ON' if geometry.compensates_zoom else 'OFF',pitch_range='+/- '+str(config['pitch_range'])+'%')
    return [(NAMES[k],value(target,k),incoming[k]) for k in KEYS]
