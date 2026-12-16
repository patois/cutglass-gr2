#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Serve stored render frames only; no rendering, audio or instrument access."""
import json
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse
ROOT=Path(__file__).resolve().parents[2];OUT=ROOT/'build/vinyl-raytrace';N=108
KINDS=('native','ray-0','ray-1','ray-2')
class Handler(BaseHTTPRequestHandler):
 def log_message(self,*args):pass
 def do_GET(self):
  path=urlparse(self.path).path
  if path=='/':data=Path(__file__).with_name('index.html').read_bytes();mime='text/html'
  elif path=='/state.json':
   counts={k:sum((OUT/k/f'{i:03}.png').is_file() for i in range(N)) for k in KINDS}
   data=json.dumps(dict(frames=N,counts=counts,initial={k:(OUT/k/'000.png').is_file() for k in KINDS})).encode();mime='application/json'
  else:
   bits=path.split('/')
   if len(bits)!=4 or bits[1]!='frames' or bits[2] not in KINDS or bits[3] not in {f'{i:03}.png' for i in range(N)}:self.send_error(404);return
   file=OUT/bits[2]/bits[3]
   if not file.is_file():self.send_response(503);self.send_header('Retry-After','2');self.end_headers();return
   data=file.read_bytes();mime='image/png'
  self.send_response(200);self.send_header('Content-Type',mime);self.send_header('Content-Length',str(len(data)));self.send_header('Cache-Control','no-store' if path.endswith('.json') or path=='/' else 'public,max-age=86400');self.end_headers();self.wfile.write(data)
if __name__=='__main__':
 print('Prerendered RISOGRAPH ray tracing: http://127.0.0.1:8778',flush=True)
 ThreadingHTTPServer(('127.0.0.1',8778),Handler).serve_forever()
