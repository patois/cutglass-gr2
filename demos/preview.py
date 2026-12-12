#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Serve the appearance studies with only the Python standard library."""
import argparse
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path


def document(silver=False):
    filename = 'silver-studies.html' if silver else 'visual-directions.html'
    fragment = Path(__file__).with_name(filename).read_text()
    # The conversation uses a variant carousel; the standalone page shows all
    # studies in order so it needs no host runtime or external dependencies.
    fragment = fragment.replace(' hidden>', '>')
    return ('''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Cutglass — visual directions</title>
<style>body{margin:0;background:#0b100d;color:#d9dedb;font:15px system-ui}
main{max-width:1180px;margin:40px auto;padding:0 20px}
h1{font-size:26px;font-weight:500;letter-spacing:-.7px}
p{color:#acbdb1;margin-bottom:28px}section{margin-bottom:32px}</style>
<main><h1>Cutglass / visual directions</h1>
<p><a style="color:#c4d7c6" href="/silver">Further silver studies</a> ·
<a style="color:#c4d7c6" href="/">Original directions</a></p>'''
            + fragment + '</main></html>').encode()


class Preview(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path not in ('/', '/index.html', '/silver'):
            self.send_error(404)
            return
        content = document(silver=self.path == '/silver')
        self.send_response(200)
        self.send_header('Content-Type', 'text/html; charset=utf-8')
        self.send_header('Content-Length', str(len(content)))
        self.send_header('Cache-Control', 'no-store')
        self.end_headers()
        self.wfile.write(content)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port', type=int, default=8769)
    args = parser.parse_args()
    server = HTTPServer(('127.0.0.1', args.port), Preview)
    print(f'Cutglass visual studies: http://127.0.0.1:{args.port}', flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
