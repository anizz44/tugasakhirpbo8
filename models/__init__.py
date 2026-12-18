"""Package models untuk entitas Mini SIAKAD."""

from .pengguna import Pengguna
from .admin import Admin
from .dosen import Dosen
from .mahasiswa import Mahasiswa

__all__ = ["Pengguna", "Admin", "Dosen", "Mahasiswa"]
