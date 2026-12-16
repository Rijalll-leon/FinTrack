import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import date

# Konfigurasi halaman
st.set_page_config(
    page_title="FinTrack",
    page_icon="💰",
    layout="wide"
)

# Desain tampilan
st.markdown("""
<style>
    .stApp {
        background-color: #F7F8F4;
    }

    [data-testid="stSidebar"] {
        background-color: #E1EEE6;
    }

    [data-testid="stMetric"] {
        background-color: #FFFFFF;
        border: 1px solid #D8E8DC;
        border-radius: 15px;
        padding: 20px;
    }

    .stButton > button {
        background-color: #40916C;
        color: white;
        border-radius: 8px;
        border: none;
    }

    h1, h2, h3 {
        color: #164E3D;
    }
</style>
""", unsafe_allow_html=True)

# Inisialisasi data transaksi
kolom = [
    "Tanggal", "Jenis", "Kategori",
    "Keterangan", "Nominal"
]

if "transaksi" not in st.session_state:
    st.session_state.transaksi = pd.DataFrame(
        columns=kolom
    )

if "anggaran" not in st.session_state:
    st.session_state.anggaran = 1500000

# Format mata uang rupiah
def rupiah(nilai):
    return f"Rp {nilai:,.0f}".replace(",", ".")

# Navigasi
st.sidebar.title("💰 FinTrack")
st.sidebar.caption("Smart Student Finance")

menu = st.sidebar.radio(
    "Menu Navigasi",
    [
        "🏠 Dashboard",
        "💸 Transaksi",
        "📊 Analisis Keuangan",
        "🎯 Anggaran",
        "📁 Kelola Data",
        "ℹ️ Tentang Kami"
    ]
)

st.sidebar.divider()
st.sidebar.info(
    "Track Your Money, Build Your Future."
)

# Pengolahan data
df = st.session_state.transaksi.copy()

df["Nominal"] = pd.to_numeric(
    df["Nominal"], errors="coerce"
).fillna(0)

df["Tanggal"] = pd.to_datetime(
    df["Tanggal"], errors="coerce"
)

pemasukan = df[df["Jenis"] == "Pemasukan"]
pengeluaran = df[df["Jenis"] == "Pengeluaran"]

total_masuk = pemasukan["Nominal"].sum()
total_keluar = pengeluaran["Nominal"].sum()
saldo = total_masuk - total_keluar


# ======================================
# MENU 1: DASHBOARD
# ======================================

if menu == "🏠 Dashboard":

    st.title("💰 FinTrack")
    st.write(
        "Kelola keuanganmu hari ini "
        "untuk masa depan yang lebih baik."
    )

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Total Pemasukan",
        rupiah(total_masuk)
    )

    c2.metric(
        "Total Pengeluaran",
        rupiah(total_keluar)
    )

    c3.metric(
        "Sisa Saldo",
        rupiah(saldo)
    )

    st.divider()

    if df.empty:
        st.info(
            "Belum ada transaksi. "
            "Silakan tambahkan transaksi melalui "
            "menu Transaksi."
        )

    else:
        c1, c2 = st.columns(2)

        with c1:
            st.subheader("Perbandingan Keuangan")

            ringkasan = pd.DataFrame({
                "Jenis": [
                    "Pemasukan", "Pengeluaran"
                ],
                "Nominal": [
                    total_masuk, total_keluar
                ]
            })

            fig = px.bar(
                ringkasan,
                x="Jenis",
                y="Nominal",
                color="Jenis",
                color_discrete_map={
                    "Pemasukan": "#40916C",
                    "Pengeluaran": "#D4A373"
                }
            )

            fig.update_layout(showlegend=False)

            st.plotly_chart(
                fig, use_container_width=True
            )

        with c2:
            st.subheader("Distribusi Pengeluaran")

            if not pengeluaran.empty:

                kategori = pengeluaran.groupby(
                    "Kategori", as_index=False
                )["Nominal"].sum()

                fig = px.pie(
                    kategori,
                    names="Kategori",
                    values="Nominal",
                    hole=0.5,
                    color_discrete_sequence=[
                        "#164E3D", "#40916C",
                        "#74C69D", "#D4A373",
                        "#B7B7A4", "#95B8D1"
                    ]
                )

                st.plotly_chart(
                    fig, use_container_width=True
                )

            else:
                st.info("Belum ada pengeluaran.")

        st.subheader("Transaksi Terbaru")

        st.dataframe(
            df.sort_values(
                "Tanggal", ascending=False
            ).head(5),
            use_container_width=True,
            hide_index=True
        )

        if saldo < 0:
            st.warning(
                "Pengeluaran melebihi pemasukan. "
                "Evaluasi kembali keuanganmu."
            )
        else:
            st.success(
                "Saldo tidak negatif. "
                "Tetap kelola pengeluaran dengan bijak."
            )


# ======================================
# MENU 2: TRANSAKSI
# ======================================

elif menu == "💸 Transaksi":

    st.title("💸 Kelola Transaksi")
    st.write("Catat pemasukan dan pengeluaranmu.")

    jenis = st.radio(
        "Jenis Transaksi",
        ["Pemasukan", "Pengeluaran"],
        horizontal=True
    )

    if jenis == "Pemasukan":
        pilihan = [
            "Uang Saku",
            "Gaji",
            "Beasiswa",
            "Bonus",
            "Lainnya"
        ]

    else:
        pilihan = [
            "Makanan",
            "Transportasi",
            "Kos",
            "Pendidikan",
            "Hiburan",
            "Belanja",
            "Kesehatan",
            "Lainnya"
        ]

    with st.form("form_transaksi"):

        c1, c2 = st.columns(2)

        with c1:
            tanggal = st.date_input(
                "Tanggal", date.today()
            )

            kategori = st.selectbox(
                "Kategori", pilihan
            )

        with c2:
            nominal = st.number_input(
                "Nominal (Rp)",
                min_value=100,
                step=1000
            )

            keterangan = st.text_input(
                "Keterangan"
            )

        simpan = st.form_submit_button(
            "Simpan Transaksi"
        )

    if simpan:

        data_baru = pd.DataFrame({
            "Tanggal": [tanggal],
            "Jenis": [jenis],
            "Kategori": [kategori],
            "Keterangan": [keterangan],
            "Nominal": [nominal]
        })

        st.session_state.transaksi = pd.concat(
            [
                st.session_state.transaksi,
                data_baru
            ],
            ignore_index=True
        )

        st.success("Transaksi berhasil disimpan.")

    st.divider()
    st.subheader("Riwayat Transaksi")

    data = st.session_state.transaksi.copy()

    if not data.empty:

        data["Tanggal"] = pd.to_datetime(
            data["Tanggal"]
        ).dt.date

        hasil_edit = st.data_editor(
            data,
            num_rows="dynamic",
            use_container_width=True,
            hide_index=True,
            column_config={
                "Tanggal": st.column_config.DateColumn(
                    required=True
                ),
                "Jenis": st.column_config.SelectboxColumn(
                    options=[
                        "Pemasukan", "Pengeluaran"
                    ],
                    required=True
                ),
                "Kategori": st.column_config.TextColumn(
                    required=True
                ),
                "Nominal": st.column_config.NumberColumn(
                    min_value=100,
                    required=True
                )
            }
        )

        if st.button("Simpan Perubahan"):

            if hasil_edit[kolom].drop(
                columns="Keterangan"
            ).isna().any().any():

                st.error(
                    "Lengkapi seluruh data transaksi."
                )

            elif (
                hasil_edit["Nominal"] < 100
            ).any():

                st.error("Nominal tidak valid.")

            else:
                st.session_state.transaksi = (
                    hasil_edit.reset_index(drop=True)
                )

                st.rerun()

        st.caption(
            "Pilih baris pada tabel untuk menghapus "
            "transaksi, atau klik sel untuk mengedit."
        )

    else:
        st.info("Belum ada riwayat transaksi.")


# ======================================
# MENU 3: ANALISIS KEUANGAN
# ======================================

elif menu == "📊 Analisis Keuangan":

    st.title("📊 Analisis Keuangan")

    if df.empty:
        st.info("Tambahkan transaksi terlebih dahulu.")

    else:

        periode = st.date_input(
            "Pilih Periode",
            value=(
                df["Tanggal"].min().date(),
                df["Tanggal"].max().date()
            )
        )

        if len(periode) != 2:
            st.warning("Pilih tanggal awal dan akhir.")
            st.stop()

        awal, akhir = periode

        data_filter = df[
            (df["Tanggal"].dt.date >= awal) &
            (df["Tanggal"].dt.date <= akhir)
        ]

        keluar = data_filter[
            data_filter["Jenis"] == "Pengeluaran"
        ]

        masuk = data_filter[
            data_filter["Jenis"] == "Pemasukan"
        ]

        jumlah_hari = (akhir - awal).days + 1

        rata_rata = (
            keluar["Nominal"].sum() / jumlah_hari
        )

        c1, c2, c3 = st.columns(3)

        c1.metric(
            "Jumlah Transaksi",
            len(data_filter)
        )

        c2.metric(
            "Rata-rata Pengeluaran/Hari",
            rupiah(rata_rata)
        )

        c3.metric(
            "Saldo Bersih Periode",
            rupiah(
                masuk["Nominal"].sum() -
                keluar["Nominal"].sum()
            )
        )

        st.subheader("Tren Keuangan")

        tren = data_filter.groupby(
            ["Tanggal", "Jenis"],
            as_index=False
        )["Nominal"].sum()

        fig = px.line(
            tren,
            x="Tanggal",
            y="Nominal",
            color="Jenis",
            markers=True,
            color_discrete_map={
                "Pemasukan": "#40916C",
                "Pengeluaran": "#D4A373"
            }
        )

        st.plotly_chart(
            fig, use_container_width=True
        )

        if not keluar.empty:

            st.subheader("Pengeluaran per Kategori")

            kategori = keluar.groupby(
                "Kategori", as_index=False
            )["Nominal"].sum()

            kategori = kategori.sort_values(
                "Nominal", ascending=False
            )

            fig = px.bar(
                kategori,
                x="Nominal",
                y="Kategori",
                orientation="h",
                color_discrete_sequence=["#40916C"]
            )

            fig.update_yaxes(
                autorange="reversed"
            )

            st.plotly_chart(
                fig, use_container_width=True
            )

            terbesar = kategori.iloc[0]

            persen = (
                terbesar["Nominal"] /
                keluar["Nominal"].sum()
            ) * 100

            st.subheader("Hasil Analisis")

            st.info(
                f"Pengeluaran terbesar terdapat pada "
                f"kategori {terbesar['Kategori']}, "
                f"yaitu {rupiah(terbesar['Nominal'])} "
                f"atau {persen:.1f}% dari total "
                f"pengeluaran pada periode terpilih."
            )

            st.write(
                "Evaluasi kategori pengeluaran terbesar "
                "untuk menentukan pengeluaran yang "
                "masih dapat dikurangi."
            )

        st.subheader("Data Periode Terpilih")

        st.dataframe(
            data_filter,
            use_container_width=True,
            hide_index=True
        )


# ======================================
# MENU 4: ANGGARAN
# ======================================

elif menu == "🎯 Anggaran":

    st.title("🎯 Evaluasi Anggaran")

    st.write(
        "Tentukan batas pengeluaran bulanan "
        "agar keuangan lebih terkontrol."
    )

    anggaran = st.number_input(
        "Target Anggaran Bulanan (Rp)",
        min_value=1000,
        value=int(st.session_state.anggaran),
        step=50000
    )

    if st.button("Simpan Anggaran"):
        st.session_state.anggaran = anggaran
        st.success("Anggaran berhasil disimpan.")

    target = st.session_state.anggaran

    bulan_ini = date.today().strftime("%Y-%m")

    keluar_bulan = pengeluaran[
        pengeluaran["Tanggal"].dt.strftime(
            "%Y-%m"
        ) == bulan_ini
    ]["Nominal"].sum()

    sisa = target - keluar_bulan

    persen = keluar_bulan / target * 100

    c1, c2, c3 = st.columns(3)

    c1.metric("Target Anggaran", rupiah(target))
    c2.metric("Pengeluaran Bulan Ini", rupiah(keluar_bulan))
    c3.metric("Sisa Anggaran", rupiah(sisa))

    st.subheader("Penggunaan Anggaran")

    st.progress(min(persen / 100, 1.0))

    st.write(
        f"Anggaran telah digunakan sebesar "
        f"{persen:.1f}%."
    )

    if persen > 100:
        st.error(
            "Pengeluaran telah melebihi anggaran!"
        )

    elif persen >= 80:
        st.warning(
            "Pengeluaran mendekati batas anggaran."
        )

    else:
        st.success(
            "Pengeluaran masih dalam batas anggaran."
        )


# ======================================
# MENU 5: KELOLA DATA
# ======================================

elif menu == "📁 Kelola Data":

    st.title("📁 Kelola Data")

    st.warning(
        "Data disimpan sementara selama sesi aktif. "
        "Unduh data sebelum menutup atau "
        "memuat ulang aplikasi."
    )

    st.subheader("Export Data")

    csv = st.session_state.transaksi.to_csv(
        index=False
    ).encode("utf-8-sig")

    st.download_button(
        "Unduh Riwayat Transaksi",
        data=csv,
        file_name="transaksi_fintrack.csv",
        mime="text/csv"
    )

    st.divider()
    st.subheader("Import Data")

    file = st.file_uploader(
        "Upload CSV atau Excel",
        type=["csv", "xlsx"]
    )

    if file is not None:

        try:

            if file.name.endswith(".csv"):
                data_import = pd.read_csv(file)
            else:
                data_import = pd.read_excel(file)

            if not set(kolom).issubset(
                data_import.columns
            ):
                st.error(
                    "Format kolom file tidak sesuai."
                )

            else:

                data_import = data_import[kolom].copy()

                data_import["Nominal"] = pd.to_numeric(
                    data_import["Nominal"],
                    errors="coerce"
                )

                data_import["Tanggal"] = pd.to_datetime(
                    data_import["Tanggal"],
                    errors="coerce"
                )

                valid = (
                    data_import["Tanggal"].notna() &
                    data_import["Nominal"].notna() &
                    (data_import["Nominal"] >= 100) &
                    data_import["Jenis"].isin([
                        "Pemasukan", "Pengeluaran"
                    ]) &
                    data_import["Kategori"].notna()
                )

                if not valid.all():
                    st.error(
                        "File mengandung transaksi "
                        "yang tidak valid."
                    )

                else:

                    st.dataframe(
                        data_import,
                        use_container_width=True
                    )

                    st.caption(
                        "Import akan menggantikan "
                        "riwayat transaksi saat ini."
                    )

                    if st.button("Import Transaksi"):

                        st.session_state.transaksi = (
                            data_import.reset_index(
                                drop=True
                            )
                        )

                        st.success(
                            "Data berhasil diimport."
                        )

        except Exception:
            st.error("File gagal dibaca.")

    st.divider()
    st.subheader("Reset Data")

    konfirmasi = st.checkbox(
        "Saya yakin ingin menghapus seluruh transaksi."
    )

    if st.button(
        "Hapus Semua Data",
        disabled=not konfirmasi
    ):

        st.session_state.transaksi = pd.DataFrame(
            columns=kolom
        )

        st.rerun()


# ======================================
# MENU 6: TENTANG KAMI
# ======================================

elif menu == "ℹ️ Tentang Kami":

    st.title("ℹ️ Tentang FinTrack")

    st.write("""
    FinTrack merupakan aplikasi berbasis web
    yang dirancang untuk membantu mahasiswa
    dalam mencatat, mengelola, dan menganalisis
    keuangan pribadi.

    Aplikasi ini mengolah data pemasukan dan
    pengeluaran menjadi informasi yang dapat
    digunakan untuk mengevaluasi kondisi
    keuangan dan mengatur anggaran.
    """)

    st.subheader("Teknologi yang Digunakan")

    st.write("""
    - Python
    - Streamlit
    - Pandas
    - Plotly
    - GitHub
    - Streamlit Community Cloud
    """)

    st.subheader("Anggota Kelompok")

    st.write("""
    1. Nama Anggota 1 - NIM
    2. Nama Anggota 2 - NIM
    3. Nama Anggota 3 - NIM
    """)

    st.write("""
    Program Studi Sains Data

    Fakultas Sains dan Teknologi

    UIN Raden Mas Said Surakarta
    """)

# Footer
st.divider()

st.caption(
    "© 2026 FinTrack | "
    "Praktikum Pemrograman Web | Sains Data"
)