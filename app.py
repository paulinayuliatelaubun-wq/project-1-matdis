import math
import streamlit as st

st.set_page_config(
    page_title="KargoNest · Kalkulator Tarif Pengiriman",
    page_icon="📦",
    layout="wide",
)

# --- DATA FUNGSI LOGIKA LOGISTIK & MATEMATIKA ---
FUNGSI_ZONA = {
    "Zona 1 (Dalam Kota)": (5000, 3000),
    "Zona 2 (Antar Kota / Dalam Provinsi)": (10000, 5000),
    "Zona 3 (Antar Pulau / Luar Provinsi)": (20000, 8000),
}

FUNGSI_LAYANAN = {
    "Reguler": 1.0,
    "Kilat": 1.5,
}

ZONA_PLACEHOLDER = "-- Pilih Zona Tujuan --"
ZONA_OPTIONS = [ZONA_PLACEHOLDER] + list(FUNGSI_ZONA.keys())
LAYANAN_OPTIONS = list(FUNGSI_LAYANAN.keys())


def format_rupiah(angka: float) -> str:
    return f"Rp{round(angka):,}".replace(",", ".")


# --- STYLING ESTETIK (KARGO & KRAFT GRID MODERN) ---
st.markdown(
    """
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

        html, body, [class*="css"] {
            font-family: 'Plus Jakarta Sans', sans-serif;
        }

        /* Latar belakang bertema KargoNest: kertas kraft hangat + pola grid rute/kardus halus */
        .stApp {
            background-color: #F4EFE6;
            background-image:
                radial-gradient(circle at 12% 8%, rgba(209, 96, 61, 0.10) 0%, transparent 38%),
                radial-gradient(circle at 90% 14%, rgba(74, 107, 93, 0.10) 0%, transparent 40%),
                url("data:image/svg+xml,%3Csvg width='64' height='64' viewBox='0 0 64 64' xmlns='http://www.w3.org/2000/svg'%3E%3Cg fill='none' stroke='%23C9B9A3' stroke-opacity='0.28' stroke-width='1'%3E%3Cpath d='M64 0H0V64'/%3E%3Cpath d='M32 0v64M0 32h64' stroke-dasharray='3 5'/%3E%3C/g%3E%3C/svg%3E");
            color: #1A242D;
        }

        .block-container {
            padding-top: 1.8rem;
            padding-bottom: 2.5rem;
            max-width: 1180px;
        }

        /* Hero Banner dengan aksen pita/label pengiriman */
        .hero-card {
            position: relative;
            background: linear-gradient(120deg, #1A242D 0%, #273746 58%, #B85232 100%);
            color: #FFFDF9;
            padding: 2rem 2.25rem;
            border-radius: 22px;
            border: 1px solid rgba(255, 255, 255, 0.14);
            box-shadow: 0 18px 36px rgba(26, 36, 45, 0.14);
            margin-bottom: 1.35rem;
            overflow: hidden;
        }
        .hero-card::after {
            content: "NEST · EXPRESS · ROUTE";
            position: absolute;
            right: 24px;
            bottom: 18px;
            font-size: 0.72rem;
            letter-spacing: 0.24em;
            color: rgba(255, 253, 249, 0.24);
            font-weight: 700;
        }
        .hero-badge {
            display: inline-flex;
            align-items: center;
            gap: 6px;
            background: rgba(255, 253, 249, 0.14);
            border: 1px solid rgba(255, 253, 249, 0.24);
            padding: 0.28rem 0.8rem;
            border-radius: 999px;
            font-size: 0.78rem;
            font-weight: 600;
            letter-spacing: 0.04em;
            margin-bottom: 0.8rem;
        }
        .hero-title {
            font-size: 2.15rem;
            font-weight: 800;
            margin: 0;
            line-height: 1.12;
            letter-spacing: -0.02em;
        }
        .hero-sub {
            color: #F4E9DC;
            margin: 0.6rem 0 0 0;
            font-size: 0.98rem;
            max-width: 780px;
        }

        /* Kartu panel ala label/kartu logistik */
        .panel-card {
            background: rgba(255, 253, 249, 0.92);
            backdrop-filter: blur(6px);
            border: 1px solid #DFD4C4;
            border-radius: 20px;
            padding: 1.4rem 1.5rem;
            box-shadow: 0 10px 24px rgba(26, 36, 45, 0.05);
            margin-bottom: 1rem;
        }
        .panel-tag {
            display: inline-block;
            font-size: 0.72rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.1em;
            color: #B85232;
            background: #FBECE6;
            padding: 0.2rem 0.6rem;
            border-radius: 999px;
            margin-bottom: 0.45rem;
        }
        .panel-heading {
            font-size: 1.22rem;
            font-weight: 750;
            color: #1A242D;
            margin: 0 0 0.9rem 0;
        }

        /* Kartu metrik output */
        .metric-box {
            background: #FFFDF9;
            border: 1px solid #DFD4C4;
            border-top: 4px solid #D1603D;
            border-radius: 18px;
            padding: 1.05rem 1.2rem;
            box-shadow: 0 8px 20px rgba(26, 36, 45, 0.05);
            height: 100%;
        }
        .metric-box.accent-sage {
            border-top-color: #4A6B5D;
        }
        .metric-label {
            font-size: 0.8rem;
            color: #5C6B78;
            font-weight: 600;
        }
        .metric-value {
            font-size: 1.42rem;
            font-weight: 800;
            color: #1A242D;
            margin-top: 0.3rem;
        }

        .empty-state {
            background: #FAF6F0;
            border: 1.5px dashed #CEBFA9;
            border-radius: 16px;
            padding: 1.25rem 1.35rem;
            color: #4A5865;
            font-size: 0.94rem;
            line-height: 1.55;
        }

        /* Expander & tombol */
        div[data-testid="stExpander"] {
            background: rgba(255, 253, 249, 0.9);
            border: 1px solid #DFD4C4;
            border-radius: 16px;
            margin-top: 0.9rem;
        }
        div.stButton > button[kind="primary"] {
            background: linear-gradient(135deg, #D1603D 0%, #B44B2B 100%);
            border: none;
            color: #FFFFFF;
            font-weight: 700;
            border-radius: 12px;
            padding: 0.55rem 1rem;
            box-shadow: 0 6px 14px rgba(180, 75, 43, 0.24);
        }
        div.stButton > button[kind="primary"]:hover {
            background: linear-gradient(135deg, #B44B2B 0%, #963B20 100%);
        }
        div.stButton > button[kind="secondary"] {
            border-radius: 12px;
            border: 1px solid #CFC2AF;
            background: #FFFDF9;
            color: #1A242D;
            font-weight: 600;
        }

        .footer-thanks {
            text-align: center;
            margin-top: 2.2rem;
            padding: 1.35rem 1.5rem;
            border-radius: 18px;
            background: rgba(255, 253, 249, 0.78);
            border: 1px solid #DFD4C4;
            color: #4A5865;
            font-size: 0.95rem;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

# --- INISIALISASI STATE ---
if "berat_input" not in st.session_state:
    st.session_state["berat_input"] = 0.0
if "zona_input" not in st.session_state:
    st.session_state["zona_input"] = ZONA_PLACEHOLDER
if "layanan_input" not in st.session_state:
    st.session_state["layanan_input"] = None
if "radio_counter" not in st.session_state:
    st.session_state["radio_counter"] = 0
if "hasil_perhitungan" not in st.session_state:
    st.session_state["hasil_perhitungan"] = None
if "pesan_peringatan" not in st.session_state:
    st.session_state["pesan_peringatan"] = None


def reset_form() -> None:
    st.session_state["berat_input"] = 0.0
    st.session_state["zona_input"] = ZONA_PLACEHOLDER
    st.session_state["layanan_input"] = None
    st.session_state["radio_counter"] += 1
    st.session_state["hasil_perhitungan"] = None
    st.session_state["pesan_peringatan"] = None


# --- HERO HEADER ---
st.markdown(
    """
    <div class="hero-card">
        <div class="hero-badge">📦 KARGONEST · SMART PARCEL PRICING</div>
        <h1 class="hero-title">KargoNest</h1>
        <p class="hero-sub">
            Kalkulator Tarif Pengiriman Modern · Fungsi <strong>Ceiling</strong> &amp; <strong>Komposisi</strong> ·
            Alur <strong>Input → Proses → Output</strong>
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

# --- PANEL INPUT & PROSES ---
col_input, col_proses = st.columns([1, 1.3], gap="large")

with col_input:
    st.markdown(
        '<div class="panel-card"><div class="panel-tag">Langkah 01</div>'
        '<div class="panel-heading">Input Perhitungan</div>',
        unsafe_allow_html=True,
    )
    berat = st.number_input(
        "Berat Paket (kg)",
        min_value=0.0,
        max_value=500.0,
        step=0.1,
        key="berat_input",
        help="Masukkan berat paket lebih dari 0 kg.",
    )
    zona = st.selectbox("Zona Tujuan", ZONA_OPTIONS, key="zona_input")

    current_layanan = st.session_state["layanan_input"]
    layanan_index = (
        LAYANAN_OPTIONS.index(current_layanan)
        if current_layanan in LAYANAN_OPTIONS
        else None
    )
    layanan = st.radio(
        "Jenis Layanan",
        LAYANAN_OPTIONS,
        index=layanan_index,
        horizontal=True,
        key=f"layanan_radio_{st.session_state['radio_counter']}",
    )
    st.session_state["layanan_input"] = layanan

    b_col1, b_col2 = st.columns(2)
    hitung_klik = b_col1.button("Hitung Ongkir", type="primary", use_container_width=True)
    b_col2.button("Reset", use_container_width=True, on_click=reset_form)
    st.markdown("</div>", unsafe_allow_html=True)

if hitung_klik:
    item_kosong = []
    if berat <= 0:
        item_kosong.append("Berat Ongkir")
    if zona == ZONA_PLACEHOLDER or zona not in FUNGSI_ZONA:
        item_kosong.append("Zona Tujuan")
    if layanan is None or layanan not in FUNGSI_LAYANAN:
        item_kosong.append("Jenis Layanan")

    if item_kosong:
        st.session_state["hasil_perhitungan"] = None
        if len(item_kosong) == 3:
            st.session_state["pesan_peringatan"] = (
                "Peringatan: silakan masukkan Berat Ongkir, Zona Tujuan, dan Jenis Layanan."
            )
        else:
            daftar_item = ", ".join(item_kosong)
            st.session_state["pesan_peringatan"] = (
                f"Peringatan: silakan lengkapi {daftar_item} terlebih dahulu sebelum menghitung ongkir."
            )
    else:
        st.session_state["pesan_peringatan"] = None
        berat_ceil = math.ceil(berat)
        biaya_dasar, tarif_kg = FUNGSI_ZONA[zona]
        pengali = FUNGSI_LAYANAN[layanan]

        subtotal_zona = biaya_dasar + (tarif_kg * berat_ceil)
        total_biaya = subtotal_zona * pengali

        st.session_state["hasil_perhitungan"] = {
            "berat": berat,
            "berat_ceil": berat_ceil,
            "zona": zona,
            "layanan": layanan,
            "biaya_dasar": biaya_dasar,
            "tarif_kg": tarif_kg,
            "pengali": pengali,
            "subtotal_zona": subtotal_zona,
            "total_biaya": total_biaya,
        }

hasil = st.session_state["hasil_perhitungan"]
peringatan = st.session_state["pesan_peringatan"]

with col_proses:
    st.markdown(
        '<div class="panel-card"><div class="panel-tag">Langkah 02</div>'
        '<div class="panel-heading">Proses &amp; Komposisi Matematika</div>',
        unsafe_allow_html=True,
    )
    if hasil is None:
        st.markdown(
            '<div class="empty-state">Isi berat paket (&gt; 0 kg), pilih zona tujuan, dan pilih jenis layanan, '
            "lalu tekan <strong>Hitung Ongkir</strong> untuk menampilkan substitusi fungsi ceiling dan komposisi.</div>",
            unsafe_allow_html=True,
        )
    else:
        zona_label = " ".join(hasil["zona"].split()[:2])
        st.markdown(
            f"""
- **Fungsi *Ceiling* Berat:** $\\lceil w \\rceil = \\lceil {hasil['berat']} \\rceil = \\mathbf{{{hasil['berat_ceil']}\\text{{ kg}}}}$
- **Fungsi Tarif Zona** $Z(z)$: Biaya dasar $B = \\mathbf{{{format_rupiah(hasil['biaya_dasar'])}}}$, Tarif/kg $T = \\mathbf{{{format_rupiah(hasil['tarif_kg'])}}}$
- **Fungsi Faktor Layanan** $k(s)$: $\\mathbf{{{hasil['pengali']}\\times}}$
- **Fungsi Komposisi Total Biaya:**
  $$f(w, z, s) = k(s) \\times \\big(B(z) + T(z) \\cdot \\lceil w \\rceil\\big)$$
  $$f({hasil['berat']}, \\text{{{zona_label}}}, \\text{{{hasil['layanan']}}}) = {hasil['pengali']} \\times \\big({round(hasil['biaya_dasar'])} + {round(hasil['tarif_kg'])} \\times {hasil['berat_ceil']}\\big) = \\mathbf{{{format_rupiah(hasil['total_biaya'])}}}$$
            """
        )
    st.markdown("</div>", unsafe_allow_html=True)

# --- PANEL OUTPUT ---
st.markdown(
    '<div class="panel-card"><div class="panel-tag">Langkah 03</div>'
    '<div class="panel-heading">Output &amp; Estimasi Tarif</div>',
    unsafe_allow_html=True,
)

if peringatan is not None:
    st.warning(peringatan)
elif hasil is None:
    st.markdown(
        '<div class="empty-state">Belum ada hasil yang dihitung. Klik <strong>Hitung Ongkir</strong> setelah melengkapi input.</div>',
        unsafe_allow_html=True,
    )
else:
    cards = [
        ("Total Ongkos Kirim", format_rupiah(hasil["total_biaya"]), ""),
        ("Berat Efektif (Ceiling)", f"{hasil['berat_ceil']} kg", "accent-sage"),
    ]
    cols = st.columns(2, gap="medium")
    for col, (label, value, extra_class) in zip(cols, cards):
        col.markdown(
            f'<div class="metric-box {extra_class}"><div class="metric-label">{label}</div>'
            f'<div class="metric-value">{value}</div></div>',
            unsafe_allow_html=True,
        )

    with st.expander("Lihat Rincian Langkah Perhitungan"):
        st.markdown(
            f"""
1. **Konversi/Pembulatan Berat:** Berat input **{hasil['berat']} kg** dibulatkan ke atas dengan fungsi *ceiling* menjadi **{hasil['berat_ceil']} kg**.
2. **Biaya Zona Sebelum Layanan:** {format_rupiah(hasil['biaya_dasar'])} + ({format_rupiah(hasil['tarif_kg'])} × {hasil['berat_ceil']}) = **{format_rupiah(hasil['subtotal_zona'])}**.
3. **Penerapan Layanan ({hasil['layanan']}):** {format_rupiah(hasil['subtotal_zona'])} × {hasil['pengali']} = **{format_rupiah(hasil['total_biaya'])}**.
            """
        )

st.markdown("</div>", unsafe_allow_html=True)

st.markdown(
    """
    <div class="footer-thanks">
        <strong>Terima kasih</strong> telah menggunakan <strong>KargoNest</strong>
    </div>
    """,
    unsafe_allow_html=True,
)