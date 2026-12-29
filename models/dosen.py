"""Class Dosen yang mewarisi Pengguna."""

from __future__ import annotations

from datetime import datetime

from .kelas_kuliah import KelasKuliah
from .nilai import Nilai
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

    # ==================================================
    # HELPER TAMPILAN & INPUT
    # ==================================================

    @staticmethod
    def _potong_teks(teks: str, maks_panjang: int) -> str:
        if len(teks) <= maks_panjang:
            return teks
        return teks[: maks_panjang - 3] + "..."

    def _pilih_kelas_diampu(self, sistem, judul_aksi: str) -> KelasKuliah | None:
        """Menampilkan kelas yang diampu dosen dan meminta pilihan kelas."""
        daftar_kelas = sistem.ambil_jadwal_mengajar_dosen(self._nidn)
        if daftar_kelas is None:
            return None

        if not daftar_kelas:
            print("\n[INFO] Belum ada kelas yang diampu oleh dosen ini.")
            return None

        print("\n" + "=" * 88)
        print(f"   {judul_aksi} - PILIH KELAS YANG DIAMPU")
        print("=" * 88)
        for idx, kelas in enumerate(daftar_kelas, start=1):
            mk = kelas.mata_kuliah
            print(
                f"{idx}. [{kelas.kode_kelas}] {mk.kode} - {mk.nama} "
                f"({kelas.nama_kelas}) | {kelas.hari}, {kelas.jam}"
            )
        print("0. Kembali")
        print("=" * 88)

        pilihan = input("Pilih nomor kelas atau masukkan kode kelas (0 untuk kembali): ").strip()
        if pilihan == "0" or not pilihan:
            return None

        if pilihan.isdigit():
            nomor = int(pilihan)
            if 1 <= nomor <= len(daftar_kelas):
                return daftar_kelas[nomor - 1]
            print("\n[PERINGATAN] Nomor kelas tidak valid.")
            return None

        for kelas in daftar_kelas:
            if kelas.kode_kelas.lower() == pilihan.lower():
                return kelas

        print("\n[PERINGATAN] Kelas tidak ditemukan dalam daftar kelas yang Anda ampu.")
        return None

    @staticmethod
    def _pilih_mahasiswa(daftar_mhs: list[dict], prompt: str) -> dict | None:
        """Memilih satu mahasiswa dari daftar berdasarkan nomor urut atau NIM."""
        pilihan = input(prompt).strip()
        if pilihan == "0" or not pilihan:
            return None

        if pilihan.isdigit():
            nomor = int(pilihan)
            if 1 <= nomor <= len(daftar_mhs):
                return daftar_mhs[nomor - 1]

        for mhs in daftar_mhs:
            if str(mhs.get("nim", "")).lower() == pilihan.lower():
                return mhs

        print("\n[PERINGATAN] Mahasiswa tidak ditemukan pada daftar kelas ini.")
        return None

    @staticmethod
    def _input_komponen_nilai(
        label: str,
        nilai_lama: float | None = None,
    ) -> float | None:
        """Membaca nilai komponen 0-100 dengan validasi.

        Jika nilai_lama diberikan, menekan Enter akan mempertahankan nilai_lama.
        Mengembalikan None jika pengguna mengetik 'batal'.
        """
        while True:
            if nilai_lama is None:
                teks = input(f"{label} (0-100, ketik 'batal' untuk batal): ").strip()
            else:
                teks = input(
                    f"{label} [saat ini: {nilai_lama:.2f}] (Enter tetap / 'batal'): "
                ).strip()

            if teks.lower() == "batal":
                return None

            if not teks and nilai_lama is not None:
                return nilai_lama

            try:
                angka = float(teks.replace(",", "."))
            except ValueError:
                print("[PERINGATAN] Input harus berupa angka antara 0 sampai 100.")
                continue

            if angka < 0 or angka > 100:
                print("[PERINGATAN] Nilai harus berada di rentang 0 sampai 100.")
                continue

            return round(angka, 2)

    @staticmethod
    def _cetak_ringkasan_nilai(nama_mhs: str, kelas: KelasKuliah, nilai: Nilai) -> None:
        """Menampilkan ringkasan nilai mahasiswa setelah disimpan/diubah."""
        print("\n" + "-" * 54)
        print("              RINGKASAN NILAI MAHASISWA")
        print("-" * 54)
        print(f"Mahasiswa   : {nama_mhs} (NIM: {nilai.mahasiswa_nim})")
        print(f"Mata Kuliah : {kelas.mata_kuliah.kode} - {kelas.mata_kuliah.nama}")
        print(f"Kelas       : {kelas.kode_kelas} ({kelas.nama_kelas})")
        print("-" * 54)
        print(f"Kehadiran (10%) : {nilai.kehadiran:.2f}")
        print(f"Tugas     (20%) : {nilai.tugas:.2f}")
        print(f"UTS       (30%) : {nilai.uts:.2f}")
        print(f"UAS       (40%) : {nilai.uas:.2f}")
        print("-" * 54)
        print(f"Nilai Akhir     : {nilai.nilai_akhir:.2f}")
        print(f"Nilai Huruf     : {nilai.nilai_huruf}")
        print("-" * 54)

    # ==================================================
    # MENU 1: PROFIL DOSEN
    # ==================================================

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

    # ==================================================
    # MENU 2: LIHAT JADWAL MENGAJAR
    # ==================================================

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
                return

            self._cetak_tabel_jadwal(daftar_kelas)
            aksi = input("\nTekan [R] untuk refresh realtime, atau [Enter] untuk kembali: ").strip().lower()
            if aksi != "r":
                break

    # ==================================================
    # MENU 3: LIHAT DAFTAR MAHASISWA
    # ==================================================

    def _cetak_tabel_mahasiswa_kelas(
        self,
        kelas: KelasKuliah,
        daftar_mhs: list[dict],
    ) -> None:
        waktu_sync = datetime.now().strftime("%d-%m-%Y %H:%M:%S")
        lebar = 110

        print("\n" + "=" * lebar)
        print(
            f"   DAFTAR MAHASISWA - [{kelas.kode_kelas}] "
            f"{kelas.mata_kuliah.kode} {kelas.mata_kuliah.nama} ({kelas.nama_kelas})"
        )
        print(f"   Sinkronisasi Realtime Supabase: {waktu_sync}")
        print("=" * lebar)

        if not daftar_mhs:
            print("Belum ada mahasiswa yang terdaftar pada kelas ini melalui KRS.")
            print("=" * lebar)
            return

        header = (
            f"{'No':<4} | {'NIM':<15} | {'Nama Mahasiswa':<28} | "
            f"{'Program Studi':<22} | {'Angk':<6} | {'Status Nilai':<20}"
        )
        print(header)
        print("-" * lebar)

        for idx, mhs in enumerate(daftar_mhs, start=1):
            nilai_obj: Nilai | None = mhs.get("nilai")
            if nilai_obj is not None:
                status_nilai = f"NA {nilai_obj.nilai_akhir:.2f} ({nilai_obj.nilai_huruf})"
            else:
                status_nilai = "Belum Dinilai"

            print(
                f"{idx:<4} | "
                f"{self._potong_teks(str(mhs.get('nim', '-')), 15):<15} | "
                f"{self._potong_teks(str(mhs.get('nama', '-')), 28):<28} | "
                f"{self._potong_teks(str(mhs.get('prodi', '-')), 22):<22} | "
                f"{str(mhs.get('angkatan', '-')):<6} | "
                f"{status_nilai:<20}"
            )

        print("-" * lebar)
        print(
            f"Jumlah Mahasiswa Terdaftar : {len(daftar_mhs)} / {kelas.kapasitas} mahasiswa"
        )
        print("=" * lebar)

    def lihat_daftar_mahasiswa(self, sistem) -> None:
        """Menampilkan mahasiswa yang terdaftar pada kelas yang diampu dosen."""
        kelas = self._pilih_kelas_diampu(sistem, "LIHAT DAFTAR MAHASISWA")
        if kelas is None:
            return

        while True:
            daftar_mhs = sistem.ambil_daftar_mahasiswa_kelas(kelas.kode_kelas)
            if daftar_mhs is None:
                return

            self._cetak_tabel_mahasiswa_kelas(kelas, daftar_mhs)
            aksi = input("\nTekan [R] untuk refresh realtime, atau [Enter] untuk kembali: ").strip().lower()
            if aksi != "r":
                break

    # ==================================================
    # MENU 4: INPUT NILAI MAHASISWA
    # ==================================================

    def input_nilai_mahasiswa(self, sistem) -> None:
        """Memasukkan komponen nilai (kehadiran, tugas, UTS, UAS) mahasiswa pada kelas diampu."""
        kelas = self._pilih_kelas_diampu(sistem, "INPUT NILAI MAHASISWA")
        if kelas is None:
            return

        daftar_mhs = sistem.ambil_daftar_mahasiswa_kelas(kelas.kode_kelas)
        if daftar_mhs is None:
            return

        if not daftar_mhs:
            print("\n[INFO] Belum ada mahasiswa yang mengambil kelas ini melalui KRS.")
            return

        self._cetak_tabel_mahasiswa_kelas(kelas, daftar_mhs)
        mhs = self._pilih_mahasiswa(
            daftar_mhs,
            "\nPilih nomor mahasiswa atau masukkan NIM (0 untuk batal): ",
        )
        if mhs is None:
            return

        if mhs.get("nilai") is not None:
            print(
                f"\n[PERINGATAN] Nilai untuk {mhs['nama']} (NIM: {mhs['nim']}) pada kelas "
                f"{kelas.kode_kelas} sudah dimasukkan."
            )
            print("Gunakan menu '5. Ubah Nilai Mahasiswa' untuk memperbarui nilai.")
            return

        print("\n" + "-" * 54)
        print(f"INPUT NILAI: {mhs['nama']} (NIM: {mhs['nim']})")
        print(f"Kelas      : {kelas.kode_kelas} - {kelas.mata_kuliah.nama}")
        print("Rumus NA   : (0.1 x Kehadiran) + (0.2 x Tugas) + (0.3 x UTS) + (0.4 x UAS)")
        print("-" * 54)

        kehadiran = self._input_komponen_nilai("Nilai Kehadiran (10%)")
        if kehadiran is None:
            print("\n[INFO] Input nilai dibatalkan.")
            return

        tugas = self._input_komponen_nilai("Nilai Tugas     (20%)")
        if tugas is None:
            print("\n[INFO] Input nilai dibatalkan.")
            return

        uts = self._input_komponen_nilai("Nilai UTS       (30%)")
        if uts is None:
            print("\n[INFO] Input nilai dibatalkan.")
            return

        uas = self._input_komponen_nilai("Nilai UAS       (40%)")
        if uas is None:
            print("\n[INFO] Input nilai dibatalkan.")
            return

        try:
            nilai_baru = Nilai(
                mahasiswa_nim=mhs["nim"],
                kode_kelas=kelas.kode_kelas,
                kehadiran=kehadiran,
                tugas=tugas,
                uts=uts,
                uas=uas,
            )
        except ValueError as err:
            print(f"\n[PERINGATAN] {err}")
            return

        if sistem.simpan_nilai_mahasiswa(nilai_baru):
            print("\n[BERHASIL] Nilai mahasiswa berhasil disimpan ke Supabase secara realtime!")
            self._cetak_ringkasan_nilai(mhs["nama"], kelas, nilai_baru)

    # ==================================================
    # MENU 5: UBAH NILAI MAHASISWA
    # ==================================================

    def _cetak_tabel_nilai_kelas(
        self,
        kelas: KelasKuliah,
        daftar_bernilai: list[dict],
    ) -> None:
        lebar = 114
        print("\n" + "=" * lebar)
        print(
            f"   DAFTAR NILAI MAHASISWA - [{kelas.kode_kelas}] "
            f"{kelas.mata_kuliah.kode} {kelas.mata_kuliah.nama} ({kelas.nama_kelas})"
        )
        print("=" * lebar)

        header = (
            f"{'No':<4} | {'NIM':<15} | {'Nama Mahasiswa':<26} | "
            f"{'Hadir':>7} | {'Tugas':>7} | {'UTS':>7} | {'UAS':>7} | {'NA':>7} | {'Huruf':<5}"
        )
        print(header)
        print("-" * lebar)

        for idx, mhs in enumerate(daftar_bernilai, start=1):
            n: Nilai = mhs["nilai"]
            print(
                f"{idx:<4} | "
                f"{self._potong_teks(str(mhs['nim']), 15):<15} | "
                f"{self._potong_teks(str(mhs['nama']), 26):<26} | "
                f"{n.kehadiran:>7.2f} | "
                f"{n.tugas:>7.2f} | "
                f"{n.uts:>7.2f} | "
                f"{n.uas:>7.2f} | "
                f"{n.nilai_akhir:>7.2f} | "
                f"{n.nilai_huruf:<5}"
            )

        print("=" * lebar)

    def ubah_nilai_mahasiswa(self, sistem) -> None:
        """Memperbarui komponen nilai mahasiswa yang telah dimasukkan sebelumnya."""
        kelas = self._pilih_kelas_diampu(sistem, "UBAH NILAI MAHASISWA")
        if kelas is None:
            return

        daftar_mhs = sistem.ambil_daftar_mahasiswa_kelas(kelas.kode_kelas)
        if daftar_mhs is None:
            return

        daftar_bernilai = [mhs for mhs in daftar_mhs if mhs.get("nilai") is not None]
        if not daftar_bernilai:
            print(
                "\n[INFO] Belum ada nilai mahasiswa pada kelas ini yang dapat diubah.\n"
                "Silakan masukkan nilai terlebih dahulu melalui menu '4. Input Nilai Mahasiswa'."
            )
            return

        self._cetak_tabel_nilai_kelas(kelas, daftar_bernilai)
        mhs = self._pilih_mahasiswa(
            daftar_bernilai,
            "\nPilih nomor mahasiswa atau masukkan NIM yang nilainya akan diubah (0 untuk batal): ",
        )
        if mhs is None:
            return

        nilai_obj: Nilai = mhs["nilai"]
        print("\n" + "-" * 58)
        print(f"UBAH NILAI: {mhs['nama']} (NIM: {mhs['nim']})")
        print(f"Kelas     : {kelas.kode_kelas} - {kelas.mata_kuliah.nama}")
        print("Tekan Enter pada komponen jika tidak ingin mengubah nilainya.")
        print("-" * 58)

        kehadiran_baru = self._input_komponen_nilai("Kehadiran (10%)", nilai_obj.kehadiran)
        if kehadiran_baru is None:
            print("\n[INFO] Perubahan nilai dibatalkan.")
            return

        tugas_baru = self._input_komponen_nilai("Tugas     (20%)", nilai_obj.tugas)
        if tugas_baru is None:
            print("\n[INFO] Perubahan nilai dibatalkan.")
            return

        uts_baru = self._input_komponen_nilai("UTS       (30%)", nilai_obj.uts)
        if uts_baru is None:
            print("\n[INFO] Perubahan nilai dibatalkan.")
            return

        uas_baru = self._input_komponen_nilai("UAS       (40%)", nilai_obj.uas)
        if uas_baru is None:
            print("\n[INFO] Perubahan nilai dibatalkan.")
            return

        if (
            kehadiran_baru == nilai_obj.kehadiran
            and tugas_baru == nilai_obj.tugas
            and uts_baru == nilai_obj.uts
            and uas_baru == nilai_obj.uas
        ):
            print("\n[INFO] Tidak ada perubahan nilai yang dilakukan.")
            return

        try:
            nilai_obj.perbarui(
                kehadiran=kehadiran_baru,
                tugas=tugas_baru,
                uts=uts_baru,
                uas=uas_baru,
            )
        except ValueError as err:
            print(f"\n[PERINGATAN] {err}")
            return

        if sistem.ubah_nilai_mahasiswa(nilai_obj):
            print("\n[BERHASIL] Nilai mahasiswa berhasil diperbarui di Supabase secara realtime!")
            self._cetak_ringkasan_nilai(mhs["nama"], kelas, nilai_obj)

    # ==================================================
    # MENU 6: REKAP NILAI PERKULIAHAN
    # ==================================================

    def _cetak_rekap_nilai_kelas(
        self,
        kelas: KelasKuliah,
        daftar_mhs: list[dict],
    ) -> None:
        waktu_sync = datetime.now().strftime("%d-%m-%Y %H:%M:%S")
        lebar = 114

        print("\n" + "=" * lebar)
        print(
            f"   REKAP NILAI PERKULIAHAN - [{kelas.kode_kelas}] "
            f"{kelas.mata_kuliah.kode} {kelas.mata_kuliah.nama} ({kelas.nama_kelas})"
        )
        print(f"   Sinkronisasi Realtime Supabase: {waktu_sync}")
        print("=" * lebar)

        if not daftar_mhs:
            print("Belum ada mahasiswa yang terdaftar pada kelas ini.")
            print("=" * lebar)
            return

        header = (
            f"{'No':<4} | {'NIM':<15} | {'Nama Mahasiswa':<26} | "
            f"{'Hadir':>7} | {'Tugas':>7} | {'UTS':>7} | {'UAS':>7} | {'NA':>7} | {'Huruf':<5}"
        )
        print(header)
        print("-" * lebar)

        daftar_na: list[float] = []
        jumlah_belum_dinilai = 0

        for idx, mhs in enumerate(daftar_mhs, start=1):
            nilai_obj: Nilai | None = mhs.get("nilai")
            if nilai_obj is not None:
                daftar_na.append(nilai_obj.nilai_akhir)
                hadir = f"{nilai_obj.kehadiran:>7.2f}"
                tugas = f"{nilai_obj.tugas:>7.2f}"
                uts = f"{nilai_obj.uts:>7.2f}"
                uas = f"{nilai_obj.uas:>7.2f}"
                na = f"{nilai_obj.nilai_akhir:>7.2f}"
                huruf = f"{nilai_obj.nilai_huruf:<5}"
            else:
                jumlah_belum_dinilai += 1
                hadir = f"{'-':>7}"
                tugas = f"{'-':>7}"
                uts = f"{'-':>7}"
                uas = f"{'-':>7}"
                na = f"{'-':>7}"
                huruf = f"{'-':<5}"

            print(
                f"{idx:<4} | "
                f"{self._potong_teks(str(mhs.get('nim', '-')), 15):<15} | "
                f"{self._potong_teks(str(mhs.get('nama', '-')), 26):<26} | "
                f"{hadir} | {tugas} | {uts} | {uas} | {na} | {huruf}"
            )

        print("-" * lebar)
        print(
            f"Total Mahasiswa : {len(daftar_mhs)} | "
            f"Sudah Dinilai : {len(daftar_na)} | "
            f"Belum Dinilai : {jumlah_belum_dinilai}"
        )
        if daftar_na:
            rata_rata = sum(daftar_na) / len(daftar_na)
            print(
                f"Rata-rata NA    : {rata_rata:.2f} | "
                f"Tertinggi : {max(daftar_na):.2f} | "
                f"Terendah : {min(daftar_na):.2f}"
            )
        print("=" * lebar)

    def rekap_nilai_perkuliahan(self, sistem) -> None:
        """Menampilkan rekap seluruh nilai mahasiswa pada kelas yang diampu."""
        kelas = self._pilih_kelas_diampu(sistem, "REKAP NILAI PERKULIAHAN")
        if kelas is None:
            return

        while True:
            daftar_mhs = sistem.ambil_daftar_mahasiswa_kelas(kelas.kode_kelas)
            if daftar_mhs is None:
                return

            self._cetak_rekap_nilai_kelas(kelas, daftar_mhs)
            aksi = input("\nTekan [R] untuk refresh realtime, atau [Enter] untuk kembali: ").strip().lower()
            if aksi != "r":
                break

    # ==================================================
    # MENU UTAMA DOSEN
    # ==================================================

    def tampilkan_menu(self, sistem) -> None:
        """Menampilkan menu khusus Dosen"""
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
                self.tampilkan_profil(sistem)
            elif pilihan == "2":
                self.lihat_jadwal_mengajar(sistem)
            elif pilihan == "3":
                self.lihat_daftar_mahasiswa(sistem)
            elif pilihan == "4":
                self.input_nilai_mahasiswa(sistem)
            elif pilihan == "5":
                self.ubah_nilai_mahasiswa(sistem)
            elif pilihan == "6":
                self.rekap_nilai_perkuliahan(sistem)
            elif pilihan == "7":
                self.logout()
            else:
                print("\n[PERINGATAN] Pilihan tidak valid. Masukkan angka 1 sampai 7.")
