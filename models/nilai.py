"""Class Nilai untuk menyimpan dan menghitung nilai mahasiswa pada Mini SIAKAD."""

from __future__ import annotations

from datetime import datetime, timezone


class Nilai:
    """Entitas nilai perkuliahan mahasiswa (Kehadiran, Tugas, UTS, UAS, NA, Huruf)."""

    BOBOT_KEHADIRAN = 0.10
    BOBOT_TUGAS = 0.20
    BOBOT_UTS = 0.30
    BOBOT_UAS = 0.40

    def __init__(
        self,
        mahasiswa_nim: str,
        kode_kelas: str,
        kehadiran: float,
        tugas: float,
        uts: float,
        uas: float,
        nilai_akhir: float | None = None,
        nilai_huruf: str | None = None,
    ) -> None:
        self._mahasiswa_nim = str(mahasiswa_nim)
        self._kode_kelas = str(kode_kelas)
        self._kehadiran = self._validasi_komponen("Kehadiran", kehadiran)
        self._tugas = self._validasi_komponen("Tugas", tugas)
        self._uts = self._validasi_komponen("UTS", uts)
        self._uas = self._validasi_komponen("UAS", uas)

        if nilai_akhir is None:
            self._nilai_akhir = self.hitung_nilai_akhir()
        else:
            self._nilai_akhir = round(max(0.0, min(100.0, float(nilai_akhir))), 2)

        if nilai_huruf and str(nilai_huruf).upper() in ("A", "B", "C", "D", "E"):
            self._nilai_huruf = str(nilai_huruf).upper()
        else:
            self._nilai_huruf = self.konversi_nilai_huruf(self._nilai_akhir)

    @staticmethod
    def _validasi_komponen(nama_komponen: str, nilai: float) -> float:
        angka = float(nilai)
        if angka < 0 or angka > 100:
            raise ValueError(f"Nilai {nama_komponen} harus berada di antara 0 sampai 100.")
        return round(angka, 2)

    @property
    def mahasiswa_nim(self) -> str:
        return self._mahasiswa_nim

    @property
    def kode_kelas(self) -> str:
        return self._kode_kelas

    @property
    def kehadiran(self) -> float:
        return self._kehadiran

    @property
    def tugas(self) -> float:
        return self._tugas

    @property
    def uts(self) -> float:
        return self._uts

    @property
    def uas(self) -> float:
        return self._uas

    @property
    def nilai_akhir(self) -> float:
        return self._nilai_akhir

    @property
    def nilai_huruf(self) -> str:
        return self._nilai_huruf

    def hitung_nilai_akhir(self) -> float:
        """Menghitung Nilai Akhir: NA = (0.1 * K) + (0.2 * T) + (0.3 * U) + (0.4 * A)."""
        na = (
            self.BOBOT_KEHADIRAN * self._kehadiran
            + self.BOBOT_TUGAS * self._tugas
            + self.BOBOT_UTS * self._uts
            + self.BOBOT_UAS * self._uas
        )
        return round(max(0.0, min(100.0, na)), 2)

    @staticmethod
    def konversi_nilai_huruf(nilai_akhir: float) -> str:
        """Mengonversi nilai akhir angka menjadi nilai huruf (A, B, C, D, E)."""
        if nilai_akhir >= 85:
            return "A"
        if nilai_akhir >= 70:
            return "B"
        if nilai_akhir >= 55:
            return "C"
        if nilai_akhir >= 40:
            return "D"
        return "E"

    def perbarui(
        self,
        kehadiran: float | None = None,
        tugas: float | None = None,
        uts: float | None = None,
        uas: float | None = None,
    ) -> None:
        """Memperbarui komponen nilai lalu menghitung ulang NA dan nilai huruf."""
        if kehadiran is not None:
            self._kehadiran = self._validasi_komponen("Kehadiran", kehadiran)
        if tugas is not None:
            self._tugas = self._validasi_komponen("Tugas", tugas)
        if uts is not None:
            self._uts = self._validasi_komponen("UTS", uts)
        if uas is not None:
            self._uas = self._validasi_komponen("UAS", uas)

        self._nilai_akhir = self.hitung_nilai_akhir()
        self._nilai_huruf = self.konversi_nilai_huruf(self._nilai_akhir)

    @classmethod
    def from_dict(cls, data: dict) -> Nilai:
        """Membuat instance Nilai dari dictionary hasil query Supabase."""
        return cls(
            mahasiswa_nim=str(data.get("mahasiswa_nim", "-")),
            kode_kelas=str(data.get("kode_kelas", "-")),
            kehadiran=float(data.get("kehadiran") or 0),
            tugas=float(data.get("tugas") or 0),
            uts=float(data.get("uts") or 0),
            uas=float(data.get("uas") or 0),
            nilai_akhir=(
                float(data["nilai_akhir"])
                if data.get("nilai_akhir") is not None
                else None
            ),
            nilai_huruf=data.get("nilai_huruf"),
        )

    def to_dict(self, sertakan_timestamp: bool = True) -> dict:
        """Mengubah objek Nilai menjadi dictionary untuk disimpan ke tabel nilai Supabase."""
        payload = {
            "mahasiswa_nim": self._mahasiswa_nim,
            "kode_kelas": self._kode_kelas,
            "kehadiran": self._kehadiran,
            "tugas": self._tugas,
            "uts": self._uts,
            "uas": self._uas,
            "nilai_akhir": self._nilai_akhir,
            "nilai_huruf": self._nilai_huruf,
        }
        if sertakan_timestamp:
            payload["updated_at"] = datetime.now(timezone.utc).isoformat()
        return payload
