/**
 * PARAMETRIA — Oxford Research Portal Client Controller
 * Handles academic tab routing, URL deep-linking (?tab=...),
 * and dual-engine (Vercel Python /api/simulate + JS fallback) distributional benchmarks.
 */

(function () {
  const VALID_TABS = new Set(["synopsis", "thesis", "scenarios", "pros-cons"]);
  const tabButtons = document.querySelectorAll(".ox-tab-btn[data-tab]");
  const tabPanels = document.querySelectorAll(".ox-panel");
  const jumpButtons = document.querySelectorAll("[data-jump]");

  function activateTab(tabName, updateUrl = true) {
    const target = VALID_TABS.has(tabName) ? tabName : "synopsis";

    tabButtons.forEach((btn) => {
      const isMatch = btn.dataset.tab === target;
      btn.classList.toggle("is-active", isMatch);
      btn.setAttribute("aria-selected", isMatch ? "true" : "false");
    });

    tabPanels.forEach((panel) => {
      panel.classList.toggle("is-active", panel.id === `tab-${target}`);
    });

    if (updateUrl && window.history && window.history.replaceState) {
      const url = new URL(window.location.href);
      url.searchParams.set("tab", target);
      window.history.replaceState(null, "", url.toString());
    }

    if (target === "scenarios" && !window.__simInitialized) {
      window.__simInitialized = true;
      runDualSimulation();
    }
  }

  tabButtons.forEach((btn) => {
    btn.addEventListener("click", () => {
      activateTab(btn.dataset.tab, true);
      window.scrollTo({ top: 0, behavior: "smooth" });
    });
  });

  jumpButtons.forEach((btn) => {
    btn.addEventListener("click", () => {
      activateTab(btn.dataset.jump, true);
      window.scrollTo({ top: 0, behavior: "smooth" });
    });
  });

  // Ensure Monograph Table of Contents anchor links scroll cleanly below sticky nav
  document.querySelectorAll('.ox-toc a[href^="#"]').forEach((link) => {
    link.addEventListener("click", (e) => {
      const hash = link.getAttribute("href");
      const target = hash ? document.querySelector(hash) : null;
      if (!target) return;
      e.preventDefault();
      if (window.history && window.history.replaceState) {
        const url = new URL(window.location.href);
        url.hash = hash;
        window.history.replaceState(null, "", url.toString());
      }
      const navOffset = 80;
      const top = target.getBoundingClientRect().top + window.scrollY - navOffset;
      window.scrollTo({ top: Math.max(0, top), behavior: "instant" });
    });
  });

  // Initialize from ?tab=... if present
  const params = new URLSearchParams(window.location.search);
  const initialTab = params.get("tab");
  if (initialTab && VALID_TABS.has(initialTab)) {
    activateTab(initialTab, false);
  }

  /* =========================================================================
     Client-Side JS Fallback Simulator (mirrors api/simulate.py mathematically)
     Used automatically only if /api/simulate is unavailable (e.g., local file://)
     ========================================================================= */
  function createRng(seed) {
    let s = seed >>> 0;
    return function () {
      s = (1664525 * s + 1013904223) >>> 0;
      return s / 4294967296;
    };
  }

  function generateDistJS(distName, n, param, rng) {
    const arr = [];
    if (distName === "uniform") {
      for (let i = 0; i < n; i++) arr.push(1 + Math.floor(rng() * n * 20));
      return arr;
    }
    if (distName === "exponential") {
      const rate = Math.max(0.25, Math.min(param, 5.0));
      for (let i = 0; i < n; i++) {
        arr.push(Math.floor(Math.exp(rate * (i / Math.max(1, n - 1)) * 6.0) * 10));
      }
      return arr;
    }
    if (distName === "zipf") {
      const alpha = Math.max(0.3, Math.min(param, 3.0));
      const domain = Math.max(20, Math.min(n, 200));
      const weights = [];
      let total = 0;
      for (let k = 0; k < domain; k++) {
        const w = 1 / Math.pow(k + 1, alpha);
        weights.push(w);
        total += w;
      }
      const cdf = [];
      let acc = 0;
      for (const w of weights) {
        acc += w / total;
        cdf.push(acc);
      }
      for (let i = 0; i < n; i++) {
        const u = rng();
        let lo = 0, hi = domain - 1;
        while (lo < hi) {
          const mid = (lo + hi) >> 1;
          if (cdf[mid] < u) lo = mid + 1;
          else hi = mid;
        }
        arr.push(lo + 1);
      }
      return arr;
    }
    if (distName === "gaussian") {
      const sigma = Math.max(0.01, Math.min(param, 0.5)) * (n * 10);
      const mu = n * 10;
      for (let i = 0; i < n; i++) {
        const u1 = Math.max(1e-9, rng());
        const u2 = rng();
        const z = Math.sqrt(-2.0 * Math.log(u1)) * Math.cos(2.0 * Math.PI * u2);
        arr.push(Math.max(1, Math.floor(mu + sigma * z)));
      }
      return arr;
    }
    // nearly_sorted
    const disorder = Math.max(0.0, Math.min(param, 1.0));
    for (let i = 1; i <= n; i++) arr.push(i);
    const swaps = Math.floor(n * disorder * 1.5);
    const span = Math.max(2, Math.floor(n * 0.05));
    for (let s = 0; s < swaps; s++) {
      const i = Math.floor(rng() * n);
      const offset = Math.floor(rng() * (2 * span + 1)) - span;
      const j = Math.max(0, Math.min(n - 1, i + offset));
      const tmp = arr[i];
      arr[i] = arr[j];
      arr[j] = tmp;
    }
    return arr;
  }

  function runFallbackJS(algo, dist, n, param) {
    const nClamped = Math.max(32, Math.min(Number(n) || 400, 1200));
    const rng = createRng(42);
    const raw = generateDistJS(dist, nClamped, param, rng);

    if (algo === "interpolation_search") {
      let arr = Array.from(new Set(raw)).sort((a, b) => a - b);
      if (arr.length < 16) {
        arr = Array.from(new Set(raw.map((v, idx) => v + idx))).sort((a, b) => a - b);
      }
      const m = arr.length;
      const interp = (target) => {
        let lo = 0, hi = m - 1, probes = 0;
        while (lo <= hi && arr[lo] <= target && target <= arr[hi]) {
          probes++;
          if (lo === hi) break;
          const denom = arr[hi] - arr[lo];
          if (denom === 0) break;
          let pos = lo + Math.floor(((target - arr[lo]) * (hi - lo)) / denom);
          pos = Math.max(lo, Math.min(hi, pos));
          if (arr[pos] === target) return probes;
          if (arr[pos] < target) lo = pos + 1;
          else hi = pos - 1;
        }
        return probes;
      };
      const binary = (target) => {
        let lo = 0, hi = m - 1, probes = 0;
        while (lo <= hi) {
          probes++;
          const mid = (lo + hi) >> 1;
          if (arr[mid] === target) return probes;
          if (arr[mid] < target) lo = mid + 1;
          else hi = mid - 1;
        }
        return probes;
      };
      const count = Math.min(45, m);
      const ic = [], bc = [];
      for (let i = 0; i < count; i++) {
        const idx = dist === "exponential"
          ? Math.floor(m * 0.75) + Math.floor(rng() * Math.max(1, Math.floor(m / 4)))
          : Math.floor(rng() * m);
        ic.push(interp(arr[idx]));
        bc.push(binary(arr[idx]));
      }
      const avgI = Number((ic.reduce((a, b) => a + b, 0) / ic.length).toFixed(2));
      const avgB = Number((bc.reduce((a, b) => a + b, 0) / bc.length).toFixed(2));
      const maxI = Math.max(...ic);
      return {
        algorithm: "Interpolation Search vs. Binary Search",
        runtime: "Client-Side JS Fallback Engine",
        theoretical_bound: dist === "uniform" ? "O(log log n)" : (dist === "exponential" ? "O(n) under exponential skew" : "O(log n / H_density)"),
        distribution_diagnostic: `Effective Distinct Keys = ${m}`,
        primary_metric_label: "Avg Probes (Interpolation)",
        primary_metric: avgI,
        baseline_metric_label: "Avg Probes (Binary Search)",
        baseline_metric: avgB,
        bars: [
          { label: "Interpolation (Avg)", value: avgI },
          { label: "Interpolation (Max)", value: maxI },
          { label: "Binary Search (Avg)", value: avgB }
        ]
      };
    }

    if (algo === "quicksort") {
      function detQSort(data) {
        const a = data.slice();
        let comps = 0;
        const stack = [[0, a.length - 1]];
        while (stack.length) {
          const [lo, hi] = stack.pop();
          if (lo >= hi) continue;
          const pivot = a[hi];
          let i = lo - 1;
          for (let j = lo; j < hi; j++) {
            comps++;
            if (a[j] <= pivot) {
              i++;
              const t = a[i]; a[i] = a[j]; a[j] = t;
            }
          }
          const t = a[i + 1]; a[i + 1] = a[hi]; a[hi] = t;
          const p = i + 1;
          if (p - 1 - lo > hi - (p + 1)) {
            stack.push([lo, p - 1], [p + 1, hi]);
          } else {
            stack.push([p + 1, hi], [lo, p - 1]);
          }
        }
        return comps;
      }

      function way3QSort(data) {
        const a = data.slice();
        let comps = 0;
        const stack = [[0, a.length - 1]];
        while (stack.length) {
          const [lo, hi] = stack.pop();
          if (lo >= hi) continue;
          const pIdx = lo + Math.floor(rng() * (hi - lo + 1));
          const tmp = a[lo]; a[lo] = a[pIdx]; a[pIdx] = tmp;
          const pivot = a[lo];
          let lt = lo, i = lo + 1, gt = hi;
          while (i <= gt) {
            comps++;
            if (a[i] < pivot) {
              const s = a[lt]; a[lt] = a[i]; a[i] = s;
              lt++; i++;
            } else if (a[i] > pivot) {
              const s = a[i]; a[i] = a[gt]; a[gt] = s;
              gt--;
            } else {
              i++;
            }
          }
          stack.push([lo, lt - 1], [gt + 1, hi]);
        }
        return comps;
      }

      const det = detQSort(raw);
      const w3 = way3QSort(raw);
      const counts = new Map();
      for (const x of raw) counts.set(x, (counts.get(x) || 0) + 1);
      let entropy = 0;
      for (const c of counts.values()) {
        const p = c / raw.length;
        entropy -= p * Math.log2(p);
      }
      return {
        algorithm: "Deterministic Quicksort vs. Entropy-Aware 3-Way Quicksort",
        runtime: "Client-Side JS Fallback Engine",
        theoretical_bound: dist === "zipf" ? "O(n * H(X))" : (dist === "nearly_sorted" ? "Theta(n^2) if pre-sorted" : "1.39 n log2 n"),
        distribution_diagnostic: `Entropy H(X) = ${entropy.toFixed(2)} bits | Unique = ${counts.size}/${raw.length}`,
        primary_metric_label: "Det. Quicksort Comparisons",
        primary_metric: det,
        baseline_metric_label: "3-Way Quicksort Comparisons",
        baseline_metric: w3,
        bars: [
          { label: "Deterministic QSort", value: det },
          { label: "3-Way Rand QSort", value: w3 },
          { label: "n * log2(n) Reference", value: Math.round(raw.length * Math.log2(Math.max(2, raw.length))) }
        ]
      };
    }

    // hashing
    const m = Math.max(16, raw.length);
    const hi = Math.max(...raw);
    const domainMax = Math.max(hi, raw.length * 20);
    const rangeBuckets = new Array(m).fill(0);
    const univBuckets = new Array(m).fill(0);
    for (const x of raw) {
      const rIdx = Math.min(m - 1, Math.max(0, Math.floor((x * m) / (domainMax + 1))));
      rangeBuckets[rIdx]++;
      const uIdx = (Math.imul(x, 2654435761) >>> 0) % m;
      univBuckets[uIdx]++;
    }
    const maxR = Math.max(...rangeBuckets);
    const maxU = Math.max(...univBuckets);
    return {
      algorithm: "Range Bucketing vs. Universal Hashing",
      runtime: "Client-Side JS Fallback Engine",
      theoretical_bound: "O(log n / log log n) uniform vs. O(n) clustered",
      distribution_diagnostic: `Empty Range Buckets = ${rangeBuckets.filter((v) => v === 0).length}/${m}`,
      primary_metric_label: "Max Bucket Load (Range)",
      primary_metric: maxR,
      baseline_metric_label: "Max Bucket Load (Universal)",
      baseline_metric: maxU,
      bars: [
        { label: "Max Load (Range Bucket)", value: maxR },
        { label: "Max Load (Universal Hash)", value: maxU },
        { label: "Ideal Mean Load (n/m)", value: Number((raw.length / m).toFixed(2)) }
      ]
    };
  }

  function renderSimResult(data) {
    const outEl = document.getElementById("sim-output");
    const badgeEl = document.getElementById("sim-engine-badge");
    if (!outEl) return;
    if (badgeEl && data.runtime) {
      badgeEl.textContent = data.runtime.toUpperCase();
    }
    const maxVal = Math.max(...data.bars.map((b) => b.value), 1);
    const barsHtml = data.bars
      .map((b) => {
        const pct = Math.max(4, Math.round((b.value / maxVal) * 100));
        return `<div class="ox-bar-row">
          <strong>${b.label}</strong>
          <div class="ox-bar-track"><div class="ox-bar-fill" style="width:${pct}%"></div></div>
          <span class="ox-mono">${b.value}</span>
        </div>`;
      })
      .join("");

    outEl.innerHTML = `
      <div class="ox-callout" style="margin-top:0;">
        <div class="ox-callout-title">${data.algorithm} &mdash; ${data.runtime}</div>
        <p style="margin:0 0 0.4rem;">
          <strong>Theoretical Bound:</strong> <span class="ox-mono">${data.theoretical_bound}</span>
          &nbsp;|&nbsp; <strong>Diagnostic:</strong> <span class="ox-mono">${data.distribution_diagnostic}</span>
        </p>
        <p style="margin:0;">
          <strong>${data.primary_metric_label}:</strong> ${data.primary_metric} &nbsp;&middot;&nbsp;
          <strong>${data.baseline_metric_label}:</strong> ${data.baseline_metric}
        </p>
      </div>
      <div class="ox-chart-bars">${barsHtml}</div>
    `;
  }

  async function runDualSimulation() {
    const algoEl = document.getElementById("sim-algo");
    const distEl = document.getElementById("sim-dist");
    const nEl = document.getElementById("sim-n");
    const paramEl = document.getElementById("sim-param");
    const outEl = document.getElementById("sim-output");
    if (!algoEl || !distEl || !nEl || !paramEl || !outEl) return;

    const algo = algoEl.value;
    const dist = distEl.value;
    const n = Number(nEl.value) || 400;
    const param = Number(paramEl.value) || 1.5;

    outEl.innerHTML = `<p style="color:var(--ox-navy);">Running distributional benchmark...</p>`;

    try {
      const url = `/api/simulate?algorithm=${encodeURIComponent(algo)}&distribution=${encodeURIComponent(dist)}&n=${encodeURIComponent(n)}&param=${encodeURIComponent(param)}`;
      const resp = await fetch(url);
      if (!resp.ok) throw new Error("Python endpoint not active");
      const json = await resp.json();
      renderSimResult(json);
    } catch (_) {
      const fallback = runFallbackJS(algo, dist, n, param);
      renderSimResult(fallback);
    }
  }

  const runBtn = document.getElementById("sim-run-btn");
  if (runBtn) {
    runBtn.addEventListener("click", runDualSimulation);
  }

  const presetExp = document.getElementById("sim-preset-exp");
  if (presetExp) {
    presetExp.addEventListener("click", () => {
      document.getElementById("sim-algo").value = "interpolation_search";
      document.getElementById("sim-dist").value = "exponential";
      document.getElementById("sim-n").value = "500";
      document.getElementById("sim-param").value = "2.4";
      runDualSimulation();
    });
  }

  const presetZipf = document.getElementById("sim-preset-zipf");
  if (presetZipf) {
    presetZipf.addEventListener("click", () => {
      document.getElementById("sim-algo").value = "quicksort";
      document.getElementById("sim-dist").value = "zipf";
      document.getElementById("sim-n").value = "600";
      document.getElementById("sim-param").value = "1.8";
      runDualSimulation();
    });
  }
})();
