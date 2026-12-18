"""Class SIAKAD untuk mengelola alur utama sistem Mini SIAKAD."""

import getpass
import os
import sys

from models import Admin, Dosen, Mahasiswa, Pengguna
from storage import PenyimpananJSON


class SIAKAD:
    """Controller utama sistem Mini SIAKAD berbasis terminal (CLI)."""

    FILE_USERS = "users.json"

    def __init__(self, folder_data: str | None = None) -> None:
        if folder_data is None:
            base_dir = os.path.dirname(os.path.abspath(__file__))
            folder_data = os.path.join(base_dir, "data")
        self._penyimpanan = PenyimpananJSON(folder_data)
        self._daftar_pengguna: list[Pengguna] = []
        self._muat_atau_inisialisasi_pengguna()

    def _data_akun_default(self) -> list[dict]:
        """Menyediakan minimal satu akun uji untuk setiap peran."""
        return [
            {
                "username": "admin",
                "password": "123",
                "nama": "Admin BAAK",
                "role": "admin",
            },
            {
                "username": "dosen1",
                "password": "123",
                "nama": "Erryck Norrys, S.Kom.",
                "role": "dosen",
                "nidn": "0410018901",
                "prodi": "Teknik Informatika",
            },
            {
                "username": "mhs1",
                "password": "123",
                "nama": "Budi Santoso",
                "role": "mahasiswa",
                "nim": "25552011001",
                "prodi": "Teknik Informatika",
                "angkatan": 2025,
            },
        ]

    def _buat_objek_pengguna(self, item: dict) -> Pengguna | None:
        """Mengubah dictionary JSON menjadi instance Admin, Dosen, atau Mahasiswa."""
        role = str(item.get("role", "")).lower()
        if role == "admin":
            return Admin(
                username=item["username"],
                password=item["password"],
                nama=item["nama"],
            )
        if role == "dosen":
            return Dosen(
                username=item["username"],
                password=item["password"],
                nama=item["nama"],
                nidn=item.get("nidn", "-"),
                prodi=item.get("prodi", "-"),
            )
        if role == "mahasiswa":
            return Mahasiswa(
                username=item["username"],
                password=item["password"],
                nama=item["nama"],
                nim=item.get("nim", "-"),
                prodi=item.get("prodi", "-"),
                angkatan=int(item.get("angkatan", 0)),
            )
        return None

    def _muat_atau_inisialisasi_pengguna(self) -> None:
        """Memuat daftar pengguna dari JSON, atau membuat akun default jika kosong."""
        data_mentah = self._penyimpanan.muat_data(self.FILE_USERS, default=[])
        if not data_mentah:
            data_mentah = self._data_akun_default()
            self._penyimpanan.simpan_data(self.FILE_USERS, data_mentah)

        self._daftar_pengguna = []
        for item in data_mentah:
            try:
                obj = self._buat_objek_pengguna(item)
                if obj is not None:
                    self._daftar_pengguna.append(obj)
            except (KeyError, ValueError, TypeError):
                continue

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
        """Meminta username & password, lalu mengembalikan objek Pengguna jika valid."""
        print("\n" + "-" * 50)
        print("                  HALAMAN LOGIN")
        print("-" * 50)
        username = input("Username : ").strip()
        password = self._input_password("Password : ")

        if not username or not password:
            print("\n[GAGAL] Username dan password tidak boleh kosong.")
            return None

        for pengguna in self._daftar_pengguna:
            if pengguna.login(username, password):
                print(
                    f"\n[BERHASIL] Selamat datang, {pengguna.nama}! "
                    f"(Role: {pengguna.role.capitalize()})"
                )
                return pengguna

        print("\n[GAGAL] Username atau password salah. Silakan coba lagi.")
        return None

    def jalankan(self) -> None:
        """Menjalankan loop utama Mini SIAKAD."""
        try:
            while True:
                print("\n" + "=" * 50)
                print("      MINI SIAKAD - UNIVERSITAS TEKNOLOGI BANDUNG")
                print("=" * 50)
                print("1. Login")
                print("2. Keluar")
                print("=" * 50)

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
