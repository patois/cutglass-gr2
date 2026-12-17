# SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0
"""Finger-placed cues anchored to native source coordinates, per deck/mode."""
import math

FRAMES_PER_TURN=48000*1.8


def snapshot(audio):
    # Two frames/one column obtains the existing coherent native cue metadata
    # without reading a monitor-sized audio window or changing the audio head.
    return audio.scopes(2,1,include_live=False)[2]


def source_key(controller,wave):
    if not wave.file_mode:return None
    deck=controller.file_deck
    return deck.playlist if deck is not None else wave.file_epoch


def place(controller):
    contacts=controller.record_members()
    if not contacts:return False
    contact=contacts[0]
    if contact[1].suspended:return False
    wave=snapshot(controller.audio)
    if not wave.cue_valid:return False
    angle=contact[1].angle
    radius=contact[1].grip_radius
    controller.cue_markers[int(wave.file_mode)]=(source_key(controller,wave),wave.cue_position,angle,radius)
    return True


def state(controller):
    if not any(controller.cue_markers):return None
    wave=snapshot(controller.audio);mode=int(wave.file_mode);anchor=controller.cue_markers[mode]
    if anchor is None:return None
    source,position,angle,radius=anchor
    if not wave.cue_valid or wave.cue_position!=position or source_key(controller,wave)!=source:
        controller.cue_markers[mode]=None;return None
    return ((angle+(wave.vinyl_head-position)/FRAMES_PER_TURN*math.tau)%math.tau,radius)


def draw(display,geometry,marker,color):
    if marker is None:return
    angle,radius=marker
    cx,cy=geometry.overview_project(radius*math.cos(angle),radius*math.sin(angle))
    display.line([(cx+5*math.cos(i*math.tau/16),cy+5*math.sin(i*math.tau/16)) for i in range(17)],color)
