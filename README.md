# SARIMA Forecast Studio – Ekspor Karet ke Meksiko

## Isi folder
| File | Fungsi |
|---|---|
| `app.py` | Aplikasi Streamlit |
| `sarima_engine.py` | Mesin SARIMA (estimasi CSS), dipakai aplikasi, notebook, dan Excel |
| `data_karet_meksiko.csv` | Data bawaan (Jan 2021 – Okt 2026) |
| `requirements.txt` | Daftar library |
| `.streamlit/config.toml` | Tema warna aplikasi |
| `SARIMA_Karet_Meksiko_Colab.ipynb` | Notebook Google Colab |
| `Perhitungan_Manual_SARIMA_Karet_Meksiko.xlsx` | Perhitungan manual dengan rumus Excel |

## Menjalankan di komputer
```
pip install -r requirements.txt
streamlit run app.py
```

## Deploy ke Streamlit Community Cloud
1. Unggah semua file (termasuk folder `.streamlit`) ke repositori GitHub.
2. Buka share.streamlit.io → *New app* → pilih repositori → *Main file path*: `app.py` → Deploy.

## Colab
Buka `SARIMA_Karet_Meksiko_Colab.ipynb` di colab.research.google.com, jalankan sel dari atas, unggah `data_karet_meksiko.csv` saat diminta.
