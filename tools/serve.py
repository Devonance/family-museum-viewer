"""Opens the museum on this computer. usage: python tools/serve.py [port]"""
import http.server, functools, sys, webbrowser; from pathlib import Path
class H(http.server.SimpleHTTPRequestHandler):
    extensions_map = {**http.server.SimpleHTTPRequestHandler.extensions_map, ".js": "text/javascript", ".mjs": "text/javascript", ".webp": "image/webp", ".gz": "application/gzip", ".glb": "model/gltf-binary", ".woff2": "font/woff2"}
    protocol_version = "HTTP/1.1"
    def end_headers(s): s.send_header("Cache-Control", "no-cache"); super().end_headers()
    def log_message(s, *a): pass
if __name__ == "__main__":
    p = int(sys.argv[1]) if len(sys.argv) > 1 else 8123; s = http.server.ThreadingHTTPServer(("127.0.0.1", p), functools.partial(H, directory=str(Path(__file__).resolve().parent.parent)))
    if "--quiet" not in sys.argv: webbrowser.open(f"http://127.0.0.1:{p}/")
    print(f"The museum is open at http://127.0.0.1:{p}/  (close this window to close it)"); s.serve_forever()
