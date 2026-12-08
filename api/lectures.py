"""
PARAMETRIA — Oxford Video Lecture Hall & Empirical Python Web Application
Served natively as a Python Serverless Web Page on Vercel (/lectures -> /api/lectures).
Hosts official free university full-course YouTube lectures (Stanford CS264 & MIT OCW)
alongside live Python-backed distributional complexity diagnostics.
"""

from http.server import BaseHTTPRequestHandler
import html
import json


LECTURES = [
    {
        "id": "A3K_GU1ito0",
        "embed_url": "https://www.youtube.com/embed/videoseries?list=PLEGCF-WLh2RL8jsZpaf2tLHa5LotFEt5b",
        "watch_url": "https://www.youtube.com/playlist?list=PLEGCF-WLh2RL8jsZpaf2tLHa5LotFEt5b",
        "official_url": "https://timroughgarden.org/f14/f14.html",
        "official_source": "Stanford University CS264 (Full Course Playlist)",
        "code": "COURSE I · STANFORD CS264 (FULL COURSE)",
        "title": "Beyond Worst-Case Analysis (Lecture 1: Three Motivating Examples + Full Playlist)",
        "speaker": "Prof. Tim Roughgarden (Stanford University)",
        "duration": "Full University Course (20 Lectures)",
        "relevance": "Core Thesis Course — Official Stanford CS264 graduate course directly addressing why worst-case complexity fails to capture real-world input distributions, smoothed noise sigma, and instance structure.",
        "thesis_link": "Chapters I–III & Scenario 4",
        "key_takeaway": "Introduces Smoothed Analysis, parameterized complexity, and semi-random input models as rigorous alternatives to pure worst-case bounds.",
    },
    {
        "id": "vK_q-C-kXhs",
        "embed_url": "https://www.youtube.com/embed/vK_q-C-kXhs?rel=0",
        "watch_url": "https://www.youtube.com/watch?v=vK_q-C-kXhs",
        "official_url": "https://ocw.mit.edu/courses/6-046j-introduction-to-algorithms-sma-5503-fall-2005/",
        "official_source": "MIT OpenCourseWare 6.046J (Fall 2005)",
        "code": "COURSE II · MIT OCW 6.046J (LECTURE 4)",
        "title": "Quicksort & Randomized Algorithms — Expected Complexity Analysis",
        "speaker": "Prof. Charles E. Leiserson (MIT OpenCourseWare)",
        "duration": "Full University Lecture (~80 min)",
        "relevance": "Official MIT OpenCourseWare lecture deriving expected O(n log n) performance via indicator random variables and contrasting input-order sensitivity against algorithmic randomization.",
        "thesis_link": "Chapter IV & Scenario 2",
        "key_takeaway": "Shows how deterministic Quicksort depends strictly on input permutation distribution while randomizing pivots decouples runtime from order skew.",
    },
    {
        "id": "s7QSM_hlS1U",
        "embed_url": "https://www.youtube.com/embed/s7QSM_hlS1U?rel=0",
        "watch_url": "https://www.youtube.com/watch?v=s7QSM_hlS1U",
        "official_url": "https://ocw.mit.edu/courses/6-046j-introduction-to-algorithms-sma-5503-fall-2005/",
        "official_source": "MIT OpenCourseWare 6.046J (Fall 2005)",
        "code": "COURSE III · MIT OCW 6.046J (LECTURE 8)",
        "title": "Universal Hashing & Perfect Hashing — Defeating Skewed Key Distributions",
        "speaker": "Prof. Charles E. Leiserson (MIT OpenCourseWare)",
        "duration": "Full University Lecture (~80 min)",
        "relevance": "Directly explains why deterministic hashing collapses to Theta(n) on clustered or adversarial key distributions and proves how universal hash families restore O(1) expected chain length.",
        "thesis_link": "Chapter IV & Scenario 3",
        "key_takeaway": "Formalizes distribution-independent expected lookup guarantees without relying on fragile uniform-key assumptions.",
    },
    {
        "id": "0M_kIqhwbFo",
        "embed_url": "https://www.youtube.com/embed/0M_kIqhwbFo?rel=0",
        "watch_url": "https://www.youtube.com/watch?v=0M_kIqhwbFo",
        "official_url": "https://ocw.mit.edu/courses/6-006-introduction-to-algorithms-fall-2011/",
        "official_source": "MIT OpenCourseWare 6.006 (Fall 2011)",
        "code": "COURSE IV · MIT OCW 6.006 (LECTURE 8)",
        "title": "Hashing with Chaining & Simple Uniform Hashing Assumption (SUHA)",
        "speaker": "Prof. Erik Demaine (MIT OpenCourseWare)",
        "duration": "Full University Lecture (~50 min)",
        "relevance": "Official MIT 6.006 full-course lecture analyzing expected vs. worst-case chaining costs, load factor alpha = n/m, and exactly where the Simple Uniform Hashing Assumption breaks down.",
        "thesis_link": "Chapter II & Scenario 3",
        "key_takeaway": "Demonstrates why naive O(1 + alpha) bounds depend critically on distributional uniformity across buckets.",
    },
    {
        "id": "cNB2lADK3_s",
        "embed_url": "https://www.youtube.com/embed/cNB2lADK3_s?rel=0",
        "watch_url": "https://www.youtube.com/watch?v=cNB2lADK3_s",
        "official_url": "https://ocw.mit.edu/courses/6-046j-design-and-analysis-of-algorithms-spring-2015/",
        "official_source": "MIT OpenCourseWare 6.046J (Spring 2015)",
        "code": "COURSE V · MIT OCW 6.046J (LECTURE 6)",
        "title": "Randomization: Matrix Multiply & Quicksort Probabilistic Bounds",
        "speaker": "Prof. Srinivas Devadas (MIT OpenCourseWare)",
        "duration": "Full University Lecture (~80 min)",
        "relevance": "Formalizes high-probability vs. expected-case bounds and compares worst-case input distribution assumptions against internal algorithmic randomness.",
        "thesis_link": "Chapter III & Pros/Cons Debate",
        "key_takeaway": "Clarifies the crucial distinction between assuming benign input distributions versus engineering distribution-oblivious guarantees.",
    },
    {
        "id": "ZA-tUyM_y7s",
        "embed_url": "https://www.youtube.com/embed/ZA-tUyM_y7s?rel=0",
        "watch_url": "https://www.youtube.com/watch?v=ZA-tUyM_y7s",
        "official_url": "https://ocw.mit.edu/courses/6-006-introduction-to-algorithms-fall-2011/",
        "official_source": "MIT OpenCourseWare 6.006 (Fall 2011)",
        "code": "COURSE VI · MIT OCW 6.006 (LECTURE 1)",
        "title": "Algorithms and Computation — Asymptotic Models & Complexity Foundations",
        "speaker": "Prof. Erik Demaine & Prof. Srini Devadas (MIT OpenCourseWare)",
        "duration": "Full University Lecture (~50 min)",
        "relevance": "Official MIT OpenCourseWare course introduction establishing asymptotic analysis, input-size scaling, and algorithmic complexity foundations.",
        "thesis_link": "Chapter I & Synopsis",
        "key_takeaway": "Sets the baseline O(f(n)) framework before introducing parametric input distribution dependencies.",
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
            f'<span class="ox-lecture-meta">{html.escape(lec["speaker"])} &middot; {html.escape(lec["duration"])}</span>'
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
        <span class="ox-pill-badge">Official Free University Courses</span>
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
        <div class="ox-breadcrumb">Parametria &rsaquo; Python Web Application &rsaquo; Official Free University Courses</div>
        <h2 class="ox-hero-title">Oxford Video Lecture Theatre &amp; Live Python Complexity Laboratory</h2>
        <p class="ox-hero-lead">
          This dedicated page is dynamically rendered by the <strong>Python Web Application</strong>
          (<span class="ox-mono">api/lectures.py</span>) and features exclusively free, official university full-course
          lectures uploaded on YouTube from <strong>Stanford University (CS264)</strong> and
          <strong>MIT OpenCourseWare (6.046J &amp; 6.006)</strong>, paired with our live Python simulation engine.
        </p>
      </div>
      <div class="ox-dossier-card">
        <h3>Lecture Hall Dossier</h3>
        <ul class="ox-meta-list">
          <li><span class="ox-meta-label">Runtime</span><span class="ox-meta-val">Python Serverless (Vercel)</span></li>
          <li><span class="ox-meta-label">Course Sources</span><span class="ox-meta-val">Stanford CS264 &amp; MIT OCW</span></li>
          <li><span class="ox-meta-label">Curated Modules</span><span class="ox-meta-val">{len(LECTURES)} Official Full Lectures</span></li>
          <li><span class="ox-meta-label">Empirical Engine</span><span class="ox-meta-val">GET /api/simulate</span></li>
        </ul>
      </div>
    </div>
  </section>

  <main class="ox-main">
    <div class="ox-section-header">
      <h2>I. Official Free University Full-Course Lectures (YouTube)</h2>
      <span class="ox-section-ref">PYTHON SERVER-RENDERED STREAM</span>
    </div>

    <div class="ox-video-grid">
      <div class="ox-video-stage">
        <div class="ox-aspect-16x9">
          <iframe
            id="yt-player"
            src="{html.escape(featured['embed_url'])}"
            title="{html.escape(featured['title'])}"
            allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share"
            referrerpolicy="strict-origin-when-cross-origin"
            allowfullscreen>
          </iframe>
        </div>
        <div class="ox-video-caption">
          <span class="ox-chapter-kicker" id="lec-code">{html.escape(featured['code'])}</span>
          <h3 id="lec-title">{html.escape(featured['title'])}</h3>
          <p id="lec-speaker" style="margin:0 0 0.5rem; color:#e7d4ab; font-weight:600;">{html.escape(featured['speaker'])} &middot; {html.escape(featured['official_source'])}</p>
          <p id="lec-relevance" style="margin:0 0 0.75rem; color:#e2e8f0; font-size:0.95rem;">{html.escape(featured['relevance'])}</p>
          <div style="display:flex; flex-wrap:wrap; gap:0.75rem; align-items:center; justify-content:space-between; border-top:1px solid rgba(197,160,89,0.35); padding-top:0.75rem;">
            <span id="lec-takeaway" style="font-size:0.86rem; color:#cbd5e1; flex:1 1 280px;"><strong>Thesis Link:</strong> {html.escape(featured['thesis_link'])} &mdash; {html.escape(featured['key_takeaway'])}</span>
            <div style="display:flex; gap:0.55rem; flex-wrap:wrap;">
              <a id="lec-official" class="ox-btn" style="border-color:#c5a059;" href="{html.escape(featured['official_url'])}" target="_blank" rel="noopener noreferrer">Official Course Site &nearr;</a>
              <a id="lec-external" class="ox-btn ox-btn-gold" href="{html.escape(featured['watch_url'])}" target="_blank" rel="noopener noreferrer">Watch on YouTube &nearr;</a>
            </div>
          </div>
        </div>
      </div>

      <aside class="ox-playlist-card">
        <h3 style="margin-top:0;">Official University Course Modules</h3>
        <p style="font-size:0.88rem; color:var(--ox-muted); margin-top:0;">
          All modules below are full-length official university lectures released free on YouTube by Stanford University and MIT OpenCourseWare.
        </p>
        {playlist_html}
        <div class="ox-callout gold" style="margin-bottom:0;">
          <div class="ox-callout-title">Cross-Reference with Thesis</div>
          <p style="margin:0; font-size:0.88rem;">
            Pair Course I (<em>Stanford CS264</em>) with <a href="/?tab=scenarios">Scenario 4</a> and
            Courses II&ndash;IV (<em>MIT 6.046J / 6.006</em>) with <a href="/?tab=scenarios">Scenarios 2 &amp; 3</a>.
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
    const officialEl = document.getElementById('lec-official');
    const extEl = document.getElementById('lec-external');

    document.querySelectorAll('.ox-lecture-btn').forEach(btn => {{
      btn.addEventListener('click', () => {{
        const lec = LECTURES[Number(btn.dataset.idx)];
        document.querySelectorAll('.ox-lecture-btn').forEach(b => b.classList.remove('is-active'));
        btn.classList.add('is-active');
        player.src = lec.embed_url;
        player.title = lec.title;
        codeEl.textContent = lec.code;
        titleEl.textContent = lec.title;
        speakerEl.textContent = lec.speaker + ' \u00b7 ' + lec.official_source;
        relEl.textContent = lec.relevance;
        takeEl.innerHTML = '<strong>Thesis Link:</strong> ' + lec.thesis_link + ' &mdash; ' + lec.key_takeaway;
        officialEl.href = lec.official_url;
        extEl.href = lec.watch_url;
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
