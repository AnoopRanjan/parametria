"""
Automated End-to-End & Unit Test Suite for PARAMETRIA
Validates static portal structure, Vercel routing, Python /lectures HTML output,
embedded YouTube lectures, JS/DOM wiring, and /api/simulate mathematical invariants.
"""

from html.parser import HTMLParser
import io
import json
from pathlib import Path
import re
import sys

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import api.lectures as lectures_mod
import api.simulate as simulate_mod


class TagCollector(HTMLParser):
    """Lightweight HTML parser collecting tag IDs, links, iframes, and scripts."""

    def __init__(self):
        super().__init__()
        self.ids = set()
        self.hrefs = []
        self.srcs = []
        self.iframe_srcs = []
        self.data_tabs = []
        self.data_jumps = []
        self.scripts = []
        self._in_script = False
        self._script_buf = []

    def handle_starttag(self, tag, attrs):
        attr_map = dict(attrs)
        if "id" in attr_map:
            self.ids.add(attr_map["id"])
        if "href" in attr_map:
            self.hrefs.append(attr_map["href"])
        if "src" in attr_map:
            self.srcs.append(attr_map["src"])
            if tag == "iframe":
                self.iframe_srcs.append(attr_map["src"])
        if "data-tab" in attr_map:
            self.data_tabs.append(attr_map["data-tab"])
        if "data-jump" in attr_map:
            self.data_jumps.append(attr_map["data-jump"])
        if tag == "script" and "src" not in attr_map:
            self._in_script = True
            self._script_buf = []

    def handle_data(self, data):
        if self._in_script:
            self._script_buf.append(data)

    def handle_endtag(self, tag):
        if tag == "script" and self._in_script:
            self._in_script = False
            self.scripts.append("".join(self._script_buf))


def invoke_http_get(handler_cls, path: str):
    """Invoke a Vercel BaseHTTPRequestHandler subclass without opening a network socket."""
    h = handler_cls.__new__(handler_cls)
    h.path = path
    h.headers = {}
    h.request_version = "HTTP/1.1"
    h.wfile = io.BytesIO()
    captured = {"status": None, "headers": {}}

    def send_response(code, message=None):
        captured["status"] = code

    def send_header(k, v):
        captured["headers"][k.lower()] = v

    def end_headers():
        pass

    h.send_response = send_response
    h.send_header = send_header
    h.end_headers = end_headers
    h.do_GET()
    return captured["status"], captured["headers"], h.wfile.getvalue().decode("utf-8")


# ---------------------------------------------------------------------------
# 1. Static Portal & Configuration Tests
# ---------------------------------------------------------------------------

def test_required_project_files_exist():
    expected = [
        "index.html",
        "css/oxford.css",
        "js/app.js",
        "api/lectures.py",
        "api/simulate.py",
        "vercel.json",
        "requirements.txt",
        "README.md",
    ]
    for rel in expected:
        assert (ROOT / rel).is_file(), f"Missing required project file: {rel}"


def test_vercel_config_rewrites():
    cfg = json.loads((ROOT / "vercel.json").read_text(encoding="utf-8"))
    rewrites = cfg.get("rewrites", [])
    pairs = {(r["source"], r["destination"]) for r in rewrites}
    assert ("/lectures", "/api/lectures") in pairs
    assert ("/lectures/", "/api/lectures") in pairs


def test_index_html_tabs_anchors_and_dom_ids():
    html_text = (ROOT / "index.html").read_text(encoding="utf-8")
    parser = TagCollector()
    parser.feed(html_text)

    # Single-word research name & Oxford branding
    assert "PARAMETRIA" in html_text

    # All 4 SPA panels and matching buttons exist
    for tab in ("synopsis", "thesis", "scenarios", "pros-cons"):
        assert tab in parser.data_tabs
        assert f"tab-{tab}" in parser.ids

    # Jump buttons point to valid tabs
    for j in parser.data_jumps:
        assert f"tab-{j}" in parser.ids

    # Lecture link points to Python app route
    assert "/lectures" in parser.hrefs

    # All internal #ch* and #bib anchors resolve to real IDs
    for href in parser.hrefs:
        if href.startswith("#") and len(href) > 1:
            assert href[1:] in parser.ids, f"Broken internal anchor: {href}"

    # All 5 scenarios & Pros/Cons headings present
    for n in range(1, 6):
        assert f"Scenario {n}:" in html_text
    assert "Advantages (Pros)" in html_text
    assert "Limitations &amp; Risks (Cons)" in html_text

    # CSS and JS asset references exist on disk
    assert "/css/oxford.css" in parser.hrefs
    assert "/js/app.js" in parser.srcs


def test_js_app_dom_bindings_and_balanced_delimiters():
    index_text = (ROOT / "index.html").read_text(encoding="utf-8")
    js_text = (ROOT / "js/app.js").read_text(encoding="utf-8")
    parser = TagCollector()
    parser.feed(index_text)

    # Every getElementById(...) in app.js must exist in index.html
    referenced_ids = re.findall(r'getElementById\(["\']([^"\']+)["\']\)', js_text)
    assert referenced_ids, "Expected DOM ID lookups in js/app.js"
    for dom_id in referenced_ids:
        assert dom_id in parser.ids, f"js/app.js references missing HTML id: {dom_id}"

    # Balanced braces check (ignoring strings/comments heuristically via simple strip)
    stripped = re.sub(r"//.*?$|/\*.*?\*/|'(?:\\.|[^'\\])*'|\"(?:\\.|[^\"\\])*\"|`(?:\\.|[^`\\])*`", "", js_text, flags=re.S | re.M)
    assert stripped.count("{") == stripped.count("}")
    assert stripped.count("(") == stripped.count(")")
    assert stripped.count("[") == stripped.count("]")


def test_oxford_css_variables_and_responsive_rules():
    css_text = (ROOT / "css/oxford.css").read_text(encoding="utf-8")
    for token in ("--ox-navy: #002147", "--ox-gold: #c5a059", "--ox-cream: #faf8f4", "@media (max-width: 960px)"):
        assert token in css_text


def test_readme_summarizes_thesis_and_architecture():
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    for keyword in ("PARAMETRIA", "Synopsis", "Full Thesis", "Pros & Cons", "/lectures", "/api/simulate", "Vercel"):
        assert keyword in readme


# ---------------------------------------------------------------------------
# 2. Python /lectures Web Application Tests
# ---------------------------------------------------------------------------

def test_lectures_http_handler_renders_oxford_youtube_page():
    status, headers, body = invoke_http_get(lectures_mod.handler, "/lectures")
    assert status == 200
    assert headers.get("content-type", "").startswith("text/html")

    parser = TagCollector()
    parser.feed(body)

    assert "PARAMETRIA" in body
    assert "/css/oxford.css" in parser.hrefs
    assert len(parser.iframe_srcs) == 1
    assert "youtube.com/embed/videoseries?list=PLEGCF-WLh2RL8jsZpaf2tLHa5LotFEt5b" in parser.iframe_srcs[0]

    # All 6 official university full-course IDs / playlist & official course links must appear
    for token in (
        "PLEGCF-WLh2RL8jsZpaf2tLHa5LotFEt5b",
        "vK_q-C-kXhs",
        "s7QSM_hlS1U",
        "0M_kIqhwbFo",
        "cNB2lADK3_s",
        "ZA-tUyM_y7s",
        "ocw.mit.edu",
        "timroughgarden.org",
    ):
        assert token in body

    # Inline script getElementById references must match rendered HTML IDs
    assert parser.scripts, "Expected inline script in Python-rendered lecture page"
    inline_js = "\n".join(parser.scripts)
    for dom_id in re.findall(r'getElementById\(["\']([^"\']+)["\']\)', inline_js):
        assert dom_id in parser.ids, f"/lectures script references missing id: {dom_id}"


# ---------------------------------------------------------------------------
# 3. Python /api/simulate API & Complexity Invariant Tests
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("algorithm", ["interpolation_search", "quicksort", "hashing"])
@pytest.mark.parametrize("distribution", ["uniform", "exponential", "zipf", "gaussian", "nearly_sorted"])
def test_simulate_endpoint_matrix(algorithm, distribution):
    path = f"/api/simulate?algorithm={algorithm}&distribution={distribution}&n=300&param=1.8&seed=7"
    status, headers, raw = invoke_http_get(simulate_mod.handler, path)
    assert status == 200
    assert headers.get("content-type", "").startswith("application/json")
    assert headers.get("access-control-allow-origin") == "*"

    data = json.loads(raw)
    for key in (
        "algorithm",
        "distribution",
        "n_effective",
        "theoretical_bound",
        "distribution_diagnostic",
        "primary_metric",
        "baseline_metric",
        "bars",
        "runtime",
    ):
        assert key in data
    assert len(data["bars"]) == 3
    assert all(isinstance(b["value"], (int, float)) and b["value"] >= 0 for b in data["bars"])


def test_simulate_input_clamping_and_malformed_query_resilience():
    # Too small n -> clamped to 32
    res_low = simulate_mod.run_simulation("quicksort", "uniform", 3, 1.0)
    assert res_low["n_effective"] == 32

    # Too large n -> clamped to 1200
    res_high = simulate_mod.run_simulation("quicksort", "uniform", 50000, 1.0)
    assert res_high["n_effective"] == 1200

    # Malformed query parameters (including NaN) fall back cleanly without 500 error
    status, _, raw = invoke_http_get(
        simulate_mod.handler,
        "/api/simulate?algorithm=unknown_algo&distribution=weird&n=notanint&param=nan&seed=bad",
    )
    assert status == 200
    data = json.loads(raw)
    assert 300 <= data["n_effective"] <= 400

    status_q, _, raw_q = invoke_http_get(
        simulate_mod.handler,
        "/api/simulate?algorithm=quicksort&distribution=uniform&n=notanint&param=inf",
    )
    assert status_q == 200
    assert json.loads(raw_q)["n_effective"] == 400


def test_interpolation_search_distributional_invariants():
    uni = simulate_mod.run_simulation("interpolation_search", "uniform", 800, 1.0, seed=42)
    exp = simulate_mod.run_simulation("interpolation_search", "exponential", 800, 2.4, seed=42)

    # Uniform interpolation beats binary search; exponential skew degrades it severely
    assert uni["primary_metric"] < uni["baseline_metric"]
    assert exp["primary_metric"] > uni["primary_metric"] * 3
    assert exp["worst_observed"] > exp["baseline_metric"]


def test_quicksort_zipf_and_nearly_sorted_invariants():
    zipf_res = simulate_mod.run_simulation("quicksort", "zipf", 600, 1.8, seed=42)
    sorted_res = simulate_mod.run_simulation("quicksort", "nearly_sorted", 600, 0.02, seed=42)

    # Entropy-aware 3-way randomized Quicksort outperforms deterministic Lomuto Quicksort
    assert zipf_res["baseline_metric"] < zipf_res["primary_metric"]
    assert sorted_res["baseline_metric"] < sorted_res["primary_metric"]


def test_hashing_gaussian_clustering_invariant():
    uni_hash = simulate_mod.run_simulation("hashing", "uniform", 500, 1.0, seed=42)
    gauss_hash = simulate_mod.run_simulation("hashing", "gaussian", 500, 0.04, seed=42)

    # Tight Gaussian clustering creates much higher range-bucket pile-up than universal hashing
    assert gauss_hash["primary_metric"] > gauss_hash["baseline_metric"] * 2
    assert gauss_hash["primary_metric"] > uni_hash["primary_metric"]
