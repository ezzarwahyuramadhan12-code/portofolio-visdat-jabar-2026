import os
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(
    page_title="Portofolio Visualisasi Data – Ekonomi Jawa Barat (2022–2026)",
    page_icon="📊",
    layout="wide",
)

# Palette
C_KAB = "#0F766E"
C_KOTA = "#D97706"
C_PROV = "#1E293B"
C_HIGHLIGHT = "#DC2626"

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

@st.cache_data
def load_data():
    df = pd.read_csv(os.path.join(BASE_DIR, "data", "dataset_clean.csv"))
    bench = pd.read_csv(os.path.join(BASE_DIR, "data", "benchmark_jabar.csv"))
    return df, bench

df, bench = load_data()

METRIC_LABELS = {
    "tpt_persen": "Tingkat Pengangguran Terbuka (%)",
    "kemiskinan_persen": "Persentase Penduduk Miskin (%)",
    "ipm": "Indeks Pembangunan Manusia (Poin)",
    "garis_kemiskinan_rp": "Garis Kemiskinan (Rp/kapita/bulan)",
}

def fmt_val(col, val):
    if col == "garis_kemiskinan_rp":
        return f"Rp{val:,.0f}".replace(",", ".")
    return f"{val:.2f}"

# Header
st.title("📊 Analisis Kesenjangan Ekonomi, Ketenagakerjaan, dan Kesejahteraan Jawa Barat (2022–2026)")
st.caption("Sumber data: Badan Pusat Statistik (BPS) Provinsi Jawa Barat • 27 Kabupaten/Kota × 5 Tahun (135 observasi bersih)")

# Sidebar Filters (global — memengaruhi KPI & seluruh grafik dashboard secara bersamaan)
st.sidebar.header("🎛️ Filter Dashboard")
tahun_range = st.sidebar.slider(
    "Rentang Tahun",
    min_value=int(df["tahun"].min()),
    max_value=int(df["tahun"].max()),
    value=(2022, 2026),
    step=1,
)
tipe_opsi = st.sidebar.multiselect(
    "Tipe Wilayah",
    options=["Kabupaten", "Kota"],
    default=["Kabupaten", "Kota"],
)
selected_metric = st.sidebar.selectbox(
    "Indikator Utama (Grafik Peringkat & Tren)",
    options=list(METRIC_LABELS.keys()),
    format_func=lambda k: METRIC_LABELS[k],
)
wilayah_tersedia = sorted(df[df["tipe_wilayah"].isin(tipe_opsi)]["wilayah"].unique())
selected_wilayah = st.sidebar.multiselect(
    "Fokus Wilayah Tertentu (opsional)",
    options=wilayah_tersedia,
    default=[],
)

# Filter dataframe
dff = df[
    (df["tahun"] >= tahun_range[0])
    & (df["tahun"] <= tahun_range[1])
    & (df["tipe_wilayah"].isin(tipe_opsi))
].copy()
if selected_wilayah:
    dff = dff[dff["wilayah"].isin(selected_wilayah)]

bench_f = bench[(bench["tahun"] >= tahun_range[0]) & (bench["tahun"] <= tahun_range[1])].copy()

if dff.empty:
    st.warning("Tidak ada data yang sesuai dengan filter. Silakan pilih minimal satu tipe wilayah.")
    st.stop()

latest_yr = int(dff["tahun"].max())
earliest_yr = int(dff["tahun"].min())
d_latest = dff[dff["tahun"] == latest_yr]
d_early = dff[dff["tahun"] == earliest_yr]

# Tabs (Dashboard & Data Storytelling dalam 1 aplikasi Streamlit)
tab_dash, tab_story, tab_data = st.tabs([
    "📊 Dashboard Interaktif",
    "📖 Data Storytelling",
    "🗂️ Data & Metodologi",
])

# ==============================================================================
# TAB 1: DASHBOARD INTERAKTIF
# ==============================================================================
with tab_dash:
    # 4 KPI bermakna yang ikut berubah saat filter berubah
    c1, c2, c3, c4 = st.columns(4)
    m_tpt = d_latest["tpt_persen"].mean()
    d_tpt = m_tpt - d_early["tpt_persen"].mean() if latest_yr > earliest_yr else None
    c1.metric(
        f"Rata-rata TPT ({latest_yr})",
        f"{m_tpt:.2f}%",
        f"{d_tpt:+.2f} pp vs {earliest_yr}" if d_tpt is not None else None,
        delta_color="inverse",
    )

    m_pov = d_latest["kemiskinan_persen"].mean()
    d_pov = m_pov - d_early["kemiskinan_persen"].mean() if latest_yr > earliest_yr else None
    c2.metric(
        f"Rata-rata Kemiskinan ({latest_yr})",
        f"{m_pov:.2f}%",
        f"{d_pov:+.2f} pp vs {earliest_yr}" if d_pov is not None else None,
        delta_color="inverse",
    )

    m_ipm = d_latest["ipm"].mean()
    d_ipm = m_ipm - d_early["ipm"].mean() if latest_yr > earliest_yr else None
    c3.metric(
        f"Rata-rata IPM ({latest_yr})",
        f"{m_ipm:.2f}",
        f"{d_ipm:+.2f} poin vs {earliest_yr}" if d_ipm is not None else None,
    )

    m_gk = d_latest["garis_kemiskinan_rp"].mean()
    d_gk_pct = ((m_gk - d_early["garis_kemiskinan_rp"].mean()) / d_early["garis_kemiskinan_rp"].mean() * 100) if latest_yr > earliest_yr else None
    c4.metric(
        f"Rata-rata Garis Kemiskinan ({latest_yr})",
        fmt_val("garis_kemiskinan_rp", m_gk),
        f"{d_gk_pct:+.1f}% vs {earliest_yr}" if d_gk_pct is not None else None,
        delta_color="inverse",
    )

    st.divider()

    col_l, col_r = st.columns([1.05, 1.0])

    # Visualisasi 1: Tren Garis
    with col_l:
        trend = dff.groupby(["tahun", "tipe_wilayah"])[selected_metric].mean().reset_index()
        fig_trend = px.line(
            trend,
            x="tahun",
            y=selected_metric,
            color="tipe_wilayah",
            markers=True,
            color_discrete_map={"Kabupaten": C_KAB, "Kota": C_KOTA},
            labels={
                "tahun": "Tahun",
                selected_metric: METRIC_LABELS[selected_metric],
                "tipe_wilayah": "Tipe Wilayah",
            },
            title=f"Tren {METRIC_LABELS[selected_metric]} ({earliest_yr}–{latest_yr})",
        )
        fig_trend.add_trace(
            go.Scatter(
                x=bench_f["tahun"],
                y=bench_f[selected_metric],
                mode="lines+markers",
                name="Benchmark Provinsi Jabar",
                line=dict(color=C_PROV, width=2.5, dash="dash"),
            )
        )
        fig_trend.update_layout(
            template="plotly_white",
            xaxis=dict(dtick=1),
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0),
            margin=dict(l=20, r=20, t=65, b=20),
            height=410,
            hovermode="x unified",
        )
        st.plotly_chart(fig_trend, use_container_width=True)

    # Visualisasi 2: Scatter Bubble IPM vs Kemiskinan (size = TPT)
    with col_r:
        fig_sc = px.scatter(
            d_latest,
            x="ipm",
            y="kemiskinan_persen",
            size="tpt_persen",
            color="tipe_wilayah",
            hover_name="wilayah",
            size_max=26,
            color_discrete_map={"Kabupaten": C_KAB, "Kota": C_KOTA},
            labels={
                "ipm": "IPM (Poin)",
                "kemiskinan_persen": "Kemiskinan (%)",
                "tpt_persen": "TPT (%)",
                "tipe_wilayah": "Tipe Wilayah",
            },
            hover_data={"garis_kemiskinan_rp": ":,.0f", "tpt_persen": ":.2f", "kategori_ipm": True},
            title=f"IPM vs Kemiskinan ({latest_yr}) — Ukuran = TPT (%)",
        )
        b_last = bench_f[bench_f["tahun"] == latest_yr]
        if not b_last.empty:
            fig_sc.add_vline(x=float(b_last["ipm"].iloc[0]), line_dash="dot", line_color="#94A3B8")
            fig_sc.add_hline(y=float(b_last["kemiskinan_persen"].iloc[0]), line_dash="dot", line_color="#94A3B8")
        fig_sc.update_layout(
            template="plotly_white",
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0),
            margin=dict(l=20, r=20, t=65, b=20),
            height=410,
        )
        st.plotly_chart(fig_sc, use_container_width=True)

    # Visualisasi 3: Peringkat Horizontal Bar
    bar_df = d_latest.sort_values(selected_metric, ascending=True)
    fig_bar = px.bar(
        bar_df,
        x=selected_metric,
        y="wilayah",
        color="tipe_wilayah",
        orientation="h",
        color_discrete_map={"Kabupaten": C_KAB, "Kota": C_KOTA},
        text=bar_df[selected_metric].apply(lambda v: fmt_val(selected_metric, v)),
        labels={
            selected_metric: METRIC_LABELS[selected_metric],
            "wilayah": "",
            "tipe_wilayah": "Tipe Wilayah",
        },
        title=f"Peringkat {METRIC_LABELS[selected_metric]} per Kabupaten/Kota ({latest_yr})",
    )
    if not b_last.empty:
        bval = float(b_last[selected_metric].iloc[0])
        fig_bar.add_vline(
            x=bval,
            line_dash="dash",
            line_color=C_PROV,
            annotation_text=f"Jabar: {fmt_val(selected_metric, bval)}",
            annotation_position="top",
        )
    fig_bar.update_traces(textposition="outside")
    fig_bar.update_layout(
        template="plotly_white",
        height=max(420, len(bar_df) * 26 + 90),
        margin=dict(l=20, r=60, t=65, b=20),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0),
    )
    st.plotly_chart(fig_bar, use_container_width=True)

# ==============================================================================
# TAB 2: DATA STORYTELLING
# ==============================================================================
with tab_story:
    st.header("📖 Cerita di Balik Angka: Paradoks Ketenagakerjaan & Kesejahteraan Jawa Barat")
    st.markdown(
        "Analisis terhadap **27 kabupaten/kota di Jawa Barat selama 2022–2026** menunjukkan bahwa "
        "perbaikan indikator makro tidak merata secara struktural antara wilayah **Kota** dan **Kabupaten**. "
        "Berikut tiga temuan utama berbasis data BPS Provinsi Jawa Barat."
    )

    d26 = df[df["tahun"] == 2026].copy()
    d22 = df[df["tahun"] == 2022].copy()

    # INSIGHT 1: Paradoks TPT Tinggi, Kemiskinan Rendah
    st.subheader("1. Paradoks Kota Industri: Pengangguran Tinggi Tidak Berarti Kemiskinan Tinggi")
    st.markdown(
        "Secara umum, pengangguran dan kemiskinan diasumsikan berjalan searah. Namun di Jawa Barat, "
        "korelasi **TPT vs Persentase Penduduk Miskin** justru **negatif lemah ($r = -0{,}244$)**. "
        "Pada 2026, **Bekasi (8,71%)** dan **Kota Cimahi (8,65%)** mencatat TPT tertinggi—jauh di atas rata-rata provinsi (6,67%)—"
        "padahal tingkat kemiskinannya termasuk yang terendah (**4,12%** dan **4,10%**). "
        "Sebaliknya, **Pangandaran** memiliki TPT terendah (**1,76%**) tetapi tingkat kemiskinannya mencapai **7,76%**, "
        "dan **Majalengka** (TPT **3,57%**) masih mencatat kemiskinan **9,70%**."
    )

    highlight_names = {"Bekasi", "Kota Cimahi", "Pangandaran", "Majalengka", "Indramayu", "Kota Depok"}
    d26_hl = d26.copy()
    d26_hl["sorotan"] = d26_hl["wilayah"].apply(lambda w: "Wilayah Sorotan" if w in highlight_names else "Wilayah Lainnya")
    fig_s1 = px.scatter(
        d26_hl,
        x="tpt_persen",
        y="kemiskinan_persen",
        color="sorotan",
        text=d26_hl["wilayah"].apply(lambda w: w if w in highlight_names else ""),
        color_discrete_map={"Wilayah Sorotan": C_HIGHLIGHT, "Wilayah Lainnya": "#94A3B8"},
        labels={"tpt_persen": "TPT 2026 (%)", "kemiskinan_persen": "Kemiskinan 2026 (%)", "sorotan": ""},
        hover_name="wilayah",
        title="Paradoks Jawa Barat (2026): Kawasan Industri vs Kabupaten Agraris",
    )
    fig_s1.update_traces(marker=dict(size=12), textposition="top center")
    fig_s1.update_layout(template="plotly_white", height=430, legend=dict(orientation="h", y=1.08, x=0))
    st.plotly_chart(fig_s1, use_container_width=True)

    # INSIGHT 2: IPM vs Kemiskinan
    st.subheader("2. Kualitas Manusia (IPM) Menjadi Pembeda Terkuat Tingkat Kemiskinan")
    st.markdown(
        "Hubungan **IPM vs Kemiskinan** sangat kuat dan negatif (**$r = -0{,}785$**), sedangkan **IPM vs Garis Kemiskinan** "
        "positif kuat (**$r = +0{,}821$**). Pada 2026, rata-rata **9 Kota** mencapai IPM **81,04** (*Sangat Tinggi*) dengan "
        "kemiskinan rata-rata **5,37%**, dibandingkan **18 Kabupaten** yang memiliki IPM rata-rata **73,88** (*Tinggi*) "
        "dan kemiskinan **7,96%**. Tiga wilayah dengan kemiskinan tertinggi 2026 berada di koridor timur/tengah: "
        "**Indramayu (10,65%)**, **Kuningan (10,07%)**, dan **Majalengka (9,70%)**."
    )

    corr_df = df[["tpt_persen", "kemiskinan_persen", "ipm", "garis_kemiskinan_rp"]].corr().round(3)
    corr_labels = ["TPT (%)", "Kemiskinan (%)", "IPM", "Garis Kemiskinan"]
    fig_corr = px.imshow(
        corr_df.values,
        x=corr_labels,
        y=corr_labels,
        text_auto=True,
        color_continuous_scale="RdBu",
        zmin=-1,
        zmax=1,
        title="Matriks Korelasi Indikator Ekonomi Jawa Barat (2022–2026, n=135)",
    )
    fig_corr.update_layout(template="plotly_white", height=390)
    st.plotly_chart(fig_corr, use_container_width=True)

    # INSIGHT 3: Perbaikan 2022-2026 vs Kenaikan Garis Kemiskinan
    st.subheader("3. Kesejahteraan Membaik, tetapi Standar Biaya Hidup Melonjak Drastis")
    st.markdown(
        "Selama 2022–2026, indikator agregat **Provinsi Jawa Barat** membaik secara konsisten: TPT turun **1,64 poin** "
        "(8,31% → 6,67%), kemiskinan turun **1,52 poin** (8,06% → 6,54%), dan IPM naik **2,99 poin** (73,63 → 76,62). "
        "**Namun**, garis kemiskinan provinsi melonjak **+34,7%** dari **Rp452.580** ke **Rp609.790/kapita/bulan** "
        "(rata-rata kenaikan antarkabupaten/kota sebesar **+31,87%**). Artinya, masyarakat berpendapatan rentan menghadapi "
        "tekanan biaya hidup yang meningkat jauh lebih cepat dibanding penurunan angka kemiskinan."
    )

    col_a, col_b = st.columns(2)
    with col_a:
        bench_idx = bench.copy()
        bench_idx["Indeks TPT (2022=100)"] = bench_idx["tpt_persen"] / bench_idx["tpt_persen"].iloc[0] * 100
        bench_idx["Indeks Kemiskinan (2022=100)"] = bench_idx["kemiskinan_persen"] / bench_idx["kemiskinan_persen"].iloc[0] * 100
        bench_idx["Indeks Garis Kemiskinan (2022=100)"] = bench_idx["garis_kemiskinan_rp"] / bench_idx["garis_kemiskinan_rp"].iloc[0] * 100
        m_bench = bench_idx.melt(
            id_vars="tahun",
            value_vars=[
                "Indeks TPT (2022=100)",
                "Indeks Kemiskinan (2022=100)",
                "Indeks Garis Kemiskinan (2022=100)",
            ],
            var_name="Indikator",
            value_name="Indeks",
        )
        fig_idx = px.line(
            m_bench,
            x="tahun",
            y="Indeks",
            color="Indikator",
            markers=True,
            color_discrete_map={
                "Indeks TPT (2022=100)": C_KAB,
                "Indeks Kemiskinan (2022=100)": C_KOTA,
                "Indeks Garis Kemiskinan (2022=100)": C_HIGHLIGHT,
            },
            title="Indeks Perubahan Provinsi Jawa Barat (Basis 2022 = 100)",
        )
        fig_idx.add_hline(y=100, line_dash="dot", line_color="#94A3B8")
        fig_idx.update_layout(template="plotly_white", xaxis=dict(dtick=1), height=370, legend=dict(orientation="h", y=-0.25))
        st.plotly_chart(fig_idx, use_container_width=True)

    with col_b:
        d22i = d22.set_index("wilayah")
        d26i = d26.set_index("wilayah")
        chg = pd.DataFrame({
            "Penurunan TPT (pp)": (d26i["tpt_persen"] - d22i["tpt_persen"]).round(2),
            "Penurunan Kemiskinan (pp)": (d26i["kemiskinan_persen"] - d22i["kemiskinan_persen"]).round(2),
            "Kenaikan IPM (poin)": (d26i["ipm"] - d22i["ipm"]).round(2),
        }).sort_values("Penurunan Kemiskinan (pp)").head(8).reset_index()
        fig_chg = px.bar(
            chg,
            x="Penurunan Kemiskinan (pp)",
            y="wilayah",
            orientation="h",
            text="Penurunan Kemiskinan (pp)",
            color_discrete_sequence=[C_KAB],
            title="8 Wilayah dengan Penurunan Kemiskinan Tercepat (2022–2026)",
        )
        fig_chg.update_traces(textposition="outside")
        fig_chg.update_layout(template="plotly_white", yaxis=dict(categoryorder="total descending"), height=370)
        st.plotly_chart(fig_chg, use_container_width=True)

    st.divider()

    # Kesimpulan, Rekomendasi, Keterbatasan
    c_k, c_r = st.columns(2)
    with c_k:
        st.markdown("### ✅ Kesimpulan")
        st.markdown(
            "- Kinerja ekonomi-sosial Jawa Barat membaik secara agregat pada 2022–2026, namun **kesenjangan Kota vs Kabupaten masih lebar**.\n"
            "- **TPT tinggi** terkonsentrasi di kawasan industri/perkotaan (**Bekasi, Kota Cimahi, Kota Sukabumi, Kota Bogor, Karawang**), sedangkan **kemiskinan tinggi & IPM rendah** terkonsentrasi di kabupaten (**Indramayu, Kuningan, Majalengka, Tasikmalaya, Cianjur, Garut**).\n"
            "- Lonjakan **Garis Kemiskinan (+34,7%)** menuntut perhatian serius agar daya beli rumah tangga rentan tidak tergerus."
        )
    with c_r:
        st.markdown("### 🎯 Rekomendasi Kebijakan")
        st.markdown(
            "- **Klaster Industri/Kota (Bekasi, Cimahi, Karawang, Bogor):** Fokus pada *link-and-match* vokasi/SMK dengan industri manufaktur-teknologi serta perluasan informasi lowongan kerja digital untuk menekan pengangguran terbuka.\n"
            "- **Klaster Kemiskinan Tinggi (Indramayu, Kuningan, Majalengka, Tasikmalaya):** Prioritaskan peningkatan **IPM** (akses pendidikan menengah/kesehatan) dan diversifikasi ekonomi bernilai tambah di luar sektor informal/pertanian primer.\n"
            "- **Pengendalian Biaya Hidup:** Jaga stabilitas harga pangan pokok di wilayah ber-Garis Kemiskinan tinggi seperti **Kota Depok (Rp983.666)** dan **Kota Bekasi (Rp964.622)**."
        )

    st.info(
        "**Keterbatasan Interpretasi:** Data yang digunakan bersifat agregat tahunan tingkat kabupaten/kota (BPS). "
        "Korelasi antarvariabel tidak otomatis membuktikan hubungan sebab-akibat langsung. Variabel struktur sektor ekonomi (PDRB sektoral), "
        "tingkat upah aktual (UMK), dan proporsi pekerja informal belum dimasukkan dalam analisis tahap ini sehingga cocok menjadi "
        "pengembangan lanjutan untuk UAS."
    )

# ==============================================================================
# TAB 3: DATA & METODOLOGI
# ==============================================================================
with tab_data:
    st.subheader("Ringkasan Dataset Bersih")
    st.write(f"Menampilkan **{len(dff)}** baris sesuai filter aktif (dari total **135 observasi** 27 kab/kota × 5 tahun).")
    st.dataframe(dff, use_container_width=True, hide_index=True)

    csv_dl = dff.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="⬇️ Unduh Data Terfilter (CSV)",
        data=csv_dl,
        file_name="jabar_ekonomi_filtered.csv",
        mime="text/csv",
    )

    st.markdown(
        "**Sumber Data Resmi (BPS Provinsi Jawa Barat):**\n"
        "- Tingkat Pengangguran Terbuka (TPT) Kabupaten/Kota (2022–2026)\n"
        "- Persentase Penduduk Miskin Menurut Kabupaten/Kota (2022–2026)\n"
        "- Indeks Pembangunan Manusia (IPM) UHH Hasil LF SP2020 (2022–2026)\n"
        "- Garis Kemiskinan Menurut Kabupaten/Kota (2022–2026)"
    )
