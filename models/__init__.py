"""Package models untuk entitas Mini SIAKAD."""

from .pengguna import Pengguna
from .admin import Admin
from .dosen import Dosen
from .mahasiswa import Mahasiswa
from .mata_kuliah import MataKuliah
from .kelas_kuliah import KelasKuliah
from .nilai import Nilai

__all__ = [
    "Pengguna",
    "Admin",
    "Dosen",
    "Mahasiswa",
    "MataKuliah",
    "KelasKuliah",
    "Nilai",
]
