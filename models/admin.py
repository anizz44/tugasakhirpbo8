
"""Class Admin (BAAK / Akademik) yang mewarisi Pengguna."""

import re
from datetime import datetime

from .kelas_kuliah import KelasKuliah
from .mata_kuliah import MataKuliah
from .pengguna import Pengguna


class Admin(Pengguna):
    """Pengguna dengan peran Administrator / BAAK."""

    DEFAULT_PASSWORD = "123"

    def __init__(self, username: str, password: str, nama: str) -> None:
        super().__init__(
            username=username,
            password=password,
            nama=nama,
            role="admin"
        )

    @staticmethod
    def _normalisasi_username_dari_nama(nama: str) -> str:
        """Membentuk dasar username dari nama (huruf kecil, tanpa gelar, spasi menjadi '_')."""
        nama_bersih = nama.split(",", 1)[0].strip()
        nama_bersih = re.sub(
            r"^(?:(?:prof|dr|drs|dra|ir|hj|h)\.?\s+)+",
            "",
            nama_bersih,
            flags=re.IGNORECASE,
        ).strip()

        if not nama_bersih:
            nama_bersih = nama.strip()

        dasar = re.sub(r"[^a-z0-9]+", "_", nama_bersih.lower()).strip("_")
        if not dasar:
            dasar = "user"
        return dasar[:45]

    def _buat_username_unik(
        self,
        nama: str,
        penyimpanan,
        username_saat_ini: str | None = None,
    ) -> str:
        """Menghasilkan username unik berdasarkan nama dosen/mahasiswa."""
        dasar = self._normalisasi_username_dari_nama(nama)
        kandidat = dasar
        nomor = 2

        while True:
            if username_saat_ini and kandidat == username_saat_ini:
                return kandidat

            sudah_ada = penyimpanan.ambil_satu(
                "users",
                filter_params={"username": kandidat},
            )
            if not sudah_ada:
                return kandidat

            suffix = str(nomor)
            kandidat = f"{dasar[: 50 - len(suffix)]}{suffix}"
            nomor += 1

    # ==================================================
    # KELOLA DATA MAHASISWA
    # ==================================================

    def tambah_data_mahasiswa(self, sistem) -> None:
        """Menambahkan data mahasiswa ke Supabase."""
        print("\n" + "=" * 50)
        print("       TAMBAH DATA MAHASISWA")
        print("=" * 50)

        nim = input("Masukkan NIM: ").strip()
        nama = input("Masukkan Nama: ").strip()
        prodi = input("Masukkan Program Studi: ").strip()

        try:
            angkatan = int(input("Masukkan Angkatan: ").strip())
        except ValueError:
            print("\n[PERINGATAN] Angkatan harus berupa angka.")
            return

        if not all([nim, nama, prodi]):
            print("\n[PERINGATAN] Semua data harus diisi.")
            return

        if angkatan <= 0:
            print("\n[PERINGATAN] Angkatan harus lebih dari 0.")
            return

        penyimpanan = sistem.penyimpanan

        try:
            mahasiswa_ada = penyimpanan.ambil_satu(
                "users",
                filter_params={"nim": nim, "role": "mahasiswa"}
            )

            if mahasiswa_ada:
                print("\n[PERINGATAN] NIM sudah terdaftar.")
                return

            username = self._buat_username_unik(nama, penyimpanan)
            password = self.DEFAULT_PASSWORD

            data_mahasiswa = {
                "username": username,
                "password": password,
                "nama": nama,
                "role": "mahasiswa",
                "nim": nim,
                "prodi": prodi,
                "angkatan": angkatan
            }

            penyimpanan.tambah_data("users", data_mahasiswa)

            print("\n[BERHASIL] Data mahasiswa berhasil ditambahkan.")
            print(f"Username : {username}")
            print(f"Password : {password}")

        except Exception as e:
            print(f"\n[ERROR] Gagal menambahkan mahasiswa: {e}")

    def tampilkan_data_mahasiswa(self, sistem) -> None:
        """Menampilkan seluruh data mahasiswa dari Supabase."""
        print("\n" + "=" * 75)
        print("                         DATA MAHASISWA")
        print("=" * 75)

        try:
            data_mahasiswa = sistem.penyimpanan.ambil_data(
                "users",
                filter_params={"role": "mahasiswa"}
            )

            if not data_mahasiswa:
                print("\n[INFO] Belum ada data mahasiswa.")
                return

            print(
                f"{'No':<5}"
                f"{'NIM':<18}"
                f"{'Nama':<25}"
                f"{'Program Studi':<20}"
                f"{'Angkatan':<10}"
            )
            print("-" * 78)

            for nomor, mahasiswa in enumerate(data_mahasiswa, start=1):
                print(
                    f"{nomor:<5}"
                    f"{mahasiswa.get('nim', '-'):<18}"
                    f"{mahasiswa.get('nama', '-'):<25}"
                    f"{mahasiswa.get('prodi', '-'):<20}"
                    f"{mahasiswa.get('angkatan', '-'):<10}"
                )

            print("=" * 75)
            print(f"Jumlah mahasiswa: {len(data_mahasiswa)}")

        except Exception as e:
            print(f"\n[ERROR] Gagal menampilkan data mahasiswa: {e}")

    def ubah_data_mahasiswa(self, sistem) -> None:
        """Mengubah data mahasiswa berdasarkan NIM."""
        print("\n" + "=" * 50)
        print("         UBAH DATA MAHASISWA")
        print("=" * 50)

        nim_lama = input("Masukkan NIM mahasiswa: ").strip()

        if not nim_lama:
            print("\n[PERINGATAN] NIM harus diisi.")
            return

        penyimpanan = sistem.penyimpanan

        try:
            mahasiswa = penyimpanan.ambil_satu(
                "users",
                filter_params={"nim": nim_lama, "role": "mahasiswa"}
            )

            if not mahasiswa:
                print("\n[INFO] Data mahasiswa tidak ditemukan.")
                return

            print("\nData mahasiswa saat ini:")
            print(f"NIM           : {mahasiswa.get('nim')}")
            print(f"Nama          : {mahasiswa.get('nama')}")
            print(f"Program Studi : {mahasiswa.get('prodi')}")
            print(f"Angkatan      : {mahasiswa.get('angkatan')}")

            print("\nMasukkan data baru.")
            print("Tekan Enter jika data tidak ingin diubah.")

            nim_baru = input("NIM baru: ").strip()
            nama_baru = input("Nama baru: ").strip()
            prodi_baru = input("Program Studi baru: ").strip()
            angkatan_baru = input("Angkatan baru: ").strip()

            data_baru = {}

            if nim_baru and nim_baru != nim_lama:
                nim_baru_ada = penyimpanan.ambil_satu(
                    "users",
                    filter_params={"nim": nim_baru, "role": "mahasiswa"}
                )

                if nim_baru_ada:
                    print("\n[PERINGATAN] NIM baru sudah digunakan.")
                    return

                data_baru["nim"] = nim_baru

            if nama_baru:
                data_baru["nama"] = nama_baru
                username_baru = self._buat_username_unik(
                    nama_baru,
                    penyimpanan,
                    username_saat_ini=mahasiswa.get("username"),
                )
                if username_baru != mahasiswa.get("username"):
                    data_baru["username"] = username_baru

            if prodi_baru:
                data_baru["prodi"] = prodi_baru

            if angkatan_baru:
                try:
                    nilai_angkatan = int(angkatan_baru)
                    if nilai_angkatan <= 0:
                        print("\n[PERINGATAN] Angkatan harus lebih dari 0.")
                        return
                    data_baru["angkatan"] = nilai_angkatan
                except ValueError:
                    print("\n[PERINGATAN] Angkatan harus berupa angka.")
                    return

            if not data_baru:
                print("\n[INFO] Tidak ada data yang diubah.")
                return

            penyimpanan.ubah_data(
                "users",
                filter_params={"nim": nim_lama, "role": "mahasiswa"},
                payload=data_baru
            )

            print("\n[BERHASIL] Data mahasiswa berhasil diperbarui.")
            if "username" in data_baru:
                print(f"Username baru: {data_baru['username']}")

        except Exception as e:
            print(f"\n[ERROR] Gagal mengubah data mahasiswa: {e}")

    def hapus_data_mahasiswa(self, sistem) -> None:
        """Menghapus data mahasiswa berdasarkan NIM."""
        print("\n" + "=" * 50)
        print("         HAPUS DATA MAHASISWA")
        print("=" * 50)

        nim = input("Masukkan NIM mahasiswa: ").strip()

        if not nim:
            print("\n[PERINGATAN] NIM harus diisi.")
            return

        penyimpanan = sistem.penyimpanan

        try:
            mahasiswa = penyimpanan.ambil_satu(
                "users",
                filter_params={"nim": nim, "role": "mahasiswa"}
            )

            if not mahasiswa:
                print("\n[INFO] Data mahasiswa tidak ditemukan.")
                return

            print("\nData mahasiswa yang akan dihapus:")
            print(f"NIM           : {mahasiswa.get('nim')}")
            print(f"Nama          : {mahasiswa.get('nama')}")
            print(f"Program Studi : {mahasiswa.get('prodi')}")
            print(f"Angkatan      : {mahasiswa.get('angkatan')}")

            data_krs = penyimpanan.ambil_data(
                "krs",
                filter_params={"mahasiswa_nim": nim}
            )

            data_nilai = penyimpanan.ambil_data(
                "nilai",
                filter_params={"mahasiswa_nim": nim}
            )

            if data_krs or data_nilai:
                print(
                    "\n[PERINGATAN] Data mahasiswa tidak dapat dihapus "
                    "karena masih memiliki data KRS atau nilai."
                )
                return

            konfirmasi = input(
                "\nApakah Anda yakin ingin menghapus data ini? (Y/T): "
            ).strip().upper()

            if konfirmasi != "Y":
                print("\n[INFO] Penghapusan data dibatalkan.")
                return

            penyimpanan.hapus_data(
                "users",
                filter_params={"nim": nim, "role": "mahasiswa"}
            )

            print("\n[BERHASIL] Data mahasiswa berhasil dihapus.")

        except Exception as e:
            print(f"\n[ERROR] Gagal menghapus data mahasiswa: {e}")

    def kelola_data_mahasiswa(self, sistem) -> None:
        """Menampilkan submenu pengelolaan data mahasiswa."""
        while True:
            print("\n" + "=" * 50)
            print("       KELOLA DATA MAHASISWA")
            print("=" * 50)
            print("1. Tambah Data Mahasiswa")
            print("2. Tampilkan Data Mahasiswa")
            print("3. Ubah Data Mahasiswa")
            print("4. Hapus Data Mahasiswa")
            print("5. Kembali")
            print("=" * 50)

            pilihan = input("Pilih menu (1-5): ").strip()

            if pilihan == "1":
                self.tambah_data_mahasiswa(sistem)
            elif pilihan == "2":
                self.tampilkan_data_mahasiswa(sistem)
            elif pilihan == "3":
                self.ubah_data_mahasiswa(sistem)
            elif pilihan == "4":
                self.hapus_data_mahasiswa(sistem)
            elif pilihan == "5":
                break
            else:
                print("\n[PERINGATAN] Pilihan tidak valid.")

    # ==================================================
    # KELOLA DATA DOSEN
    # ==================================================

    def tambah_data_dosen(self, sistem) -> None:
        """Menambahkan data dosen ke Supabase."""
        print("\n" + "=" * 50)
        print("          TAMBAH DATA DOSEN")
        print("=" * 50)

        nidn = input("Masukkan NIDN: ").strip()
        nama = input("Masukkan Nama: ").strip()
        prodi = input("Masukkan Program Studi: ").strip()

        if not all([nidn, nama, prodi]):
            print("\n[PERINGATAN] Semua data harus diisi.")
            return

        penyimpanan = sistem.penyimpanan

        try:
            dosen_ada = penyimpanan.ambil_satu(
                "users",
                filter_params={"nidn": nidn, "role": "dosen"}
            )

            if dosen_ada:
                print("\n[PERINGATAN] NIDN sudah terdaftar.")
                return

            username = self._buat_username_unik(nama, penyimpanan)
            password = self.DEFAULT_PASSWORD

            data_dosen = {
                "username": username,
                "password": password,
                "nama": nama,
                "role": "dosen",
                "nidn": nidn,
                "prodi": prodi
            }

            penyimpanan.tambah_data("users", data_dosen)

            print("\n[BERHASIL] Data dosen berhasil ditambahkan.")
            print(f"Username : {username}")
            print(f"Password : {password}")

        except Exception as e:
            print(f"\n[ERROR] Gagal menambahkan dosen: {e}")

    def tampilkan_data_dosen(self, sistem) -> None:
        """Menampilkan seluruh data dosen dari Supabase."""
        print("\n" + "=" * 75)
        print("                          DATA DOSEN")
        print("=" * 75)

        try:
            data_dosen = sistem.penyimpanan.ambil_data(
                "users",
                filter_params={"role": "dosen"}
            )

            if not data_dosen:
                print("\n[INFO] Belum ada data dosen.")
                return

            print(
                f"{'No':<5}"
                f"{'NIDN':<18}"
                f"{'Nama':<30}"
                f"{'Program Studi':<22}"
            )
            print("-" * 75)

            for nomor, dosen in enumerate(data_dosen, start=1):
                print(
                    f"{nomor:<5}"
                    f"{dosen.get('nidn', '-'):<18}"
                    f"{dosen.get('nama', '-'):<30}"
                    f"{dosen.get('prodi', '-'):<22}"
                )

            print("=" * 75)
            print(f"Jumlah dosen: {len(data_dosen)}")

        except Exception as e:
            print(f"\n[ERROR] Gagal menampilkan data dosen: {e}")

    def ubah_data_dosen(self, sistem) -> None:
        """Mengubah data dosen berdasarkan NIDN."""
        print("\n" + "=" * 50)
        print("           UBAH DATA DOSEN")
        print("=" * 50)

        nidn_lama = input("Masukkan NIDN dosen: ").strip()

        if not nidn_lama:
            print("\n[PERINGATAN] NIDN harus diisi.")
            return

        penyimpanan = sistem.penyimpanan

        try:
            dosen = penyimpanan.ambil_satu(
                "users",
                filter_params={"nidn": nidn_lama, "role": "dosen"}
            )

            if not dosen:
                print("\n[INFO] Data dosen tidak ditemukan.")
                return

            print("\nData dosen saat ini:")
            print(f"NIDN          : {dosen.get('nidn')}")
            print(f"Nama          : {dosen.get('nama')}")
            print(f"Program Studi : {dosen.get('prodi')}")

            print("\nMasukkan data baru.")
            print("Tekan Enter jika data tidak ingin diubah.")

            nidn_baru = input("NIDN baru: ").strip()
            nama_baru = input("Nama baru: ").strip()
            prodi_baru = input("Program Studi baru: ").strip()

            data_baru = {}

            if nidn_baru and nidn_baru != nidn_lama:
                nidn_ada = penyimpanan.ambil_satu(
                    "users",
                    filter_params={"nidn": nidn_baru, "role": "dosen"}
                )

                if nidn_ada:
                    print("\n[PERINGATAN] NIDN sudah digunakan.")
                    return

                kelas_dosen = penyimpanan.ambil_data(
                    "kelas_kuliah",
                    filter_params={"dosen_nidn": nidn_lama}
                )

                if kelas_dosen:
                    print(
                        "\n[PERINGATAN] NIDN tidak dapat diubah "
                        "karena dosen masih memiliki kelas perkuliahan."
                    )
                    return

                data_baru["nidn"] = nidn_baru

            if nama_baru:
                data_baru["nama"] = nama_baru
                username_baru = self._buat_username_unik(
                    nama_baru,
                    penyimpanan,
                    username_saat_ini=dosen.get("username"),
                )
                if username_baru != dosen.get("username"):
                    data_baru["username"] = username_baru

            if prodi_baru:
                data_baru["prodi"] = prodi_baru

            if not data_baru:
                print("\n[INFO] Tidak ada data yang diubah.")
                return

            penyimpanan.ubah_data(
                "users",
                filter_params={"nidn": nidn_lama, "role": "dosen"},
                payload=data_baru
            )

            print("\n[BERHASIL] Data dosen berhasil diperbarui.")
            if "username" in data_baru:
                print(f"Username baru: {data_baru['username']}")

        except Exception as e:
            print(f"\n[ERROR] Gagal mengubah data dosen: {e}")

    def hapus_data_dosen(self, sistem) -> None:
        """Menghapus data dosen berdasarkan NIDN."""
        print("\n" + "=" * 50)
        print("           HAPUS DATA DOSEN")
        print("=" * 50)

        nidn = input("Masukkan NIDN dosen: ").strip()

        if not nidn:
            print("\n[PERINGATAN] NIDN harus diisi.")
            return

        penyimpanan = sistem.penyimpanan

        try:
            dosen = penyimpanan.ambil_satu(
                "users",
                filter_params={"nidn": nidn, "role": "dosen"}
            )

            if not dosen:
                print("\n[INFO] Data dosen tidak ditemukan.")
                return

            print("\nData dosen yang akan dihapus:")
            print(f"NIDN          : {dosen.get('nidn')}")
            print(f"Nama          : {dosen.get('nama')}")
            print(f"Program Studi : {dosen.get('prodi')}")

            kelas_dosen = penyimpanan.ambil_data(
                "kelas_kuliah",
                filter_params={"dosen_nidn": nidn}
            )

            if kelas_dosen:
                print(
                    "\n[PERINGATAN] Data dosen tidak dapat dihapus "
                    "karena masih memiliki kelas perkuliahan."
                )
                return

            konfirmasi = input(
                "\nApakah Anda yakin ingin menghapus data ini? (Y/T): "
            ).strip().upper()

            if konfirmasi != "Y":
                print("\n[INFO] Penghapusan data dibatalkan.")
                return

            penyimpanan.hapus_data(
                "users",
                filter_params={"nidn": nidn, "role": "dosen"}
            )

            print("\n[BERHASIL] Data dosen berhasil dihapus.")

        except Exception as e:
            print(f"\n[ERROR] Gagal menghapus data dosen: {e}")

    def kelola_data_dosen(self, sistem) -> None:
        """Menampilkan submenu pengelolaan data dosen."""
        while True:
            print("\n" + "=" * 50)
            print("          KELOLA DATA DOSEN")
            print("=" * 50)
            print("1. Tambah Data Dosen")
            print("2. Tampilkan Data Dosen")
            print("3. Ubah Data Dosen")
            print("4. Hapus Data Dosen")
            print("5. Kembali")
            print("=" * 50)

            pilihan = input("Pilih menu (1-5): ").strip()

            if pilihan == "1":
                self.tambah_data_dosen(sistem)
            elif pilihan == "2":
                self.tampilkan_data_dosen(sistem)
            elif pilihan == "3":
                self.ubah_data_dosen(sistem)
            elif pilihan == "4":
                self.hapus_data_dosen(sistem)
            elif pilihan == "5":
                break
            else:
                print("\n[PERINGATAN] Pilihan tidak valid.")


    
    # ==================================================
    # KELOLA MATA KULIAH
    # ==================================================

    
    def tambah_mata_kuliah(self, sistem):
        """Menambahkan data mata kuliah."""

        print("\n" + "=" * 50)
        print("             TAMBAH DATA MATA KULIAH")
        print("=" * 50)

        kode = input("Masukkan kode mata kuliah : ").strip().upper()
        nama = input("Masukkan nama mata kuliah : ").strip()

        try:
            sks = int(input("Masukkan jumlah SKS       : "))
        except ValueError:
            print("\nJumlah SKS harus berupa angka!")
            return

        if not kode or not nama:
            print("\nKode dan nama mata kuliah tidak boleh kosong!")
            return

        if sks <= 0:
            print("\nJumlah SKS harus lebih dari 0!")
            return

        penyimpanan = sistem.penyimpanan

        data_lama = penyimpanan.ambil_satu(
            "mata_kuliah",
            {"kode": kode}
        )

        if data_lama:
            print("\nKode mata kuliah sudah digunakan!")
            return

        mata_kuliah = MataKuliah(kode, nama, sks)

        try:
            penyimpanan.tambah_data(
                "mata_kuliah",
                mata_kuliah.to_dict()
            )
            print("\nData mata kuliah berhasil ditambahkan!")
        except Exception as e:
            print(f"\nGagal menambahkan data: {e}")

    def tampilkan_mata_kuliah(self, sistem):
        """Menampilkan seluruh data mata kuliah."""

        print("\n" + "=" * 75)
        print("                       DATA MATA KULIAH")
        print("=" * 75)

        penyimpanan = sistem.penyimpanan

        try:
            data_mata_kuliah = penyimpanan.ambil_data(
                "mata_kuliah",
                order="kode.asc"
            )

            if not data_mata_kuliah:
                print("\nBelum ada data mata kuliah.")
                return

            data_mata_kuliah = [
                MataKuliah.from_dict(data)
                for data in data_mata_kuliah
            ]

            print(
                f"{'No':<5}"
                f"{'Kode Mata Kuliah':<20}"
                f"{'Nama Mata Kuliah':<35}"
                f"{'SKS':<10}"
            )
            print("-" * 75)

            for nomor, mata_kuliah in enumerate(
                data_mata_kuliah, start=1
            ):
                print(
                    f"{nomor:<5}"
                    f"{mata_kuliah.kode:<20}"
                    f"{mata_kuliah.nama:<35}"
                    f"{mata_kuliah.sks:<10}"
                )

            print("=" * 75)

        except Exception as e:
            print(f"\nGagal menampilkan data: {e}")

    def ubah_mata_kuliah(self, sistem):
        """Mengubah data mata kuliah."""

        print("\n" + "=" * 50)
        print("              UBAH DATA MATA KULIAH")
        print("=" * 50)

        kode_lama = input("Masukkan kode mata kuliah: ").strip().upper()

        penyimpanan = sistem.penyimpanan

        try:
            data_lama = penyimpanan.ambil_satu(
                "mata_kuliah",
                {"kode": kode_lama}
            )

            if not data_lama:
                print("\nData mata kuliah tidak ditemukan!")
                return

            mata_kuliah_lama = MataKuliah.from_dict(data_lama)

            print("\nData mata kuliah saat ini:")
            print(f"Kode : {mata_kuliah_lama.kode}")
            print(f"Nama : {mata_kuliah_lama.nama}")
            print(f"SKS  : {mata_kuliah_lama.sks}")

            print("\nMasukkan data baru.")
            print("Tekan Enter jika data tidak ingin diubah.")

            kode_baru = input(
                "Kode mata kuliah baru: "
            ).strip().upper()

            nama_baru = input(
                "Nama mata kuliah baru: "
            ).strip()

            sks_baru = input(
                "Jumlah SKS baru: "
            ).strip()

            kode = kode_baru if kode_baru else mata_kuliah_lama.kode
            nama = nama_baru if nama_baru else mata_kuliah_lama.nama

            if sks_baru:
                try:
                    sks = int(sks_baru)
                except ValueError:
                    print("\nJumlah SKS harus berupa angka!")
                    return
            else:
                sks = mata_kuliah_lama.sks

            if sks <= 0:
                print("\nJumlah SKS harus lebih dari 0!")
                return

            if not kode or not nama:
                print("\nKode dan nama mata kuliah tidak boleh kosong!")
                return

            if kode != kode_lama:
                data_kode = penyimpanan.ambil_satu(
                    "mata_kuliah",
                    {"kode": kode}
                )

                if data_kode:
                    print("\nKode mata kuliah sudah digunakan!")
                    return

                kelas_terkait = penyimpanan.ambil_data(
                    "kelas_kuliah",
                    {"kode_mk": kode_lama}
                )

                if kelas_terkait:
                    print(
                        "\nKode tidak dapat diubah karena sudah "
                        "digunakan pada kelas perkuliahan."
                    )
                    return

            mata_kuliah_baru = MataKuliah(kode, nama, sks)

            penyimpanan.ubah_data(
                "mata_kuliah",
                {"kode": kode_lama},
                mata_kuliah_baru.to_dict()
            )

            print("\nData mata kuliah berhasil diubah!")

        except Exception as e:
            print(f"\nGagal mengubah data: {e}")

    def hapus_mata_kuliah(self, sistem):
        """Menghapus data mata kuliah."""

        print("\n" + "=" * 50)
        print("              HAPUS DATA MATA KULIAH")
        print("=" * 50)

        kode = input("Masukkan kode mata kuliah: ").strip().upper()

        penyimpanan = sistem.penyimpanan

        try:
            data_mata_kuliah = penyimpanan.ambil_satu(
                "mata_kuliah",
                {"kode": kode}
            )

            if not data_mata_kuliah:
                print("\nData mata kuliah tidak ditemukan!")
                return

            mata_kuliah = MataKuliah.from_dict(data_mata_kuliah)

            print("\nData mata kuliah yang akan dihapus:")
            print(f"Kode : {mata_kuliah.kode}")
            print(f"Nama : {mata_kuliah.nama}")
            print(f"SKS  : {mata_kuliah.sks}")

            kelas_terkait = penyimpanan.ambil_data(
                "kelas_kuliah",
                {"kode_mk": kode}
            )

            if kelas_terkait:
                print(
                    "\nData tidak dapat dihapus karena masih "
                    "digunakan pada kelas perkuliahan."
                )
                return

            konfirmasi = input(
                "\nApakah yakin ingin menghapus data? (Y/T): "
            ).strip().upper()

            if konfirmasi != "Y":
                print("\nPenghapusan dibatalkan.")
                return

            penyimpanan.hapus_data(
                "mata_kuliah",
                {"kode": kode}
            )

            print("\nData mata kuliah berhasil dihapus!")

        except Exception as e:
            print(f"\nGagal menghapus data: {e}")

    def kelola_mata_kuliah(self, sistem):
        """Menu pengelolaan data mata kuliah."""

        while True:
            print("\n" + "=" * 50)
            print("              KELOLA MATA KULIAH")
            print("=" * 50)
            print("1. Tambah Data Mata Kuliah")
            print("2. Tampilkan Data Mata Kuliah")
            print("3. Ubah Data Mata Kuliah")
            print("4. Hapus Data Mata Kuliah")
            print("5. Kembali")
            print("=" * 50)

            pilihan = input("Pilih menu (1-5): ").strip()

            if pilihan == "1":
                self.tambah_mata_kuliah(sistem)
            elif pilihan == "2":
                self.tampilkan_mata_kuliah(sistem)
            elif pilihan == "3":
                self.ubah_mata_kuliah(sistem)
            elif pilihan == "4":
                self.hapus_mata_kuliah(sistem)
            elif pilihan == "5":
                break
            else:
                print("\nPilihan tidak valid!")

    
    # ==================================================
    # KELOLA KELAS PERKULIAHAN
    # ==================================================

    def tambah_kelas_perkuliahan(self, sistem) -> None:
        """Membuat kelas dan menentukan dosen serta kapasitas."""

        print("\n" + "=" * 50)
        print("         TAMBAH KELAS PERKULIAHAN")
        print("=" * 50)

        penyimpanan = sistem.penyimpanan

        try:
            # Mengambil data mata kuliah
            data_mk = penyimpanan.ambil_data(
                "mata_kuliah",
                order="kode.asc"
            )

            if not data_mk:
                print("\n[INFO] Belum ada data mata kuliah.")
                print("Tambahkan mata kuliah terlebih dahulu.")
                return

            print("\nDAFTAR MATA KULIAH")
            print("-" * 65)

            for mk in data_mk:
                print(
                    f"{mk.get('kode')} - "
                    f"{mk.get('nama')} "
                    f"({mk.get('sks')} SKS)"
                )

            kode_mk = input(
                "\nMasukkan kode mata kuliah: "
            ).strip().upper()

            mata_kuliah_data = penyimpanan.ambil_satu(
                "mata_kuliah",
                {"kode": kode_mk}
            )

            if not mata_kuliah_data:
                print("\n[PERINGATAN] Mata kuliah tidak ditemukan.")
                return

            mata_kuliah = MataKuliah.from_dict(mata_kuliah_data)

            # Mengambil data dosen
            data_dosen = penyimpanan.ambil_data(
                "users",
                filter_params={"role": "dosen"}
            )

            if not data_dosen:
                print("\n[INFO] Belum ada data dosen.")
                print("Tambahkan data dosen terlebih dahulu.")
                return

            print("\nDAFTAR DOSEN PENGAMPU")
            print("-" * 65)

            for dosen in data_dosen:
                print(
                    f"{dosen.get('nidn')} - "
                    f"{dosen.get('nama')}"
                )

            dosen_nidn = input(
                "\nMasukkan NIDN dosen pengampu: "
            ).strip()

            dosen_terpilih = penyimpanan.ambil_satu(
                "users",
                {
                    "nidn": dosen_nidn,
                    "role": "dosen"
                }
            )

            if not dosen_terpilih:
                print("\n[PERINGATAN] Dosen tidak ditemukan.")
                return

            # Mengisi identitas kelas
            kode_kelas = input(
                "\nMasukkan kode kelas: "
            ).strip().upper()

            nama_kelas = input(
                "Masukkan nama kelas: "
            ).strip()

            if not kode_kelas or not nama_kelas:
                print("\n[PERINGATAN] Data kelas harus diisi.")
                return

            kelas_ada = penyimpanan.ambil_satu(
                "kelas_kuliah",
                {"kode_kelas": kode_kelas}
            )

            if kelas_ada:
                print("\n[PERINGATAN] Kode kelas sudah digunakan.")
                return

            try:
                kapasitas = int(
                    input("Masukkan kapasitas mahasiswa: ")
                )
            except ValueError:
                print("\n[PERINGATAN] Kapasitas harus berupa angka.")
                return

            if kapasitas <= 0:
                print("\n[PERINGATAN] Kapasitas harus lebih dari 0.")
                return

            # Membuat objek kelas
            kelas = KelasKuliah(
                kode_kelas=kode_kelas,
                mata_kuliah=mata_kuliah,
                nama_kelas=nama_kelas,
                dosen_nidn=dosen_nidn,
                kapasitas=kapasitas,
                hari="-",
                jam="-",
                ruangan="-"
            )

            penyimpanan.tambah_data(
                "kelas_kuliah",
                kelas.to_dict()
            )

            print("\n[BERHASIL] Kelas perkuliahan berhasil dibuat.")
            print(f"Kode Kelas       : {kelas.kode_kelas}")
            print(f"Mata Kuliah      : {mata_kuliah.nama}")
            print(f"Nama Kelas       : {kelas.nama_kelas}")
            print(f"Dosen Pengampu   : {dosen_terpilih.get('nama')}")
            print(f"Kapasitas        : {kelas.kapasitas} mahasiswa")

        except Exception as e:
            print(f"\n[ERROR] Gagal membuat kelas: {e}")

    def tampilkan_data_kelas(self, sistem) -> None:
        """Menampilkan data kelas perkuliahan."""

        print("\n" + "=" * 105)
        print("                         DATA KELAS PERKULIAHAN")
        print("=" * 105)

        penyimpanan = sistem.penyimpanan

        try:
            data_kelas = penyimpanan.ambil_data(
                "kelas_kuliah",
                order="kode_kelas.asc"
            )

            if not data_kelas:
                print("\n[INFO] Belum ada kelas perkuliahan.")
                return

            data_mk = penyimpanan.ambil_data("mata_kuliah")
            data_dosen = penyimpanan.ambil_data(
                "users",
                filter_params={"role": "dosen"}
            )

            daftar_mk = {
                mk.get("kode"): mk.get("nama")
                for mk in data_mk
            }

            daftar_dosen = {
                dosen.get("nidn"): dosen.get("nama")
                for dosen in data_dosen
            }

            print(
                f"{'No':<5}"
                f"{'Kode Kelas':<15}"
                f"{'Mata Kuliah':<30}"
                f"{'Nama Kelas':<15}"
                f"{'Dosen Pengampu':<25}"
                f"{'Kapasitas':<10}"
            )

            print("-" * 105)

            for nomor, data in enumerate(data_kelas, start=1):
                kode_mk = data.get("kode_mk", "-")
                nidn = data.get("dosen_nidn", "-")

                nama_mk = daftar_mk.get(kode_mk, "-")
                nama_dosen = daftar_dosen.get(nidn, "-")

                print(
                    f"{nomor:<5}"
                    f"{data.get('kode_kelas', '-'):<15}"
                    f"{nama_mk:<30}"
                    f"{data.get('nama_kelas', '-'):<15}"
                    f"{nama_dosen:<25}"
                    f"{data.get('kapasitas', 0):<10}"
                )

            print("=" * 105)
            print(f"Jumlah kelas: {len(data_kelas)}")

        except Exception as e:
            print(f"\n[ERROR] Gagal menampilkan data kelas: {e}")

    def kelola_kelas_perkuliahan(self, sistem) -> None:
        """Menu pengelolaan kelas perkuliahan."""

        while True:
            print("\n" + "=" * 50)
            print("          KELOLA KELAS PERKULIAHAN")
            print("=" * 50)
            print("1. Tambah Kelas Perkuliahan")
            print("2. Tampilkan Data Kelas")
            print("3. Kembali")
            print("=" * 50)

            pilihan = input("Pilih menu (1-3): ").strip()

            if pilihan == "1":
                self.tambah_kelas_perkuliahan(sistem)
            elif pilihan == "2":
                self.tampilkan_data_kelas(sistem)
            elif pilihan == "3":
                break
            else:
                print("\n[PERINGATAN] Pilihan tidak valid.")

    
    # ==================================================
    # KELOLA JADWAL PERKULIAHAN
    # ==================================================

    def atur_jadwal_perkuliahan(self, sistem) -> None:
        """Mengatur hari, jam, dan ruangan untuk kelas."""

        print("\n" + "=" * 50)
        print("          ATUR JADWAL PERKULIAHAN")
        print("=" * 50)

        penyimpanan = sistem.penyimpanan

        try:
            data_kelas = penyimpanan.ambil_data(
                "kelas_kuliah",
                order="kode_kelas.asc"
            )

            if not data_kelas:
                print("\n[INFO] Belum ada kelas perkuliahan.")
                return

            data_mk = penyimpanan.ambil_data("mata_kuliah")
            daftar_mk = {
                mk.get("kode"): mk.get("nama")
                for mk in data_mk
            }

            print("\nDAFTAR KELAS PERKULIAHAN")
            print("-" * 75)

            for kelas in data_kelas:
                kode_mk = kelas.get("kode_mk", "-")
                nama_mk = daftar_mk.get(kode_mk, "-")

                print(
                    f"{kelas.get('kode_kelas')} - "
                    f"{nama_mk} - "
                    f"{kelas.get('nama_kelas')}"
                )

            kode_kelas = input(
                "\nMasukkan kode kelas yang akan diatur: "
            ).strip().upper()

            kelas = penyimpanan.ambil_satu(
                "kelas_kuliah",
                {"kode_kelas": kode_kelas}
            )

            if not kelas:
                print("\n[PERINGATAN] Kelas tidak ditemukan.")
                return

            nama_mk = daftar_mk.get(
                kelas.get("kode_mk"), "-"
            )

            print("\nData kelas yang dipilih:")
            print(f"Kode Kelas  : {kelas.get('kode_kelas')}")
            print(f"Mata Kuliah : {nama_mk}")
            print(f"Nama Kelas  : {kelas.get('nama_kelas')}")

            hari = input("\nMasukkan hari (Senin-Minggu): ").strip().title()

            daftar_hari = [
                "Senin", "Selasa", "Rabu", "Kamis",
                "Jumat", "Sabtu", "Minggu"
            ]

            if hari not in daftar_hari:
                print("\n[PERINGATAN] Nama hari tidak valid.")
                return

            jam = input(
                "Masukkan jam (contoh 08:00-10:30): "
            ).strip()

            try:
                if "-" not in jam:
                    raise ValueError

                jam_mulai, jam_selesai = jam.split("-", 1)

                waktu_mulai = datetime.strptime(
                    jam_mulai.strip(), "%H:%M"
                )
                waktu_selesai = datetime.strptime(
                    jam_selesai.strip(), "%H:%M"
                )

                if waktu_selesai <= waktu_mulai:
                    print(
                        "\n[PERINGATAN] Jam selesai harus "
                        "lebih besar dari jam mulai."
                    )
                    return

            except ValueError:
                print(
                    "\n[PERINGATAN] Format jam tidak valid. "
                    "Gunakan format HH:MM-HH:MM."
                )
                return

            ruangan = input("Masukkan ruangan: ").strip()

            if not ruangan:
                print("\n[PERINGATAN] Ruangan harus diisi.")
                return

            data_jadwal = {
                "hari": hari,
                "jam": jam,
                "ruangan": ruangan
            }

            penyimpanan.ubah_data(
                "kelas_kuliah",
                {"kode_kelas": kode_kelas},
                data_jadwal
            )

            print("\n[BERHASIL] Jadwal perkuliahan berhasil diatur.")
            print(f"Kode Kelas : {kode_kelas}")
            print(f"Mata Kuliah: {nama_mk}")
            print(f"Hari       : {hari}")
            print(f"Jam        : {jam}")
            print(f"Ruangan    : {ruangan}")

        except Exception as e:
            print(f"\n[ERROR] Gagal mengatur jadwal: {e}")

    def tampilkan_jadwal_perkuliahan(self, sistem) -> None:
        """Menampilkan seluruh jadwal perkuliahan."""

        print("\n" + "=" * 110)
        print("                         JADWAL PERKULIAHAN")
        print("=" * 110)

        penyimpanan = sistem.penyimpanan

        try:
            data_kelas = penyimpanan.ambil_data(
                "kelas_kuliah",
                order="kode_kelas.asc"
            )

            if not data_kelas:
                print("\n[INFO] Belum ada kelas perkuliahan.")
                return

            data_mk = penyimpanan.ambil_data("mata_kuliah")
            data_dosen = penyimpanan.ambil_data(
                "users",
                filter_params={"role": "dosen"}
            )

            daftar_mk = {
                mk.get("kode"): mk.get("nama")
                for mk in data_mk
            }

            daftar_dosen = {
                dosen.get("nidn"): dosen.get("nama")
                for dosen in data_dosen
            }

            print(
                f"{'No':<5}"
                f"{'Kode Kelas':<15}"
                f"{'Mata Kuliah':<30}"
                f"{'Dosen Pengampu':<25}"
                f"{'Hari':<12}"
                f"{'Jam':<18}"
                f"{'Ruangan':<15}"
            )

            print("-" * 120)

            jumlah_terjadwal = 0

            for nomor, kelas in enumerate(data_kelas, start=1):
                kode_mk = kelas.get("kode_mk", "-")
                nidn = kelas.get("dosen_nidn", "-")

                nama_mk = daftar_mk.get(kode_mk, "-")
                nama_dosen = daftar_dosen.get(nidn, "-")

                hari = kelas.get("hari", "-")
                jam = kelas.get("jam", "-")
                ruangan = kelas.get("ruangan", "-")

                if hari != "-" and jam != "-" and ruangan != "-":
                    jumlah_terjadwal += 1

                print(
                    f"{nomor:<5}"
                    f"{kelas.get('kode_kelas', '-'):<15}"
                    f"{nama_mk:<30}"
                    f"{nama_dosen:<25}"
                    f"{hari:<12}"
                    f"{jam:<18}"
                    f"{ruangan:<15}"
                )

            print("=" * 120)
            print(f"Jumlah kelas: {len(data_kelas)}")
            print(f"Jumlah kelas yang sudah memiliki jadwal: {jumlah_terjadwal}")

        except Exception as e:
            print(f"\n[ERROR] Gagal menampilkan jadwal: {e}")

    def kelola_jadwal_perkuliahan(self, sistem) -> None:
        """Menu pengelolaan jadwal perkuliahan."""

        while True:
            print("\n" + "=" * 50)
            print("          KELOLA JADWAL PERKULIAHAN")
            print("=" * 50)
            print("1. Atur Jadwal Perkuliahan")
            print("2. Tampilkan Jadwal Perkuliahan")
            print("3. Kembali")
            print("=" * 50)

            pilihan = input("Pilih menu (1-3): ").strip()

            if pilihan == "1":
                self.atur_jadwal_perkuliahan(sistem)
            elif pilihan == "2":
                self.tampilkan_jadwal_perkuliahan(sistem)
            elif pilihan == "3":
                break
            else:
                print("\n[PERINGATAN] Pilihan tidak valid.")

    # ==================================================
    # LIHAT DATA KRS MAHASISWA
    # ==================================================

    def lihat_data_krs_mahasiswa(self, sistem) -> None:
        """Menampilkan mahasiswa yang mengambil mata kuliah tertentu."""

        print("\n" + "=" * 60)
        print("             LIHAT DATA KRS MAHASISWA")
        print("=" * 60)

        penyimpanan = sistem.penyimpanan

        try:
            # Mengambil daftar mata kuliah
            daftar_mk = penyimpanan.ambil_data(
                "mata_kuliah",
                order="kode.asc"
            )

            if not daftar_mk:
                print("\n[INFO] Belum ada data mata kuliah.")
                return

            print("\nDAFTAR MATA KULIAH")
            print("-" * 70)
            print(
                f"{'No':<5}"
                f"{'Kode':<15}"
                f"{'Nama Mata Kuliah':<40}"
                f"{'SKS':<10}"
            )
            print("-" * 70)

            for nomor, mk in enumerate(daftar_mk, start=1):
                print(
                    f"{nomor:<5}"
                    f"{mk.get('kode', '-'):<15}"
                    f"{mk.get('nama', '-'):<40}"
                    f"{mk.get('sks', '-'):<10}"
                )

            print("-" * 70)

            # Memilih mata kuliah
            try:
                pilihan = int(
                    input("Pilih nomor mata kuliah: ").strip()
                )
            except ValueError:
                print("\n[PERINGATAN] Pilihan harus berupa angka.")
                return

            if pilihan < 1 or pilihan > len(daftar_mk):
                print("\n[PERINGATAN] Nomor mata kuliah tidak valid.")
                return

            mata_kuliah = daftar_mk[pilihan - 1]
            kode_mk = mata_kuliah.get("kode")

            # Mengambil kelas dari mata kuliah yang dipilih
            daftar_kelas = penyimpanan.ambil_data(
                "kelas_kuliah",
                filter_params={"kode_mk": kode_mk}
            )

            print("\n" + "=" * 85)
            print(f"DATA KRS MATA KULIAH: {mata_kuliah.get('nama')}")
            print("=" * 85)

            if not daftar_kelas:
                print("\n[INFO] Belum ada kelas untuk mata kuliah ini.")
                return

            # Mengambil seluruh data mahasiswa
            daftar_mahasiswa = penyimpanan.ambil_data(
                "users",
                filter_params={"role": "mahasiswa"}
            )

            data_mahasiswa = {
                m.get("nim"): m.get("nama", "-")
                for m in daftar_mahasiswa
            }

            jumlah_mahasiswa = 0

            print(
                f"{'No':<5}"
                f"{'NIM':<20}"
                f"{'Nama Mahasiswa':<30}"
                f"{'Kode Kelas':<20}"
            )
            print("-" * 85)

            # Menampilkan mahasiswa berdasarkan kelas
            for kelas in daftar_kelas:
                kode_kelas = kelas.get("kode_kelas")

                data_krs = penyimpanan.ambil_data(
                    "krs",
                    filter_params={"kode_kelas": kode_kelas}
                )

                for krs in data_krs:
                    nim = krs.get("mahasiswa_nim")

                    if nim in data_mahasiswa:
                        jumlah_mahasiswa += 1

                        print(
                            f"{jumlah_mahasiswa:<5}"
                            f"{nim:<20}"
                            f"{data_mahasiswa[nim]:<30}"
                            f"{kode_kelas:<20}"
                        )

            print("=" * 85)

            if jumlah_mahasiswa == 0:
                print("[INFO] Belum ada mahasiswa yang mengambil mata kuliah ini.")
            else:
                print(f"Jumlah mahasiswa yang mengambil mata kuliah: {jumlah_mahasiswa}")

        except Exception as e:
            print(f"\n[ERROR] Gagal menampilkan data KRS: {e}")

    
    # ==================================================
    # LAPORAN AKADEMIK
    # ==================================================

    def laporan_akademik(self, sistem) -> None:
        """Menampilkan rekap data akademik."""

        print("\n" + "=" * 60)
        print("                  LAPORAN AKADEMIK")
        print("=" * 60)

        penyimpanan = sistem.penyimpanan

        try:
            # Mengambil data dari database
            data_mahasiswa = penyimpanan.ambil_data(
                "users",
                filter_params={"role": "mahasiswa"}
            )

            data_kelas = penyimpanan.ambil_data(
                "kelas_kuliah"
            )

            data_krs = penyimpanan.ambil_data(
                "krs"
            )

            data_nilai = penyimpanan.ambil_data(
                "nilai"
            )

            # Menghitung mahasiswa yang sudah mengisi KRS
            mahasiswa_krs = {
                krs.get("mahasiswa_nim")
                for krs in data_krs
                if krs.get("mahasiswa_nim")
            }
 
            # Menampilkan rekap mahasiswa
            print("\n1. REKAP MAHASISWA")
            print("-" * 60)
            print(
                f"Jumlah Mahasiswa Terdaftar : {len(data_mahasiswa)}"
            )

            # Menampilkan rekap kelas
            print("\n2. REKAP KELAS")
            print("-" * 60)
            print(
                f"Jumlah Kelas Perkuliahan   : {len(data_kelas)}"
            )

            # Menampilkan rekap KRS
            print("\n3. REKAP KRS")
            print("-" * 60)
            print(
                f"Jumlah Mahasiswa Mengisi KRS : {len(mahasiswa_krs)}"
            )
            print(
                f"Jumlah Data KRS              : {len(data_krs)}"
            )

            # Menampilkan rekap nilai
            print("\n4. REKAP NILAI")
            print("-" * 60)
            print(
                f"Jumlah Data Nilai          : {len(data_nilai)}"
            )

            print("\n" + "=" * 60)
            print("[BERHASIL] Laporan akademik berhasil ditampilkan.")
            print("=" * 60)

        except Exception as e:
            print(f"\n[ERROR] Gagal menampilkan laporan akademik: {e}")




    # ==================================================
    # MENU UTAMA ADMIN
    # ==================================================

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
                self.kelola_data_mahasiswa(sistem)
            elif pilihan == "2":
                self.kelola_data_dosen(sistem)
            elif pilihan == "3":
                self.kelola_mata_kuliah(sistem)
            elif pilihan == "4":
                self.kelola_kelas_perkuliahan(sistem)
            elif pilihan == "5":
                self.kelola_jadwal_perkuliahan(sistem)
            elif pilihan == "6":
                self.lihat_data_krs_mahasiswa(sistem)
            elif pilihan == "7":
                self.laporan_akademik(sistem)
            elif pilihan == "8":
                self.logout()
            else:
                print("\n[PERINGATAN] Pilihan tidak valid. Masukkan angka 1 sampai 8.")
