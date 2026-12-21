# SPDX-License-Identifier: MIT
from contextlib import contextmanager
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
from processing_layout import ProcessingLayout

class Tests(unittest.TestCase):
    @contextmanager
    def system(self,cpus=(0,1,2,3),deny_output=False):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder);masks={100:set(cpus)};calls=[]
            def task(tid,name):
                path=root/str(tid);path.mkdir();(path/'comm').write_text(name+'\n')
            task(100,'python3')
            def get(tid):return set(masks[100 if tid==0 else tid])
            def put(tid,mask):
                if deny_output and mask=={3}:raise PermissionError('denied')
                masks[tid]=set(mask);calls.append((tid,set(mask)))
            def spawn(named=True):
                for tid,name in ((101,'cutglass-out'),(102,'cutglass-ain'),(103,'cutglass-uin'),(104,'input')):
                    task(tid,name if named else 'python3');masks[tid]=set(masks[100])
            with patch('processing_layout.threading.get_native_id',return_value=100),patch('processing_layout.os.sched_getaffinity',side_effect=get,create=True),patch('processing_layout.os.sched_setaffinity',side_effect=put,create=True),patch.dict('processing_layout.os.environ',{'GR2_CPU_SEPARATION':'1'}):
                yield root,masks,calls,spawn
    def test_display_nice_is_best_effort_and_main_only(self):
        with self.system() as (root,masks,calls,spawn):
            p=ProcessingLayout(root);p.start_workers();spawn();p.finish()
            with patch('processing_layout.os.getpriority',return_value=0),patch('processing_layout.os.setpriority',side_effect=PermissionError) as adjust:
                p.prioritize_display()
                adjust.assert_called_once_with(0,100,-8)
                self.assertIsNone(p.info['display_nice'])
                self.assertTrue(p.info['enabled'])
    def test_role_placement_and_inherited_background_mask(self):
        with self.system() as (root,masks,calls,spawn):
            p=ProcessingLayout(root);self.assertEqual(masks[100],{2});p.start_workers();self.assertEqual(masks[100],{0,1,2,3});spawn()
            result=p.finish();self.assertTrue(result['enabled'])
            self.assertEqual(masks,{100:{2},101:{3},102:{1},103:{1},104:{0,1,2,3}})
            self.assertEqual(result['worker_cpus'],{'output':3,'analog':1,'usb':1})
            self.assertEqual(result['analysis_cpu'],0)
    def test_display_preparation_does_not_constrain_new_audio_workers(self):
        with self.system() as (root,masks,calls,spawn):
            p=ProcessingLayout(root);spawn(False)
            self.assertTrue(all(mask=={2} for mask in masks.values()))
            p.start_workers()
            self.assertTrue(all(mask=={0,1,2,3} for mask in masks.values()))
    def test_allowed_cpu_indices_need_not_be_contiguous(self):
        with self.system((3,5,7,9)) as (root,masks,calls,spawn):
            p=ProcessingLayout(root);p.start_workers();spawn();self.assertTrue(p.finish()['enabled'])
            self.assertEqual(masks[100],{7});self.assertEqual(masks[101],{9});self.assertEqual(masks[102],{5})
            self.assertEqual(p.analysis,3)
    def test_smaller_cpu_set_uses_os_placement(self):
        with self.system((0,1)) as (root,masks,calls,spawn):
            p=ProcessingLayout(root);p.start_workers();spawn();self.assertFalse(p.finish()['enabled']);self.assertFalse(calls)
            self.assertIsNone(p.analysis)
    def test_failed_worker_pin_restores_display_and_inherited_workers(self):
        with self.system(deny_output=True) as (root,masks,calls,spawn):
            p=ProcessingLayout(root);p.start_workers();spawn();result=p.finish()
            self.assertFalse(result['enabled']);self.assertIn('denied',result['error'])
            self.assertIsNone(p.analysis)
            for mask in masks.values():self.assertEqual(mask,{0,1,2,3})
    def test_missing_worker_names_restore_original_cpu_access(self):
        with self.system() as (root,masks,calls,spawn):
            p=ProcessingLayout(root);p.start_workers();spawn(False)
            with patch('processing_layout.time.monotonic',side_effect=(0,1)):result=p.finish()
            self.assertFalse(result['enabled']);self.assertIn('unavailable',result['error'])
            for mask in masks.values():self.assertEqual(mask,{0,1,2,3})
    def test_exiting_background_task_does_not_disable_audio_placement(self):
        with self.system() as (root,masks,calls,spawn):
            p=ProcessingLayout(root);p.start_workers();spawn()
            def get(tid):
                if tid==104:raise ProcessLookupError()
                return masks[100 if tid==0 else tid]
            with patch('processing_layout.os.sched_getaffinity',side_effect=get):
                self.assertTrue(p.finish()['enabled'])
    def test_explicit_opt_out_does_not_change_affinity(self):
        with self.system() as (root,masks,calls,spawn):
            with patch.dict('processing_layout.os.environ',{'GR2_CPU_SEPARATION':'0'}):
                p=ProcessingLayout(root);self.assertFalse(p.finish()['enabled']);self.assertFalse(calls)
    def test_affinity_query_error_does_not_block_startup(self):
        with self.system() as (root,masks,calls,spawn):
            with patch('processing_layout.os.sched_getaffinity',side_effect=OSError('unavailable')):
                p=ProcessingLayout(root);self.assertFalse(p.finish()['enabled']);self.assertIn('unavailable',p.info['error'])

class BackgroundTests(unittest.TestCase):
    def test_analysis_core_follows_allowed_set_and_respects_small_masks_and_opt_out(self):
        from processing_layout import background_file_cpu
        for allowed,wanted in (({0,1,2,3},0),({3,5,7,9},3),({2},None),({1,3},None)):
            with patch('processing_layout.os.sched_getaffinity',return_value=allowed,create=True),patch('processing_layout.os.sched_setaffinity',create=True) as pin,patch.dict('processing_layout.os.environ',{'GR2_CPU_SEPARATION':'1'}):
                self.assertEqual(background_file_cpu(),wanted)
                if wanted is None:pin.assert_not_called()
                else:pin.assert_called_once_with(0,{wanted})
        with patch.dict('processing_layout.os.environ',{'GR2_CPU_SEPARATION':'0'}),patch('processing_layout.os.sched_setaffinity',create=True) as pin:
            self.assertIsNone(background_file_cpu());pin.assert_not_called()
    def test_denied_placement_does_not_abort_file_work(self):
        from processing_layout import background_file_cpu
        with patch('processing_layout.os.sched_getaffinity',return_value={0,1,2,3},create=True),patch('processing_layout.os.sched_setaffinity',side_effect=PermissionError,create=True):
            self.assertIsNone(background_file_cpu())

if __name__=='__main__':unittest.main()
