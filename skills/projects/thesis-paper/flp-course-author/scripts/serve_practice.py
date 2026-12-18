#!/usr/bin/env python3
"""Local-only two-origin development harness. Never deploy this as a platform."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import threading

ROOT=Path(__file__).resolve().parent.parent
class Handler(SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header('X-Content-Type-Options','nosniff')
        self.send_header('Cache-Control','no-store')
        self.send_header('Permissions-Policy','camera=(), microphone=(), geolocation=()')
        self.send_header('Content-Security-Policy',"default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self'; connect-src 'self'; object-src 'none'; base-uri 'none'; form-action 'none'; frame-src http://127.0.0.1:46501; frame-ancestors http://localhost:46310")
        super().end_headers()
    def list_directory(self,path):
        self.send_error(404);return None
def main():
    servers=[]
    try:
        servers.append(ThreadingHTTPServer(('localhost',46310),partial(Handler,directory=str(ROOT/'assets/dev-host'))))
        servers.append(ThreadingHTTPServer(('127.0.0.1',46501),partial(Handler,directory=str(ROOT/'assets/course-template'))))
        for server in servers: threading.Thread(target=server.serve_forever,daemon=True).start()
        print('Development harness: http://localhost:46310/\nCourse origin: http://127.0.0.1:46501/\nCtrl+C stops both; local machine only.',flush=True)
        threading.Event().wait()
    except KeyboardInterrupt: pass
    finally:
        for server in servers: server.shutdown();server.server_close()
if __name__=='__main__':main()
