# SPDX-License-Identifier: MIT
import math
import unittest
from rate_probe import points,commands,centered_geometry

class Tests(unittest.TestCase):
    def test_constant_source_travel_at_different_zooms_and_modes(self):
        for zoom in (.15,.5,1,2):
            for travel in ('REAL MM','FIXED 100%'):
                for rate in (-11.73,-3.83,1,3.83,11.73):
                    rows=commands(centered_geometry(zoom,travel),rate)
                    self.assertAlmostEqual(sum(row[1] for row in rows),rate*2304,places=7)
    def test_rejects_the_old_extreme_zoom_and_cadence_wrap(self):
        for rate in (31.71,63.83):
            with self.assertRaisesRegex(ValueError,'wrap'):
                points(centered_geometry(.15,'FIXED 100%'),rate,period=384)
        for rate in (-63.83,63.83):
            self.assertEqual(len(points(centered_geometry(),rate)),13)
    def test_high_rate_circle_stays_inside_each_combined_half(self):
        for deck in (0,1):
            g=centered_geometry();g.pan_x=((256+512*deck)-512)/g.px
            g.scene_clip=(512*deck,34,512,566)
            path=points(g,63.83)
            self.assertTrue(all(512*deck<=x<512*(deck+1) for _,x,y in path))
            g.pan_x=0
            with self.assertRaisesRegex(ValueError,'viewport'):points(g,63.83)
    def test_rejects_muted_rates_invalid_intervals_and_hidden_contacts(self):
        for rate in (0,64,-64,math.inf,math.nan):
            with self.assertRaises(ValueError):points(centered_geometry(),rate)
        with self.assertRaises(ValueError):points(centered_geometry(),1,period=0)
        g=centered_geometry();g.pan_x=1000
        with self.assertRaisesRegex(ValueError,'viewport'):points(g,1)

if __name__=='__main__':unittest.main()
