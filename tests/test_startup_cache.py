# SPDX-License-Identifier: MIT
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
import zlib
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'app'))
import startup_cache as cache


class Tests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)/'cache'
        self.patch=patch.object(cache,'ROOT',self.root);self.patch.start();self.addCleanup(self.patch.stop)
        cache.manifest.cache_clear();self.addCleanup(cache.manifest.cache_clear)

    def make(self,raw=b'abcd',compressed=None,**row):
        self.root.mkdir(exist_ok=True)
        info=dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest());info.update(row)
        (self.root/'manifest.json').write_text(json.dumps(dict(format=1,byteorder='little',files={'sample':info})))
        (self.root/'sample.bin.z').write_bytes(zlib.compress(raw) if compressed is None else compressed)

    def test_source_only_generation_and_exact_cached_pixels(self):
        self.assertEqual(cache.pixels('sample',1,1,lambda:'generated'),'generated')
        cache.manifest.cache_clear();self.make()
        def unexpected():raise AssertionError('Runtime must not generate cached graphics')
        self.assertEqual(bytes(cache.pixels('sample',1,1,unexpected)),b'abcd')

    def test_corruption_and_wrong_digest_rejected(self):
        for data in (b'bad',zlib.compress(b'other'),zlib.compress(b'abcd')+b'trailing'):
            self.make(compressed=data);cache.manifest.cache_clear()
            with self.assertRaises((ValueError,zlib.error)):cache.load('sample',4)
        self.make(sha256='0'*64);cache.manifest.cache_clear()
        with self.assertRaises(ValueError):cache.load('sample',4)

    def test_bounded_decompression_truncation_and_incomplete_manifest(self):
        for data in (zlib.compress(b'a'*1000000),zlib.compress(b'abcd')[:-1]):
            self.make(compressed=data);cache.manifest.cache_clear()
            with self.assertRaises(ValueError):cache.load('sample',4)
        self.make();cache.manifest.cache_clear()
        for name,size in (('missing',4),('sample',8),('../sample',4),('sample',cache.MAX_BYTES+1)):
            with self.assertRaises(ValueError):cache.load(name,size)

    def test_packaged_cache_cannot_silently_fall_back(self):
        self.root.mkdir()
        with self.assertRaises(FileNotFoundError):cache.pixels('sample',1,1,lambda:'wrong')


if __name__=='__main__':unittest.main()
