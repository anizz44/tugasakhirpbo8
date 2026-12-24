"""Class Dosen yang mewarisi Pengguna."""

from __future__ import annotations

from datetime import datetime

from .kelas_kuliah import KelasKuliah
from .pengguna import Pengguna


class Dosen(Pengguna):
    """Pengguna dengan peran Dosen."""

    def __init__(
        self,
        username: str,
        password: str,
        nama: str,
        nidn: str,
        prodi: str,
    ) -> None:
        super().__init__(username=username, password=password, nama=nama, role="dosen")
        self._nidn = nidn
        self._prodi = prodi

    @property
    def nidn(self) -> str:
        return self._nidn

    @property
    def prodi(self) -> str:
        return self._prodi

    def perbarui_profil(self, nama: str, nidn: str, prodi: str) -> None:
        """Memperbarui atribut profil dosen setelah sinkronisasi realtime."""
        self._nama = nama
        self._nidn = nidn
        self._prodi = prodi

    def to_dict(self) -> dict:
        data = super().to_dict()
        data.update({
            "nidn": self._nidn,
            "prodi": self._prodi,
        })
        return data

    def tampilkan_profil(self, sistem=None) -> None:
        """Menampilkan identitas dosen (NIDN, nama, program studi) secara realtime."""
        waktu_sync = None
        if sistem is not None:
            data_terbaru = sistem.ambil_profil_dosen(self._username)
            if data_terbaru is not None:
                self.perbarui_profil(
                    nama=str(data_terbaru.get("nama") or self._nama),
                    nidn=str(data_terbaru.get("nidn") or self._nidn),
                    prodi=str(data_terbaru.get("prodi") or self._prodi),
                )
                waktu_sync = datetime.now().strftime("%d-%m-%Y %H:%M:%S")

        print("\n" + "-" * 48)
        print("                  PROFIL DOSEN")
        print("-" * 48)
        print(f"NIDN          : {self._nidn}")
        print(f"Nama          : {self._nama}")
        print(f"Program Studi : {self._prodi}")
        print(f"Username      : {self._username}")
        if waktu_sync:
            print(f"Sinkronisasi  : {waktu_sync} (Supabase Realtime)")
        print("-" * 48)

    @staticmethod
    def _potong_teks(teks: str, maks_panjang: int) -> str:
        if len(teks) <= maks_panjang:
            return teks
        return teks[: maks_panjang - 3] + "..."

    def _cetak_tabel_jadwal(self, daftar_kelas: list[KelasKuliah]) -> None:
        waktu_sync = datetime.now().strftime("%d-%m-%Y %H:%M:%S")
        lebar = 122

        print("\n" + "=" * lebar)
        print(f"   JADWAL MENGAJAR DOSEN - {self._nama} (NIDN: {self._nidn})")
        print(f"   Sinkronisasi Realtime Supabase: {waktu_sync}")
        print("=" * lebar)

        if not daftar_kelas:
            print("Belum ada jadwal mengajar yang terdaftar untuk dosen ini di database Supabase.")
            print("=" * lebar)
            return

        header = (
            f"{'No':<4} | {'Kode MK':<8} | {'Mata Kuliah':<32} | {'SKS':<3} | "
            f"{'Kelas':<12} | {'Hari':<8} | {'Jam':<14} | {'Ruangan':<14} | {'Kap':<3}"
        )
        print(header)
        print("-" * lebar)

        total_sks = 0
        for idx, kelas in enumerate(daftar_kelas, start=1):
            mk = kelas.mata_kuliah
            total_sks += mk.sks
            print(
                f"{idx:<4} | "
                f"{self._potong_teks(mk.kode, 8):<8} | "
                f"{self._potong_teks(mk.nama, 32):<32} | "
                f"{mk.sks:<3} | "
                f"{self._potong_teks(kelas.nama_kelas, 12):<12} | "
                f"{self._potong_teks(kelas.hari, 8):<8} | "
                f"{self._potong_teks(kelas.jam, 14):<14} | "
                f"{self._potong_teks(kelas.ruangan, 14):<14} | "
                f"{kelas.kapasitas:<3}"
            )

        print("-" * lebar)
        print(f"Total Kelas Diampu : {len(daftar_kelas)} kelas   |   Total Beban SKS : {total_sks} SKS")
        print("=" * lebar)

    def lihat_jadwal_mengajar(self, sistem) -> None:
        """Menampilkan kelas yang diampu dosen secara realtime dari Supabase."""
        while True:
            daftar_kelas = sistem.ambil_jadwal_mengajar_dosen(self._nidn)
            if daftar_kelas is None:
                # Pesan error sudah ditampilkan oleh controller SIAKAD
                return

            self._cetak_tabel_jadwal(daftar_kelas)
            aksi = input("\nTekan [R] untuk refresh realtime, atau [Enter] untuk kembali: ").strip().lower()
            if aksi != "r":
                break

    def tampilkan_menu(self, sistem) -> None:
        """Menampilkan menu khusus Dosen (tahap saat ini aktif hingga Lihat Jadwal Mengajar)."""
        while self._sedang_login:
            print("\n" + "=" * 50)
            print(f"   MENU DOSEN - {self.nama}")
            print("=" * 50)
            print("1. Profil Dosen")
            print("2. Lihat Jadwal Mengajar")
            print("3. Lihat Daftar Mahasiswa      [Tahap Berikutnya]")
            print("4. Input Nilai Mahasiswa       [Tahap Berikutnya]")
            print("5. Ubah Nilai Mahasiswa        [Tahap Berikutnya]")
            print("6. Rekap Nilai Perkuliahan     [Tahap Berikutnya]")
            print("7. Logout")
            print("=" * 50)

            pilihan = input("Pilih menu (1-7): ").strip()

            if pilihan == "1":
                self.tampilkan_profil(sistem)
            elif pilihan == "2":
                self.lihat_jadwal_mengajar(sistem)
            elif pilihan == "3":
                print("\n[INFO] Fitur Lihat Daftar Mahasiswa akan ditambahkan pada tahap berikutnya.")
            elif pilihan == "4":
                print("\n[INFO] Fitur Input Nilai Mahasiswa akan ditambahkan pada tahap berikutnya.")
            elif pilihan == "5":
                print("\n[INFO] Fitur Ubah Nilai Mahasiswa akan ditambahkan pada tahap berikutnya.")
            elif pilihan == "6":
                print("\n[INFO] Fitur Rekap Nilai Perkuliahan akan ditambahkan pada tahap berikutnya.")
            elif pilihan == "7":
                self.logout()
            else:
                print("\n[PERINGATAN] Pilihan tidak valid. Masukkan angka 1 sampai 7.")
