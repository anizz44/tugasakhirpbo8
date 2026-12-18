"""Class Admin (BAAK / Akademik) yang mewarisi Pengguna."""

from .pengguna import Pengguna


class Admin(Pengguna):
    """Pengguna dengan peran Administrator / BAAK."""

    def __init__(self, username: str, password: str, nama: str) -> None:
        super().__init__(username=username, password=password, nama=nama, role="admin")

    def tampilkan_menu(self, sistem) -> None:
        """Menampilkan menu khusus Admin/Akademik."""
        while self._sedang_login:
            print("\n" + "=" * 50)
            print(f"   MENU ADMIN / AKADEMIK - {self.nama}")
            print("=" * 50)
            print("1. Kelola Data Mahasiswa")
            print("2. Kelola Data Dosen")
            print("3. Kelola Mata Kuliah")
            print("4. Kelola Kelas Perkuliahan")
            print("5. Kelola Jadwal Perkuliahan")
            print("6. Lihat Data KRS Mahasiswa")
            print("7. Laporan Akademik")
            print("8. Logout")
            print("=" * 50)

            pilihan = input("Pilih menu (1-8): ").strip()

            if pilihan == "1":
                print("\n[INFO] Fitur Kelola Data Mahasiswa siap dikembangkan pada tahap berikutnya.")
            elif pilihan == "2":
                print("\n[INFO] Fitur Kelola Data Dosen siap dikembangkan pada tahap berikutnya.")
            elif pilihan == "3":
                print("\n[INFO] Fitur Kelola Mata Kuliah siap dikembangkan pada tahap berikutnya.")
            elif pilihan == "4":
                print("\n[INFO] Fitur Kelola Kelas Perkuliahan siap dikembangkan pada tahap berikutnya.")
            elif pilihan == "5":
                print("\n[INFO] Fitur Kelola Jadwal Perkuliahan siap dikembangkan pada tahap berikutnya.")
            elif pilihan == "6":
                print("\n[INFO] Fitur Lihat Data KRS Mahasiswa siap dikembangkan pada tahap berikutnya.")
            elif pilihan == "7":
                print("\n[INFO] Fitur Laporan Akademik siap dikembangkan pada tahap berikutnya.")
            elif pilihan == "8":
                self.logout()
            else:
                print("\n[PERINGATAN] Pilihan tidak valid. Masukkan angka 1 sampai 8.")
