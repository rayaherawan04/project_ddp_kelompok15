from datetime import date
import os
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Pengelolaan Jadwal Ronda", layout="wide")



FILE_JADWAL = "jadwal_ronda.csv"
FILE_IURAN = "iuran_ronda.csv"

KOLOM_JADWAL = [
    "id",
    "tanggal",
    "hari",
    "shift",
    "pos_ronda",
    "nama_warga",
    "blok_rumah",
    "status_jadwal",
    "keterangan",
]

KOLOM_IURAN = [
    "id",
    "tanggal_bayar",
    "periode",
    "nama_warga",
    "blok_rumah",
    "jumlah_iuran",
    "status_bayar",
    "keterangan",
]

NAMA_HARI_INDO = {
    0: "Senin",
    1: "Selasa",
    2: "Rabu",
    3: "Kamis",
    4: "Jumat",
    5: "Sabtu",
    6: "Minggu",
}


def siapkan_csv():
    if not os.path.exists(FILE_JADWAL):
        pd.DataFrame(columns=KOLOM_JADWAL).to_csv(FILE_JADWAL, index=False)

    if not os.path.exists(FILE_IURAN):
        pd.DataFrame(columns=KOLOM_IURAN).to_csv(FILE_IURAN, index=False)


def baca_jadwal():
    return pd.read_csv(FILE_JADWAL)


def simpan_jadwal(df):
    df.to_csv(FILE_JADWAL, index=False)


def baca_iuran():
    return pd.read_csv(FILE_IURAN)


def simpan_iuran(df):
    df.to_csv(FILE_IURAN, index=False)


siapkan_csv()

st.title("🛡️ Pengelolaan Jadwal Ronda Warga")
st.write("Kelola jadwal ronda dan pembayaran iuran warga langsung melalui file CSV.")

password_admin = st.sidebar.text_input("Password Pengurus", type="password")
is_admin = password_admin == "ronda123"

if is_admin:
    st.sidebar.success("Mode Pengurus Aktif")
else:
    st.sidebar.info("Mode Lihat Data (Password pengurus: `ronda123`)")

menu = st.sidebar.selectbox(
    "Menu Utama",
    [
        "Daftar Jadwal Ronda",
        "Buat Jadwal Baru",
        "Ubah / Tukar / Hapus Jadwal",
        "Pembayaran Iuran",
    ],
)

df_jadwal = baca_jadwal()
df_iuran = baca_iuran()

# 1. Daftar Jadwal Ronda
if menu == "Daftar Jadwal Ronda":
    st.subheader("Daftar Jadwal Ronda")

    if len(df_jadwal) == 0:
        st.warning("Belum ada jadwal ronda di `jadwal_ronda.csv`.")
    else:
        col_f1, col_f2, col_f3 = st.columns(3)
        with col_f1:
            pilihan_hari = st.selectbox(
                "Filter Hari",
                ["Semua"] + sorted(df_jadwal["hari"].dropna().unique().tolist()),
            )
        with col_f2:
            pilihan_pos = st.selectbox(
                "Filter Pos Ronda",
                ["Semua"] + sorted(df_jadwal["pos_ronda"].dropna().unique().tolist()),
            )
        with col_f3:
            pilihan_shift = st.selectbox(
                "Filter Shift",
                ["Semua"] + sorted(df_jadwal["shift"].dropna().unique().tolist()),
            )

        df_tampil = df_jadwal.copy()
        if pilihan_hari != "Semua":
            df_tampil = df_tampil[df_tampil["hari"] == pilihan_hari]
        if pilihan_pos != "Semua":
            df_tampil = df_tampil[df_tampil["pos_ronda"] == pilihan_pos]
        if pilihan_shift != "Semua":
            df_tampil = df_tampil[df_tampil["shift"] == pilihan_shift]

        total_jadwal = len(df_tampil)
        total_aktif = 0
        for stt in df_tampil["status_jadwal"]:
            if stt == "Aktif":
                total_aktif += 1

        k1, k2 = st.columns(2)
        k1.metric("Jumlah Jadwal Ditampilkan", total_jadwal)
        k2.metric("Jadwal Aktif", total_aktif)

        st.dataframe(df_tampil, use_container_width=True, hide_index=True)

# 2. Buat Jadwal Baru
elif menu == "Buat Jadwal Baru":
    if not is_admin:
        st.error("Masukkan password pengurus di sidebar untuk membuat jadwal baru.")
    else:
        st.subheader("Buat Jadwal Ronda Baru")

        tanggal = st.date_input("Tanggal Ronda", value=date.today())
        hari_otomatis = NAMA_HARI_INDO[tanggal.weekday()]
        st.text_input("Hari (otomatis)", value=hari_otomatis, disabled=True)

        shift = st.selectbox(
            "Shift Ronda",
            ["Shift 1 (22:00 - 01:00)", "Shift 2 (01:00 - 04:00)"],
        )
        pos_ronda = st.selectbox("Pos Ronda", ["Pos RT 01", "Pos RT 02", "Pos Utama"])
        nama_warga = st.text_input("Nama Warga")
        blok_rumah = st.text_input("Blok / No. Rumah")
        status_jadwal = st.selectbox("Status Jadwal", ["Aktif", "Tukar Jadwal", "Libur"])
        keterangan = st.text_input("Keterangan Jadwal (opsional)")

        if st.button("Simpan Jadwal"):
            if nama_warga.strip() == "" or blok_rumah.strip() == "":
                st.warning("Nama warga dan blok/nomor rumah wajib diisi.")
            else:
                id_baru = 1 if len(df_jadwal) == 0 else int(df_jadwal["id"].max()) + 1
                baris_baru = {
                    "id": id_baru,
                    "tanggal": str(tanggal),
                    "hari": hari_otomatis,
                    "shift": shift,
                    "pos_ronda": pos_ronda,
                    "nama_warga": nama_warga.strip(),
                    "blok_rumah": blok_rumah.strip(),
                    "status_jadwal": status_jadwal,
                    "keterangan": keterangan.strip(),
                }
                df_jadwal = pd.concat([df_jadwal, pd.DataFrame([baris_baru])], ignore_index=True)
                simpan_jadwal(df_jadwal)
                st.success("Jadwal baru berhasil ditambahkan ke `jadwal_ronda.csv`!")

# 3. Ubah / Tukar / Hapus Jadwal (Digabung)
elif menu == "Ubah / Tukar / Hapus Jadwal":
    if not is_admin:
        st.error("Masukkan password pengurus di sidebar untuk mengubah atau menghapus jadwal.")
    else:
        st.subheader("Ubah / Tukar atau Hapus Jadwal Ronda")

        if len(df_jadwal) == 0:
            st.info("Belum ada jadwal di `jadwal_ronda.csv`.")
        else:
            daftar_label = [
                f"ID {r['id']} | {r['tanggal']} ({r['hari']}) - {r['nama_warga']} [{r['shift']}]"
                for _, r in df_jadwal.iterrows()
            ]
            label_dipilih = st.selectbox("Pilih Jadwal", daftar_label)
            id_dipilih = int(label_dipilih.split(" | ")[0].replace("ID ", ""))

            baris_lama = df_jadwal[df_jadwal["id"] == id_dipilih].iloc[0]

            st.markdown("#### Ubah / Tukar Jadwal")
            tanggal_baru = st.date_input(
                "Tanggal Baru",
                value=date.fromisoformat(str(baris_lama["tanggal"])),
            )
            hari_baru = NAMA_HARI_INDO[tanggal_baru.weekday()]
            shift_baru = st.selectbox(
                "Shift Baru",
                ["Shift 1 (22:00 - 01:00)", "Shift 2 (01:00 - 04:00)"],
                index=0 if "Shift 1" in str(baris_lama["shift"]) else 1,
            )
            pos_baru = st.selectbox(
                "Pos Ronda Baru",
                ["Pos RT 01", "Pos RT 02", "Pos Utama"],
                index=["Pos RT 01", "Pos RT 02", "Pos Utama"].index(baris_lama["pos_ronda"])
                if baris_lama["pos_ronda"] in ["Pos RT 01", "Pos RT 02", "Pos Utama"]
                else 0,
            )
            status_baru = st.selectbox(
                "Status Jadwal",
                ["Aktif", "Tukar Jadwal", "Libur"],
                index=["Aktif", "Tukar Jadwal", "Libur"].index(baris_lama["status_jadwal"])
                if baris_lama["status_jadwal"] in ["Aktif", "Tukar Jadwal", "Libur"]
                else 0,
            )
            ket_baru = st.text_input("Keterangan", value=str(baris_lama["keterangan"] or ""))

            if st.button("Simpan Perubahan Jadwal"):
                idx = df_jadwal.index[df_jadwal["id"] == id_dipilih][0]
                df_jadwal.loc[idx, "tanggal"] = str(tanggal_baru)
                df_jadwal.loc[idx, "hari"] = hari_baru
                df_jadwal.loc[idx, "shift"] = shift_baru
                df_jadwal.loc[idx, "pos_ronda"] = pos_baru
                df_jadwal.loc[idx, "status_jadwal"] = status_baru
                df_jadwal.loc[idx, "keterangan"] = ket_baru.strip()
                simpan_jadwal(df_jadwal)
                st.success(f"Jadwal ID {id_dipilih} berhasil diperbarui!")

            st.divider()
            st.markdown("#### Hapus Jadwal Terpilih")
            if st.button("Hapus Jadwal Ini"):
                df_jadwal = df_jadwal[df_jadwal["id"] != id_dipilih]
                simpan_jadwal(df_jadwal)
                st.success(f"Jadwal ID {id_dipilih} berhasil dihapus dari `jadwal_ronda.csv`.")

# 4. Pembayaran Iuran
elif menu == "Pembayaran Iuran":
    st.subheader("Pembayaran Iuran Ronda Warga")

    if len(df_iuran) > 0:
        total_transaksi = len(df_iuran)
        total_nominal = 0
        for nom in df_iuran["jumlah_iuran"]:
            total_nominal += int(nom)

        k1, k2 = st.columns(2)
        k1.metric("Jumlah Catatan Iuran", total_transaksi)
        k2.metric("Total Iuran Tercatat (Rp)", f"{total_nominal:,}".replace(",", "."))

        st.dataframe(df_iuran, use_container_width=True, hide_index=True)
    else:
        st.info("Belum ada catatan pembayaran iuran di `iuran_ronda.csv`.")

    st.divider()
    st.markdown("#### Catat Pembayaran Iuran Baru")

    if not is_admin:
        st.warning("Masukkan password pengurus di sidebar untuk mencatat pembayaran iuran.")
    else:
        tanggal_bayar = st.date_input("Tanggal Bayar", value=date.today())
        periode = st.text_input("Periode Iuran", placeholder="Contoh: Desember 2026")
        nama_warga_iuran = st.text_input("Nama Warga (Iuran)")
        blok_rumah_iuran = st.text_input("Blok / No. Rumah (Iuran)")
        jumlah_iuran = st.number_input("Jumlah Iuran (Rp)", min_value=0, step=5000, value=25000)
        status_bayar = st.selectbox("Status Pembayaran", ["Lunas", "Cicilan / Sebagian", "Belum Lunas"])
        ket_iuran = st.text_input("Keterangan Iuran (opsional)")

        if st.button("Simpan Pembayaran Iuran"):
            if periode.strip() == "" or nama_warga_iuran.strip() == "" or blok_rumah_iuran.strip() == "":
                st.warning("Periode, nama warga, dan blok/nomor rumah wajib diisi.")
            else:
                id_iuran_baru = 1 if len(df_iuran) == 0 else int(df_iuran["id"].max()) + 1
                baris_iuran = {
                    "id": id_iuran_baru,
                    "tanggal_bayar": str(tanggal_bayar),
                    "periode": periode.strip(),
                    "nama_warga": nama_warga_iuran.strip(),
                    "blok_rumah": blok_rumah_iuran.strip(),
                    "jumlah_iuran": int(jumlah_iuran),
                    "status_bayar": status_bayar,
                    "keterangan": ket_iuran.strip(),
                }
                df_iuran = pd.concat([df_iuran, pd.DataFrame([baris_iuran])], ignore_index=True)
                simpan_iuran(df_iuran)
                st.success("Pembayaran iuran berhasil disimpan ke `iuran_ronda.csv`!")
