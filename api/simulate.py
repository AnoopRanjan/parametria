"""
PARAMETRIA — Empirical Distributional Complexity Simulator (Python Serverless Endpoint)
Runs real-time Python simulations comparing algorithmic complexity across
parameterized input distributions (Uniform, Zipfian, Gaussian, Exponential, Nearly-Sorted).
"""

from http.server import BaseHTTPRequestHandler
import json
import math
import random
from urllib.parse import parse_qs, urlparse


def generate_distribution(dist_name: str, n: int, param: float, rng: random.Random) -> list[int]:
    """Generate an integer dataset of size n governed by the requested distribution parameter."""
    if dist_name == "uniform":
        return [rng.randint(1, n * 20) for _ in range(n)]

    if dist_name == "exponential":
        # param controls exponential growth base / skew intensity (1.0 .. 4.0)
        rate = max(0.25, min(param, 5.0))
        return [int(math.exp(rate * (i / max(1, n - 1)) * 6.0) * 10) for i in range(n)]

    if dist_name == "zipf":
        # param is Zipfian exponent alpha (0.5 .. 3.0)
        alpha = max(0.3, min(param, 3.0))
        domain = max(20, min(n, 200))
        weights = [1.0 / ((k + 1) ** alpha) for k in range(domain)]
        total_w = sum(weights)
        cdf = []
        acc = 0.0
        for w in weights:
            acc += w / total_w
            cdf.append(acc)
        data = []
        for _ in range(n):
            u = rng.random()
            # Binary search in CDF
            lo, hi = 0, domain - 1
            while lo < hi:
                mid = (lo + hi) // 2
                if cdf[mid] < u:
                    lo = mid + 1
                else:
                    hi = mid
            data.append(lo + 1)
        return data

    if dist_name == "gaussian":
        # param controls standard deviation ratio sigma (0.02 .. 0.50 of range)
        sigma = max(0.01, min(param, 0.5)) * (n * 10)
        mu = n * 10
        return [max(1, int(rng.gauss(mu, sigma))) for _ in range(n)]

    if dist_name == "nearly_sorted":
        # param controls disorder / inversion swap fraction (0.0 .. 1.0)
        disorder = max(0.0, min(param, 1.0))
        arr = list(range(1, n + 1))
        swaps = int(n * disorder * 1.5)
        for _ in range(swaps):
            i = rng.randrange(n)
            j = max(0, min(n - 1, i + rng.randint(-max(2, int(n * 0.05)), max(2, int(n * 0.05)))))
            arr[i], arr[j] = arr[j], arr[i]
        return arr

    return [rng.randint(1, n * 20) for _ in range(n)]


def simulate_interpolation_search(dist_name: str, n: int, param: float, rng: random.Random) -> dict:
    """Compare Interpolation Search vs Binary Search on sorted arrays from the given distribution."""
    raw = generate_distribution(dist_name, n, param, rng)
    arr = sorted(set(raw))
    if len(arr) < 16:
        # Ensure distinct strictly increasing elements for skewed discrete samples
        arr = sorted(set(raw[i] + i for i in range(len(raw))))
    m = len(arr)

    def interp_probes(target: int) -> int:
        lo, hi = 0, m - 1
        probes = 0
        while lo <= hi and arr[lo] <= target <= arr[hi]:
            probes += 1
            if lo == hi:
                break
            denom = arr[hi] - arr[lo]
            if denom == 0:
                break
            pos = lo + ((target - arr[lo]) * (hi - lo)) // denom
            if pos < lo:
                pos = lo
            elif pos > hi:
                pos = hi
            if arr[pos] == target:
                return probes
            if arr[pos] < target:
                lo = pos + 1
            else:
                hi = pos - 1
        return probes

    def binary_probes(target: int) -> int:
        lo, hi = 0, m - 1
        probes = 0
        while lo <= hi:
            probes += 1
            mid = (lo + hi) // 2
            if arr[mid] == target:
                return probes
            if arr[mid] < target:
                lo = mid + 1
            else:
                hi = mid - 1
        return probes

    sample_indices = [rng.randrange(m) for _ in range(min(45, m))]
    # Bias upper tail slightly on exponential to show degradation clearly
    if dist_name == "exponential":
        sample_indices = [int(m * 0.75) + rng.randrange(max(1, m // 4)) for _ in range(min(45, m))]

    interp_counts = [interp_probes(arr[idx]) for idx in sample_indices]
    binary_counts = [binary_probes(arr[idx]) for idx in sample_indices]

    gaps = [arr[i + 1] - arr[i] for i in range(m - 1)]
    mean_gap = sum(gaps) / max(1, len(gaps))
    max_gap = max(gaps) if gaps else 0
    skew_ratio = round(max_gap / max(1e-9, mean_gap), 2)

    return {
        "algorithm": "Interpolation Search vs. Binary Search",
        "distribution": dist_name,
        "n_effective": m,
        "param": param,
        "primary_metric_label": "Avg Probes (Interpolation)",
        "primary_metric": round(sum(interp_counts) / len(interp_counts), 2),
        "baseline_metric_label": "Avg Probes (Binary Search)",
        "baseline_metric": round(sum(binary_counts) / len(binary_counts), 2),
        "worst_observed": max(interp_counts),
        "theoretical_bound": "O(log log n)" if dist_name == "uniform" else ("O(n) under exponential skew" if dist_name == "exponential" else "O(log n / H_density)"),
        "distribution_diagnostic": f"Max/Mean Gap Ratio = {skew_ratio}x",
        "bars": [
            {"label": "Interpolation (Avg)", "value": round(sum(interp_counts) / len(interp_counts), 2)},
            {"label": "Interpolation (Max)", "value": max(interp_counts)},
            {"label": "Binary Search (Avg)", "value": round(sum(binary_counts) / len(binary_counts), 2)},
        ],
    }


def simulate_quicksort(dist_name: str, n: int, param: float, rng: random.Random) -> dict:
    """Compare Standard Deterministic Quicksort (first/last pivot) vs 3-Way Randomized Quicksort."""
    arr = generate_distribution(dist_name, n, param, rng)

    # Iterative deterministic last-element Quicksort (captures O(n^2) on sorted/low-disorder & high-dup)
    def det_quicksort_comparisons(data: list[int]) -> int:
        a = list(data)
        comps = 0
        stack = [(0, len(a) - 1)]
        while stack:
            lo, hi = stack.pop()
            if lo >= hi:
                continue
            pivot = a[hi]
            i = lo - 1
            for j in range(lo, hi):
                comps += 1
                if a[j] <= pivot:
                    i += 1
                    a[i], a[j] = a[j], a[i]
            a[i + 1], a[hi] = a[hi], a[i + 1]
            p = i + 1
            # Push larger partition first to bound stack
            if p - 1 - lo > hi - (p + 1):
                stack.append((lo, p - 1))
                stack.append((p + 1, hi))
            else:
                stack.append((p + 1, hi))
                stack.append((lo, p - 1))
        return comps

    # 3-Way Randomized Quicksort (exploits low entropy / high duplicate density)
    def three_way_quicksort_comparisons(data: list[int]) -> int:
        a = list(data)
        comps = 0
        stack = [(0, len(a) - 1)]
        while stack:
            lo, hi = stack.pop()
            if lo >= hi:
                continue
            p_idx = rng.randint(lo, hi)
            a[lo], a[p_idx] = a[p_idx], a[lo]
            pivot = a[lo]
            lt, i, gt = lo, lo + 1, hi
            while i <= gt:
                comps += 1
                if a[i] < pivot:
                    a[lt], a[i] = a[i], a[lt]
                    lt += 1
                    i += 1
                elif a[i] > pivot:
                    comps += 1
                    a[i], a[gt] = a[gt], a[i]
                    gt -= 1
                else:
                    comps += 1
                    i += 1
            stack.append((lo, lt - 1))
            stack.append((gt + 1, hi))
        return comps

    det_comps = det_quicksort_comparisons(arr)
    way3_comps = three_way_quicksort_comparisons(arr)
    unique_ratio = round(len(set(arr)) / max(1, len(arr)), 3)

    # Shannon entropy estimate
    counts = {}
    for x in arr:
        counts[x] = counts.get(x, 0) + 1
    entropy = -sum((c / len(arr)) * math.log2(c / len(arr)) for c in counts.values())

    return {
        "algorithm": "Deterministic Quicksort vs. Entropy-Aware 3-Way Quicksort",
        "distribution": dist_name,
        "n_effective": len(arr),
        "param": param,
        "primary_metric_label": "Det. Quicksort Comparisons",
        "primary_metric": det_comps,
        "baseline_metric_label": "3-Way Quicksort Comparisons",
        "baseline_metric": way3_comps,
        "worst_observed": det_comps,
        "theoretical_bound": "O(n * H(X))" if dist_name == "zipf" else ("Theta(n^2) if pre-sorted" if dist_name == "nearly_sorted" else "1.39 n log2 n"),
        "distribution_diagnostic": f"Entropy H(X) = {entropy:.2f} bits | Unique Ratio = {unique_ratio}",
        "bars": [
            {"label": "Deterministic QSort", "value": det_comps},
            {"label": "3-Way Rand QSort", "value": way3_comps},
            {"label": "n * log2(n) Reference", "value": round(len(arr) * math.log2(max(2, len(arr))))},
        ],
    }


def simulate_hashing(dist_name: str, n: int, param: float, rng: random.Random) -> dict:
    """Measure Bucket/Hash Load imbalance under naive range-bucket vs universal multiplicative hashing."""
    arr = generate_distribution(dist_name, n, param, rng)
    m = max(16, n)
    lo, hi = min(arr), max(arr)
    span = max(1, hi - lo)

    # Order-preserving range bucketing over nominal keyspace [0, n * 20]
    # (sensitive to clustering/skew around mean or small values)
    domain_max = max(hi, len(arr) * 20)
    range_buckets = [0] * m
    for x in arr:
        idx = min(m - 1, max(0, (x * m) // (domain_max + 1)))
        range_buckets[idx] += 1

    # Universal multiplicative hashing (decorrelates input clustering)
    a_mult = 2654435761
    univ_buckets = [0] * m
    for x in arr:
        idx = ((x * a_mult) & 0xFFFFFFFF) % m
        univ_buckets[idx] += 1

    return {
        "algorithm": "Range Bucketing vs. Universal Hashing",
        "distribution": dist_name,
        "n_effective": len(arr),
        "param": param,
        "primary_metric_label": "Max Bucket Load (Range)",
        "primary_metric": max(range_buckets),
        "baseline_metric_label": "Max Bucket Load (Universal)",
        "baseline_metric": max(univ_buckets),
        "worst_observed": max(range_buckets),
        "theoretical_bound": "O(log n / log log n) uniform vs. O(n) clustered",
        "distribution_diagnostic": f"Range Empty Buckets = {range_buckets.count(0)}/{m}",
        "bars": [
            {"label": "Max Load (Range Bucket)", "value": max(range_buckets)},
            {"label": "Max Load (Universal Hash)", "value": max(univ_buckets)},
            {"label": "Ideal Mean Load (n/m)", "value": round(len(arr) / m, 2)},
        ],
    }


def run_simulation(algorithm: str, distribution: str, n: int, param: float, seed: int = 42) -> dict:
    """Dispatch simulation request safely with bounded input size for fast serverless response."""
    n_clamped = max(32, min(int(n), 1200))
    rng = random.Random(seed)
    if algorithm == "interpolation_search":
        return simulate_interpolation_search(distribution, n_clamped, param, rng)
    if algorithm == "quicksort":
        return simulate_quicksort(distribution, n_clamped, param, rng)
    if algorithm == "hashing":
        return simulate_hashing(distribution, n_clamped, param, rng)
    return simulate_interpolation_search(distribution, n_clamped, param, rng)


class handler(BaseHTTPRequestHandler):
    def _send_json(self, payload: dict, status: int = 200) -> None:
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        parsed = urlparse(self.path)
        qs = parse_qs(parsed.query)
        algorithm = qs.get("algorithm", ["interpolation_search"])[0]
        distribution = qs.get("distribution", ["uniform"])[0]
        try:
            n = int(qs.get("n", ["400"])[0])
        except ValueError:
            n = 400
        try:
            param = float(qs.get("param", ["1.5"])[0])
            if not math.isfinite(param):
                param = 1.5
        except ValueError:
            param = 1.5
        try:
            seed = int(qs.get("seed", ["42"])[0])
        except ValueError:
            seed = 42

        result = run_simulation(algorithm, distribution, n, param, seed)
        result["runtime"] = "Python Serverless Engine (Vercel)"
        self._send_json(result)
