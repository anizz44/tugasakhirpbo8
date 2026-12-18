"""Class Dosen yang mewarisi Pengguna."""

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

    def to_dict(self) -> dict:
        data = super().to_dict()
        data.update({
            "nidn": self._nidn,
            "prodi": self._prodi,
        })
        return data

    def tampilkan_profil(self) -> None:
        """Menampilkan identitas dosen (NIDN, nama, program studi)."""
        print("\n" + "-" * 40)
        print("           PROFIL DOSEN")
        print("-" * 40)
        print(f"NIDN          : {self._nidn}")
        print(f"Nama          : {self._nama}")
        print(f"Program Studi : {self._prodi}")
        print("-" * 40)

    def tampilkan_menu(self, sistem) -> None:
        """Menampilkan menu khusus Dosen."""
        while self._sedang_login:
            print("\n" + "=" * 50)
            print(f"   MENU DOSEN - {self.nama}")
            print("=" * 50)
            print("1. Profil Dosen")
            print("2. Lihat Jadwal Mengajar")
            print("3. Lihat Daftar Mahasiswa")
            print("4. Input Nilai Mahasiswa")
            print("5. Ubah Nilai Mahasiswa")
            print("6. Rekap Nilai Perkuliahan")
            print("7. Logout")
            print("=" * 50)

            pilihan = input("Pilih menu (1-7): ").strip()

            if pilihan == "1":
                self.tampilkan_profil()
            elif pilihan == "2":
                print("\n[INFO] Fitur Lihat Jadwal Mengajar siap dikembangkan pada tahap berikutnya.")
            elif pilihan == "3":
                print("\n[INFO] Fitur Lihat Daftar Mahasiswa siap dikembangkan pada tahap berikutnya.")
            elif pilihan == "4":
                print("\n[INFO] Fitur Input Nilai Mahasiswa siap dikembangkan pada tahap berikutnya.")
            elif pilihan == "5":
                print("\n[INFO] Fitur Ubah Nilai Mahasiswa siap dikembangkan pada tahap berikutnya.")
            elif pilihan == "6":
                print("\n[INFO] Fitur Rekap Nilai Perkuliahan siap dikembangkan pada tahap berikutnya.")
            elif pilihan == "7":
                self.logout()
            else:
                print("\n[PERINGATAN] Pilihan tidak valid. Masukkan angka 1 sampai 7.")
