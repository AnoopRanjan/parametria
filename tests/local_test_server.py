"""
Local HTTP test server for running browser-based E2E automation tests against
PARAMETRIA (serves static HTML/CSS/JS alongside Python /lectures and /api/simulate).
"""

from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import sys
from urllib.parse import parse_qs, urlparse

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import api.lectures as lectures_mod
import api.simulate as simulate_mod


class ParametriaTestHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path in ("/lectures", "/lectures/", "/api/lectures"):
            body = lectures_mod.render_lecture_page().encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)
            return

        if parsed.path == "/api/simulate":
            qs = parse_qs(parsed.query)
            algorithm = qs.get("algorithm", ["interpolation_search"])[0]
            distribution = qs.get("distribution", ["uniform"])[0]
            try:
                n = int(qs.get("n", ["400"])[0])
            except ValueError:
                n = 400
            try:
                param = float(qs.get("param", ["1.5"])[0])
                if not __import__("math").isfinite(param):
                    param = 1.5
            except ValueError:
                param = 1.5
            try:
                seed = int(qs.get("seed", ["42"])[0])
            except ValueError:
                seed = 42

            result = simulate_mod.run_simulation(algorithm, distribution, n, param, seed)
            result["runtime"] = "Python Serverless Engine (Local Test Server)"
            body = json.dumps(result).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Access-Control-Allow-Origin", "*")
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)
            return

        super().do_GET()


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8765
    server = ThreadingHTTPServer(("127.0.0.1", port), ParametriaTestHandler)
    print(f"Parametria test server listening on http://127.0.0.1:{port}", flush=True)
    server.serve_forever()
