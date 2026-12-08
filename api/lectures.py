"""
PARAMETRIA — Oxford Video Lecture Hall & Empirical Python Web Application
Served natively as a Python Serverless Web Page on Vercel (/lectures -> /api/lectures).
Hosts the curated embedded YouTube explanatory lectures alongside live Python-backed
distributional complexity diagnostics.
"""

from http.server import BaseHTTPRequestHandler
import html
import json


LECTURES = [
    {
        "id": "UGgifI3TvUc",
        "code": "LECTURE I · STANFORD CS THEORY",
        "title": "Smoothed Analysis of Numerical Algorithms",
        "speaker": "Prof. Daniel A. Spielman (Yale University)",
        "duration": "Colloquium Lecture",
        "relevance": "Core Thesis Pillar — Explains why worst-case exponential bounds (e.g., Simplex on Klee–Minty cubes) collapse to polynomial time when parameterized by input perturbation variance sigma.",
        "thesis_link": "Chapter III & Scenario 4",
        "key_takeaway": "Complexity is governed by max_x E[T(x + N(0, sigma^2))], directly introducing variance sigma as an explicit complexity parameter.",
    },
    {
        "id": "vK_q-C-kXhs",
        "code": "LECTURE II · MIT 6.046J (FALL 2005)",
        "title": "Quicksort, Randomized Algorithms & Expected Complexity",
        "speaker": "Prof. Charles E. Leiserson (MIT OpenCourseWare)",
        "duration": "Full University Lecture",
        "relevance": "Demonstrates indicator random variable expectation analysis and why distributional assumptions over pivot/input permutations separate O(n log n) from O(n^2).",
        "thesis_link": "Chapter IV & Scenario 2",
        "key_takeaway": "When input randomness is absent, algorithmic randomization restores uniform-like expectation; when duplicates follow Zipf skew, entropy H(X) refines the bound further.",
    },
    {
        "id": "cNB2lADK3_s",
        "code": "LECTURE III · MIT 6.046J (SPRING 2015)",
        "title": "Randomization: Matrix Multiply & Quicksort Analysis",
        "speaker": "Prof. Srinivas Devadas (MIT OpenCourseWare)",
        "duration": "Full University Lecture",
        "relevance": "Formalizes the distinction between worst-case input distribution assumptions (average-case) and internal algorithmic randomization (distributional invariance).",
        "thesis_link": "Chapter II & Pros/Cons Debate",
        "key_takeaway": "Highlights the epistemic risk of assuming uniform input distributions versus designing distribution-oblivious randomized guarantees.",
    },
    {
        "id": "7uK2ZJ3bCko",
        "code": "LECTURE IV · FOUNDATIONAL COMPLEXITY",
        "title": "Worst-Case, Best-Case, and Average-Case Efficiencies",
        "speaker": "Monalisa CS Academic Series",
        "duration": "Conceptual Deep Dive",
        "relevance": "Walks step-by-step through probability-weighted expectation E[T(n)] = sum p_i * C_i, demonstrating how non-uniform query probabilities shift average cost.",
        "thesis_link": "Chapter I & Synopsis",
        "key_takeaway": "Even in elementary sequential search, shifting hit-probability p or target skew alters expected comparisons by constant or asymptotic factors.",
    },
    {
        "id": "5g7K86jYto8",
        "code": "LECTURE V · ALGORITHMIC FOUNDATIONS",
        "title": "Best Case, Worst Case and Average Case Analysis",
        "speaker": "CodeWithHarry CS Series",
        "duration": "Visual Primer",
        "relevance": "Provides an intuitive geometric walkthrough of why a single Big-O curve cannot capture real-world input variance.",
        "thesis_link": "Synopsis & Introductory Framing",
        "key_takeaway": "Establishes the foundational vocabulary before introducing parametric distribution families.",
    },
]


def render_lecture_page() -> str:
    """Build the Oxford-themed HTML page served directly by Python."""
    featured = LECTURES[0]
    playlist_buttons = []
    for idx, lec in enumerate(LECTURES):
        active_cls = " is-active" if idx == 0 else ""
        playlist_buttons.append(
            f'<button class="ox-lecture-btn{active_cls}" data-idx="{idx}" type="button">'
            f'<span class="ox-lecture-meta">{html.escape(lec["code"])}</span>'
            f'<span class="ox-lecture-title">{html.escape(lec["title"])}</span>'
            f'<span class="ox-lecture-meta">{html.escape(lec["speaker"])}</span>'
            f"</button>"
        )

    lectures_json = json.dumps(LECTURES)
    playlist_html = "\n".join(playlist_buttons)

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>PARAMETRIA | Oxford Video Lecture Hall (Python Application)</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=EB+Garamond:ital,wght@0,400;0,600;1,400&family=JetBrains+Mono:wght@400;600&family=Playfair+Display:wght@600;700&family=Source+Sans+3:wght@400;600;700&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="/css/oxford.css">
</head>
<body>
  <div class="ox-utility-bar">
    <div class="ox-utility-inner">
      <div class="ox-utility-links">
        <span>University of Oxford &middot; Department of Computer Science Research Monograph</span>
      </div>
      <div class="ox-utility-links">
        <span>Python Serverless Lecture Engine</span>
        <span>&middot;</span>
        <a href="/">Return to Main Portal</a>
      </div>
    </div>
  </div>

  <header class="ox-masthead">
    <div class="ox-masthead-inner">
      <a href="/" class="ox-brand">
        <svg class="ox-crest" viewBox="0 0 80 94" aria-hidden="true">
          <path d="M8 8 H72 V48 C72 70 40 88 40 88 C40 88 8 70 8 48 Z" fill="#00142c" stroke="#c5a059" stroke-width="3.5"/>
          <path d="M16 18 H64 V46 C64 63 40 77 40 77 C40 77 16 63 16 46 Z" fill="#0b3362" stroke="#c5a059" stroke-width="1.2"/>
          <rect x="24" y="25" width="32" height="20" rx="2" fill="#faf8f4" stroke="#c5a059" stroke-width="1.4"/>
          <line x1="40" y1="25" x2="40" y2="45" stroke="#002147" stroke-width="1.4"/>
          <circle cx="28" cy="57" r="4.5" fill="#c5a059"/>
          <circle cx="52" cy="57" r="4.5" fill="#c5a059"/>
          <circle cx="40" cy="64" r="4.5" fill="#c5a059"/>
        </svg>
        <div class="ox-brand-meta">
          <span class="ox-dept-kicker">Oxford Algorithmic Complexity Series &middot; Python Application</span>
          <h1 class="ox-research-name">PARAMETRIA</h1>
          <span class="ox-research-sub">Why the Parameters of Input Distributions Need Be Taken Into Account for a More Precise Evaluation of Complexity for Certain Algorithms</span>
        </div>
      </a>
      <div class="ox-badge-stack">
        <span class="ox-pill-badge"><span class="ox-dot-live"></span> Python Web App Active</span>
        <span class="ox-pill-badge">Video Lecture Hall &amp; Live Lab</span>
      </div>
    </div>
  </header>

  <nav class="ox-nav-bar" aria-label="Primary Research Navigation">
    <div class="ox-nav-inner">
      <div class="ox-tabs">
        <a class="ox-tab-link" href="/?tab=synopsis">Synopsis</a>
        <a class="ox-tab-link" href="/?tab=thesis">Full Thesis</a>
        <a class="ox-tab-link" href="/?tab=scenarios">Solution &amp; Scenarios</a>
        <a class="ox-tab-link ox-tab-important" href="/?tab=pros-cons">Pros &amp; Cons <span class="ox-tab-tag">Important</span></a>
        <a class="ox-tab-link is-active" href="/lectures">Video Lectures <span class="ox-tab-tag python-tag">Python App</span></a>
      </div>
    </div>
  </nav>

  <section class="ox-hero-banner">
    <div class="ox-hero-inner">
      <div>
        <div class="ox-breadcrumb">Parametria &rsaquo; Python Web Application &rsaquo; Curated YouTube Video Lectures</div>
        <h2 class="ox-hero-title">Oxford Video Lecture Theatre &amp; Live Python Complexity Laboratory</h2>
        <p class="ox-hero-lead">
          This dedicated page is dynamically rendered by the <strong>Python Web Application</strong>
          (<span class="ox-mono">api/lectures.py</span>) and paired with the live Python simulation engine
          (<span class="ox-mono">api/simulate.py</span>). Watch the foundational university lectures below and
          immediately verify their distributional theorems using live Python benchmarks.
        </p>
      </div>
      <div class="ox-dossier-card">
        <h3>Lecture Hall Dossier</h3>
        <ul class="ox-meta-list">
          <li><span class="ox-meta-label">Runtime</span><span class="ox-meta-val">Python Serverless (Vercel)</span></li>
          <li><span class="ox-meta-label">Curated Lectures</span><span class="ox-meta-val">{len(LECTURES)} Embedded Videos</span></li>
          <li><span class="ox-meta-label">Primary Seminar</span><span class="ox-meta-val">Smoothed Analysis (Spielman)</span></li>
          <li><span class="ox-meta-label">Empirical Engine</span><span class="ox-meta-val">GET /api/simulate</span></li>
        </ul>
      </div>
    </div>
  </section>

  <main class="ox-main">
    <div class="ox-section-header">
      <h2>I. Embedded Explanatory YouTube Lectures</h2>
      <span class="ox-section-ref">PYTHON SERVER-RENDERED STREAM</span>
    </div>

    <div class="ox-video-grid">
      <div class="ox-video-stage">
        <div class="ox-aspect-16x9">
          <iframe
            id="yt-player"
            src="https://www.youtube.com/embed/{html.escape(featured['id'])}?rel=0"
            title="{html.escape(featured['title'])}"
            allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share"
            referrerpolicy="strict-origin-when-cross-origin"
            allowfullscreen>
          </iframe>
        </div>
        <div class="ox-video-caption">
          <span class="ox-chapter-kicker" id="lec-code">{html.escape(featured['code'])}</span>
          <h3 id="lec-title">{html.escape(featured['title'])}</h3>
          <p id="lec-speaker" style="margin:0 0 0.5rem; color:#e7d4ab; font-weight:600;">{html.escape(featured['speaker'])}</p>
          <p id="lec-relevance" style="margin:0 0 0.75rem; color:#e2e8f0; font-size:0.95rem;">{html.escape(featured['relevance'])}</p>
          <div style="display:flex; flex-wrap:wrap; gap:0.75rem; align-items:center; justify-content:space-between; border-top:1px solid rgba(197,160,89,0.35); padding-top:0.75rem;">
            <span id="lec-takeaway" style="font-size:0.86rem; color:#cbd5e1;"><strong>Thesis Link:</strong> {html.escape(featured['thesis_link'])} &mdash; {html.escape(featured['key_takeaway'])}</span>
            <a id="lec-external" class="ox-btn ox-btn-gold" href="https://www.youtube.com/watch?v={html.escape(featured['id'])}" target="_blank" rel="noopener noreferrer">Open on YouTube &nearr;</a>
          </div>
        </div>
      </div>

      <aside class="ox-playlist-card">
        <h3 style="margin-top:0;">Select Lecture Module</h3>
        <p style="font-size:0.88rem; color:var(--ox-muted); margin-top:0;">
          Choose any lecture below to load the embedded YouTube seminar and its synchronized thesis commentary.
        </p>
        {playlist_html}
        <div class="ox-callout gold" style="margin-bottom:0;">
          <div class="ox-callout-title">Cross-Reference with Thesis</div>
          <p style="margin:0; font-size:0.88rem;">
            Pair Lecture I (<em>Smoothed Analysis</em>) with <a href="/?tab=scenarios">Scenario 4</a> and
            Lecture II (<em>MIT Quicksort</em>) with <a href="/?tab=scenarios">Scenario 2</a> for complete mathematical proofs.
          </p>
        </div>
      </aside>
    </div>

    <section class="ox-lab-box" style="margin-top:2.4rem;">
      <div class="ox-section-header" style="margin-bottom:1rem;">
        <h2>II. Live Python Distributional Complexity Experiment</h2>
        <span class="ox-section-ref">CALLS PYTHON /api/simulate</span>
      </div>
      <p style="margin-top:0;">
        Execute a live Python simulation right from the lecture hall to observe how changing an input distribution&rsquo;s
        parameters (<span class="ox-mono">&sigma;</span>, Zipf <span class="ox-mono">&alpha;</span>, exponential skew, or disorder)
        transforms actual runtime operations.
      </p>
      <div class="ox-controls-row">
        <div class="ox-field">
          <label for="py-algo">Algorithm</label>
          <select id="py-algo">
            <option value="interpolation_search">Interpolation vs. Binary Search</option>
            <option value="quicksort">Det. Quicksort vs. 3-Way QSort</option>
            <option value="hashing">Range Buckets vs. Universal Hash</option>
          </select>
        </div>
        <div class="ox-field">
          <label for="py-dist">Input Distribution</label>
          <select id="py-dist">
            <option value="uniform">Uniform U(a, b)</option>
            <option value="exponential">Exponential Skew (a * e^(r*i))</option>
            <option value="zipf">Zipfian Power-Law (alpha)</option>
            <option value="gaussian">Gaussian Clustered (sigma)</option>
            <option value="nearly_sorted">Nearly Sorted (disorder)</option>
          </select>
        </div>
        <div class="ox-field">
          <label for="py-n">Input Size (n)</label>
          <input id="py-n" type="number" min="64" max="1200" step="32" value="400">
        </div>
        <div class="ox-field">
          <label for="py-param">Distribution Parameter</label>
          <input id="py-param" type="number" min="0.05" max="4.0" step="0.1" value="1.8">
        </div>
      </div>
      <button id="py-run-btn" class="ox-btn" type="button">Execute Python Benchmark</button>
      <div id="py-result" style="margin-top:1.25rem;">
        <p style="color:var(--ox-muted); margin:0;">Click <strong>Execute Python Benchmark</strong> to run the server-side Python simulation.</p>
      </div>
    </section>
  </main>

  <footer class="ox-footer">
    <div class="ox-footer-inner">
      <div>
        <h4>PARAMETRIA Research Monograph</h4>
        <p>An Oxford-styled academic investigation into parametric input distributions, smoothed complexity, and distributional algorithm evaluation.</p>
      </div>
      <div>
        <h4>Research Sections</h4>
        <p><a href="/?tab=synopsis">Synopsis</a> &middot; <a href="/?tab=thesis">Full Thesis</a><br>
           <a href="/?tab=scenarios">Solution &amp; Scenarios</a> &middot; <a href="/?tab=pros-cons">Pros &amp; Cons</a></p>
      </div>
      <div>
        <h4>Python Endpoints</h4>
        <p><span class="ox-mono" style="background:rgba(255,255,255,0.1);color:#fff;">/lectures</span> (HTML Lecture Hall)<br>
           <span class="ox-mono" style="background:rgba(255,255,255,0.1);color:#fff;">/api/simulate</span> (JSON Benchmark)</p>
      </div>
    </div>
  </footer>

  <script>
    const LECTURES = {lectures_json};
    const player = document.getElementById('yt-player');
    const codeEl = document.getElementById('lec-code');
    const titleEl = document.getElementById('lec-title');
    const speakerEl = document.getElementById('lec-speaker');
    const relEl = document.getElementById('lec-relevance');
    const takeEl = document.getElementById('lec-takeaway');
    const extEl = document.getElementById('lec-external');

    document.querySelectorAll('.ox-lecture-btn').forEach(btn => {{
      btn.addEventListener('click', () => {{
        const lec = LECTURES[Number(btn.dataset.idx)];
        document.querySelectorAll('.ox-lecture-btn').forEach(b => b.classList.remove('is-active'));
        btn.classList.add('is-active');
        player.src = 'https://www.youtube.com/embed/' + encodeURIComponent(lec.id) + '?rel=0';
        player.title = lec.title;
        codeEl.textContent = lec.code;
        titleEl.textContent = lec.title;
        speakerEl.textContent = lec.speaker;
        relEl.textContent = lec.relevance;
        takeEl.innerHTML = '<strong>Thesis Link:</strong> ' + lec.thesis_link + ' &mdash; ' + lec.key_takeaway;
        extEl.href = 'https://www.youtube.com/watch?v=' + encodeURIComponent(lec.id);
      }});
    }});

    document.getElementById('py-run-btn').addEventListener('click', async () => {{
      const algo = document.getElementById('py-algo').value;
      const dist = document.getElementById('py-dist').value;
      const n = document.getElementById('py-n').value;
      const param = document.getElementById('py-param').value;
      const out = document.getElementById('py-result');
      out.innerHTML = '<p style="color:var(--ox-navy);">Running Python complexity simulation...</p>';
      try {{
        const url = `/api/simulate?algorithm=${{encodeURIComponent(algo)}}&distribution=${{encodeURIComponent(dist)}}&n=${{encodeURIComponent(n)}}&param=${{encodeURIComponent(param)}}`;
        const resp = await fetch(url);
        if (!resp.ok) throw new Error('HTTP ' + resp.status);
        const data = await resp.json();
        const maxVal = Math.max(...data.bars.map(b => b.value), 1);
        const barsHtml = data.bars.map(b => {{
          const pct = Math.max(4, Math.round((b.value / maxVal) * 100));
          return `<div class="ox-bar-row">
            <strong>${{b.label}}</strong>
            <div class="ox-bar-track"><div class="ox-bar-fill" style="width:${{pct}}%"></div></div>
            <span class="ox-mono">${{b.value}}</span>
          </div>`;
        }}).join('');
        out.innerHTML = `
          <div class="ox-callout">
            <div class="ox-callout-title">${{data.algorithm}} &mdash; ${{data.runtime}}</div>
            <p style="margin:0 0 0.4rem;">
              <strong>Theoretical Bound:</strong> <span class="ox-mono">${{data.theoretical_bound}}</span>
              &nbsp;|&nbsp; <strong>Diagnostic:</strong> <span class="ox-mono">${{data.distribution_diagnostic}}</span>
            </p>
            <p style="margin:0;">
              <strong>${{data.primary_metric_label}}:</strong> ${{data.primary_metric}} &nbsp;&middot;&nbsp;
              <strong>${{data.baseline_metric_label}}:</strong> ${{data.baseline_metric}}
            </p>
          </div>
          <div class="ox-chart-bars">${{barsHtml}}</div>
        `;
      }} catch (err) {{
        out.innerHTML = '<p style="color:var(--ox-crimson);">Could not reach Python endpoint /api/simulate (' + err.message + '). Deploy to Vercel to invoke live serverless Python execution.</p>';
      }}
    }});
  </script>
</body>
</html>
"""


class handler(BaseHTTPRequestHandler):
    def do_GET(self):
        body = render_lecture_page().encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)
