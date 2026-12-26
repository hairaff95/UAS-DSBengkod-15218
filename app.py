import base64
import json
from html import escape
from pathlib import Path
from pickle import UnpicklingError

import joblib
import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="Prediksi Keinginan Pindah Kerja",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS: Plus Jakarta Sans + Royal-Blue CRM Dashboard + Sidebar Navigation
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap');

    html, body, [class*="css"], .stApp {
        font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif !important;
        background-color: #f4f7fc;
        color: #111827;
    }

    section[data-testid="stSidebar"] {
        background-color: #ffffff !important;
        border-right: 1px solid #eaecf0;
    }

    /* Styling tombol navigasi sidebar agar mirip pill navbar pada referensi */
    section[data-testid="stSidebar"] div.stButton > button {
        justify-content: flex-start !important;
        border-radius: 999px !important;
        padding: 0.55rem 1rem !important;
        font-size: 0.88rem !important;
        font-weight: 500 !important;
        transition: all 0.15s ease;
    }
    section[data-testid="stSidebar"] div.stButton > button[kind="primary"] {
        background-color: #1654ec !important;
        border-color: #1654ec !important;
        color: #ffffff !important;
        font-weight: 600 !important;
        box-shadow: 0 4px 12px rgba(22, 84, 236, 0.22);
    }
    section[data-testid="stSidebar"] div.stButton > button[kind="secondary"] {
        background-color: transparent !important;
        border: 1px solid transparent !important;
        color: #475467 !important;
    }
    section[data-testid="stSidebar"] div.stButton > button[kind="secondary"]:hover {
        background-color: #f2f4f7 !important;
        color: #101828 !important;
    }

    .brand-row {
        display: flex;
        align-items: center;
        gap: 0.6rem;
        padding: 0.25rem 0.2rem 1rem 0.2rem;
        font-size: 1.05rem;
        font-weight: 700;
        color: #111827;
    }

    /* Royal Blue Hero Banner */
    .crm-hero {
        background: linear-gradient(135deg, #1b5ef7 0%, #1448d6 100%);
        border-radius: 20px;
        padding: 1.25rem 1.75rem 1.5rem 1.75rem;
        color: #ffffff;
        margin-bottom: 1rem;
        box-shadow: 0 12px 28px rgba(22, 84, 236, 0.18);
    }

    .hero-top-bar {
        display: flex;
        justify-content: space-between;
        align-items: center;
        gap: 0.75rem;
        flex-wrap: wrap;
        margin-bottom: 1.15rem;
    }

    .hero-pill-group {
        display: flex;
        align-items: center;
        gap: 0.6rem;
        flex-wrap: wrap;
    }

    .hero-pill {
        background: rgba(255, 255, 255, 0.16);
        border: 1px solid rgba(255, 255, 255, 0.22);
        color: #ffffff;
        padding: 0.38rem 0.85rem;
        border-radius: 999px;
        font-size: 0.8rem;
        font-weight: 500;
        display: inline-flex;
        align-items: center;
        gap: 0.45rem;
    }

    .hero-main {
        display: flex;
        justify-content: space-between;
        align-items: flex-end;
        flex-wrap: wrap;
        gap: 1rem;
    }

    .hero-title {
        font-size: 1.6rem;
        font-weight: 700;
        color: #ffffff;
        margin: 0;
        letter-spacing: -0.02em;
    }

    .hero-sub {
        font-size: 0.9rem;
        color: #dbeafe;
        margin: 0.25rem 0 0.85rem 0;
    }

    .hero-remind {
        font-size: 0.8rem;
        color: #e0e7ff;
        display: inline-flex;
        align-items: center;
        gap: 0.4rem;
    }

    .quick-actions {
        display: flex;
        gap: 0.85rem;
        align-items: center;
        flex-wrap: wrap;
    }

    .qa-item {
        display: flex;
        flex-direction: column;
        align-items: center;
        gap: 0.3rem;
        font-size: 0.7rem;
        color: #e0e7ff;
        font-weight: 500;
    }

    .qa-circle {
        width: 38px;
        height: 38px;
        border-radius: 50%;
        background: rgba(255, 255, 255, 0.18);
        border: 1px solid rgba(255, 255, 255, 0.28);
        display: flex;
        align-items: center;
        justify-content: center;
    }

    /* 5 KPI Cards */
    .kpi-card {
        background-color: #ffffff;
        border: 1px solid #eaecf0;
        border-radius: 14px;
        padding: 0.9rem 1.05rem;
        box-shadow: 0 2px 8px rgba(16, 24, 40, 0.04);
        margin-bottom: 1rem;
    }
    .kpi-top {
        display: flex;
        justify-content: space-between;
        align-items: center;
        font-size: 0.8rem;
        color: #475467;
        font-weight: 600;
        margin-bottom: 0.55rem;
    }
    .kpi-bottom {
        display: flex;
        justify-content: space-between;
        align-items: baseline;
    }
    .kpi-left {
        display: flex;
        align-items: center;
        gap: 0.45rem;
        font-size: 1.35rem;
        font-weight: 700;
        color: #101828;
    }
    .kpi-delta {
        font-size: 0.74rem;
        color: #16a34a;
        font-weight: 600;
    }

    /* Card headers & containers */
    div[data-testid="stVerticalBlockBorderWrapper"] {
        background-color: #ffffff;
        border: 1px solid #eaecf0 !important;
        border-radius: 14px !important;
        box-shadow: 0 2px 10px rgba(16, 24, 40, 0.03);
        padding: 0.45rem;
    }

    .card-hdr {
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding-bottom: 0.55rem;
        margin-bottom: 0.55rem;
        border-bottom: 1px solid #f2f4f7;
        font-weight: 600;
        font-size: 0.95rem;
        color: #101828;
    }
    .card-hdr-left {
        display: flex;
        align-items: center;
        gap: 0.45rem;
    }

    .res-stay {
        background-color: #ecfdf3;
        border: 1px solid #abefc6;
        border-radius: 12px;
        padding: 1rem 1.2rem;
        color: #067647;
        margin-bottom: 1rem;
    }
    .res-leave {
        background-color: #fef3f2;
        border: 1px solid #fecdca;
        border-radius: 12px;
        padding: 1rem 1.2rem;
        color: #b42318;
        margin-bottom: 1rem;
    }

    /* Tombol utama di semua versi Streamlit */
    div.stButton > button[kind="primary"],
    div.stButton > button[data-testid="stBaseButton-primary"] {
        background-color: #1654ec !important;
        border-color: #1654ec !important;
        color: #ffffff !important;
        border-radius: 999px !important;
        font-weight: 600 !important;
        padding: 0.55rem 1.25rem;
    }
    div.stButton > button[kind="primary"]:hover,
    div.stButton > button[data-testid="stBaseButton-primary"]:hover {
        background-color: #1244c4 !important;
        border-color: #1244c4 !important;
    }
</style>
""", unsafe_allow_html=True)

def icon(name, color="475467", size=16):
    return f'<img src="https://api.iconify.design/lucide/{name}.svg?color=%23{color}" width="{size}" height="{size}" style="vertical-align:middle;" />'

def find_model():
    project = Path(__file__).resolve().parent
    filename = "model_pindah_kerja.joblib"
    shipped_model = project / filename
    if shipped_model.is_file():
        return shipped_model
    runs = [
        model
        for folder in ("output_lokal", "output_colab")
        for model in (project / folder).glob(f"*/{filename}")
        if model.is_file()
    ]
    return max(runs, key=lambda model: model.parent.name, default=None)


@st.cache_resource
def load_model(path, modified_ns):
    # modified_ns membuat cache diperbarui saat file model diganti.
    return joblib.load(path)


model_path = find_model()
if model_path is None:
    st.error(
        "Model belum tersedia. Letakkan model_pindah_kerja.joblib di samping app.py "
        "atau jalankan kembali pelatihan lokal."
    )
    st.stop()

model_revision = (model_path, model_path.stat().st_mtime_ns)
try:
    bundle = load_model(*model_revision)
except (OSError, EOFError, ImportError, ValueError, UnpicklingError) as error:
    st.error(f"Model gagal dimuat. Periksa file model dan versi pustaka. {error}")
    st.stop()

pipeline = bundle['pipeline']
features = bundle['features']
num_features = bundle['num_features']
cat_options = bundle.get('cat_options', {})
defaults = bundle['default_values']
metrics = bundle.get('metrics', {})
def fmt_pct(key):
    v = metrics.get(key)
    return f"{v*100:.2f}%" if v is not None else "-"
n_test_label = f"{metrics.get('n_test', 0):,} data uji" if metrics.get('n_test') else "-"
top_features = bundle.get('top_features', {})
model_name = escape(bundle['model_name'])
short_model_name = {
    'Random Forest': 'RF', 'Logistic Regression': 'LR', 'Voting Classifier': 'Voting'
}.get(model_name, model_name)

steps = pipeline.named_steps
preprocessor = steps.get("prep", steps.get("preprocessor"))
transformers = preprocessor.named_transformers_
numeric_steps = transformers["num"].named_steps
scaler = numeric_steps.get("scale", numeric_steps.get("scaler", "passthrough"))
sampler = steps.get("smote", "passthrough")
classifier = steps["classifier"]
pipeline_labels = ["Imputasi", "One-hot encoding"]
if scaler != "passthrough":
    pipeline_labels.append(type(scaler).__name__)
if sampler != "passthrough":
    pipeline_labels.append(type(sampler).__name__)
if getattr(classifier, "class_weight", None) == "balanced":
    pipeline_labels.append("Bobot kelas seimbang")
pipeline_labels.append(bundle["model_name"])
balance_label = "Bobot kelas" if getattr(classifier, "class_weight", None) == "balanced" else "Validasi"
if sampler != "passthrough":
    balance_label = type(sampler).__name__

# Batas simulasi mengikuti skala fitur dan rentang data UAS.
# Nilai 21 dan 5 mewakili kategori >20 dan >4 pada preprocessing.
input_limits = {
    "indeks_pembangunan_kota": (1, 0.001, "%.3f"),
    "jarak_rumah_ke_kantor_km": (60, 0.1, "%.1f"),
    "lama_pengalaman_thn": (21, 0.5, "%.1f"),
    "jeda_pindah_kerja_thn": (5, 1, "%d"),
    "skor_kepuasan_kerja": (100, 0.1, "%.1f"),
    "persentase_kenaikan_gaji": (20, 0.01, "%.2f"),
    "estimasi_gaji_bulanan_juta": (44, 0.001, "%.3f"),
    "jam_pelatihan": (4200, 1, "%d"),
    "skor_tes_awal": (100, 0.1, "%.1f"),
    "jumlah_modul_selesai": (44, 1, "%d"),
}

# Inisialisasi state halaman & data input
if st.session_state.get("model_revision") != model_revision:
    st.session_state["model_revision"] = model_revision
    st.session_state.pop("saved_input_df", None)
    st.session_state.pop("last_result", None)
    for feature in features:
        st.session_state.pop(f"crm2_{feature}", None)

if "active_page" not in st.session_state:
    st.session_state["active_page"] = "Simulasi & Prediksi"
if "saved_input_df" not in st.session_state:
    st.session_state["saved_input_df"] = pd.DataFrame([{col: defaults[col] for col in features}])[features]
if "last_result" not in st.session_state:
    st.session_state["last_result"] = None

pages = [
    "Simulasi & Prediksi",
    "Hasil Prediksi Model",
    "Ringkasan Data Input",
    "Analisis Fitur & Model",
    "Hasil Running Colab",
]


def go_to(page_name):
    st.session_state["active_page"] = page_name


# Sidebar Navbar
with st.sidebar:
    st.markdown("""
    <div class="brand-row">
        <img src="https://api.iconify.design/ph/sparkle-fill.svg?color=%231654ec" width="24" height="24" />
        <span>BengKod DS</span>
    </div>
    """, unsafe_allow_html=True)

    for page_name in pages:
        btn_type = "primary" if st.session_state["active_page"] == page_name else "secondary"
        st.button(
            page_name, key=f"nav_{page_name}", type=btn_type, width="stretch",
            on_click=go_to, args=(page_name,),
        )

    st.divider()
    st.caption("**Pipeline Aktif:**")
    st.caption(" → ".join(pipeline_labels))

GAYA_TABEL_COLAB = """
<style>
.colab-grid {
    overflow: auto;
    max-height: min(65vh, 620px);
    border: 1px solid #dce0e3;
    border-radius: 9px;
    background: white;
    color-scheme: light;
}
.colab-grid:focus-visible { outline: 2px solid #1654ec; outline-offset: -2px; }
.colab-grid table.dataframe {
    width: max-content;
    min-width: 100%;
    margin: 0;
    border: 0;
    border-collapse: separate;
    border-spacing: 0;
    font: 14px/1.5 -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
    font-variant-numeric: tabular-nums;
    color: #181b20;
}
.colab-grid .dataframe :is(th, td) {
    padding: 10px 15px;
    height: 42px;
    box-sizing: border-box;
    max-width: min(420px, 72vw);
    overflow-wrap: anywhere;
    vertical-align: middle;
    text-align: left;
    border: 0;
    border-right: 1px solid #e0e3e6;
    border-bottom: 1px solid #e0e3e6;
    background: white;
    font: inherit;
}
.colab-grid .dataframe tr > :last-child { border-right: 0; }
.colab-grid .dataframe tbody tr:last-child > * { border-bottom: 0; }
.colab-grid .dataframe thead { position: sticky; top: 0; z-index: 2; }
.colab-grid .dataframe thead th { font-weight: 600; color: #101318; }
.colab-grid .dataframe th:first-child {
    position: sticky;
    left: 0;
    z-index: 1;
    min-width: 52px;
    max-width: min(300px, 35vw);
    color: #47515e;
    box-shadow: 1px 0 #e0e3e6;
}
.colab-grid .dataframe th:first-child,
.colab-grid .dataframe td { font-variant-numeric: tabular-nums; }
.colab-grid .dataframe th:first-child { text-align: center; }
.colab-grid .dataframe thead tr:first-child th:first-child:empty::before { content: "#"; }
.colab-grid .dataframe tbody tr:hover > * { background: #f3f7fc; }
@media (max-width: 600px) {
    .colab-grid .dataframe :is(th, td) { padding: 8px 10px; font-size: 13px; }
}
</style>
"""


def tampilkan_output(output):
    data = output.get("data", {})
    if output.get("output_type") == "error":
        st.error(f"{output.get('ename')} · {output.get('evalue')}")
    elif "image/png" in data:
        st.image(base64.b64decode("".join(data["image/png"])))
    elif "text/html" in data and "<table" in "".join(data["text/html"]):
        html = "".join(data["text/html"])
        table = html[html.index("<table"):html.rindex("</table>") + 8]
        st.html(f'<div class="colab-grid" role="region" aria-label="Tabel hasil Colab" tabindex="0">{table}</div>')
    elif "text/markdown" in data:
        st.markdown("".join(data["text/markdown"]))
    else:
        text = "".join(output.get("text", data.get("text/plain", ""))).strip()
        if text:
            st.code(text, language=None)


def tampilkan_notebook():
    st.html(GAYA_TABEL_COLAB)
    st.title("Hasil Running Colab")
    report = model_path.with_name("hasil_colab.ipynb")
    if not report.is_file():
        st.info("Tambahkan hasil_colab.ipynb dari ZIP ekspor Colab di folder yang sama dengan model.")
        return
    notebook = json.loads(report.read_text(encoding="utf-8"))
    st.caption("Laporan publik memuat hasil agregat. Contoh baris peserta dan log akses Drive telah disisihkan.")
    st.download_button("Unduh notebook beserta hasil", report.read_bytes(), file_name=report.name)
    for cell in notebook["cells"]:
        source = "".join(cell["source"])
        if cell["cell_type"] == "markdown":
            st.markdown(source)
        elif cell["cell_type"] == "code":
            with st.container(border=True):
                st.caption(f"[{cell.get('execution_count') or ' '}]")
                st.code(source, language="python", line_numbers=True)
                for output in cell.get("outputs", []):
                    tampilkan_output(output)


if st.session_state["active_page"] == "Hasil Running Colab":
    tampilkan_notebook()
    st.stop()

# Royal Blue Hero Banner
st.markdown(f"""
<div class="crm-hero">
    <div class="hero-top-bar">
        <div class="hero-pill-group">
            <span class="hero-pill">{icon("calendar", "ffffff", 14)} UAS 2026/2027</span>
            <span class="hero-pill">{icon("search", "ffffff", 14)} Prediksi Keinginan Pindah Kerja Peserta Pelatihan</span>
        </div>
        <div class="hero-pill-group">
            <span class="hero-pill">{icon("layers", "ffffff", 14)} {model_name} (Tuned)</span>
        </div>
    </div>
    <div class="hero-main">
        <div>
            <h1 class="hero-title">Prediksi Keinginan Pindah Kerja.</h1>
            <p class="hero-sub">Analisis potensi retensi dan perpindahan kerja peserta pelatihan secara interaktif.</p>
            <div class="hero-remind">{icon("clock", "e0e7ff", 14)} Model terpilih melalui cross-validation · F1 uji {fmt_pct("f1")}</div>
        </div>
        <div class="quick-actions">
            <div class="qa-item"><div class="qa-circle">{icon("database", "ffffff", 16)}</div><span>EDA</span></div>
            <div class="qa-item"><div class="qa-circle">{icon("filter", "ffffff", 16)}</div><span>Clean</span></div>
            <div class="qa-item"><div class="qa-circle">{icon("scale", "ffffff", 16)}</div><span>{balance_label}</span></div>
            <div class="qa-item"><div class="qa-circle">{icon("sliders", "ffffff", 16)}</div><span>Tuning</span></div>
            <div class="qa-item"><div class="qa-circle">{icon("check-circle", "ffffff", 16)}</div><span>Deploy</span></div>
        </div>
    </div>
</div>
""", unsafe_allow_html=True)

# 5 KPI Cards di bawah Banner
k1, k2, k3, k4, k5 = st.columns(5, gap="small")
with k1:
    st.markdown(f'<div class="kpi-card"><div class="kpi-top"><span>Model Terpilih</span></div><div class="kpi-bottom"><div class="kpi-left">{icon("cpu", "101828", 18)} <span>{short_model_name}</span></div><span class="kpi-delta">Tuned</span></div></div>', unsafe_allow_html=True)
with k2:
    st.markdown(f'<div class="kpi-card"><div class="kpi-top"><span>Accuracy</span></div><div class="kpi-bottom"><div class="kpi-left">{icon("check-square", "101828", 18)} <span>{fmt_pct("accuracy")}</span></div><span class="kpi-delta">{n_test_label}</span></div></div>', unsafe_allow_html=True)
with k3:
    st.markdown(f'<div class="kpi-card"><div class="kpi-top"><span>Precision</span></div><div class="kpi-bottom"><div class="kpi-left">{icon("target", "101828", 18)} <span>{fmt_pct("precision")}</span></div><span class="kpi-delta">Kelas 1</span></div></div>', unsafe_allow_html=True)
with k4:
    st.markdown(f'<div class="kpi-card"><div class="kpi-top"><span>Recall</span></div><div class="kpi-bottom"><div class="kpi-left">{icon("activity", "101828", 18)} <span>{fmt_pct("recall")}</span></div><span class="kpi-delta">Kelas 1</span></div></div>', unsafe_allow_html=True)
with k5:
    st.markdown(f'<div class="kpi-card"><div class="kpi-top"><span>F1-Score</span></div><div class="kpi-bottom"><div class="kpi-left">{icon("award", "101828", 18)} <span>{fmt_pct("f1")}</span></div><span class="kpi-delta">Utama</span></div></div>', unsafe_allow_html=True)

grup_demografi = [
    'kode_kota', 'indeks_pembangunan_kota', 'jarak_rumah_ke_kantor_km',
    'jenis_kelamin', 'status_kuliah', 'pendidikan', 'jurusan'
]
grup_pekerjaan = [
    'pengalaman_relevan', 'lama_pengalaman_thn', 'jeda_pindah_kerja_thn',
    'ukuran_perusahaan', 'tipe_perusahaan', 'skor_kepuasan_kerja',
    'persentase_kenaikan_gaji', 'estimasi_gaji_bulanan_juta'
]
grup_pelatihan = [
    'jam_pelatihan', 'skor_tes_awal', 'jumlah_modul_selesai',
    'sumber_info', 'akses_lamaran_linkedin', 'sertifikasi_it', 'kegiatan_ekstrakurikuler'
]

def render_input(col, container, saved_row):
    label = col.replace('_', ' ').title()
    cur_val = saved_row[col] if col in saved_row else defaults[col]
    if col in num_features:
        batas, langkah, pola = input_limits[col]
        tipe = int if pola == "%d" else float
        petunjuk = {"lama_pengalaman_thn": " Masukkan 21 untuk lebih dari 20 tahun.",
                    "jeda_pindah_kerja_thn": " Masukkan 5 untuk lebih dari 4 tahun."}
        return container.number_input(
            label=label, min_value=tipe(0), max_value=tipe(batas), value=tipe(cur_val),
            key=f"crm2_{col}", step=langkah, format=pola,
            help=f"Rentang simulasi 0–{batas}." + petunjuk.get(col, ""),
        )
    options = cat_options.get(col, [str(defaults[col])])
    cur_str = str(cur_val)
    default_idx = options.index(cur_str) if cur_str in options else 0
    return container.selectbox(label=label, options=options, index=default_idx, key=f"crm2_{col}")


def predict_current_input():
    saved_row = st.session_state["saved_input_df"].iloc[0]
    row = {col: st.session_state.get(f"crm2_{col}", saved_row[col]) for col in features}
    for col in num_features:
        batas, _, pola = input_limits[col]
        nilai = row[col]
        if nilai is None or not 0 <= nilai <= batas or (pola == "%d" and not float(nilai).is_integer()):
            st.session_state["last_result"] = None
            st.session_state["input_error"] = f"Periksa {col.replace('_', ' ')}. Rentang simulasi 0–{batas}."
            return
    input_df = pd.DataFrame([row], columns=features)
    predictions = pipeline.predict(input_df)
    probabilities = pipeline.predict_proba(input_df)[0]
    by_class = dict(zip(pipeline.classes_, probabilities, strict=True))
    st.session_state["saved_input_df"] = input_df
    st.session_state["last_result"] = {
        "pred": int(predictions[0]),
        "proba_stay": float(by_class[0]),
        "proba_leave": float(by_class[1]),
    }
    go_to("Hasil Prediksi Model")


current_page = st.session_state["active_page"]

# ==================== PAGE 1: SIMULASI & PREDIKSI ====================
if current_page == "Simulasi & Prediksi":
    saved_row = st.session_state["saved_input_df"].iloc[0].to_dict()
    if pesan := st.session_state.pop("input_error", None):
        st.error(pesan)
    st.caption("Arahkan kursor ke tanda tanya untuk melihat batas simulasi. Gunakan 21 untuk pengalaman di atas 20 tahun dan 5 untuk jeda di atas 4 tahun.")
    user_input = {}
    c1, c2, c3 = st.columns(3, gap="medium")

    with c1:
        with st.container(border=True, height=760):
            st.markdown(f'<div class="card-hdr"><div class="card-hdr-left">{icon("users", "1654ec", 16)}<span>Demografi & Pendidikan</span></div></div>', unsafe_allow_html=True)
            for col in grup_demografi:
                if col in features:
                    user_input[col] = render_input(col, st, saved_row)

    with c2:
        with st.container(border=True, height=760):
            st.markdown(f'<div class="card-hdr"><div class="card-hdr-left">{icon("briefcase", "1654ec", 16)}<span>Pengalaman & Pekerjaan</span></div></div>', unsafe_allow_html=True)
            for col in grup_pekerjaan:
                if col in features:
                    user_input[col] = render_input(col, st, saved_row)

    with c3:
        with st.container(border=True, height=760):
            st.markdown(f'<div class="card-hdr"><div class="card-hdr-left">{icon("graduation-cap", "1654ec", 16)}<span>Pelatihan & Aktivitas</span></div></div>', unsafe_allow_html=True)
            for col in grup_pelatihan:
                if col in features:
                    user_input[col] = render_input(col, st, saved_row)

    for col in features:
        if col not in user_input:
            user_input[col] = defaults[col]

    input_df = pd.DataFrame([user_input])[features]
    if not input_df.equals(st.session_state["saved_input_df"]):
        st.session_state["last_result"] = None
    st.session_state["saved_input_df"] = input_df

    with st.container(border=True):
        act_l, act_r = st.columns([2.2, 1], vertical_alignment="center")
        with act_l:
            st.markdown(f'<div class="card-hdr-left" style="font-weight:600;font-size:1rem;">{icon("sparkles", "1654ec", 17)}<span>Jalankan Prediksi</span></div>', unsafe_allow_html=True)
            st.caption("Setelah menekan tombol, Anda akan diarahkan otomatis ke halaman Hasil Prediksi Model.")
        with act_r:
            st.button(
                "Prediksi Keinginan Pindah Kerja", type="primary", width="stretch",
                on_click=predict_current_input,
            )

# ==================== PAGE 2: HASIL PREDIKSI MODEL ====================
elif current_page == "Hasil Prediksi Model":
    with st.container(border=True):
        st.markdown(f'<div class="card-hdr"><div class="card-hdr-left">{icon("sparkles", "1654ec", 16)}<span>Hasil Prediksi Model</span></div></div>', unsafe_allow_html=True)

        res = st.session_state.get("last_result")
        if res is None:
            st.info("Belum ada prediksi yang dijalankan. Silakan isi parameter pada halaman Simulasi & Prediksi terlebih dahulu.")
            st.button(
                "Ke Halaman Simulasi & Prediksi", type="primary",
                on_click=go_to, args=("Simulasi & Prediksi",),
            )
        else:
            pred = res["pred"]
            proba_stay = res["proba_stay"]
            proba_leave = res["proba_leave"]

            res_l, res_r = st.columns([1.3, 1], gap="large")
            with res_l:
                if pred == 1:
                    st.markdown(f"""
                    <div class="res-leave">
                        <strong style="font-size:1.1rem;">Berpotensi Ingin Pindah Kerja</strong><br>
                        <span style="font-size:0.95rem;">Peserta diprediksi berpotensi mencari pekerjaan baru (probabilitas: <b>{proba_leave*100:.1f}%</b>).</span>
                    </div>
                    """, unsafe_allow_html=True)
                else:
                    st.markdown(f"""
                    <div class="res-stay">
                        <strong style="font-size:1.1rem;">Cenderung Bertahan (Tidak Pindah)</strong><br>
                        <span style="font-size:0.95rem;">Peserta diprediksi cenderung bertahan di pekerjaan saat ini (probabilitas pindah: <b>{proba_leave*100:.1f}%</b>).</span>
                    </div>
                    """, unsafe_allow_html=True)

                m1, m2, m3 = st.columns(3)
                m1.metric("Keputusan", "Pindah (1)" if pred == 1 else "Bertahan (0)")
                m2.metric("Prob. Bertahan", f"{proba_stay*100:.1f}%")
                m3.metric("Prob. Pindah", f"{proba_leave*100:.1f}%")

                st.write("**Indikator Risiko Pindah Kerja:**")
                st.progress(min(max(proba_leave, 0.0), 1.0))

            with res_r:
                prob_df = pd.DataFrame({
                    'Kelas': ['Bertahan (0)', 'Ingin Pindah (1)'],
                    'Probabilitas': [proba_stay, proba_leave]
                }).set_index('Kelas')
                st.bar_chart(prob_df, height=280)

            b1, b2, _ = st.columns([1, 1, 2])
            with b1:
                st.button(
                    "Ubah Input & Prediksi Ulang", type="primary", width="stretch",
                    on_click=go_to, args=("Simulasi & Prediksi",),
                )
            with b2:
                st.button(
                    "Lihat Ringkasan Data Input", width="stretch",
                    on_click=go_to, args=("Ringkasan Data Input",),
                )

# ==================== PAGE 3: RINGKASAN DATA INPUT ====================
elif current_page == "Ringkasan Data Input":
    input_df = st.session_state["saved_input_df"]
    with st.container(border=True):
        st.markdown(f'<div class="card-hdr"><div class="card-hdr-left">{icon("table", "1654ec", 16)}<span>Ringkasan Data Input Peserta</span></div></div>', unsafe_allow_html=True)
        st.caption("Menampilkan seluruh nilai fitur peserta yang saat ini digunakan untuk prediksi.")
        st.dataframe(input_df, width="stretch")

    with st.container(border=True):
        st.markdown(f'<div class="card-hdr"><div class="card-hdr-left">{icon("list", "1654ec", 16)}<span>Detail Nilai per Fitur</span></div></div>', unsafe_allow_html=True)
        detail_df = pd.DataFrame({
            "Fitur": [c.replace("_", " ").title() for c in input_df.columns],
            "Nama Kolom": input_df.columns.tolist(),
            "Nilai Input": [str(v) for v in input_df.iloc[0].values]
        })
        st.dataframe(detail_df, width="stretch", hide_index=True)

# ==================== PAGE 4: ANALISIS FITUR & MODEL ====================
elif current_page == "Analisis Fitur & Model":
    with st.container(border=True):
        st.subheader("Mengapa model ini dipilih?")
        st.write(f"**{model_name}** meraih rata-rata F1 validasi silang tertinggi di antara tiga model utama setelah GridSearchCV. "
                 "Simulasi dilakukan sebelum peserta mengajukan resign. Fitur status pengajuan resign yang tersedia pada Direct Modeling dikeluarkan agar tidak membocorkan informasi tersebut.")
        report = model_path.with_name("hasil_colab.ipynb")
        if report.is_file():
            ringkas = json.loads(report.read_text(encoding="utf-8"))["metadata"].get("evaluasi_uas")
            if ringkas and ringkas["model"] == model_name and abs(ringkas["f1"] - metrics["f1"]) < 1e-8:
                kiri, kanan = st.columns(2)
                kiri.metric("F1 validasi silang · 5 fold", f"{ringkas['cv']:.2%}")
                kanan.metric("F1 uji · model aplikasi", fmt_pct("f1"))
                st.markdown("**Eksperimen lanjutan pada data uji yang sama**")
                st.dataframe(pd.DataFrame(ringkas["tambahan"]), hide_index=True, width="stretch",
                             column_config={k: st.column_config.NumberColumn(format="%.2f%%")
                                            for k in ("Accuracy", "Precision", "Recall", "F1")})
                st.caption("RF awal adalah model aplikasi. Perbandingan lanjutan bersifat eksploratif karena data uji sudah digunakan sebelumnya. Konfirmasi pada data baru diperlukan sebelum mengganti model.")

    with st.container(border=True):
        st.markdown(f'<div class="card-hdr"><div class="card-hdr-left">{icon("bar-chart-2", "1654ec", 16)}<span>Top 10 Fitur Paling Berpengaruh ({model_name})</span></div></div>', unsafe_allow_html=True)
        if top_features:
            fi_df = pd.DataFrame({
                'Fitur': list(top_features.keys()),
                'Penurunan F1': list(top_features.values())
            }).set_index('Fitur')
            st.bar_chart(fi_df, height=360)

    with st.container(border=True):
        st.markdown(f'<div class="card-hdr"><div class="card-hdr-left">{icon("book-open", "1654ec", 16)}<span>Keterangan Fitur Input</span></div></div>', unsafe_allow_html=True)
        st.markdown("""
        - **Demografi & Pendidikan:** `kode_kota`, `indeks_pembangunan_kota` (0–1), `jenis_kelamin`, `status_kuliah`, `pendidikan`, `jurusan`, `kegiatan_ekstrakurikuler`.
        - **Pengalaman & Pekerjaan:** `pengalaman_relevan`, `lama_pengalaman_thn`, `jeda_pindah_kerja_thn`, `ukuran_perusahaan`, `tipe_perusahaan`, `skor_kepuasan_kerja`, `persentase_kenaikan_gaji`, `estimasi_gaji_bulanan_juta`, `jarak_rumah_ke_kantor_km`.
        - **Pelatihan & Aktivitas:** `jam_pelatihan`, `skor_tes_awal` (0–100), `jumlah_modul_selesai`, `sumber_info`, `akses_lamaran_linkedin`, `sertifikasi_it`.
        """)
