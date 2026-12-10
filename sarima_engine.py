"""
Mesin SARIMA (p,d,q)(P,D,Q)[s] - estimasi Conditional Sum of Squares (CSS).
Rekursi yang dipakai SAMA PERSIS dengan rumus pada file Excel perhitungan manual,
sehingga hasil aplikasi = hasil Excel.

Notasi (konvensi Box-Jenkins):
  Phi(B) phi(B) (1-B)^d (1-B^s)^D y_t = c + theta(B) Theta(B^s) e_t
  w_t = (1-B)^d (1-B^s)^D y_t
  e_t = sum_k a_k (w_{t-k} - mu) - sum_k m_k e_{t-k}      (a_0 = m_0 = 1)
"""
from __future__ import annotations
import itertools, warnings
from dataclasses import dataclass, field
import numpy as np
from scipy.optimize import least_squares

# ---------------------------------------------------------------- polinomial
def _pmul(a, b):
    out = np.zeros(len(a) + len(b) - 1)
    for i, x in enumerate(a):
        out[i:i + len(b)] += x * np.asarray(b)
    return out

def _poly(coefs, lag):
    """ 1 + c1 B^lag + c2 B^(2 lag) + ... """
    out = np.zeros(len(coefs) * lag + 1); out[0] = 1.0
    for i, c in enumerate(coefs, 1):
        out[i * lag] = c
    return out

def diff_poly(d, D, s):
    p = np.array([1.0])
    for _ in range(d): p = _pmul(p, [1.0, -1.0])
    for _ in range(D):
        q = np.zeros(s + 1); q[0] = 1; q[s] = -1
        p = _pmul(p, q)
    return p

@dataclass
class Spec:
    p: int = 0; d: int = 0; q: int = 0
    P: int = 0; D: int = 0; Q: int = 0
    s: int = 12
    @property
    def has_mean(self): return self.d + self.D == 0
    @property
    def n_par(self): return self.p + self.q + self.P + self.Q + (1 if self.has_mean else 0)
    def label(self):
        return f"SARIMA({self.p},{self.d},{self.q})({self.P},{self.D},{self.Q})[{self.s}]"

def split_params(spec: Spec, th):
    th = np.asarray(th, float); i = 0
    mu = 0.0
    if spec.has_mean: mu = th[0]; i = 1
    phi = th[i:i + spec.p]; i += spec.p
    the = th[i:i + spec.q]; i += spec.q
    Phi = th[i:i + spec.P]; i += spec.P
    Th = th[i:i + spec.Q]
    return mu, phi, the, Phi, Th

def combined_polys(spec, th):
    """A(B)=phi(B)Phi(B^s) ; M(B)=theta(B)Theta(B^s)  (a_0=m_0=1)"""
    mu, phi, the, Phi, Th = split_params(spec, th)
    A = _pmul(_poly(-phi, 1), _poly(-Phi, spec.s))
    M = _pmul(_poly(the, 1), _poly(Th, spec.s))
    return mu, A, M

def difference(y, spec):
    dp = diff_poly(spec.d, spec.D, spec.s)
    n_lost = len(dp) - 1
    w = np.full(len(y), np.nan)
    for t in range(n_lost, len(y)):
        w[t] = sum(dp[k] * y[t - k] for k in range(len(dp)))
    return w, dp, n_lost

# ---------------------------------------------------------------- residual CSS
def residuals(y, spec, th):
    mu, A, M = combined_polys(spec, th)
    w, dp, t0 = difference(np.asarray(y, float), spec)
    pa = len(A) - 1
    start = t0 + pa
    e = np.zeros(len(y))
    for t in range(start, len(y)):
        v = sum(A[k] * (w[t - k] - mu) for k in range(pa + 1))
        v -= sum(M[k] * e[t - k] for k in range(1, len(M)) if t - k >= 0)
        e[t] = v
    return e, w, start

def fit(y, spec: Spec, x0=None):
    y = np.asarray(y, float)
    k = spec.n_par
    scale = np.std(y)
    if k == 0:
        th = np.array([])
    else:
        lo = np.full(k, -0.999); hi = np.full(k, 0.999)
        x_init = np.zeros(k) if x0 is None else np.asarray(x0, float)
        # mean parameter (jika ada) tidak dibatasi
        if spec.has_mean:
            lo[0], hi[0] = -np.inf, np.inf
            x_init = x_init.copy(); x_init[0] = np.mean(y) if x0 is None else x_init[0]
        def f(th):
            e, _, st = residuals(y, spec, th)
            return e[st:] / scale
        best = None
        for init in (x_init, np.where(np.arange(k) == 0, x_init, 0.1)):
            try:
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore")
                    r = least_squares(f, init, bounds=(lo, hi), method="trf")
                if best is None or r.cost < best.cost: best = r
            except Exception:
                pass
        th = best.x
    e, w, st = residuals(y, spec, th)
    sse = float(np.sum(e[st:] ** 2))
    n_eff = len(y) - st
    sigma2 = sse / max(n_eff - k, 1)
    return Model(spec=spec, theta=th, sse=sse, n_eff=n_eff, sigma2=sigma2, start=st, e=e, w=w)

@dataclass
class Model:
    spec: Spec
    theta: np.ndarray
    sse: float
    n_eff: int
    sigma2: float
    start: int
    e: np.ndarray = field(repr=False)
    w: np.ndarray = field(repr=False)

    # ------------- prediksi satu langkah (data latih)
    def fitted(self, y):
        y = np.asarray(y, float)
        dp = diff_poly(self.spec.d, self.spec.D, self.spec.s)
        out = np.full(len(y), np.nan)
        for t in range(self.start, len(y)):
            w_hat = self.w[t] - self.e[t]
            out[t] = w_hat - sum(dp[k] * y[t - k] for k in range(1, len(dp)))
        return out

    # ------------- ramalan multi-langkah dari akhir y
    def forecast(self, y, h):
        y = list(np.asarray(y, float)); n = len(y)
        mu, A, M = combined_polys(self.spec, self.theta)
        dp = diff_poly(self.spec.d, self.spec.D, self.spec.s)
        w = list(self.w[:n]); e = list(self.e[:n])
        out = []
        for _ in range(h):
            t = len(y)
            w_hat = mu - sum(A[k] * (w[t - k] - mu) for k in range(1, len(A)))
            w_hat += sum(M[k] * e[t - k] for k in range(1, len(M)) if t - k >= 0)
            y_hat = w_hat - sum(dp[k] * y[t - k] for k in range(1, len(dp)))
            w.append(w_hat); e.append(0.0); y.append(y_hat); out.append(y_hat)
        return np.array(out)

    def forecast_se(self, h):
        _, A, M = combined_polys(self.spec, self.theta)
        dp = diff_poly(self.spec.d, self.spec.D, self.spec.s)
        full = _pmul(A, dp)               # phi_full(B)
        psi = np.zeros(h); 
        for j in range(h):
            v = M[j] if j < len(M) else 0.0
            v -= sum(full[k] * psi[j - k] for k in range(1, min(j, len(full) - 1) + 1))
            psi[j] = v if j > 0 else 1.0
        return np.sqrt(self.sigma2 * np.cumsum(psi ** 2))

# ---------------------------------------------------------------- metrik
def metrics(actual, pred):
    a = np.asarray(actual, float); f = np.asarray(pred, float)
    err = a - f
    mae = np.mean(np.abs(err)); mse = np.mean(err ** 2); rmse = np.sqrt(mse)
    mape = np.mean(np.abs(err / a)) * 100
    ss_tot = np.sum((a - a.mean()) ** 2)
    r2 = 1 - np.sum(err ** 2) / ss_tot if ss_tot > 0 else np.nan
    return dict(MAE=mae, MSE=mse, RMSE=rmse, MAPE=mape, R2=r2)

def mape_category(m):
    if m < 10: return "Sangat baik (< 10%)"
    if m < 20: return "Baik (10–20%)"
    if m < 50: return "Cukup / wajar (20–50%)"
    return "Kurang akurat (> 50%)"

def ljung_box(res, lags=12, n_par=0):
    from scipy.stats import chi2
    r = np.asarray(res, float); n = len(r); r = r - r.mean()
    den = np.sum(r ** 2)
    acf = np.array([np.sum(r[k:] * r[:-k]) / den for k in range(1, lags + 1)])
    Q = n * (n + 2) * np.sum(acf ** 2 / (n - np.arange(1, lags + 1)))
    dof = max(lags - n_par, 1)
    return Q, 1 - chi2.cdf(Q, dof)

def acf(x, nlags=24):
    x = np.asarray(x, float); x = x[~np.isnan(x)]; x = x - x.mean()
    den = np.sum(x ** 2)
    return np.array([np.sum(x[k:] * x[:len(x) - k]) / den for k in range(1, nlags + 1)])

# ---------------------------------------------------------------- grid search
def grid_search(y, splits=(0.7, 0.75, 0.8, 0.85, 0.9), max_p=2, max_q=2, max_P=1, max_Q=1,
                ds=(0, 1), Ds=(0, 1), s=12, progress=None):
    y = np.asarray(y, float); rows = []
    combos = [c for c in itertools.product(range(max_p + 1), ds, range(max_q + 1),
                                           range(max_P + 1), Ds, range(max_Q + 1))
              if not (c[4] == 1 and c[3] + c[5] == 0)]
    total = len(combos) * len(splits); done = 0
    for sp in splits:
        n = int(round(len(y) * sp)); tr, te = y[:n], y[n:]
        for p, d, q, P, D, Q in combos:
            spec = Spec(p, d, q, P, D, Q, s)
            done += 1
            if progress: progress(done / total)
            try:
                m = fit(tr, spec)
                f = m.forecast(tr, len(te))
                mm = metrics(te, f)
                lb = ljung_box(m.e[m.start:], 12, spec.n_par)[1]
                rows.append(dict(split=sp, n_train=n, spec=spec, label=spec.label(),
                                 MAPE=mm["MAPE"], RMSE=mm["RMSE"], MAE=mm["MAE"], lb_p=lb,
                                 theta=m.theta))
            except Exception:
                continue
    rows.sort(key=lambda r: r["MAPE"])
    return rows
