"""Class SIAKAD untuk mengelola alur utama sistem Mini SIAKAD berbasis Supabase Realtime."""

from __future__ import annotations

import getpass
import os
import sys

from models import Admin, Dosen, KelasKuliah, Mahasiswa, Nilai, Pengguna
from storage import PenyimpananSupabase, SupabaseError


class SIAKAD:
    """Controller utama sistem Mini SIAKAD berbasis terminal (CLI)."""

    TABEL_USERS = "users"
    TABEL_MATA_KULIAH = "mata_kuliah"
    TABEL_KELAS_KULIAH = "kelas_kuliah"
    TABEL_KRS = "krs"
    TABEL_NILAI = "nilai"

    def __init__(self, penyimpanan: PenyimpananSupabase | None = None) -> None:
        if penyimpanan is not None:
            self._penyimpanan = penyimpanan
        else:
            env_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env")
            self._penyimpanan = PenyimpananSupabase(env_path=env_path)

    @property
    def penyimpanan(self) -> PenyimpananSupabase:
        return self._penyimpanan

    def _buat_objek_pengguna(self, item: dict) -> Pengguna | None:
        """Mengubah dictionary hasil query Supabase menjadi objek Admin, Dosen, atau Mahasiswa."""
        role = str(item.get("role") or "").strip().lower()
        username = str(item.get("username") or "")
        password = str(item.get("password") or "")
        nama = str(item.get("nama") or "-")

        if role == "admin":
            return Admin(username=username, password=password, nama=nama)
        if role == "dosen":
            return Dosen(
                username=username,
                password=password,
                nama=nama,
                nidn=str(item.get("nidn") or "-"),
                prodi=str(item.get("prodi") or "-"),
            )
        if role == "mahasiswa":
            angkatan_raw = item.get("angkatan")
            try:
                angkatan = int(angkatan_raw) if angkatan_raw is not None else 0
            except (ValueError, TypeError):
                angkatan = 0
            return Mahasiswa(
                username=username,
                password=password,
                nama=nama,
                nim=str(item.get("nim") or "-"),
                prodi=str(item.get("prodi") or "-"),
                angkatan=angkatan,
            )
        return None

    @staticmethod
    def _input_password(prompt: str = "Password : ") -> str:
        """Membaca password secara tersembunyi di terminal interaktif."""
        if sys.stdin.isatty():
            try:
                return getpass.getpass(prompt).strip()
            except Exception:
                pass
        return input(prompt).strip()

    def proses_login(self) -> Pengguna | None:
        """Memverifikasi login pengguna secara realtime terhadap tabel users di Supabase."""
        print("\n" + "-" * 50)
        print("                  HALAMAN LOGIN")
        print("-" * 50)
        username = input("Username : ").strip()
        password = self._input_password("Password : ")

        if not username or not password:
            print("\n[GAGAL] Username dan password tidak boleh kosong.")
            return None

        try:
            data_user = self._penyimpanan.ambil_satu(
                self.TABEL_USERS,
                filter_params={"username": username},
            )
        except SupabaseError as err:
            print(f"\n[ERROR SUPABASE] {err}")
            return None

        if not data_user:
            try:
                ada_data = self._penyimpanan.ambil_data(
                    self.TABEL_USERS,
                    select="username",
                    limit=1,
                )
            except SupabaseError:
                ada_data = [{}]

            if not ada_data:
                print(
                    "\n[GAGAL] Data pengguna di Supabase masih kosong atau terblokir RLS policy.\n"
                    "Pastikan seluruh isi file 'database/schema.sql' sudah dijalankan di Supabase SQL Editor."
                )
            else:
                print("\n[GAGAL] Username atau password salah. Silakan coba lagi.")
            return None

        pengguna = self._buat_objek_pengguna(data_user)
        if pengguna is not None and pengguna.login(username, password):
            print(
                f"\n[BERHASIL] Selamat datang, {pengguna.nama}! "
                f"(Role: {pengguna.role.capitalize()})"
            )
            return pengguna

        print("\n[GAGAL] Username atau password salah. Silakan coba lagi.")
        return None

    # ==========================================
    # FITUR DOSEN
    # ==========================================

    def ambil_profil_dosen(self, username: str) -> dict | None:
        """Mengambil data profil dosen terbaru secara realtime dari Supabase."""
        try:
            return self._penyimpanan.ambil_satu(
                self.TABEL_USERS,
                filter_params={"username": username, "role": "dosen"},
            )
        except SupabaseError as err:
            print(f"\n[PERINGATAN] Gagal menyinkronkan profil realtime: {err}")
            return None

    def ambil_jadwal_mengajar_dosen(self, nidn: str) -> list[KelasKuliah] | None:
        """Mengambil daftar kelas dan jadwal mengajar dosen secara realtime dari Supabase."""
        try:
            data_kelas = self._penyimpanan.ambil_data(
                self.TABEL_KELAS_KULIAH,
                filter_params={"dosen_nidn": nidn},
                select=(
                    "kode_kelas,kode_mk,nama_kelas,dosen_nidn,kapasitas,"
                    "hari,jam,ruangan,mata_kuliah(kode,nama,sks)"
                ),
            )
        except SupabaseError as err:
            print(f"\n[ERROR SUPABASE] Gagal mengambil jadwal mengajar: {err}")
            return None

        daftar_kelas: list[KelasKuliah] = []
        for item in data_kelas:
            try:
                daftar_kelas.append(KelasKuliah.from_dict(item))
            except (KeyError, ValueError, TypeError):
                continue

        daftar_kelas.sort(key=lambda kelas: kelas.kunci_urut_jadwal())
        return daftar_kelas

    def ambil_daftar_mahasiswa_kelas(self, kode_kelas: str) -> list[dict] | None:
        """Mengambil daftar mahasiswa yang terdaftar di KRS kelas tertentu beserta nilai (jika ada)."""
        try:
            data_krs = self._penyimpanan.ambil_data(
                self.TABEL_KRS,
                filter_params={"kode_kelas": kode_kelas},
                select="mahasiswa_nim,kode_kelas",
            )
            if not data_krs:
                return []

            data_mahasiswa = self._penyimpanan.ambil_data(
                self.TABEL_USERS,
                filter_params={"role": "mahasiswa"},
                select="nim,nama,prodi,angkatan",
            )
            peta_mahasiswa = {
                str(mhs.get("nim")): mhs
                for mhs in data_mahasiswa
                if mhs.get("nim")
            }

            data_nilai = self._penyimpanan.ambil_data(
                self.TABEL_NILAI,
                filter_params={"kode_kelas": kode_kelas},
            )
            peta_nilai: dict[str, Nilai] = {}
            for item in data_nilai:
                try:
                    obj_nilai = Nilai.from_dict(item)
                    peta_nilai[obj_nilai.mahasiswa_nim] = obj_nilai
                except (ValueError, TypeError, KeyError):
                    continue

            hasil: list[dict] = []
            nim_tercatat: set[str] = set()
            for item in data_krs:
                nim = str(item.get("mahasiswa_nim") or "").strip()
                if not nim or nim in nim_tercatat:
                    continue
                nim_tercatat.add(nim)
                info_mhs = peta_mahasiswa.get(nim, {})
                hasil.append({
                    "nim": nim,
                    "nama": str(info_mhs.get("nama") or "(Data mahasiswa tidak ditemukan)"),
                    "prodi": str(info_mhs.get("prodi") or "-"),
                    "angkatan": info_mhs.get("angkatan") or "-",
                    "nilai": peta_nilai.get(nim),
                })

            hasil.sort(key=lambda row: row["nim"])
            return hasil
        except SupabaseError as err:
            print(f"\n[ERROR SUPABASE] Gagal mengambil daftar mahasiswa kelas: {err}")
            return None

    def simpan_nilai_mahasiswa(self, nilai: Nilai) -> bool:
        """Menyimpan data nilai baru mahasiswa ke tabel nilai di Supabase secara realtime."""
        try:
            self._penyimpanan.tambah_data(self.TABEL_NILAI, nilai.to_dict())
            return True
        except SupabaseError as err:
            print(f"\n[ERROR SUPABASE] Gagal menyimpan nilai mahasiswa: {err}")
            return False

    def ubah_nilai_mahasiswa(self, nilai: Nilai) -> bool:
        """Memperbarui data nilai mahasiswa yang sudah ada di tabel nilai Supabase secara realtime."""
        try:
            payload = nilai.to_dict()
            payload.pop("mahasiswa_nim", None)
            payload.pop("kode_kelas", None)
            hasil = self._penyimpanan.ubah_data(
                self.TABEL_NILAI,
                filter_params={
                    "mahasiswa_nim": nilai.mahasiswa_nim,
                    "kode_kelas": nilai.kode_kelas,
                },
                payload=payload,
            )
            return bool(hasil)
        except SupabaseError as err:
            print(f"\n[ERROR SUPABASE] Gagal memperbarui nilai mahasiswa: {err}")
            return False

    # ==========================================
    # FITUR MAHASISWA
    # ==========================================

    def _ambil_daftar_kelas(self) -> list[KelasKuliah] | None:
        """Mengambil seluruh kelas beserta mata kuliahnya."""
        try:
            data = self._penyimpanan.ambil_data(
                self.TABEL_KELAS_KULIAH,
                select=(
                    "kode_kelas,kode_mk,nama_kelas,dosen_nidn,"
                    "kapasitas,hari,jam,ruangan,"
                    "mata_kuliah(kode,nama,sks)"
                ),
            )

            daftar = []
            for item in data:
                try:
                    daftar.append(KelasKuliah.from_dict(item))
                except (ValueError, TypeError, KeyError):
                    continue

            daftar.sort(key=lambda kelas: kelas.kunci_urut_jadwal())
            return daftar

        except SupabaseError as err:
            print(f"\n[ERROR SUPABASE] {err}")
            return None

    def _ambil_kelas(self, kode_kelas: str) -> KelasKuliah | None:
        """Mengambil satu kelas berdasarkan kode kelas."""
        try:
            data = self._penyimpanan.ambil_satu(
                self.TABEL_KELAS_KULIAH,
                filter_params={"kode_kelas": kode_kelas},
                select=(
                    "kode_kelas,kode_mk,nama_kelas,dosen_nidn,"
                    "kapasitas,hari,jam,ruangan,"
                    "mata_kuliah(kode,nama,sks)"
                ),
            )
            if data:
                return KelasKuliah.from_dict(data)
            return None
        except SupabaseError as err:
            print(f"\n[ERROR SUPABASE] {err}")
            return None

    def _ambil_krs_mahasiswa(self, nim: str) -> list[dict] | None:
        """Mengambil KRS berdasarkan NIM mahasiswa."""
        try:
            return self._penyimpanan.ambil_data(
                self.TABEL_KRS,
                filter_params={"mahasiswa_nim": nim},
            )
        except SupabaseError as err:
            print(f"\n[ERROR SUPABASE] {err}")
            return None

    @staticmethod
    def _nilai_dan_huruf(data: dict) -> tuple[float, str]:
        """Menghitung nilai akhir dan menentukan nilai huruf."""
        obj_nilai = Nilai.from_dict(data)
        return obj_nilai.nilai_akhir, obj_nilai.nilai_huruf

    def menu_lihat_mata_kuliah(self, mahasiswa: Mahasiswa) -> None:
        """Menampilkan daftar mata kuliah."""
        print("\n" + "=" * 65)
        print("                  DAFTAR MATA KULIAH")
        print("=" * 65)

        try:
            daftar = self._penyimpanan.ambil_data(self.TABEL_MATA_KULIAH)
        except SupabaseError as err:
            print(f"\n[ERROR SUPABASE] {err}")
            return

        if not daftar:
            print("\nBelum ada data mata kuliah.")
            return

        print(f"{'KODE':<12} {'NAMA MATA KULIAH':<35} {'SKS':>5}")
        print("-" * 65)

        for item in daftar:
            print(
                f"{item.get('kode', '-'):<12} "
                f"{item.get('nama', '-'):<35} "
                f"{item.get('sks', 0):>5}"
            )

        print("=" * 65)

        print("\nDAFTAR KELAS YANG TERSEDIA")
        daftar_kelas = self._ambil_daftar_kelas()
        if daftar_kelas is None:
            return

        for kelas in daftar_kelas:
            print(
                f"{kelas.kode_kelas} | "
                f"{kelas.mata_kuliah.nama} | "
                f"{kelas.mata_kuliah.sks} SKS | "
                f"{kelas.nama_kelas}"
            )

    def menu_pengisian_krs(self, mahasiswa: Mahasiswa) -> None:
        """Memproses pengambilan kelas oleh mahasiswa."""
        print("\n" + "=" * 55)
        print("                 PENGISIAN KRS")
        print("=" * 55)

        daftar_kelas = self._ambil_daftar_kelas()
        if daftar_kelas is None:
            return

        if not daftar_kelas:
            print("\nBelum ada kelas yang tersedia.")
            return

        print("Daftar kelas:")
        for kelas in daftar_kelas:
            print(
                f"\nKode Kelas : {kelas.kode_kelas}"
                f"\nMata Kuliah: {kelas.mata_kuliah.nama}"
                f"\nSKS        : {kelas.mata_kuliah.sks}"
                f"\nKelas      : {kelas.nama_kelas}"
                f"\nJadwal     : {kelas.hari}, {kelas.jam}"
                f"\nRuangan    : {kelas.ruangan}"
                f"\nKapasitas  : {kelas.kapasitas}"
            )

        kode = input("\nMasukkan kode kelas yang ingin diambil: ").strip()

        kelas_dipilih = next(
            (
                kelas
                for kelas in daftar_kelas
                if kelas.kode_kelas.lower() == kode.lower()
            ),
            None,
        )

        if kelas_dipilih is None:
            print("\n[PERINGATAN] Kode kelas tidak ditemukan.")
            return

        try:
            sudah_ada = self._penyimpanan.ambil_satu(
                self.TABEL_KRS,
                filter_params={
                    "mahasiswa_nim": mahasiswa.nim,
                    "kode_kelas": kelas_dipilih.kode_kelas,
                },
            )
            if sudah_ada:
                print("\n[PERINGATAN] Kelas tersebut sudah ada di KRS.")
                return

            daftar_krs = self._ambil_krs_mahasiswa(mahasiswa.nim)
            if daftar_krs is None:
                return

            total_sks = 0
            for item in daftar_krs:
                kelas_lama = self._ambil_kelas(item["kode_kelas"])
                if kelas_lama:
                    total_sks += kelas_lama.mata_kuliah.sks
                    if (
                        kelas_lama.hari.strip().lower()
                        == kelas_dipilih.hari.strip().lower()
                    ):
                        if self._jadwal_bentrok(kelas_lama.jam, kelas_dipilih.jam):
                            print(
                                "\n[PERINGATAN] Jadwal kelas bentrok "
                                "dengan KRS yang sudah diambil."
                            )
                            return

            if total_sks + kelas_dipilih.mata_kuliah.sks > 24:
                print("\n[PERINGATAN] Total KRS melebihi batas 24 SKS.")
                return

            jumlah_peserta = self._penyimpanan.ambil_data(
                self.TABEL_KRS,
                filter_params={"kode_kelas": kelas_dipilih.kode_kelas},
                select="id",
            )
            if len(jumlah_peserta) >= kelas_dipilih.kapasitas:
                print("\n[PERINGATAN] Kapasitas kelas sudah penuh.")
                return

            self._penyimpanan.tambah_data(
                self.TABEL_KRS,
                {
                    "mahasiswa_nim": mahasiswa.nim,
                    "kode_kelas": kelas_dipilih.kode_kelas,
                },
            )
            print("\n[BERHASIL] Kelas berhasil ditambahkan ke KRS.")

        except SupabaseError as err:
            print(f"\n[ERROR SUPABASE] Gagal mengisi KRS: {err}")

    @staticmethod
    def _jadwal_bentrok(jam1: str, jam2: str) -> bool:
        """Memeriksa apakah dua rentang jam saling bertabrakan."""
        try:
            def ubah_ke_menit(rentang: str) -> tuple[int, int]:
                awal, akhir = rentang.split("-")

                def konversi(jam: str) -> int:
                    jam_int, menit_int = map(int, jam.strip().split(":"))
                    return jam_int * 60 + menit_int

                return konversi(awal), konversi(akhir)

            mulai1, selesai1 = ubah_ke_menit(jam1)
            mulai2, selesai2 = ubah_ke_menit(jam2)
            return mulai1 < selesai2 and mulai2 < selesai1
        except (ValueError, AttributeError):
            return False

    def menu_lihat_krs(self, mahasiswa: Mahasiswa) -> None:
        """Menampilkan KRS dan total SKS mahasiswa."""
        print("\n" + "=" * 65)
        print("                    KRS SAYA")
        print("=" * 65)

        daftar_krs = self._ambil_krs_mahasiswa(mahasiswa.nim)
        if daftar_krs is None:
            return

        if not daftar_krs:
            print("\nKamu belum mengambil mata kuliah.")
            return

        total_sks = 0
        for nomor, item in enumerate(daftar_krs, start=1):
            kelas = self._ambil_kelas(item["kode_kelas"])
            if not kelas:
                continue

            total_sks += kelas.mata_kuliah.sks
            print(
                f"\n{nomor}. {kelas.mata_kuliah.nama}"
                f"\n   Kode MK    : {kelas.mata_kuliah.kode}"
                f"\n   Kode Kelas : {kelas.kode_kelas}"
                f"\n   Kelas      : {kelas.nama_kelas}"
                f"\n   SKS        : {kelas.mata_kuliah.sks}"
            )

        print("\n" + "-" * 65)
        print(f"TOTAL SKS: {total_sks}")
        print("=" * 65)

    def menu_jadwal_mahasiswa(self, mahasiswa: Mahasiswa) -> None:
        """Menampilkan jadwal kuliah berdasarkan KRS."""
        print("\n" + "=" * 65)
        print("                 JADWAL PERKULIAHAN")
        print("=" * 65)

        daftar_krs = self._ambil_krs_mahasiswa(mahasiswa.nim)
        if daftar_krs is None:
            return

        daftar_kelas = []
        for item in daftar_krs:
            kelas = self._ambil_kelas(item["kode_kelas"])
            if kelas:
                daftar_kelas.append(kelas)

        if not daftar_kelas:
            print("\nBelum ada jadwal perkuliahan.")
            return

        daftar_kelas.sort(key=lambda kelas: kelas.kunci_urut_jadwal())

        for kelas in daftar_kelas:
            print(
                f"\nMata Kuliah : {kelas.mata_kuliah.nama}"
                f"\nKelas       : {kelas.nama_kelas}"
                f"\nHari        : {kelas.hari}"
                f"\nJam         : {kelas.jam}"
                f"\nRuangan     : {kelas.ruangan}"
            )
            print("-" * 50)

    def _ambil_nilai_mahasiswa(self, nim: str) -> list[dict] | None:
        """Mengambil data nilai mahasiswa."""
        try:
            return self._penyimpanan.ambil_data(
                self.TABEL_NILAI,
                filter_params={"mahasiswa_nim": nim},
            )
        except SupabaseError as err:
            print(f"\n[ERROR SUPABASE] {err}")
            return None

    def menu_lihat_nilai(self, mahasiswa: Mahasiswa) -> None:
        """Menampilkan nilai mahasiswa."""
        print("\n" + "=" * 65)
        print("                     NILAI SAYA")
        print("=" * 65)

        daftar_nilai = self._ambil_nilai_mahasiswa(mahasiswa.nim)
        if daftar_nilai is None:
            return

        if not daftar_nilai:
            print("\nBelum ada nilai yang dimasukkan oleh dosen.")
            return

        for nomor, item in enumerate(daftar_nilai, start=1):
            kelas = self._ambil_kelas(item["kode_kelas"])
            if not kelas:
                continue

            nilai_akhir, huruf = self._nilai_dan_huruf(item)
            print(
                f"\n{nomor}. {kelas.mata_kuliah.nama}"
                f"\n   Kehadiran  : {item.get('kehadiran', 0)}"
                f"\n   Tugas      : {item.get('tugas', 0)}"
                f"\n   UTS        : {item.get('uts', 0)}"
                f"\n   UAS        : {item.get('uas', 0)}"
                f"\n   Nilai Akhir: {nilai_akhir:.2f}"
                f"\n   Nilai Huruf: {huruf}"
            )
            print("-" * 50)

    def menu_transkrip_nilai(self, mahasiswa: Mahasiswa) -> None:
        """Menampilkan transkrip nilai dan menghitung IPK."""
        print("\n" + "=" * 70)
        print("                  TRANSKRIP NILAI MAHASISWA")
        print("=" * 70)

        daftar_nilai = self._ambil_nilai_mahasiswa(mahasiswa.nim)
        if daftar_nilai is None:
            return

        if not daftar_nilai:
            print("\nBelum ada nilai untuk ditampilkan.")
            return

        bobot_nilai = {
            "A": 4.00,
            "B": 3.00,
            "C": 2.00,
            "D": 1.00,
            "E": 0.00,
        }

        total_sks = 0
        total_mutu = 0

        print(
            f"{'MATA KULIAH':<30}"
            f"{'SKS':>6}"
            f"{'NA':>10}"
            f"{'HURUF':>10}"
        )
        print("-" * 70)

        for item in daftar_nilai:
            kelas = self._ambil_kelas(item["kode_kelas"])
            if not kelas:
                continue

            nilai_akhir, huruf = self._nilai_dan_huruf(item)
            sks = kelas.mata_kuliah.sks

            total_sks += sks
            total_mutu += sks * bobot_nilai[huruf]
            print(
                f"{kelas.mata_kuliah.nama[:29]:<30}"
                f"{sks:>6}"
                f"{nilai_akhir:>10.2f}"
                f"{huruf:>10}"
            )

        print("-" * 70)
        ipk = total_mutu / total_sks if total_sks > 0 else 0
        print(f"TOTAL SKS : {total_sks}")
        print(f"TOTAL MUTU: {total_mutu:.2f}")
        print(f"IPK       : {ipk:.2f}")
        print("=" * 70)

    def jalankan(self) -> None:
        """Menjalankan loop utama Mini SIAKAD."""
        try:
            while True:
                print("\n" + "=" * 54)
                print("   MINI SIAKAD - UNIVERSITAS TEKNOLOGI BANDUNG")
                print("=" * 54)
                print("1. Login")
                print("2. Keluar")
                print("=" * 54)

                pilihan = input("Pilih menu (1-2): ").strip()

                if pilihan == "1":
                    pengguna_aktif = self.proses_login()
                    if pengguna_aktif is not None:
                        pengguna_aktif.tampilkan_menu(self)
                elif pilihan == "2":
                    print("\nTerima kasih telah menggunakan Mini SIAKAD. Sampai jumpa!")
                    break
                else:
                    print("\n[PERINGATAN] Pilihan tidak valid. Masukkan angka 1 atau 2.")
        except (KeyboardInterrupt, EOFError):
            print("\n\n[INFO] Program dihentikan dengan aman. Sampai jumpa!")
