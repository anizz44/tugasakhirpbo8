"""Class induk Pengguna untuk seluruh peran pada Mini SIAKAD."""

from abc import ABC, abstractmethod


class Pengguna(ABC):
    """Class parent (abstrak) untuk semua jenis pengguna sistem."""

    def __init__(self, username: str, password: str, nama: str, role: str) -> None:
        self._username = username
        self._password = password
        self._nama = nama
        self._role = role
        self._sedang_login = False

    @property
    def username(self) -> str:
        return self._username

    @property
    def nama(self) -> str:
        return self._nama

    @property
    def role(self) -> str:
        return self._role

    @property
    def sedang_login(self) -> bool:
        return self._sedang_login

    def login(self, username: str, password: str) -> bool:
        """Memverifikasi kredensial pengguna."""
        if self._username == username and self._password == password:
            self._sedang_login = True
            return True
        return False

    def logout(self) -> None:
        """Mengakhiri sesi login pengguna."""
        self._sedang_login = False
        print(f"\n[INFO] {self._nama} ({self._role}) berhasil logout.")

    def to_dict(self) -> dict:
        """Mengubah objek pengguna menjadi dictionary untuk disimpan ke database."""
        return {
            "username": self._username,
            "password": self._password,
            "nama": self._nama,
            "role": self._role,
        }

    @abstractmethod
    def tampilkan_menu(self, sistem) -> None:
        """Menampilkan menu khusus sesuai peran pengguna (wajib di-override)."""
        pass
