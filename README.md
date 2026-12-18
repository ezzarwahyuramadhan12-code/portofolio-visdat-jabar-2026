# Portofolio Visualisasi Data – Ekonomi Jawa Barat (2022–2026)

Proyek Akhir **TUGAS 7 – Visualisasi Data 2026** (S1 Sains Data)  
Analisis kesenjangan ekonomi, ketenagakerjaan, dan kesejahteraan di 27 kabupaten/kota Provinsi Jawa Barat (2022–2026) menggunakan data resmi BPS Provinsi Jawa Barat.

## Struktur Folder
- `index.html` — Website portofolio utama (GitHub Pages)
- `viz/viz1.html`, `viz/viz2.html`, `viz/viz3.html` — 3 visualisasi interaktif Plotly
- `app.py` — Aplikasi Streamlit (Tab Dashboard Interaktif + Tab Data Storytelling)
- `data/dataset_clean.csv` — Dataset bersih (135 baris × 8 kolom)
- `data/benchmark_jabar.csv` — Nilai agregat Provinsi Jawa Barat (2022–2026)
- `notebooks/analisis_visdat_jabar_2022_2026.ipynb` — Notebook dokumentasi Google Colab
- `requirements.txt` — Library Python untuk deploy Streamlit

## Cara Publikasi Cepat (GitHub Pages + Streamlit Community Cloud)
1. Buat repository publik di GitHub, misalnya `portofolio-visdat-jabar-2026`.
2. Upload seluruh isi folder ini ke branch `main`.
3. **Aktifkan GitHub Pages:** masuk ke *Settings → Pages → Deploy from a branch → `main` / `/ (root)` → Save*.
   - Website portofolio akan aktif di `https://<username>.github.io/<nama-repo>/`.
4. **Deploy Streamlit:** buka [share.streamlit.io](https://share.streamlit.io), login dengan GitHub, klik *New app*, pilih repo ini, *Main file path:* `app.py`, lalu klik *Deploy*.
5. **Perbarui link di `index.html`:** ganti placeholder `NAMA LENGKAP`, `NIM`, `URL_STREAMLIT_APP`, dan `URL_GITHUB_REPO` dengan link asli kamu, lalu commit.
6. **Upload notebook ke Google Colab:** buka `notebooks/analisis_visdat_jabar_2022_2026.ipynb` di Colab, ubah akses berbagi menjadi *"Anyone with the link can view"*, lalu masukkan ke PDF pengumpulan.
