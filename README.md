# PARAMETRIA

**Research Topic:** *Why the Parameters of Input Distributions Need Be Taken Into Account for a More Precise Evaluation of Complexity for Certain Algorithms*

> **Parametria** is an Oxford-themed academic research portal and hybrid web application (static HTML/CSS/JavaScript + Python Serverless Web App) ready for one-click deployment on **Vercel**—with no batch files required.

---

## Thesis in a Glimpse

Classical algorithm analysis usually collapses performance into a single-variable function of input size $n$:
- **Worst-Case $W(n)$** assumes an adversary picks the single hardest input of size $n$.
- **Naive Average-Case $A_U(n)$** silently assumes every input permutation or key is drawn uniformly at random.

**Parametria's Core Argument:**  
For *distribution-sensitive algorithms*—such as **Interpolation Search**, **Quicksort / 3-Way Quicksort**, **Timsort**, **Bucket Sort / Order-Preserving Hashing**, **the Simplex Method**, and **Entropy Coding**—runtime complexity is not a scalar function $T(n)$, but a **parametric surface** $T_A(n; \theta)$ governed by the input distribution's parameters $\theta$:

1. **Density Ratio ($\rho = p_{\max}/p_{\min}$) & Growth Rate ($r$):** Separates $\Theta(\log \log n)$ Interpolation Search on uniform data from $\Theta(n)$ collapse on exponentially skewed keys.
2. **Shannon Empirical Entropy ($H(X)$) & Zipf Skew ($\alpha$):** Collapses sorting complexity in 3-Way Quicksort from $\Theta(n \log n)$ down to $O(n \cdot (1 + H(X))) \to O(n)$ when duplicate skew is high ($\alpha > 1$).
3. **Inversion Count ($I$) & Natural Runs ($r$):** Explains why Timsort achieves $O(n + n \log(I/n + 1)) \approx O(n)$ on nearly-sorted real-world telemetry.
4. **Cluster Variance ($\sigma^2$):** Shows how tight Gaussian clustering collapses order-preserving range bucketing into $O(n^2)$ pile-ups.
5. **Smoothed Perturbation Variance ($\sigma_{\text{smooth}}$):** Explains Spielman & Teng's resolution of the Simplex Method paradox—turning $O(2^n)$ Klee–Minty worst-cases into $O(\text{poly}(n, d, 1/\sigma))$ under tiny realistic noise.

---

## What Is Explained on This Website

| Website Section | Technology | Contents |
| :--- | :--- | :--- |
| **Synopsis** | Static HTML / CSS / JS (`index.html`) | Executive abstract, the dual blind spots of Worst-Case vs. Uniform Average-Case, and a comparative Complexity Collapse Matrix. |
| **Full Thesis** | Static HTML / CSS / JS (`index.html`) | Complete 6-chapter Oxford monograph covering epistemological foundations, parameter taxonomy, Yao/Smoothed extensions, formal theorems, hybrid algorithm engineering, and academic bibliography. |
| **Solution & Scenarios** | HTML / CSS / JS + Python (`/api/simulate`) | Direct 4-point answer to the research question, **5 detailed real-world scenarios** (Financial Telemetry, E-Commerce Streams, Geo-Spatial Bucketing, Airline Simplex LP, Genomics/CDN), and an interactive Distributional Complexity Simulator. |
| **Pros & Cons (Important Tab)** | Static HTML / CSS / JS (`index.html`) | Dedicated critical evaluation comparing **6 Pros** (predictive precision, hybrid switching, tighter bounds) against **6 Cons** (loss of worst-case HashDoS security, distribution drift, estimation overhead, intractability), plus a Paradigm Decision Matrix. |
| **Video Lectures (Python App)** | **Python Web App** (`api/lectures.py` at `/lectures`) | Server-rendered Oxford Video Lecture Theatre hosting official free full-course university YouTube lectures (**Stanford CS264 Beyond Worst-Case Analysis** playlist and **MIT OpenCourseWare 6.046J / 6.006** lectures on Quicksort, Universal Hashing, Chaining &amp; Asymptotics) paired with live Python `/api/simulate` experiments. |

---

## Project Architecture (Vercel-Ready)

```text
├── index.html          # Main Oxford Research Portal (Synopsis, Thesis, Scenarios, Pros & Cons)
├── css/oxford.css      # University of Oxford Navy, Parchment & Gold stylesheet
├── js/app.js           # Tab controller & dual-engine simulator (Python API + JS fallback)
├── api/
│   ├── lectures.py     # Python serverless web page serving /lectures with embedded YouTube videos
│   └── simulate.py     # Python serverless JSON API running live distributional benchmarks
├── vercel.json         # Clean rewrites (/lectures -> /api/lectures)
├── requirements.txt    # Zero external pip dependencies (Python standard library only)
└── README.md           # This thesis-in-a-glimpse guide
```

---

## Deploying to Vercel (No Batch File Needed)

1. Push this directory to GitHub, GitLab, or Bitbucket—or deploy directly with the Vercel CLI (`vercel`).
2. Vercel automatically serves `index.html`, `css/oxford.css`, and `js/app.js` as static assets, compiles `api/lectures.py` and `api/simulate.py` as Python Serverless Functions, and applies `vercel.json` so `/lectures` loads the Python Video Lecture Hall seamlessly.
