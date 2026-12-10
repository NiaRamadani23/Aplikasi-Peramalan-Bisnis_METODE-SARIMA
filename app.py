# -*- coding: utf-8 -*-
"""SARIMA Forecast Studio – Ekspor Karet ke Meksiko  (Streamlit)"""
import io, os, itertools
import numpy as np, pandas as pd
import plotly.graph_objects as go
import streamlit as st
import sarima_engine as se

# ------------------------------------------------------------------ konfigurasi
st.set_page_config(page_title="SARIMA Forecast Studio", page_icon="◐", layout="wide",
                   initial_sidebar_state="expanded")

INK, MUTED, TEAL, CORAL, MINT, LINE = "#16302D", "#6F7F7D", "#136765", "#E4572E", "#EAF6F1", "#E7ECEA"
BULAN = ["Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli", "Agustus",
         "September", "Oktober", "November", "Desember"]
HERE = os.path.dirname(os.path.abspath(__file__))

st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=DM+Mono:wght@400;500&display=swap');
html, body, [class*="css"], .stApp {{ font-family: 'DM Sans', system-ui, sans-serif; color:{INK}; }}
.stApp {{ background:#FBFCFB; }}
#MainMenu, footer, header[data-testid="stHeader"] {{ visibility:hidden; height:0; }}
.block-container {{ padding-top:2.2rem; padding-bottom:4rem; max-width:1180px; }}
section[data-testid="stSidebar"] {{ background:#FFFFFF; border-right:1px solid {LINE}; }}
section[data-testid="stSidebar"] .block-container {{ padding-top:1.6rem; }}
h1,h2,h3 {{ letter-spacing:-0.02em; color:{INK}; }}
.eyebrow {{ font-size:.72rem; letter-spacing:.16em; text-transform:uppercase; color:{TEAL}; font-weight:600; }}
.hero-title {{ font-size:2.35rem; font-weight:700; line-height:1.1; margin:.25rem 0 .5rem 0; letter-spacing:-0.03em; }}
.hero-sub {{ color:{MUTED}; font-size:1rem; max-width:640px; }}
.sec {{ font-size:.72rem; letter-spacing:.14em; text-transform:uppercase; color:{MUTED}; font-weight:600; margin:2rem 0 .6rem 0; }}
.card {{ background:#fff; border:1px solid {LINE}; border-radius:16px; padding:1.05rem 1.2rem; height:100%; }}
.card .lbl {{ font-size:.74rem; color:{MUTED}; font-weight:500; letter-spacing:.02em; }}
.card .val {{ font-size:1.75rem; font-weight:700; letter-spacing:-0.02em; margin-top:.15rem; font-variant-numeric: tabular-nums; }}
.card .sub {{ font-size:.76rem; color:{MUTED}; margin-top:.1rem; }}
.pill {{ display:inline-block; padding:.18rem .65rem; border-radius:999px; font-size:.74rem; font-weight:600; }}
.pill.good {{ background:#E3F5EA; color:#146C3A; }} .pill.ok {{ background:#FFF2D6; color:#8A5A00; }}
.pill.bad {{ background:#FDE5DE; color:#A3321A; }} .pill.info {{ background:{MINT}; color:{TEAL}; }}
.note {{ background:{MINT}; border-radius:12px; padding:.8rem 1rem; font-size:.88rem; color:{INK}; }}
.eq {{ font-family:'DM Mono', monospace; font-size:.86rem; background:#F4F7F6; border-radius:10px; padding:.7rem .9rem; color:{INK}; }}
div[data-testid="stTabs"] button {{ font-weight:600; font-size:.92rem; }}
div[data-testid="stTabs"] button[aria-selected="true"] {{ color:{TEAL}; }}
.stButton > button, .stDownloadButton > button {{ border-radius:10px; border:1px solid {TEAL}; background:{TEAL}; color:white; font-weight:600; }}
.stButton > button:hover, .stDownloadButton > button:hover {{ background:#0E504F; border-color:#0E504F; color:white; }}
[data-testid="stSidebar"] label, [data-testid="stSidebar"] p {{ font-size:.86rem; }}
</style>""", unsafe_allow_html=True)

# ------------------------------------------------------------------ data
def build_index(df_in):
    """Terima DataFrame bebas, kembalikan Series bulanan (index = awal bulan)."""
    df = df_in.copy(); df.columns = [str(c).strip() for c in df.columns]
    low = {c.lower(): c for c in df.columns}
    num_cols = [c for c in df.columns if pd.api.types.is_numeric_dtype(df[c]) and c.lower() not in ("tahun", "year", "no")]
    if not num_cols: raise ValueError("Tidak ditemukan kolom angka (volume).")
    vcol = next((low[k] for k in low if any(w in k for w in ("volume", "nilai", "jumlah", "value", "kunjungan", "y"))
                 and low[k] in num_cols), num_cols[-1])
    if "tahun" in low and "bulan" in low:
        yr = df[low["tahun"]].ffill().astype(int)
        mo = df[low["bulan"]].astype(str).str.strip().str.capitalize().map(
            {b: i + 1 for i, b in enumerate(BULAN)} | {b[:3]: i + 1 for i, b in enumerate(BULAN)})
        idx = pd.to_datetime(dict(year=yr, month=mo, day=1))
    else:
        dcol = next((c for c in df.columns if "date" in c.lower() or "tanggal" in c.lower() or "periode" in c.lower()), None)
        if dcol is None: raise ValueError("Butuh kolom 'Tahun' + 'Bulan' atau kolom tanggal.")
        idx = pd.to_datetime(df[dcol]).dt.to_period("M").dt.to_timestamp()
    s = pd.Series(df[vcol].astype(float).values, index=idx).dropna().sort_index()
    return s[~s.index.duplicated()]

@st.cache_data(show_spinner=False)
def load_default():
    p = os.path.join(HERE, "data_karet_meksiko.csv")
    return build_index(pd.read_csv(p))

# ------------------------------------------------------------------ model (cache)
@st.cache_data(show_spinner=False)
def run_eval(y_tuple, spec_t, n_train, horizon):
    y = np.array(y_tuple, float); spec = se.Spec(*spec_t)
    tr, te = y[:n_train], y[n_train:]
    m = se.fit(tr, spec)
    fit_tr = m.fitted(tr)
    fc_te = m.forecast(tr, len(te)) if len(te) else np.array([])
    m_all = se.fit(y, spec)
    fc_fut = m_all.forecast(y, horizon); se_fut = m_all.forecast_se(horizon)
    return dict(theta=m.theta, sse=m.sse, n_eff=m.n_eff, sigma2=m.sigma2, start=m.start, e=m.e,
                fit_tr=fit_tr, fc_te=fc_te, fc_fut=fc_fut, se_fut=se_fut, theta_all=m_all.theta,
                sigma_all=np.sqrt(m_all.sigma2))

@st.cache_data(show_spinner=False)
def run_grid(y_tuple, split, max_p, max_q, max_P, max_Q, ds, Ds):
    y = np.array(y_tuple, float)
    return se.grid_search(y, splits=(split,), max_p=max_p, max_q=max_q, max_P=max_P, max_Q=max_Q, ds=ds, Ds=Ds)

# ------------------------------------------------------------------ sidebar
with st.sidebar:
    st.markdown(f"<div class='eyebrow'>Peramalan Bisnis</div><div style='font-size:1.25rem;font-weight:700;margin-bottom:1rem'>SARIMA Studio</div>", unsafe_allow_html=True)
    st.markdown("**Data**")
    src = st.radio("Sumber data", ["Data bawaan (karet → Meksiko)", "Unggah CSV / Excel", "Input manual"], label_visibility="collapsed")
    series = None
    try:
        if src.startswith("Data bawaan"):
            series = load_default()
        elif src.startswith("Unggah"):
            up = st.file_uploader("Kolom: Tahun, Bulan, Volume — atau Tanggal, Nilai", type=["csv", "xlsx", "xls"])
            if up is not None:
                df_up = pd.read_csv(up) if up.name.lower().endswith(".csv") else pd.read_excel(up, header=None)
                if not up.name.lower().endswith(".csv"):      # cari baris header
                    hdr = next((i for i in range(min(8, len(df_up))) if any(str(v).strip().lower() in ("tahun", "bulan", "tanggal", "date") for v in df_up.iloc[i].values)), 0)
                    df_up.columns = df_up.iloc[hdr].astype(str); df_up = df_up.iloc[hdr + 1:].reset_index(drop=True)
                    for c in df_up.columns:
                        conv = pd.to_numeric(df_up[c], errors="coerce")
                        if conv.notna().sum() > 0.8 * len(df_up): df_up[c] = conv
                series = build_index(df_up)
        else:
            start = st.date_input("Bulan pertama", pd.Timestamp("2021-01-01"))
            txt = st.text_area("Nilai (satu per baris atau pisahkan koma)", "120\n135\n128\n150\n160\n155\n170\n180\n175\n190\n200\n210\n"
                               "130\n145\n140\n160\n172\n168\n185\n195\n190\n205\n215\n228\n140\n155\n150\n172\n185\n180\n198\n208\n204\n220\n232\n245", height=130)
            vals = [float(v) for v in txt.replace(",", "\n").split() if v.strip()]
            series = pd.Series(vals, index=pd.date_range(pd.Timestamp(start).replace(day=1), periods=len(vals), freq="MS"))
    except Exception as ex:
        st.error(f"Gagal membaca data: {ex}")
    if series is None or len(series) < 30:
        st.info("Butuh minimal 30 observasi bulanan."); st.stop()

    st.markdown("---"); st.markdown("**Skenario data**")
    split_lbl = st.select_slider("Data latih : data uji", ["70:30", "75:25", "80:20", "85:15", "90:10"], value="90:10")
    st.markdown("---"); st.markdown("**Parameter SARIMA** (p,d,q)(P,D,Q)[s]")
    c1, c2, c3 = st.columns(3)
    p = c1.number_input("p", 0, 5, 0); d = c2.number_input("d", 0, 2, 1); q = c3.number_input("q", 0, 5, 2)
    c4, c5, c6 = st.columns(3)
    P = c4.number_input("P", 0, 2, 1); D = c5.number_input("D", 0, 1, 0); Q = c6.number_input("Q", 0, 2, 0)
    s_per = st.number_input("Periode musiman (s)", 2, 24, 12)
    horizon = st.slider("Bulan diramalkan", 3, 24, 6)
    st.caption("Model rekomendasi untuk data bawaan: (0,1,2)(1,0,0)[12] pada skenario 90:10.")

# ------------------------------------------------------------------ hitung
y = series.values.astype(float); N = len(y)
n_train = int(round(N * int(split_lbl.split(":")[0]) / 100)); n_test = N - n_train
spec = se.Spec(int(p), int(d), int(q), int(P), int(D), int(Q), int(s_per))
if n_train - (spec.d + spec.D * spec.s + spec.p + spec.s * spec.P) < 15:
    st.warning("Data latih terlalu pendek untuk orde ini. Kurangi orde atau gunakan skenario dengan data latih lebih banyak."); st.stop()
res = run_eval(tuple(y), (spec.p, spec.d, spec.q, spec.P, spec.D, spec.Q, spec.s), n_train, horizon)
idx = series.index; fut_idx = pd.date_range(idx[-1] + pd.offsets.MonthBegin(1), periods=horizon, freq="MS")
fit_ok = ~np.isnan(res["fit_tr"])
m_tr = se.metrics(y[:n_train][fit_ok], res["fit_tr"][fit_ok])
m_te = se.metrics(y[n_train:], res["fc_te"]) if n_test else None
lb_Q, lb_p = se.ljung_box(res["e"][res["start"]:n_train], 12, spec.n_par)

def fmt(v, dec=0): return f"{v:,.{dec}f}".replace(",", "X").replace(".", ",").replace("X", ".")
def kg(v): return fmt(v / 1e6, 2) + " jt"

# ------------------------------------------------------------------ header
st.markdown(f"""<div class='eyebrow'>Time-series analytics · Ekspor komoditas</div>
<div class='hero-title'>SARIMA Forecast Studio</div>
<div class='hero-sub'>Eksplorasi parameter, evaluasi akurasi, dan proyeksi volume ekspor karet ke Meksiko dalam satu halaman. {N} observasi · {idx[0]:%b %Y} – {idx[-1]:%b %Y}.</div>""", unsafe_allow_html=True)

def layout(fig, h=380):
    fig.update_layout(height=h, margin=dict(l=8, r=8, t=10, b=8), paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                      font=dict(family="DM Sans", color=INK, size=12), hovermode="x unified",
                      legend=dict(orientation="h", y=1.08, x=0, bgcolor="rgba(0,0,0,0)"),
                      xaxis=dict(showgrid=False, linecolor=LINE), yaxis=dict(gridcolor=LINE, zeroline=False, tickformat=",.0f"))
    return fig

tabs = st.tabs(["Ringkasan", "Peramalan", "Diagnostik", "Seleksi model", "Data"])

# ------------------------------------------------------------------ TAB 1
with tabs[0]:
    st.markdown("<div class='sec'>Konfigurasi aktif</div>", unsafe_allow_html=True)
    k = st.columns(4)
    for col, (l, v, sb) in zip(k, [("Model", spec.label().replace("SARIMA", "SARIMA "), f"{spec.n_par} parameter"),
                                   ("Skenario", split_lbl, "latih : uji"), ("Data latih", f"{n_train}", "observasi"), ("Data uji", f"{n_test}", "observasi")]):
        col.markdown(f"<div class='card'><div class='lbl'>{l}</div><div class='val' style='font-size:{'1.15rem' if l=='Model' else '1.75rem'};padding-top:{'.5rem' if l=='Model' else '0'}'>{v}</div><div class='sub'>{sb}</div></div>", unsafe_allow_html=True)

    st.markdown("<div class='sec'>Performa model</div>", unsafe_allow_html=True)
    if m_te:
        cat = se.mape_category(m_te["MAPE"]); cls = "good" if m_te["MAPE"] < 10 else "ok" if m_te["MAPE"] < 20 else "bad"
        g = st.columns(5)
        cards = [("MAPE uji", f"{fmt(m_te['MAPE'],2)}%", f"<span class='pill {cls}'>{cat}</span>"),
                 ("RMSE uji", kg(m_te["RMSE"]), "kg"), ("MAE uji", kg(m_te["MAE"]), "kg"),
                 ("R² uji", fmt(m_te["R2"], 3), "koef. determinasi"), ("MAPE latih", f"{fmt(m_tr['MAPE'],2)}%", "prediksi 1-langkah")]
        for col, (l, v, sb) in zip(g, cards):
            col.markdown(f"<div class='card'><div class='lbl'>{l}</div><div class='val'>{v}</div><div class='sub'>{sb}</div></div>", unsafe_allow_html=True)
        if m_te["MAPE"] >= 10:
            st.markdown("<div class='note' style='margin-top:.8rem'>MAPE di bawah 10% menandakan akurasi sangat baik. Coba skenario atau orde lain pada tab <b>Seleksi model</b>.</div>", unsafe_allow_html=True)
        if m_tr["MAPE"] > 2 * m_te["MAPE"] and m_te["MAPE"] < 10:
            st.markdown(f"<div class='note' style='margin-top:.8rem'>Perhatikan: MAPE latih ({fmt(m_tr['MAPE'],1)}%) jauh lebih besar daripada MAPE uji. Periode uji relatif tenang dibanding data latih, sehingga hasil uji bisa terlihat lebih baik dari kemampuan model sebenarnya.</div>", unsafe_allow_html=True)
    else:
        st.info("Pilih skenario dengan data uji untuk melihat evaluasi.")

    st.markdown("<div class='sec'>Aktual vs prediksi</div>", unsafe_allow_html=True)
    fig = go.Figure()
    fig.add_vrect(x0=idx[n_train] if n_test else idx[-1], x1=idx[-1], fillcolor="#FFF4CC", opacity=.55, line_width=0, annotation_text="data uji" if n_test else None, annotation_position="top left")
    fig.add_trace(go.Scatter(x=idx, y=y, name="Aktual", line=dict(color=INK, width=2), mode="lines"))
    fig.add_trace(go.Scatter(x=idx[:n_train], y=res["fit_tr"], name="Prediksi latih", line=dict(color=TEAL, width=1.6, dash="dot")))
    if n_test: fig.add_trace(go.Scatter(x=idx[n_train:], y=res["fc_te"], name="Ramalan uji", line=dict(color=CORAL, width=2.4), mode="lines+markers", marker=dict(size=6)))
    st.plotly_chart(layout(fig, 400), width="stretch")

    st.markdown("<div class='sec'>Model & parameter</div>", unsafe_allow_html=True)
    mu, phi, the, Phi, Th = se.split_params(spec, res["theta"])
    rows = []
    if spec.has_mean: rows.append(("μ (konstanta)", mu))
    rows += [(f"φ{i+1} (AR)", v) for i, v in enumerate(phi)] + [(f"θ{i+1} (MA)", v) for i, v in enumerate(the)]
    rows += [(f"Φ{i+1} (SAR)", v) for i, v in enumerate(Phi)] + [(f"Θ{i+1} (SMA)", v) for i, v in enumerate(Th)]
    a, b = st.columns([1, 1.4])
    with a:
        if rows: st.dataframe(pd.DataFrame(rows, columns=["Parameter", "Estimasi"]).style.format({"Estimasi": "{:.4f}"}), hide_index=True, width="stretch")
        st.caption("Estimasi: Conditional Sum of Squares — sama dengan rumus pada file Excel perhitungan manual.")
    with b:
        st.markdown(f"<div class='eq'>Σe² (SSE) = {fmt(res['sse'])}<br>σ (std. error) = {fmt(np.sqrt(res['sigma2']))}<br>n efektif = {res['n_eff']}<br>Ljung-Box (lag 12): Q = {fmt(lb_Q,2)}, p = {fmt(lb_p,3)} → {'residual acak ✓' if lb_p>0.05 else 'residual masih berautokorelasi'}</div>", unsafe_allow_html=True)

# ------------------------------------------------------------------ TAB 2
with tabs[1]:
    st.markdown(f"<div class='sec'>Ramalan {horizon} bulan ke depan</div>", unsafe_allow_html=True)
    st.caption("Model dilatih ulang dengan seluruh data, interval kepercayaan 95%.")
    f, se_ = res["fc_fut"], res["se_fut"]; lo, hi = np.maximum(f - 1.96 * se_, 0), f + 1.96 * se_
    show_n = min(36, N)
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=list(fut_idx) + list(fut_idx[::-1]), y=list(hi) + list(lo[::-1]), fill="toself", fillcolor="rgba(228,87,46,.12)", line=dict(width=0), name="Interval 95%", hoverinfo="skip"))
    fig.add_trace(go.Scatter(x=idx[-show_n:], y=y[-show_n:], name="Aktual", line=dict(color=INK, width=2)))
    fig.add_trace(go.Scatter(x=[idx[-1]] + list(fut_idx), y=[y[-1]] + list(f), name="Ramalan", line=dict(color=CORAL, width=2.6), mode="lines+markers", marker=dict(size=6)))
    st.plotly_chart(layout(fig, 400), width="stretch")
    tb = pd.DataFrame({"Periode": [f"{BULAN[t.month-1]} {t.year}" for t in fut_idx], "Ramalan (kg)": f.round(0), "Batas bawah": lo.round(0), "Batas atas": hi.round(0)})
    a, b = st.columns([2, 1])
    with a: st.dataframe(tb.style.format({"Ramalan (kg)": "{:,.0f}", "Batas bawah": "{:,.0f}", "Batas atas": "{:,.0f}"}), hide_index=True, width="stretch")
    with b:
        st.markdown(f"<div class='card'><div class='lbl'>Rata-rata ramalan</div><div class='val'>{kg(f.mean())}</div><div class='sub'>kg per bulan · total {kg(f.sum())} kg</div></div>", unsafe_allow_html=True)
        st.download_button("Unduh ramalan (CSV)", tb.to_csv(index=False).encode(), "ramalan_sarima.csv", "text/csv")

# ------------------------------------------------------------------ TAB 3
with tabs[2]:
    st.markdown("<div class='sec'>Residual data latih</div>", unsafe_allow_html=True)
    e = res["e"][res["start"]:n_train]; ei = idx[res["start"]:n_train]
    a, b = st.columns(2)
    fig = go.Figure(go.Bar(x=ei, y=e, marker_color=TEAL)); fig.add_hline(y=0, line_color=INK, line_width=1)
    a.plotly_chart(layout(fig, 300), width="stretch")
    lags = min(24, len(e) // 3); ac = se.acf(e, lags); ci = 1.96 / np.sqrt(len(e))
    fig = go.Figure(go.Bar(x=list(range(1, lags + 1)), y=ac, marker_color=[CORAL if abs(v) > ci else TEAL for v in ac]))
    fig.add_hline(y=ci, line_dash="dot", line_color=MUTED); fig.add_hline(y=-ci, line_dash="dot", line_color=MUTED)
    b.plotly_chart(layout(fig, 300).update_layout(hovermode="closest", yaxis=dict(gridcolor=LINE, zeroline=False, tickformat=".2f"), xaxis=dict(showgrid=False, linecolor=LINE, title="lag")), width="stretch")
    a.caption("Residual (e) per bulan"); b.caption("ACF residual — batang oranye keluar dari batas 95% (autokorelasi signifikan)")
    st.markdown(f"<span class='pill {'good' if lb_p>0.05 else 'bad'}'>Ljung-Box p = {fmt(lb_p,3)}</span> &nbsp; <span style='color:{MUTED};font-size:.88rem'>p > 0,05 → residual berperilaku acak (white noise), model memadai.</span>", unsafe_allow_html=True)
    st.markdown("<div class='sec'>Persamaan model</div>", unsafe_allow_html=True)
    mu, A_, M_ = se.combined_polys(spec, res["theta"])
    ar = " ".join(f"{-A_[k]:+.4f}·W(t−{k})" for k in range(1, len(A_)) if abs(A_[k]) > 1e-12)
    ma = " ".join(f"{M_[k]:+.4f}·e(t−{k})" for k in range(1, len(M_)) if abs(M_[k]) > 1e-12)
    st.markdown(f"<div class='eq'>W(t) = {'%.4f ' % mu if spec.has_mean else ''}{ar} {ma} + e(t)<br><span style='color:{MUTED}'>W(t) adalah data setelah differencing (d={spec.d}, D={spec.D}, s={spec.s})</span></div>", unsafe_allow_html=True)

# ------------------------------------------------------------------ TAB 4
with tabs[3]:
    st.markdown("<div class='sec'>Cari model terbaik otomatis</div>", unsafe_allow_html=True)
    st.caption("Mencoba banyak kombinasi orde pada skenario yang dipilih, diurutkan dari MAPE uji terendah. Pencarian 126 model memerlukan sekitar 10–20 detik.")
    g1, g2, g3, g4 = st.columns(4)
    mp = g1.number_input("maks p", 0, 3, 2); mq = g2.number_input("maks q", 0, 3, 2)
    mP = g3.number_input("maks P", 0, 2, 1); mQ = g4.number_input("maks Q", 0, 2, 1)
    if st.button("Jalankan pencarian") or "grid" in st.session_state and st.session_state.get("grid_key") == (split_lbl, N):
        if not (st.session_state.get("grid_key") == (split_lbl, N, mp, mq, mP, mQ) and "grid" in st.session_state):
            with st.spinner("Mengestimasi model…"):
                st.session_state["grid"] = run_grid(tuple(y), n_train / N, mp, mq, mP, mQ, (0, 1), (0, 1))
                st.session_state["grid_key"] = (split_lbl, N, mp, mq, mP, mQ)
        grid = st.session_state["grid"]
        if n_test and grid:
            df = pd.DataFrame([dict(Model=r["label"], **{"MAPE uji (%)": r["MAPE"], "RMSE uji": r["RMSE"], "MAE uji": r["MAE"], "Ljung-Box p": r["lb_p"]}) for r in grid[:20]])
            df["Residual acak"] = np.where(df["Ljung-Box p"] > 0.05, "✓", "–")
            df.insert(0, "#", range(1, len(df) + 1))
            st.dataframe(df.style.format({"MAPE uji (%)": "{:.2f}", "RMSE uji": "{:,.0f}", "MAE uji": "{:,.0f}", "Ljung-Box p": "{:.3f}"}).background_gradient(subset=["MAPE uji (%)"], cmap="Greens_r"), hide_index=True, width="stretch")
            st.markdown("<div class='note'>Pilih model dengan MAPE rendah <b>dan</b> residual acak (✓), lalu masukkan ordenya di panel kiri. Karena uji hanya beberapa bulan, hati-hati terhadap model yang kebetulan cocok pada satu jendela data.</div>", unsafe_allow_html=True)

# ------------------------------------------------------------------ TAB 5
with tabs[4]:
    st.markdown("<div class='sec'>Deret waktu</div>", unsafe_allow_html=True)
    fig = go.Figure(go.Scatter(x=idx, y=y, line=dict(color=TEAL, width=2), fill="tozeroy", fillcolor="rgba(19,103,101,.08)"))
    st.plotly_chart(layout(fig, 320), width="stretch")
    a, b = st.columns([1.4, 1])
    with a:
        dfv = pd.DataFrame({"Periode": [f"{BULAN[t.month-1]} {t.year}" for t in idx], "Volume (kg)": y, "Data": ["Latih"] * n_train + ["Uji"] * n_test})
        st.dataframe(dfv.style.format({"Volume (kg)": "{:,.0f}"}), hide_index=True, height=360, width="stretch")
    with b:
        st.markdown("<div class='sec' style='margin-top:0'>Statistik ringkas</div>", unsafe_allow_html=True)
        desc = pd.DataFrame({"": ["Rata-rata", "Simpangan baku", "Minimum", "Maksimum", "Koef. variasi"],
                             "Nilai": [fmt(y.mean()), fmt(y.std(ddof=1)), fmt(y.min()), fmt(y.max()), f"{y.std(ddof=1)/y.mean()*100:.1f}%"]})
        st.dataframe(desc, hide_index=True, width="stretch")
        st.caption("Sumber data bawaan: Pusdatin Kementan – datanonkom.pertanian.go.id")
