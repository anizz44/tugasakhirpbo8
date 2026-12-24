"""Class KelasKuliah untuk menyimpan kelas, dosen pengampu, kapasitas, dan jadwal."""

from __future__ import annotations

from .mata_kuliah import MataKuliah


class KelasKuliah:
    """Entitas kelas perkuliahan beserta jadwal mengajar."""

    URUTAN_HARI = {
        "senin": 1,
        "selasa": 2,
        "rabu": 3,
        "kamis": 4,
        "jumat": 5,
        "jum'at": 5,
        "sabtu": 6,
        "minggu": 7,
    }

    def __init__(
        self,
        kode_kelas: str,
        mata_kuliah: MataKuliah,
        nama_kelas: str,
        dosen_nidn: str,
        kapasitas: int,
        hari: str,
        jam: str,
        ruangan: str,
    ) -> None:
        self._kode_kelas = kode_kelas
        self._mata_kuliah = mata_kuliah
        self._nama_kelas = nama_kelas
        self._dosen_nidn = dosen_nidn
        self._kapasitas = int(kapasitas)
        self._hari = hari
        self._jam = jam
        self._ruangan = ruangan

    @property
    def kode_kelas(self) -> str:
        return self._kode_kelas

    @property
    def mata_kuliah(self) -> MataKuliah:
        return self._mata_kuliah

    @property
    def nama_kelas(self) -> str:
        return self._nama_kelas

    @property
    def dosen_nidn(self) -> str:
        return self._dosen_nidn

    @property
    def kapasitas(self) -> int:
        return self._kapasitas

    @property
    def hari(self) -> str:
        return self._hari

    @property
    def jam(self) -> str:
        return self._jam

    @property
    def ruangan(self) -> str:
        return self._ruangan

    def kunci_urut_jadwal(self) -> tuple[int, str, str]:
        """Menghasilkan kunci pengurutan jadwal berdasarkan hari dan jam."""
        urutan = self.URUTAN_HARI.get(self._hari.strip().lower(), 99)
        return (urutan, self._jam, self._kode_kelas)

    @classmethod
    def from_dict(cls, data: dict) -> KelasKuliah:
        """Membuat instance KelasKuliah dari dictionary hasil query Supabase."""
        relasi_mk = data.get("mata_kuliah")
        if isinstance(relasi_mk, dict):
            mk = MataKuliah.from_dict(relasi_mk)
        else:
            mk = MataKuliah(
                kode=str(data.get("kode_mk", "-")),
                nama=str(data.get("nama_mk", "-")),
                sks=int(data.get("sks", 0)),
            )

        return cls(
            kode_kelas=str(data.get("kode_kelas", "-")),
            mata_kuliah=mk,
            nama_kelas=str(data.get("nama_kelas", "-")),
            dosen_nidn=str(data.get("dosen_nidn", "-")),
            kapasitas=int(data.get("kapasitas", 0)),
            hari=str(data.get("hari", "-")),
            jam=str(data.get("jam", "-")),
            ruangan=str(data.get("ruangan", "-")),
        )

    def to_dict(self) -> dict:
        """Mengubah objek KelasKuliah menjadi dictionary untuk database."""
        return {
            "kode_kelas": self._kode_kelas,
            "kode_mk": self._mata_kuliah.kode,
            "nama_kelas": self._nama_kelas,
            "dosen_nidn": self._dosen_nidn,
            "kapasitas": self._kapasitas,
            "hari": self._hari,
            "jam": self._jam,
            "ruangan": self._ruangan,
        }
