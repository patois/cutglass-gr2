# SPDX-License-Identifier: MIT
from pathlib import Path
import sys
import unittest
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from memory import history_policy,file_cache_policy,dual_deck_policy
class Tests(unittest.TestCase):
    def test_reserved_total_maps_to_hardware_tier(self):
        for gib,minutes in ((1.8,21),(2,21),(3.8,42),(4,42),(7.8,84),(8,84),(16,84)):
            p=history_policy(gib*1024**3)
            self.assertEqual(p['seconds'],minutes*60)
            self.assertEqual(p['raw_buffer_bytes'],minutes*60*48000*2*4)
            self.assertEqual(p['buffer_bytes'],minutes*60*48000*2*4*2)
            self.assertLess(p['buffer_bytes'],p['total_bytes']*.51)
    def test_file_window_is_bounded_by_total_memory_independent_of_playlist_length(self):
        for gib,mib in ((1.8,128),(2,128),(3.8,256),(8,512),(16,512)):
            p=file_cache_policy(gib*1024**3)
            self.assertEqual(p['buffer_bytes'],mib*1024**2)
            self.assertEqual(p['frames']*2*4*2,p['buffer_bytes'])
            self.assertLess(p['buffer_bytes']+history_policy(gib*1024**3)['buffer_bytes'],p['total_bytes']*.58)
    def test_dual_deck_budget_does_not_double_combined_retention(self):
        for gib,minutes in ((1.8,10.5),(2,10.5),(4,21),(8,42)):
            total=int(gib*1024**3);p=dual_deck_policy(total)
            self.assertEqual(p['history_seconds_per_deck'],minutes*60)
            self.assertEqual(p['total_history_bytes'],history_policy(total)['buffer_bytes'])
            self.assertEqual(p['total_file_bytes'],file_cache_policy(total)['buffer_bytes'])
    def test_only_total_pages_are_queried(self):
        queried=[]
        def sysconf(key):
            queried.append(key)
            return {'SC_PHYS_PAGES':524288,'SC_PAGE_SIZE':4096}[key]
        with patch('memory.os.sysconf',side_effect=sysconf):p=history_policy()
        self.assertEqual(set(queried),{'SC_PHYS_PAGES','SC_PAGE_SIZE'})
        self.assertEqual(p['buffer_bytes'],967680000)
if __name__=='__main__':unittest.main()
