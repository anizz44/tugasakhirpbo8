"""Class MataKuliah untuk menyimpan informasi mata kuliah pada Mini SIAKAD."""

from __future__ import annotations


class MataKuliah:
    """Entitas mata kuliah (kode, nama, SKS)."""

    def __init__(self, kode: str, nama: str, sks: int) -> None:
        self._kode = kode
        self._nama = nama
        self._sks = int(sks)

    @property
    def kode(self) -> str:
        return self._kode

    @property
    def nama(self) -> str:
        return self._nama

    @property
    def sks(self) -> int:
        return self._sks

    @classmethod
    def from_dict(cls, data: dict) -> MataKuliah:
        """Membuat instance MataKuliah dari dictionary hasil query Supabase."""
        return cls(
            kode=str(data.get("kode", "-")),
            nama=str(data.get("nama", "-")),
            sks=int(data.get("sks", 0)),
        )

    def to_dict(self) -> dict:
        """Mengubah objek MataKuliah menjadi dictionary untuk database."""
        return {
            "kode": self._kode,
            "nama": self._nama,
            "sks": self._sks,
        }

    def __str__(self) -> str:
        return f"{self._kode} - {self._nama} ({self._sks} SKS)"
