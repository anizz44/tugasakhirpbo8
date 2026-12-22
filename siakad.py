"""Class SIAKAD untuk mengelola alur utama sistem Mini SIAKAD berbasis Supabase Realtime."""

from __future__ import annotations

import getpass
import os
import sys

from models import Admin, Dosen, KelasKuliah, Mahasiswa, Pengguna
from storage import PenyimpananSupabase, SupabaseError


class SIAKAD:
    """Controller utama sistem Mini SIAKAD berbasis terminal (CLI)."""

    TABEL_USERS = "users"
    TABEL_MATA_KULIAH = "mata_kuliah"
    TABEL_KELAS_KULIAH = "kelas_kuliah"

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
