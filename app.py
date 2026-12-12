# -*- coding: utf-8 -*-
"""SARIMA Forecast Studio – Ekspor Karet ke Meksiko (Streamlit)"""
import os
import numpy as np, pandas as pd
import plotly.graph_objects as go
import streamlit as st
import sarima_engine as se

st.set_page_config(page_title="SARIMA Forecast Studio", page_icon="💧", layout="wide", initial_sidebar_state="expanded")

INK, MUTED, WINE, WINE_D = "#2E1F23", "#8A7A76", "#6E2437", "#3E1120"
GOLD, PLUM, ROSE, LINE, MINT = "#B8935A", "#7B5C8E", "#C9788A", "#EADFD0", "#F6EBD3"
BULAN = ["Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli", "Agustus", "September", "Oktober", "November", "Desember"]
HERE = os.path.dirname(os.path.abspath(__file__))

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:ital,wght@0,500;0,600;0,700;0,800;1,500;1,600;1,700&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500&display=swap');
html, body, [class*="css"], .stApp { font-family:'Plus Jakarta Sans', system-ui, sans-serif; color:__INK__; }
.stApp { background:
  radial-gradient(820px 440px at 100% -5%, #F6DDD2 0%, rgba(246,221,210,0) 62%),
  radial-gradient(700px 440px at -5% 38%, #F2E5C8 0%, rgba(242,229,200,0) 60%),
  radial-gradient(720px 420px at 95% 96%, #EBDDE9 0%, rgba(235,221,233,0) 60%), #FCF8F2; background-attachment:fixed; }
.stApp:before { content:""; position:fixed; inset:0; pointer-events:none; z-index:0; opacity:.55;
  background-image:url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='180' height='180'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='.85' numOctaves='2' stitchTiles='stitch'/><feColorMatrix values='0 0 0 0 .45 0 0 0 0 .32 0 0 0 0 .25 0 0 0 .07 0'/></filter><rect width='100%' height='100%' filter='url(%23n)'/></svg>"); }
#MainMenu, footer, header[data-testid="stHeader"] { visibility:hidden; height:0; }
.block-container { padding-top:1.4rem; padding-bottom:3rem; max-width:1240px; position:relative; z-index:1; }
@keyframes up { from {opacity:0; transform:translateY(16px);} to {opacity:1; transform:none;} }
@keyframes shine { 0% { left:-180px; } 55%,100% { left:115%; } }
@keyframes floaty { 0%,100% { transform:translateY(0); } 50% { transform:translateY(-10px); } }
.serif, .hero h1, .glass .gv, .kpi .val, .panel h4, .ct, .sec, .gstats b { font-family:'Playfair Display', Georgia, 'Times New Roman', serif; }

section[data-testid="stSidebar"] { background:linear-gradient(180deg,rgba(255,252,247,.92),rgba(250,241,228,.92)); backdrop-filter:blur(14px); border-right:1px solid rgba(184,147,90,.38); }
section[data-testid="stSidebar"] .block-container { padding-top:1.1rem; }
.brand { display:flex; gap:.8rem; align-items:center; padding:.2rem 0 1.1rem 0; margin-bottom:.4rem; border-bottom:1px solid rgba(184,147,90,.35); }
.brand .logo { width:46px; height:46px; border-radius:50%; display:grid; place-items:center; font-size:1.3rem; color:#F6E2B0;
  background:radial-gradient(circle at 30% 25%,#9A4258,__WINE__ 55%,__WINE_D__); border:2px solid #E1C284; box-shadow:0 0 0 3px rgba(225,194,132,.25), 0 12px 22px -8px rgba(110,36,55,.65); }
.brand .bt { font-family:'Playfair Display',Georgia,serif; font-weight:700; font-size:1.18rem; letter-spacing:-.01em; line-height:1.1; }
.brand .bs { font-size:.62rem; letter-spacing:.24em; text-transform:uppercase; color:__GOLD__; margin-top:.28rem; font-weight:700; }
.side-h { font-size:.66rem; letter-spacing:.2em; text-transform:uppercase; font-weight:800; color:__GOLD__; margin:.3rem 0 .55rem 0; }
.credit { margin-top:1.4rem; padding-top:.9rem; border-top:1px solid rgba(184,147,90,.35); font-size:.72rem; color:__MUTED__; line-height:1.6; }
.credit b { font-family:'Playfair Display',Georgia,serif; font-size:.9rem; color:__WINE__; font-weight:600; }

/* HERO (ringkas) */
.hero { position:relative; overflow:hidden; display:grid; grid-template-columns:1.3fr .8fr 1fr; gap:1.5rem; align-items:center; border-radius:24px; padding:1.45rem 1.7rem; margin-bottom:.9rem; animation:up .7s ease both;
  border:1px solid transparent; background:linear-gradient(135deg,#FFFDF9,#FAF1E0) padding-box, linear-gradient(135deg,#EBD3A0,#B8935A 38%,#F5E4B5 66%,#B8935A) border-box; box-shadow:0 24px 40px -32px rgba(110,36,55,.6); }
.hero:before { content:""; position:absolute; left:-46px; top:-46px; width:190px; height:190px; border-radius:50%; pointer-events:none; background:repeating-linear-gradient(135deg, transparent 0 9px, rgba(184,147,90,.2) 9px 10px); }
.hero > * { position:relative; z-index:1; }
.hero .eb { font-size:.62rem; letter-spacing:.28em; text-transform:uppercase; font-weight:800; color:__GOLD__; display:flex; align-items:center; gap:.65rem; }
.hero .eb:before { content:""; width:9px; height:9px; background:__GOLD__; border-radius:0 50% 50% 50%; transform:rotate(45deg); }
.hero h1 { font-size:2.5rem; font-weight:700; letter-spacing:-.03em; line-height:1.05; margin:.6rem 0 .55rem 0; color:__WINE__; padding:0; }
.hero h1 span { color:inherit; font-style:inherit; font-weight:inherit; background:none; }
.hero h1 span.it, .hero h1 .it { font-style:italic; font-weight:600; color:#A77A38; }
.hero p { color:#6F5E5B; font-size:.86rem; line-height:1.65; max-width:460px; margin:0; }
.chips { display:flex; flex-wrap:wrap; gap:.4rem; margin-top:.95rem; }
.chip { background:__MINT__; border:1px solid rgba(184,147,90,.55); color:__WINE__; padding:.24rem .7rem; border-radius:999px; font-size:.66rem; font-weight:700; }
.hart { text-align:center; } .hart svg { width:100%; height:auto; max-height:165px; }
.hart .cap { font-size:.58rem; letter-spacing:.2em; text-transform:uppercase; color:__MUTED__; font-weight:700; margin-top:.15rem; }
.glass { border-radius:18px; padding:1rem 1.15rem .95rem 1.15rem; color:#fff; border:1px solid rgba(225,194,132,.55);
  background:radial-gradient(240px 160px at 100% 0%, rgba(240,200,121,.30), transparent 65%), linear-gradient(145deg,__WINE_D__,__WINE__ 70%,#7D2E44); box-shadow:0 20px 32px -22px rgba(74,20,36,.95); }
.glass .gt { display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:.4rem; font-size:.6rem; letter-spacing:.2em; text-transform:uppercase; font-weight:700; color:#E8C98B; }
.glass .gv { font-size:2.8rem; font-weight:700; letter-spacing:-.03em; line-height:1; margin:.5rem 0 0 0; color:#FFF3DC; font-variant-numeric:lining-nums tabular-nums; }
.glass .gv small { font-size:1.05rem; font-weight:600; margin-left:.12rem; color:#E8C98B; }
.glass .gf { font-size:.62rem; color:#D9BF8A; margin-top:.25rem; display:flex; justify-content:space-between; letter-spacing:.04em; }
.gstats { display:grid; grid-template-columns:1fr 1fr; gap:.8rem; margin-top:.65rem; padding-top:.6rem; border-top:1px solid rgba(232,193,112,.35); }
.gstats span { display:block; font-size:.56rem; letter-spacing:.16em; text-transform:uppercase; color:#D9BF8A; font-weight:700; }
.gstats b { display:block; font-size:.98rem; font-weight:600; color:#FFF3DC; margin-top:.15rem; }
.pd { white-space:nowrap; padding:.16rem .6rem; border-radius:7px; font-size:.6rem; font-weight:800; letter-spacing:.06em; text-transform:uppercase; transform:rotate(-3deg); }
.pd.good { background:rgba(232,193,112,.26); color:#FBE8B6; border:1.5px double rgba(232,193,112,.85); } .pd.ok { background:rgba(201,120,138,.3); color:#FBD3DA; border:1.5px double #FBD3DA; } .pd.bad { background:rgba(255,120,120,.3); color:#FFD0D0; border:1.5px double #FFD0D0; }
.ticker { overflow:hidden; border-radius:10px; padding:.4rem 0; margin:0 0 .5rem 0; background:linear-gradient(90deg,__WINE_D__,__WINE__); border:1px solid rgba(225,194,132,.5);
  -webkit-mask-image:linear-gradient(90deg,transparent,#000 4%,#000 96%,transparent); mask-image:linear-gradient(90deg,transparent,#000 4%,#000 96%,transparent); }
.ticker .track { display:inline-flex; white-space:nowrap; animation:slide 70s linear infinite; }
.ticker span { font-family:'JetBrains Mono',monospace; font-size:.68rem; color:#E8D3A6; margin-right:2.2rem; letter-spacing:.04em; }
.ticker b { color:#FFF3DC; font-weight:500; } .ticker .up { color:#F0C879; } .ticker .dn { color:#F2A3B0; }
@keyframes slide { from { transform:translateX(0); } to { transform:translateX(-50%); } }

/* SECTION */
.sec { font-size:1.5rem; font-style:italic; font-weight:600; letter-spacing:-.01em; color:__WINE__; margin:2.2rem 0 1rem 0; display:flex; align-items:center; gap:.9rem; }
.sec:before { content:"◆"; font-style:normal; font-size:.62rem; color:__GOLD__; }
.sec:after { content:""; flex:1; height:1px; background:linear-gradient(90deg,rgba(184,147,90,.55),transparent); }

/* CARDS – foil emas */
.kpi, .panel, .note { border:1px solid transparent; background:linear-gradient(#FFFDF9,#FFFDF9) padding-box, linear-gradient(135deg,#EBD3A0,#B8935A 38%,#F5E4B5 66%,#B8935A) border-box; }
.kpi { position:relative; overflow:hidden; border-radius:20px; padding:1.25rem 1.35rem 1.1rem 1.35rem; height:100%;
  box-shadow:0 20px 36px -26px rgba(110,36,55,.55); animation:up .65s ease both; transition:transform .2s ease, box-shadow .2s ease; }
.kpi:before { content:""; position:absolute; left:22px; right:22px; top:0; height:3px; border-radius:0 0 4px 4px; background:linear-gradient(90deg,#EBD3A0,#B8935A,#F5E4B5); }
.kpi:hover { transform:translateY(-4px); box-shadow:0 28px 44px -26px rgba(110,36,55,.65); }
.kpi .top { display:flex; align-items:center; gap:.65rem; }
.kpi .ico { width:36px; height:36px; border-radius:12px; display:grid; place-items:center; font-size:.9rem; font-weight:800; color:#fff; box-shadow:0 10px 16px -8px rgba(0,0,0,.4), inset 0 1px 0 rgba(255,255,255,.35); }
.kpi .lbl { font-size:.68rem; color:__MUTED__; font-weight:700; letter-spacing:.14em; text-transform:uppercase; }
.kpi .val { font-size:2.3rem; font-weight:700; letter-spacing:-.025em; margin:.8rem 0 .15rem 0; font-variant-numeric:lining-nums tabular-nums; }
.kpi .sub { font-size:.74rem; color:__MUTED__; font-weight:500; }
.kpi .bar { height:4px; border-radius:4px; background:#F1E8DA; margin-top:.85rem; overflow:hidden; }
.kpi .bar i { display:block; height:100%; border-radius:4px; }
.panel { border-radius:22px; padding:1.3rem 1.45rem; box-shadow:0 20px 36px -26px rgba(110,36,55,.5); animation:up .7s ease both; }
.panel h4 { margin:0 0 .8rem 0; font-size:1.15rem; font-weight:700; }
.ins { display:flex; gap:.85rem; align-items:flex-start; padding:.75rem 0; border-bottom:1px solid __LINE__; font-size:.87rem; line-height:1.6; }
.ins:last-child { border-bottom:0; }
.ins .dot { flex:0 0 28px; height:28px; border-radius:50%; display:grid; place-items:center; font-size:.8rem; font-weight:700; color:#fff; margin-top:.05rem; font-family:'Playfair Display',Georgia,serif; box-shadow:0 6px 12px -6px rgba(0,0,0,.4); }
.ptable { width:100%; border-collapse:collapse; border:0 !important; font-size:.84rem; margin:0; }
.ptable tr { border:0 !important; background:transparent !important; }
.ptable td { padding:.45rem .1rem; border:0 !important; border-bottom:1px solid __LINE__ !important; background:transparent !important; } .ptable tr:last-child td { border-bottom:0 !important; }
.ptable td:last-child { text-align:right; font-family:'JetBrains Mono',monospace; font-weight:500; }
.pill { display:inline-block; padding:.22rem .8rem; border-radius:999px; font-size:.74rem; font-weight:800; }
.pill.good { background:#F4E7C6; color:#7A5A12; } .pill.ok { background:#F8DEE2; color:#8A3447; } .pill.bad { background:#F9D9D2; color:#A3321A; }
.note { border-radius:16px; padding:1rem 1.25rem; font-size:.88rem; line-height:1.65; }
.eq { font-family:'JetBrains Mono',monospace; font-size:.84rem; background:rgba(255,253,249,.95); border:1px dashed rgba(184,147,90,.7); border-radius:16px; padding:1.05rem 1.25rem; line-height:1.8; }
.ct { font-weight:700; font-size:1.18rem; margin:.1rem 0 .1rem 0; }
.cs { font-size:.78rem; color:__MUTED__; margin-bottom:.2rem; }
.foot { margin-top:3rem; padding-top:1.2rem; text-align:center; color:__MUTED__; font-size:.76rem; letter-spacing:.04em; position:relative; }
.foot:before { content:"◆"; position:absolute; top:-.55rem; left:50%; transform:translateX(-50%); background:#FCF8F2; padding:0 .8rem; color:__GOLD__; font-size:.6rem; }
.foot:after { content:""; position:absolute; top:0; left:0; right:0; height:1px; background:linear-gradient(90deg,transparent,rgba(184,147,90,.6),transparent); z-index:-1; }
.foot b { font-family:'Playfair Display',Georgia,serif; font-size:.95rem; color:__WINE__; font-weight:600; letter-spacing:0; }

/* TABS & WIDGET */
div[data-testid="stTabs"] [role="tablist"] { gap:.3rem; padding:.4rem; border-radius:20px; border:1px solid transparent; width:fit-content;
  background:linear-gradient(#FFFDF9,#FFFDF9) padding-box, linear-gradient(135deg,#EBD3A0,#B8935A 40%,#F5E4B5 70%,#B8935A) border-box; box-shadow:0 14px 28px -22px rgba(110,36,55,.55); }
div[data-testid="stTabs"] [role="tab"] { border-radius:14px; padding:.58rem 1.25rem; height:auto; margin:0; }
div[data-testid="stTabs"] [role="tab"] p { font-weight:700; font-size:.86rem; color:__MUTED__; letter-spacing:.01em; }
div[data-testid="stTabs"] [role="tab"][aria-selected="true"] { background:linear-gradient(135deg,__WINE_D__,__WINE__ 75%,#8E3A50); box-shadow:0 12px 22px -10px rgba(110,36,55,.85), inset 0 1px 0 rgba(255,230,180,.3); }
div[data-testid="stTabs"] [role="tab"][aria-selected="true"] p { color:#FBE8B6; }
div[data-testid="stTabs"] [data-baseweb="tab-highlight"], div[data-testid="stTabs"] [data-baseweb="tab-border"] { display:none; }
div[data-testid="stVerticalBlockBorderWrapper"] { border-radius:22px; border:1px solid transparent !important;
  background:linear-gradient(#FFFDF9,#FFFDF9) padding-box, linear-gradient(135deg,#EBD3A0,#B8935A 38%,#F5E4B5 66%,#B8935A) border-box; box-shadow:0 20px 36px -26px rgba(110,36,55,.5); }
.stButton > button, .stDownloadButton > button { border-radius:14px; border:1px solid #E1C284; background:linear-gradient(135deg,__WINE_D__,__WINE__); color:#FBE8B6; font-weight:700; padding:.58rem 1.4rem; letter-spacing:.02em; box-shadow:0 14px 24px -12px rgba(110,36,55,.9), inset 0 1px 0 rgba(255,230,180,.3); }
.stButton > button:hover, .stDownloadButton > button:hover { filter:brightness(1.12); color:#fff; border:1px solid #F1D99B; }
[data-testid="stDataFrame"] { border-radius:16px; overflow:hidden; border:1px solid rgba(184,147,90,.4); }
[data-testid="stSidebar"] label, [data-testid="stSidebar"] p { font-size:.85rem; }
/* PROPORSI & ORNAMEN */
.stApp { counter-reset:sec; }
.block-container { padding-top:1.1rem; max-width:1180px; }
.sec { counter-increment:sec; font-size:1.28rem; margin:1.8rem 0 .85rem 0; gap:.75rem; }
.sec:before { content:counter(sec, decimal-leading-zero); font-family:'JetBrains Mono',monospace; font-style:normal; font-size:.62rem; font-weight:500; letter-spacing:.1em; color:#fff; background:__GOLD__; padding:.2rem .42rem; border-radius:6px 6px 6px 0; }
.kpi { border-radius:18px 18px 18px 4px; padding:1.05rem 1.15rem .95rem 1.15rem; }
.kpi:after { content:""; position:absolute; right:-20px; top:-20px; width:72px; height:72px; border-radius:50%; pointer-events:none; background:repeating-linear-gradient(135deg, transparent 0 6px, rgba(184,147,90,.24) 6px 7px); }
.kpi .ico { width:30px; height:30px; border-radius:10px; font-size:.76rem; }
.kpi .lbl { font-size:.62rem; }
.kpi .val { font-size:1.9rem; margin:.65rem 0 .1rem 0; }
.kpi .sub { font-size:.7rem; } .kpi .bar { margin-top:.7rem; height:3px; }
.panel { border-radius:18px 18px 18px 4px; padding:1.1rem 1.25rem; } .panel h4 { font-size:1.05rem; margin-bottom:.6rem; }
.ct { font-size:1.05rem; } .cs { font-size:.74rem; }
.note { border-radius:14px 14px 14px 4px; padding:.85rem 1.1rem; font-size:.84rem; }
div[data-testid="stVerticalBlockBorderWrapper"] { border-radius:18px 18px 18px 4px; }
.pill { border-radius:7px; transform:rotate(-2deg); letter-spacing:.03em; border:1.5px double currentColor; }
div[data-testid="stTabs"] [role="tablist"] { padding:.3rem; border-radius:16px; }
div[data-testid="stTabs"] [role="tab"] { padding:.45rem 1.05rem; border-radius:11px; }
div[data-testid="stTabs"] [role="tab"] p { font-size:.8rem; }
.brand .logo { width:40px; height:40px; background:#FFFDF9; border:1.5px solid #E1C284; box-shadow:0 0 0 3px rgba(225,194,132,.22); }
.brand .logo i { display:block; width:15px; height:15px; border-radius:0 50% 50% 50%; transform:rotate(45deg); background:linear-gradient(135deg,#9A4258,__WINE__ 60%,__WINE_D__); box-shadow:0 5px 8px -2px rgba(110,36,55,.6); }
/* PENGAMAN: tetap terbaca walau config.toml bertema gelap */
[data-testid="stWidgetLabel"] p, [data-testid="stWidgetLabel"] label, [data-testid="stRadio"] label p, [data-testid="stRadio"] label span, [data-testid="stSliderThumbValue"], [data-testid="stTickBarMin"], [data-testid="stTickBarMax"] { color:__INK__ !important; }
[data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] p { color:__MUTED__ !important; }
[data-baseweb="input"], [data-baseweb="base-input"], [data-baseweb="select"] > div { background:#FFFDF9 !important; border-color:#E1C284 !important; }
[data-baseweb="input"] input, [data-baseweb="base-input"] input { color:__INK__ !important; -webkit-text-fill-color:__INK__ !important; background:transparent !important; }
[data-testid="stNumberInput"] button { background:#F6EBD3 !important; color:__WINE__ !important; }
[data-testid="stFileUploaderDropzone"] { background:#FFFDF9 !important; border:1px dashed #C9A468 !important; }
[data-testid="stFileUploaderDropzone"], [data-testid="stFileUploaderDropzone"] small, [data-testid="stFileUploaderDropzone"] span, [data-testid="stFileUploaderDropzone"] div { color:__INK__ !important; }
[data-testid="stFileUploaderDropzone"] button { background:__WINE__ !important; color:#FFF3DC !important; border:none !important; }
[data-testid="stAlert"] { background:#F6EBD3 !important; border:1px solid #E1C284 !important; }
[data-testid="stAlert"], [data-testid="stAlert"] * { color:__INK__ !important; }
[data-testid="stSidebar"] [data-testid="stSelectSlider"] [data-testid="stThumbValue"] { color:__WINE__ !important; }
[data-testid="stNumberInputContainer"] { background:#FFFDF9 !important; border:1px solid #E1C284 !important; }
[data-testid="stNumberInputField"] { color:__INK__ !important; -webkit-text-fill-color:__INK__ !important; }
.brand .bt, .brand b { color:__WINE_D__ !important; }
[data-testid="stSidebar"] [data-testid="stFileUploader"] section, [data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"] { background:#FFFDF9 !important; }
@media (max-width:1100px) { .hero { grid-template-columns:1fr 1fr; } .hart { display:none; } }
@media (max-width:900px) { .hero { grid-template-columns:1fr; padding:1.8rem; } .hero h1 { font-size:2.4rem; } }

/* ===== PERBAIKAN: rapi tanpa miring ===== */
.pd, .pill { transform:none !important; }
.pd { border-radius:999px !important; padding:.2rem .72rem !important; letter-spacing:.04em !important; text-transform:none !important; font-size:.64rem !important; border:1px solid currentColor !important; }
.pill { border-radius:999px !important; border:1px solid currentColor !important; }
.kpi, .panel { border-radius:20px !important; }
.note { border-radius:16px !important; }
div[data-testid="stVerticalBlockBorderWrapper"] { border-radius:20px !important; }
.sec:before { border-radius:6px !important; }

/* ===== tombol Upload terbaca ===== */
[data-testid="stFileUploaderDropzone"] button { background:linear-gradient(135deg,__WINE_D__,__WINE__) !important; border:1px solid #E1C284 !important; border-radius:12px !important; padding:.5rem 1.15rem !important; box-shadow:0 10px 18px -10px rgba(110,36,55,.8) !important; }
[data-testid="stFileUploaderDropzone"] button, [data-testid="stFileUploaderDropzone"] button *, [data-testid="stFileUploaderDropzone"] button p, [data-testid="stFileUploaderDropzone"] button span, [data-testid="stFileUploaderDropzone"] button div { color:#FFF3DC !important; -webkit-text-fill-color:#FFF3DC !important; font-weight:700 !important; opacity:1 !important; }
[data-testid="stFileUploaderDropzone"] button svg, [data-testid="stFileUploaderDropzone"] button svg * { fill:#F6E2B0 !important; stroke:#F6E2B0 !important; color:#F6E2B0 !important; }

/* ===== radio & slider: anggur + emas (bukan merah) ===== */
label[data-baseweb="radio"] > div:first-child { border-color:#C9A468 !important; background-color:#FFFDF9 !important; }
label[data-baseweb="radio"]:has(input:checked) > div:first-child { background-color:__WINE__ !important; border-color:__WINE__ !important; }
label[data-baseweb="radio"]:has(input:checked) > div:first-child > div { background-color:#FFF3DC !important; }
[data-baseweb="slider"] [role="slider"] { background-color:__WINE__ !important; box-shadow:0 0 0 5px rgba(184,147,90,.32) !important; border:2px solid #FFFDF9 !important; }
[data-baseweb="slider"] div[style*="linear-gradient"] { filter:hue-rotate(-14deg) brightness(.66) saturate(1.1); }

/* ===== TABEL MEWAH ===== */
.lux { border-radius:20px; border:1px solid transparent; overflow:hidden; animation:up .6s ease both;
  background:linear-gradient(#FFFDF9,#FFFDF9) padding-box, linear-gradient(135deg,#EBD3A0,#B8935A 38%,#F5E4B5 66%,#B8935A) border-box; box-shadow:0 20px 36px -26px rgba(110,36,55,.5); }
.lux table, .lux thead, .lux tbody, .lux tr, .lux td, .lux th { border-left:0 !important; border-right:0 !important; border-top:0 !important; }
.lux tbody td { border-bottom:1px solid #F3EADB !important; } .lux tbody tr:last-child td { border-bottom:0 !important; }
.lux thead th { border-bottom:2px solid #D9B872 !important; }
.lux .sc { overflow:auto; }
.lux .sc::-webkit-scrollbar { width:8px; height:8px; } .lux .sc::-webkit-scrollbar-thumb { background:#D9B872; border-radius:8px; } .lux .sc::-webkit-scrollbar-track { background:#FBF3E4; }
.lux table { width:100%; border-collapse:separate; border-spacing:0; font-size:.84rem; font-variant-numeric:tabular-nums; }
.lux thead th { position:sticky; top:0; z-index:2; background:#4E1426; color:#F1DDA8; font-size:.74rem; letter-spacing:.05em; text-transform:none; font-weight:700; padding:.95rem 1rem; text-align:right; white-space:nowrap; }
.lux thead th.l, .lux tbody td.l { text-align:left; }
.lux tbody td { padding:.68rem 1rem; text-align:right; border-bottom:1px solid #F3EADB; color:__INK__; white-space:nowrap; }
.lux tbody tr:nth-child(even) td { background:#FCF7EE; }
.lux tbody tr:hover td { background:#F7E9CB; }
.lux tbody tr:last-child td { border-bottom:0; }
.lux tbody tr.hi td { background:#F9EDCF !important; }
.lux tbody tr.hi td:first-child { box-shadow:inset 4px 0 0 #B8935A; }
.lux td.mut { color:__MUTED__; } .lux td.b { font-weight:700; color:__WINE__; }
.lux .tag { display:inline-block; padding:.16rem .7rem; border-radius:999px; font-size:.64rem; font-weight:800; letter-spacing:.06em; text-transform:uppercase; }
.lux .tag.latih { background:#F4E7C6; color:#7A5A12; } .lux .tag.uji { background:#F8DEE2; color:#8A3447; }
.lux .tag.ok { background:#F4E7C6; color:#7A5A12; } .lux .tag.no { background:#EFE9E4; color:#8A7A76; } .lux .tag.use { background:__WINE__; color:#FBE8B6; margin-left:.5rem; }
.lux .neg { color:#A3324A; } .lux .pos { color:#8A6A1E; }
.lux .mb { display:flex; align-items:center; gap:.7rem; justify-content:flex-end; }
.lux .mb .t { width:96px; height:6px; border-radius:6px; background:#F1E8DA; overflow:hidden; flex:none; }
.lux .mb .t i { display:block; height:100%; border-radius:6px; background:linear-gradient(90deg,#D9B872,__WINE__); }
.lux .mb span { min-width:3.6rem; text-align:right; }
.lux .cap { padding:.75rem 1rem; font-size:.74rem; color:__MUTED__; border-top:1px solid #F3EADB; background:#FFFDF9; }
.empty { text-align:center; padding:3.2rem 1.5rem; }
.empty .em-ico { width:76px; height:76px; margin:0 auto 1.2rem auto; border-radius:50%; display:grid; place-items:center; font-size:1.9rem; color:#F6E2B0; background:radial-gradient(circle at 30% 25%,#9A4258,__WINE__ 55%,__WINE_D__); border:2px solid #E1C284; box-shadow:0 0 0 6px rgba(225,194,132,.25), 0 20px 30px -14px rgba(110,36,55,.7); }
.empty h2 { font-family:'Playfair Display',Georgia,serif; font-size:2rem; margin:.2rem 0 .5rem 0; color:__WINE__; font-weight:700; }
.empty p { color:__MUTED__; max-width:520px; margin:0 auto 1.6rem auto; line-height:1.7; font-size:.95rem; }
</style>
"""
for k, v in dict(INK=INK, MUTED=MUTED, WINE=WINE, WINE_D=WINE_D, GOLD=GOLD, LINE=LINE, MINT=MINT).items():
    CSS = CSS.replace(f"__{k}__", v)
st.markdown(CSS, unsafe_allow_html=True)

# ------------------------------------------------------------------ util
def fmt(v, dec=0): return f"{v:,.{dec}f}".replace(",", "X").replace(".", ",").replace("X", ".")
def kg(v): return fmt(v / 1e6, 2) + " jt"

def chart(fig, title=None, sub=None):
    with st.container(border=True):
        if title: st.markdown(f"<div class='ct'>{title}</div>" + (f"<div class='cs'>{sub}</div>" if sub else ""), unsafe_allow_html=True)
        st.plotly_chart(fig, width="stretch")

def lux_table(headers, rows, left=(0,), height=None, hi=(), cap=None):
    """Tabel HTML bergaya mewah (header anggur, zebra, garis emas, header lengket)."""
    th = "".join(f"<th class='{'l' if i in left else ''}'>{h}</th>" for i, h in enumerate(headers))
    trs = []
    for r_i, row in enumerate(rows):
        tds = "".join(f"<td class='{'l' if i in left else ''}'>{c}</td>" for i, c in enumerate(row))
        trs.append(f"<tr class='{'hi' if r_i in hi else ''}'>{tds}</tr>")
    st_ = f"max-height:{height}px;" if height else ""
    cp = f"<div class='cap'>{cap}</div>" if cap else ""
    return f"<div class='lux'><div class='sc' style='{st_}'><table><thead><tr>{th}</tr></thead><tbody>{''.join(trs)}</tbody></table></div>{cp}</div>"

def mbar(val, vmax, text):
    w = 0 if vmax <= 0 else max(3, min(100, val / vmax * 100))
    return f"<div class='mb'><div class='t'><i style='width:{w:.0f}%'></i></div><span>{text}</span></div>"

def tg(kind, text): return f"<span class='tag {kind}'>{text}</span>"

def layout(fig, h=380):
    fig.update_layout(height=h, margin=dict(l=6, r=6, t=8, b=6), paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                      font=dict(family="Plus Jakarta Sans, system-ui, Segoe UI, Arial, sans-serif", color=INK, size=12), hovermode="x unified",
                      hoverlabel=dict(bgcolor="#FFFDF9", bordercolor="#B8935A", font=dict(family="Plus Jakarta Sans, system-ui, Segoe UI, Arial, sans-serif", size=12)),
                      legend=dict(orientation="h", y=1.1, x=0, bgcolor="rgba(0,0,0,0)"),
                      xaxis=dict(showgrid=False, linecolor=LINE, tickfont=dict(color=MUTED)),
                      yaxis=dict(gridcolor="#F1E9DD", zeroline=False, tickformat=",.0f", tickfont=dict(color=MUTED)))
    return fig

def spark(vals, fc=None, w=360, h=96):
    """SVG sparkline dari data asli (+ ramalan putus-putus)."""
    vals = list(vals); fc = list(fc) if fc is not None else []
    allv = vals + fc; lo, hi = min(allv), max(allv); rng = (hi - lo) or 1
    n = len(allv)
    xy = lambda i, v: (6 + i * (w - 12) / (n - 1), 8 + (h - 22) * (1 - (v - lo) / rng))
    pts = [xy(i, v) for i, v in enumerate(vals)]
    line = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    area = f"{pts[0][0]:.1f},{h} " + line + f" {pts[-1][0]:.1f},{h}"
    svg = f"<svg viewBox='0 0 {w} {h}' width='100%' height='{h}' preserveAspectRatio='none' style='display:block;margin-top:.6rem'>"
    svg += "<defs><linearGradient id='ga' x1='0' y1='0' x2='0' y2='1'><stop offset='0' stop-color='#E8C170' stop-opacity='.4'/><stop offset='1' stop-color='#E8C170' stop-opacity='0'/></linearGradient></defs>"
    svg += f"<polygon points='{area}' fill='url(#ga)'/><polyline points='{line}' fill='none' stroke='#FFF3DC' stroke-width='2.2' stroke-linejoin='round' stroke-linecap='round'/>"
    if fc:
        fp = [pts[-1]] + [xy(len(vals) + i, v) for i, v in enumerate(fc)]
        svg += f"<polyline points='{' '.join(f'{x:.1f},{y:.1f}' for x, y in fp)}' fill='none' stroke='#F0C879' stroke-width='2.8' stroke-dasharray='5 5' stroke-linecap='round'/>"
        ex, ey = fp[-1]
        svg += f"<circle cx='{ex:.1f}' cy='{ey:.1f}' r='4.5' fill='#F0C879' stroke='#3A0F1C' stroke-width='2'/>"
    return svg + "</svg>"

def hero_art(vals, dates):
    """Batang pohon karet: tinggi = volume 12 bulan terakhir; goresan sadap + tetes getah."""
    v = np.asarray(vals[-12:], float); lo, hi = v.min(), v.max(); base = 168
    p = [f'<svg viewBox="0 0 330 200" xmlns="http://www.w3.org/2000/svg"><defs><linearGradient id="bk" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#9A4258"/><stop offset="1" stop-color="{WINE_D}"/></linearGradient></defs>',
         f'<line x1="4" y1="{base}" x2="326" y2="{base}" stroke="{GOLD}" stroke-width="1.5" stroke-dasharray="3 4"/>']
    for i, x in enumerate(v):
        h = 34 + 100 * (x - lo) / (hi - lo + 1e-9); x0 = 12 + i * 26; w = 16; top = base - h; last = i == len(v) - 1
        p.append(f'<rect x="{x0}" y="{top:.1f}" width="{w}" height="{h:.1f}" rx="8" fill="{GOLD if last else "url(#bk)"}"/>')
        cy = top + .36 * h
        p.append(f'<path d="M{x0} {cy:.1f} L{x0 + w} {cy + 8:.1f}" stroke="#FFF3DC" stroke-width="1.6" stroke-linecap="round"/>')
        p.append(f'<circle cx="{x0 + w - 1}" cy="{cy + 12:.1f}" r="2.4" fill="{GOLD}"><animate attributeName="cy" values="{cy + 12:.1f};{cy + 30:.1f}" dur="2.8s" begin="{i * .24:.2f}s" repeatCount="indefinite"/><animate attributeName="opacity" values="1;0" dur="2.8s" begin="{i * .24:.2f}s" repeatCount="indefinite"/></circle>')
        p.append(f'<text x="{x0 + w / 2}" y="{base + 15}" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="8.5" font-weight="{700 if last else 500}" fill="{WINE if last else MUTED}">{BULAN[dates[-12:][i].month - 1][0]}</text>')
    return "".join(p) + "</svg>"

def ticker(vals, dates):
    items = []
    for i in range(len(vals) - 12, len(vals)):
        ch = (vals[i] / vals[i - 1] - 1) * 100
        items.append(f"<span><b>{BULAN[dates[i].month - 1][:3].upper()} {dates[i].year}</b> · {fmt(vals[i] / 1e6, 2)} jt kg · <i class='{'up' if ch >= 0 else 'dn'}' style='font-style:normal'>{'▲' if ch >= 0 else '▼'} {fmt(abs(ch), 1)}%</i></span>")
    return "".join(items) * 2

# ------------------------------------------------------------------ data
def build_index(df_in):
    df = df_in.copy(); df.columns = [str(c).strip() for c in df.columns]
    low = {c.lower(): c for c in df.columns}
    num_cols = [c for c in df.columns if pd.api.types.is_numeric_dtype(df[c]) and c.lower() not in ("tahun", "year", "no")]
    if not num_cols: raise ValueError("Tidak ditemukan kolom angka (volume).")
    vcol = next((low[k] for k in low if any(w in k for w in ("volume", "nilai", "jumlah", "value", "kunjungan")) and low[k] in num_cols), num_cols[-1])
    if "tahun" in low and "bulan" in low:
        yr = df[low["tahun"]].ffill().astype(int)
        mo = df[low["bulan"]].astype(str).str.strip().str.capitalize().map({b: i + 1 for i, b in enumerate(BULAN)} | {b[:3]: i + 1 for i, b in enumerate(BULAN)})
        idx = pd.to_datetime(dict(year=yr, month=mo, day=1))
    else:
        dcol = next((c for c in df.columns if any(k in c.lower() for k in ("date", "tanggal", "periode"))), None)
        if dcol is None: raise ValueError("Butuh kolom 'Tahun' + 'Bulan' atau kolom tanggal.")
        idx = pd.to_datetime(df[dcol]).dt.to_period("M").dt.to_timestamp()
    s = pd.Series(df[vcol].astype(float).values, index=idx).dropna().sort_index()
    return s[~s.index.duplicated()]

@st.cache_data(show_spinner=False)
def load_default():
    return build_index(pd.read_csv(os.path.join(HERE, "data_karet_meksiko.csv")))

@st.cache_data(show_spinner=False)
def run_eval(y_tuple, spec_t, n_train, horizon):
    y = np.array(y_tuple, float); spec = se.Spec(*spec_t)
    tr, te = y[:n_train], y[n_train:]
    m = se.fit(tr, spec)
    fc_te = m.forecast(tr, len(te)) if len(te) else np.array([])
    m_all = se.fit(y, spec)
    return dict(theta=m.theta, sse=m.sse, n_eff=m.n_eff, sigma2=m.sigma2, start=m.start, e=m.e, fit_tr=m.fitted(tr), fc_te=fc_te,
                fc_fut=m_all.forecast(y, horizon), se_fut=m_all.forecast_se(horizon))

@st.cache_data(show_spinner=False)
def run_grid(y_tuple, split, max_p, max_q, max_P, max_Q, ds, Ds):
    return se.grid_search(np.array(y_tuple, float), splits=(split,), max_p=max_p, max_q=max_q, max_P=max_P, max_Q=max_Q, ds=ds, Ds=Ds)

@st.cache_data(show_spinner=False)
def run_sens(y_tuple, spec_t):
    """MAPE uji pada lima skenario pembagian data (orde model sama)."""
    y = np.array(y_tuple, float); spec = se.Spec(*spec_t); out = []
    for pct in (70, 75, 80, 85, 90):
        n = int(round(len(y) * pct / 100))
        if len(y) - n < 1 or n - (spec.d + spec.D * spec.s + spec.p + spec.s * spec.P) < 15: continue
        try:
            m = se.fit(y[:n], spec); r = se.metrics(y[n:], m.forecast(y[:n], len(y) - n))
            out.append((f"{pct}:{100 - pct}", len(y) - n, r["MAPE"]))
        except Exception:
            pass
    return out

# ------------------------------------------------------------------ sidebar
main_ph = st.empty()
with st.sidebar:
    st.markdown("<div class='brand'><div class='logo'><i></i></div><div><div class='bt'>SARIMA Studio</div><div class='bs'>Peramalan Bisnis</div></div></div>", unsafe_allow_html=True)
    st.markdown("<div class='side-h'>Sumber data</div>", unsafe_allow_html=True)
    src = st.radio("Sumber data", ["Data bawaan (karet → Meksiko)", "Unggah CSV / Excel", "Input manual"], label_visibility="collapsed")
    series = None
    try:
        if src.startswith("Data bawaan"):
            series = load_default()
        elif src.startswith("Unggah"):
            up = st.file_uploader("Kolom: Tahun, Bulan, Volume — atau Tanggal, Nilai", type=["csv", "xlsx", "xls"])
            if up is not None:
                if up.name.lower().endswith(".csv"): df_up = pd.read_csv(up)
                else:
                    df_up = pd.read_excel(up, header=None)
                    hdr = next((i for i in range(min(8, len(df_up))) if any(str(v).strip().lower() in ("tahun", "bulan", "tanggal", "date") for v in df_up.iloc[i].values)), 0)
                    df_up.columns = df_up.iloc[hdr].astype(str); df_up = df_up.iloc[hdr + 1:].reset_index(drop=True)
                    for c in df_up.columns:
                        conv = pd.to_numeric(df_up[c], errors="coerce")
                        if conv.notna().sum() > 0.8 * len(df_up): df_up[c] = conv
                series = build_index(df_up)
        else:
            start = st.date_input("Bulan pertama", pd.Timestamp("2021-01-01"))
            txt = st.text_area("Nilai (satu per baris atau pisahkan koma)", "120\n135\n128\n150\n160\n155\n170\n180\n175\n190\n200\n210\n130\n145\n140\n160\n172\n168\n185\n195\n190\n205\n215\n228\n140\n155\n150\n172\n185\n180\n198\n208\n204\n220\n232\n245", height=130)
            vals = [float(v) for v in txt.replace(",", "\n").split() if v.strip()]
            series = pd.Series(vals, index=pd.date_range(pd.Timestamp(start).replace(day=1), periods=len(vals), freq="MS"))
    except Exception as ex:
        st.error(f"Gagal membaca data: {ex}")
    if series is None or len(series) < 30:
        n_have = 0 if series is None else len(series)
        msg = ("Unggah file data bulananmu pada panel kiri untuk mulai menganalisis." if n_have == 0 else f"Data yang terbaca baru {n_have} observasi. Dibutuhkan minimal 30 observasi bulanan.")
        ex = lux_table(["Tahun", "Bulan", "Volume"], [["2021", "Januari", "3.201.240"], ["", "Februari", "3.891.720"], ["", "Maret", "3.383.940"], ["", "April", "3.412.920"]], left=(0, 1))
        main_ph.markdown(f"<div class='panel empty'><div class='em-ico'>✦</div><h2>Siap menganalisis datamu</h2><p>{msg}</p></div><div class='sec'>Contoh format data</div>{ex}<div class='note' style='margin-top:1rem'>Boleh memakai kolom <b>Tahun + Bulan + Nilai</b>, atau <b>Tanggal + Nilai</b>. Format file: CSV atau Excel (.xlsx).</div>", unsafe_allow_html=True)
        st.stop()

    st.markdown("<div class='side-h' style='margin-top:1.1rem'>Skenario data</div>", unsafe_allow_html=True)
    split_lbl = st.select_slider("Data latih : data uji", ["70:30", "75:25", "80:20", "85:15", "90:10"], value="90:10")
    st.markdown("<div class='side-h' style='margin-top:1.1rem'>Parameter SARIMA</div><div style='font-size:.78rem;color:#667B80;margin:-.3rem 0 .6rem 0'>(p,d,q)(P,D,Q)[s]</div>", unsafe_allow_html=True)
    c1, c2, c3 = st.columns(3)
    p = c1.number_input("p", 0, 5, 0); d = c2.number_input("d", 0, 2, 1); q = c3.number_input("q", 0, 5, 2)
    c4, c5, c6 = st.columns(3)
    P = c4.number_input("P", 0, 2, 1); D = c5.number_input("D", 0, 1, 0); Q = c6.number_input("Q", 0, 2, 0)
    s_per = st.number_input("Periode musiman (s)", 2, 24, 12)
    horizon = st.slider("Bulan diramalkan", 3, 24, 6)
    st.caption("Rekomendasi data bawaan: (0,1,2)(1,0,0)[12] pada skenario 90:10.")

# ------------------------------------------------------------------ hitung
y = series.values.astype(float); N = len(y); idx = series.index
n_train = int(round(N * int(split_lbl.split(":")[0]) / 100)); n_test = N - n_train
spec = se.Spec(int(p), int(d), int(q), int(P), int(D), int(Q), int(s_per))
if n_train - (spec.d + spec.D * spec.s + spec.p + spec.s * spec.P) < 15:
    st.warning("Data latih terlalu pendek untuk orde ini. Kurangi orde atau pilih skenario dengan data latih lebih banyak."); st.stop()
res = run_eval(tuple(y), (spec.p, spec.d, spec.q, spec.P, spec.D, spec.Q, spec.s), n_train, horizon)
fut_idx = pd.date_range(idx[-1] + pd.offsets.MonthBegin(1), periods=horizon, freq="MS")
fit_ok = ~np.isnan(res["fit_tr"])
m_tr = se.metrics(y[:n_train][fit_ok], res["fit_tr"][fit_ok])
m_te = se.metrics(y[n_train:], res["fc_te"]) if n_test else None
lb_Q, lb_p = se.ljung_box(res["e"][res["start"]:n_train], 12, spec.n_par)
f, se_ = res["fc_fut"], res["se_fut"]; lo, hi = np.maximum(f - 1.96 * se_, 0), f + 1.96 * se_
main_mape = m_te["MAPE"] if m_te else m_tr["MAPE"]
cls = "good" if main_mape < 10 else "ok" if main_mape < 20 else "bad"
cat = se.mape_category(main_mape)

# ------------------------------------------------------------------ hero
chips = f"<span class='chip'>◷ {N} observasi · {idx[0]:%b %Y} – {idx[-1]:%b %Y}</span><span class='chip'>◈ {spec.label()}</span><span class='chip'>◐ Skenario {split_lbl}</span><span class='chip'>▤ {n_train} latih · {n_test} uji</span>"
nx_lbl = f"{BULAN[fut_idx[0].month-1][:3]} {fut_idx[0].year}"
st.markdown(f"""<div class='hero'>
<div class='hl'><div class='eb'>Time-series analytics · Ekspor komoditas</div>
<h1>SARIMA <span class='it'>Forecast Studio</span></h1>
<p>Eksplorasi parameter, evaluasi akurasi, dan proyeksi volume ekspor karet ke Meksiko dalam satu dashboard.</p>
<div class='chips'>{chips}</div></div>
<div class='hart'>{hero_art(y, idx)}<div class='cap'>tinggi batang = volume 12 bulan terakhir</div></div>
<div class='glass'><div class='gt'><span>{'MAPE data uji' if m_te else 'MAPE data latih'}</span><span class='pd {cls}'>{cat}</span></div>
<div class='gv'>{fmt(main_mape, 2)}<small>%</small></div>
{spark(y[-36:], f, w=300, h=50)}
<div class='gf'><span>36 bulan terakhir</span><span>--- ramalan {horizon} bulan</span></div>
<div class='gstats'><div><span>Ramalan {nx_lbl}</span><b>{kg(f[0])} kg</b></div><div><span>Rata-rata {horizon} bulan</span><b>{kg(f.mean())} kg</b></div></div></div></div>
<div class='ticker'><div class='track'>{ticker(y, idx)}</div></div>""", unsafe_allow_html=True)

tabs = st.tabs(["Ringkasan", "Peramalan", "Diagnostik", "Tabel perhitungan", "Seleksi model", "Data"])

# ------------------------------------------------------------------ TAB 1
with tabs[0]:
    st.markdown("<div class='sec'>Indikator akurasi</div>", unsafe_allow_html=True)
    mean_y = y.mean()
    def kpi(color, ico, lbl, val, sub, pct, delay=0):
        return (f"<div class='kpi' style='animation-delay:{delay}s'><div class='top'><div class='ico' style='background:{color}'>{ico}</div><div class='lbl'>{lbl}</div></div>"
                f"<div class='val'>{val}</div><div class='sub'>{sub}</div><div class='bar'><i style='width:{max(4, min(100, pct)):.0f}%;background:{color}'></i></div></div>")
    ref = m_te or m_tr; tag = "uji" if m_te else "latih"
    k = st.columns(4, gap="medium")
    k[0].markdown(kpi(WINE, "√", f"RMSE {tag}", kg(ref["RMSE"]), f"{ref['RMSE']/mean_y*100:.1f}% dari rata-rata data", ref["RMSE"] / mean_y * 300), unsafe_allow_html=True)
    k[1].markdown(kpi(ROSE, "Δ", f"MAE {tag}", kg(ref["MAE"]), f"{ref['MAE']/mean_y*100:.1f}% dari rata-rata data", ref["MAE"] / mean_y * 300, .08), unsafe_allow_html=True)
    k[2].markdown(kpi(PLUM, "R²", f"R² {tag}", fmt(ref["R2"], 3), "makin mendekati 1 makin baik", max(ref["R2"], 0) * 100, .16), unsafe_allow_html=True)
    k[3].markdown(kpi(GOLD, "%", "MAPE latih", f"{fmt(m_tr['MAPE'],2)}%", "prediksi 1-langkah pada data latih", m_tr["MAPE"] * 2.5, .24), unsafe_allow_html=True)

    st.markdown("<div class='sec'>Aktual vs prediksi</div>", unsafe_allow_html=True)
    cA, cB = st.columns([1.75, 1], gap="medium")
    with cA:
        fig = go.Figure()
        if n_test: fig.add_vrect(x0=idx[n_train], x1=idx[-1], fillcolor="#F6EBD3", opacity=.7, line_width=0, annotation_text="data uji", annotation_position="top left", annotation_font=dict(color="#7A5A12", size=11))
        fig.add_trace(go.Scatter(x=idx, y=y, mode="lines", line=dict(color="rgba(110,36,55,.13)", width=9), hoverinfo="skip", showlegend=False))
        fig.add_trace(go.Scatter(x=idx, y=y, name="Aktual", mode="lines", line=dict(color="#6E2437", width=2.4), fill="tozeroy", fillcolor="rgba(110,36,55,.06)", hovertemplate="%{y:,.0f} kg"))
        imax, imin = int(np.argmax(y)), int(np.argmin(y))
        fig.add_trace(go.Scatter(x=[idx[imax]], y=[y[imax]], mode="markers+text", text=["  puncak"], textposition="middle right", textfont=dict(size=11, color="#7A5A12"), marker=dict(symbol="diamond", size=12, color=GOLD, line=dict(color="white", width=2)), showlegend=False, hoverinfo="skip"))
        fig.add_trace(go.Scatter(x=[idx[imin]], y=[y[imin]], mode="markers+text", text=["  terendah"], textposition="middle right", textfont=dict(size=11, color="#8A3447"), marker=dict(symbol="diamond", size=12, color=ROSE, line=dict(color="white", width=2)), showlegend=False, hoverinfo="skip"))
        fig.add_trace(go.Scatter(x=idx[:n_train], y=res["fit_tr"], name="Prediksi latih", mode="lines", line=dict(color=ROSE, width=1.9, dash="dot"), hovertemplate="%{y:,.0f} kg"))
        if n_test: fig.add_trace(go.Scatter(x=idx[n_train:], y=res["fc_te"], name="Ramalan uji", mode="lines+markers", line=dict(color=GOLD, width=3), marker=dict(size=8, line=dict(color="white", width=2)), hovertemplate="%{y:,.0f} kg"))
        fig.update_xaxes(rangeselector=dict(buttons=[dict(count=2, label="2 th", step="year", stepmode="backward"), dict(count=3, label="3 th", step="year", stepmode="backward"), dict(step="all", label="Semua")],
                                            bgcolor="#F6EBD3", activecolor="#E8C98B", bordercolor="#EADFD0", font=dict(size=11, color=INK), x=1, xanchor="right", y=1.17))
        chart(layout(fig, 410), "Volume ekspor (kg)", "Garis anggur = data aktual · putus-putus mawar = prediksi data latih · emas = ramalan data uji")
    with cB:
        pr = []
        mu_, phi_, the_, Phi_, Th_ = se.split_params(spec, res["theta"])
        if spec.has_mean: pr.append(("μ (konstanta)", mu_))
        pr += [(f"φ{i+1} (AR)", v) for i, v in enumerate(phi_)] + [(f"θ{i+1} (MA)", v) for i, v in enumerate(the_)]
        pr += [(f"Φ{i+1} (SAR)", v) for i, v in enumerate(Phi_)] + [(f"Θ{i+1} (SMA)", v) for i, v in enumerate(Th_)]
        rows = "".join(f"<tr><td>{n}</td><td>{v:+.4f}</td></tr>" for n, v in pr)
        rows += f"<tr><td>σ (std. error)</td><td>{fmt(np.sqrt(res['sigma2']))}</td></tr><tr><td>Ljung-Box p</td><td>{lb_p:.3f}</td></tr>"
        st.markdown(f"<div class='panel'><h4>Parameter model</h4><table class='ptable'>{rows}</table><div style='font-size:.72rem;color:{MUTED};margin-top:.7rem'>Estimasi CSS — sama dengan rumus pada file Excel.</div></div>", unsafe_allow_html=True)

    # insight otomatis
    chg = (f.mean() / y[-6:].mean() - 1) * 100
    ins = [(WINE, "1", f"Model <b>{spec.label()}</b> pada skenario <b>{split_lbl}</b> menghasilkan MAPE {'uji' if m_te else 'latih'} <b>{fmt(main_mape,2)}%</b> — kategori <b>{cat.split(' (')[0].lower()}</b>."),
           (PLUM, "2", f"Ramalan {horizon} bulan ke depan rata-rata <b>{kg(f.mean())} kg</b> per bulan, <b>{'naik' if chg>0 else 'turun'} {abs(chg):.1f}%</b> dibanding rata-rata 6 bulan terakhir."),
           (ROSE, "3", "Residual <b>acak</b> (Ljung-Box p = %s &gt; 0,05) sehingga model dianggap memadai." % fmt(lb_p, 3) if lb_p > 0.05 else f"Residual masih berautokorelasi (Ljung-Box p = {fmt(lb_p,3)}); pertimbangkan orde lain.")]
    if m_te and m_tr["MAPE"] > 2 * m_te["MAPE"]:
        ins.append((GOLD, "!", f"MAPE latih ({fmt(m_tr['MAPE'],1)}%) jauh lebih besar dari MAPE uji. Periode uji relatif tenang, jadi hasil uji bisa terlihat lebih baik dari kemampuan model sebenarnya."))
    if m_te:
        ape_te = np.abs((y[n_train:] - res["fc_te"]) / y[n_train:]) * 100; iw = int(np.argmax(ape_te)); cv = y.std(ddof=1) / y.mean() * 100
        ins.append((GOLD, "?", f"Penyebab error: data berfluktuasi tinggi (koef. variasi {cv:.0f}%, rentang {kg(y.min())}–{kg(y.max())} kg) sehingga lonjakan mendadak sulit ditangkap model. Error uji terbesar pada <b>{BULAN[idx[n_train + iw].month - 1]} {idx[n_train + iw].year}</b> (APE {fmt(ape_te[iw], 1)}%)."))
    st.markdown("<div class='sec'>Insight otomatis</div>", unsafe_allow_html=True)
    st.markdown("<div class='panel'>" + "".join(f"<div class='ins'><div class='dot' style='background:{c}'>{n}</div><div>{t}</div></div>" for c, n, t in ins) + "</div>", unsafe_allow_html=True)
    sens = run_sens(tuple(y), (spec.p, spec.d, spec.q, spec.P, spec.D, spec.Q, spec.s))
    if sens:
        srows = "".join(f"<tr><td>{a_} <span style='color:{MUTED}'>({n_} bulan uji)</span></td><td>{fmt(m_, 2)}% · {se.mape_category(m_).split(' (')[0].lower()}</td></tr>" for a_, n_, m_ in sens)
        st.markdown("<div class='sec'>Uji sensitivitas skenario</div>", unsafe_allow_html=True)
        st.markdown(f"<div class='panel'><table class='ptable'>{srows}</table><div style='font-size:.8rem;color:{MUTED};margin-top:.8rem'>MAPE uji bergantung pada jendela data uji. Rata-rata kelima skenario: <b>{fmt(np.mean([x[2] for x in sens]), 1)}%</b> — gambaran akurasi yang lebih realistis daripada satu skenario saja.</div></div>", unsafe_allow_html=True)

# ------------------------------------------------------------------ TAB 2
with tabs[1]:
    st.markdown(f"<div class='sec'>Ramalan {horizon} bulan ke depan</div>", unsafe_allow_html=True)
    k = st.columns(3, gap="medium")
    k[0].markdown(kpi(WINE, "μ", "Rata-rata ramalan", kg(f.mean()) + " kg", f"total {horizon} bulan: {kg(f.sum())} kg", 60), unsafe_allow_html=True)
    k[1].markdown(kpi(PLUM, "Δ", "Dibanding 6 bulan terakhir", f"{chg:+.1f}%".replace(".", ","), "rata-rata ramalan vs rata-rata aktual", min(abs(chg) * 5, 100), .08), unsafe_allow_html=True)
    k[2].markdown(kpi(GOLD, "±", f"Rentang bulan ke-{horizon}", kg(1.96 * se_[-1]) + " kg", "interval kepercayaan 95% — makin jauh makin lebar", min(1.96 * se_[-1] / f.mean() * 40, 100), .16), unsafe_allow_html=True)
    show_n = min(36, N)
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=list(fut_idx) + list(fut_idx[::-1]), y=list(hi) + list(lo[::-1]), fill="toself", fillcolor="rgba(184,147,90,.20)", mode="lines", line=dict(width=0), name="Interval 95%", hoverinfo="skip"))
    fig.add_trace(go.Scatter(x=idx[-show_n:], y=y[-show_n:], name="Aktual", mode="lines", line=dict(color="#6E2437", width=2.4), fill="tozeroy", fillcolor="rgba(110,36,55,.06)", hovertemplate="%{y:,.0f} kg"))
    fig.add_trace(go.Scatter(x=[idx[-1]] + list(fut_idx), y=[y[-1]] + list(f), name="Ramalan", mode="lines+markers", line=dict(color=GOLD, width=3), marker=dict(size=8, line=dict(color="white", width=2)), hovertemplate="%{y:,.0f} kg"))
    st.markdown("<div style='height:.9rem'></div>", unsafe_allow_html=True)
    chart(layout(fig, 400), "Proyeksi volume ekspor", "Model dilatih ulang dengan seluruh data · area emas = interval kepercayaan 95%")
    tb = pd.DataFrame({"Periode": [f"{BULAN[t.month-1]} {t.year}" for t in fut_idx], "Ramalan (kg)": f.round(0), "Batas bawah": lo.round(0), "Batas atas": hi.round(0)})
    a, b = st.columns([2.2, 1], gap="medium")
    with a:
        rws = [[p_, f"<b style='color:{WINE}'>{fmt(v)}</b>", fmt(l_), fmt(h_)] for p_, v, l_, h_ in zip(tb["Periode"], tb["Ramalan (kg)"], tb["Batas bawah"], tb["Batas atas"])]
        st.markdown(lux_table(["Periode", "Ramalan (kg)", "Batas bawah", "Batas atas"], rws, left=(0,), cap="Interval kepercayaan 95% — makin jauh horizonnya, makin lebar."), unsafe_allow_html=True)
    with b:
        st.markdown(f"<div class='note'>Ramalan jangka pendek (≤ 6 bulan) lebih dapat diandalkan. Makin jauh horizonnya, interval makin lebar.</div><div style='height:.8rem'></div>", unsafe_allow_html=True)
        st.download_button("⬇ Unduh ramalan (CSV)", tb.to_csv(index=False).encode(), "ramalan_sarima.csv", "text/csv")

# ------------------------------------------------------------------ TAB 3
with tabs[2]:
    st.markdown("<div class='sec'>Diagnostik residual (data latih)</div>", unsafe_allow_html=True)
    e = res["e"][res["start"]:n_train]; ei = idx[res["start"]:n_train]
    a, b = st.columns(2, gap="medium")
    with a:
        fig = go.Figure(go.Bar(x=ei, y=e, marker_color=[WINE if v >= 0 else ROSE for v in e], hovertemplate="%{y:,.0f}")); fig.add_hline(y=0, line_color=INK, line_width=1)
        chart(layout(fig, 300), "Residual per bulan", "Sebaiknya menyebar acak di sekitar nol")
    with b:
        lags = min(24, len(e) // 3); ac = se.acf(e, lags); ci = 1.96 / np.sqrt(len(e))
        fig = go.Figure(go.Bar(x=list(range(1, lags + 1)), y=ac, marker_color=[GOLD if abs(v) > ci else WINE for v in ac], hovertemplate="%{y:.3f}"))
        fig.add_hline(y=ci, line_dash="dot", line_color=MUTED); fig.add_hline(y=-ci, line_dash="dot", line_color=MUTED)
        chart(layout(fig, 300).update_layout(hovermode="closest", yaxis=dict(gridcolor="#F1E9DD", zeroline=False, tickformat=".2f"), xaxis=dict(showgrid=False, title="lag")), "ACF residual", "Batang emas = keluar dari batas 95%")
    st.markdown(f"<div class='note'><span class='pill {'good' if lb_p>0.05 else 'bad'}'>Ljung-Box p = {fmt(lb_p,3)}</span> &nbsp; p &gt; 0,05 berarti residual berperilaku acak (white noise), sehingga model dianggap memadai.</div>", unsafe_allow_html=True)
    st.markdown("<div class='sec'>Persamaan model</div>", unsafe_allow_html=True)
    mu, A_, M_ = se.combined_polys(spec, res["theta"])
    ar = " ".join(f"{-A_[k]:+.4f}·W(t−{k})" for k in range(1, len(A_)) if abs(A_[k]) > 1e-12)
    ma = " ".join(f"{M_[k]:+.4f}·e(t−{k})" for k in range(1, len(M_)) if abs(M_[k]) > 1e-12)
    st.markdown(f"<div class='eq'>W(t) = {'%.4f ' % mu if spec.has_mean else ''}{ar} {ma} + e(t)<br><span style='color:{MUTED}'>W(t) = data setelah differencing (d={spec.d}, D={spec.D}, s={spec.s})</span></div>", unsafe_allow_html=True)

# ------------------------------------------------------------------ TAB 4
with tabs[3]:
    st.markdown("<div class='sec'>Tabel perhitungan (seperti di Excel)</div>", unsafe_allow_html=True)
    w_all, _, _ = se.difference(y, spec)
    yhat = np.concatenate([res["fit_tr"], res["fc_te"]]) if n_test else res["fit_tr"]
    err = y - yhat
    e_col = np.concatenate([res["e"][:n_train], np.full(n_test, np.nan)]).astype(float); e_col[:res["start"]] = np.nan
    def _c(arr, d=0): return ["–" if pd.isna(v) else fmt(v, d) for v in arr]
    ape = np.abs(err / y) * 100; ape_max = float(np.nanmax(ape)) if np.isfinite(ape).any() else 1.0
    rws = []
    for i in range(N):
        e_ = err[i]; has = not np.isnan(e_)
        err_html = "–" if not has else f"<span class='{'neg' if e_ < 0 else 'pos'}'>{fmt(e_)}</span>"
        ape_html = "–" if not has else mbar(ape[i], ape_max, fmt(ape[i], 2))
        rws.append([str(i + 1), f"{BULAN[idx[i].month-1][:3]} {idx[i].year}", tg("latih" if i < n_train else "uji", "Latih" if i < n_train else "Uji"),
                    fmt(y[i]), "–" if np.isnan(w_all[i]) else fmt(w_all[i]), "–" if np.isnan(e_col[i]) else fmt(e_col[i]),
                    "–" if np.isnan(yhat[i]) else f"<b style='color:{WINE}'>{fmt(yhat[i])}</b>", err_html, ape_html])
    st.markdown(lux_table(["t", "Periode", "Data", "Yt (kg)", "Wt", "et", "Ŷt (forecast)", "Error", "APE (%)"], rws, left=(0, 1, 2), height=540, hi=set(range(n_train, N)),
                          cap="Baris berlatar emas = data uji (ramalan multi-langkah). Gulir untuk melihat seluruh data."), unsafe_allow_html=True)
    st.markdown("<div class='note'><b>Cara membaca:</b> Wt = data setelah differencing · et = residual (data latih) · Ŷt = prediksi satu langkah (latih) atau ramalan multi-langkah (uji) · APE = |Error| / Yt × 100. Kolom ini sama dengan sheet <i>Evaluasi 90-10</i> pada file Excel.</div>", unsafe_allow_html=True)

# ------------------------------------------------------------------ TAB 5
with tabs[4]:
    st.markdown("<div class='sec'>Cari model terbaik otomatis</div>", unsafe_allow_html=True)
    st.markdown("<div class='cs'>Mencoba banyak kombinasi orde pada skenario yang dipilih, diurutkan dari MAPE uji terendah. Pencarian 126 model memerlukan sekitar 10–20 detik.</div>", unsafe_allow_html=True)
    g1, g2, g3, g4 = st.columns(4)
    mp = g1.number_input("maks p", 0, 3, 2); mq = g2.number_input("maks q", 0, 3, 2)
    mP = g3.number_input("maks P", 0, 2, 1); mQ = g4.number_input("maks Q", 0, 2, 1)
    key = (split_lbl, N, mp, mq, mP, mQ)
    if st.button("Jalankan pencarian") or st.session_state.get("grid_key") == key:
        if st.session_state.get("grid_key") != key:
            with st.spinner("Mengestimasi model…"):
                st.session_state["grid"] = run_grid(tuple(y), n_train / N, mp, mq, mP, mQ, (0, 1), (0, 1)); st.session_state["grid_key"] = key
        grid = st.session_state["grid"]
        if n_test and grid:
            top = grid[:20]; mx = max(r["MAPE"] for r in top)
            rws = []; hi_ = set()
            for k_, r in enumerate(top):
                is_cur = r["spec"] == spec
                if is_cur: hi_.add(k_)
                rws.append([str(k_ + 1), f"<b>{r['label']}</b>" + (tg("use", "dipakai") if is_cur else ""), mbar(r["MAPE"], mx, fmt(r["MAPE"], 2)),
                            fmt(r["RMSE"]), fmt(r["MAE"]), fmt(r["lb_p"], 3), tg("ok", "✓ acak") if r["lb_p"] > 0.05 else tg("no", "tidak")])
            st.markdown(lux_table(["#", "Model", "MAPE uji (%)", "RMSE uji", "MAE uji", "Ljung-Box p", "Residual"], rws, left=(0, 1), height=560, hi=hi_,
                                  cap="Baris berlatar emas = model yang sedang kamu pakai. Residual ✓ berarti lolos uji Ljung-Box (p > 0,05)."), unsafe_allow_html=True)
            st.markdown("<div class='note'>Pilih model dengan MAPE rendah <b>dan</b> residual acak (✓), lalu masukkan ordenya di panel kiri. Karena data uji hanya beberapa bulan, hati-hati terhadap model yang kebetulan cocok pada satu jendela data.</div>", unsafe_allow_html=True)

# ------------------------------------------------------------------ TAB 6
with tabs[5]:
    st.markdown("<div class='sec'>Deret waktu</div>", unsafe_allow_html=True)
    fig = go.Figure(go.Scatter(x=idx, y=y, mode="lines", line=dict(color=WINE, width=2.4), fill="tozeroy", fillcolor="rgba(110,36,55,.10)", hovertemplate="%{y:,.0f} kg"))
    chart(layout(fig, 320), "Deret waktu data", "Data historis yang sedang dianalisis")
    a, b = st.columns([1.5, 1], gap="medium")
    with a:
        vmax = float(y.max())
        rws = [[f"{BULAN[t.month-1]} {t.year}", mbar(v, vmax, fmt(v)), tg("latih" if i < n_train else "uji", "Latih" if i < n_train else "Uji")] for i, (t, v) in enumerate(zip(idx, y))]
        st.markdown(lux_table(["Periode", "Volume (kg)", "Data"], rws, left=(0,), height=420, hi=set(range(n_train, N))), unsafe_allow_html=True)
    with b:
        stat = [("Rata-rata", fmt(y.mean())), ("Simpangan baku", fmt(y.std(ddof=1))), ("Minimum", fmt(y.min())), ("Maksimum", fmt(y.max())), ("Koef. variasi", f"{y.std(ddof=1)/y.mean()*100:.1f}%")]
        st.markdown("<div class='panel'><h4>Statistik ringkas</h4><table class='ptable'>" + "".join(f"<tr><td>{a_}</td><td>{b_}</td></tr>" for a_, b_ in stat) + "</table></div>", unsafe_allow_html=True)

st.markdown("<div class='foot'>Peramalan Bisnis · Metode SARIMA</div>", unsafe_allow_html=True)
