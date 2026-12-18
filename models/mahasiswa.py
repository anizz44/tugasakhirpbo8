"""Class Mahasiswa yang mewarisi Pengguna."""

from .pengguna import Pengguna


class Mahasiswa(Pengguna):
    """Pengguna dengan peran Mahasiswa."""

    def __init__(
        self,
        username: str,
        password: str,
        nama: str,
        nim: str,
        prodi: str,
        angkatan: int,
    ) -> None:
        super().__init__(username=username, password=password, nama=nama, role="mahasiswa")
        self._nim = nim
        self._prodi = prodi
        self._angkatan = angkatan

    @property
    def nim(self) -> str:
        return self._nim

    @property
    def prodi(self) -> str:
        return self._prodi

    @property
    def angkatan(self) -> int:
        return self._angkatan

    def to_dict(self) -> dict:
        data = super().to_dict()
        data.update({
            "nim": self._nim,
            "prodi": self._prodi,
            "angkatan": self._angkatan,
        })
        return data

    def tampilkan_profil(self) -> None:
        """Menampilkan identitas mahasiswa (NIM, nama, prodi, angkatan)."""
        print("\n" + "-" * 40)
        print("         PROFIL MAHASISWA")
        print("-" * 40)
        print(f"NIM           : {self._nim}")
        print(f"Nama          : {self._nama}")
        print(f"Program Studi : {self._prodi}")
        print(f"Angkatan      : {self._angkatan}")
        print("-" * 40)

    def tampilkan_menu(self, sistem) -> None:
        """Menampilkan menu khusus Mahasiswa."""
        while self._sedang_login:
            print("\n" + "=" * 50)
            print(f"   MENU MAHASISWA - {self.nama}")
            print("=" * 50)
            print("1. Profil Mahasiswa")
            print("2. Lihat Mata Kuliah")
            print("3. Pengisian KRS")
            print("4. Lihat KRS Saya")
            print("5. Jadwal Perkuliahan")
            print("6. Lihat Nilai")
            print("7. Transkrip Nilai")
            print("8. Logout")
            print("=" * 50)

            pilihan = input("Pilih menu (1-8): ").strip()

            if pilihan == "1":
                self.tampilkan_profil()
            elif pilihan == "2":
                print("\n[INFO] Fitur Lihat Mata Kuliah siap dikembangkan pada tahap berikutnya.")
            elif pilihan == "3":
                print("\n[INFO] Fitur Pengisian KRS siap dikembangkan pada tahap berikutnya.")
            elif pilihan == "4":
                print("\n[INFO] Fitur Lihat KRS Saya siap dikembangkan pada tahap berikutnya.")
            elif pilihan == "5":
                print("\n[INFO] Fitur Jadwal Perkuliahan siap dikembangkan pada tahap berikutnya.")
            elif pilihan == "6":
                print("\n[INFO] Fitur Lihat Nilai siap dikembangkan pada tahap berikutnya.")
            elif pilihan == "7":
                print("\n[INFO] Fitur Transkrip Nilai siap dikembangkan pada tahap berikutnya.")
            elif pilihan == "8":
                self.logout()
            else:
                print("\n[PERINGATAN] Pilihan tidak valid. Masukkan angka 1 sampai 8.")
