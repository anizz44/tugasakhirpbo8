"""Class PenyimpananJSON untuk membaca dan menyimpan data ke file JSON."""

import json
import os


class PenyimpananJSON:
    """Mengelola persistensi data Mini SIAKAD menggunakan file JSON."""

    def __init__(self, folder_data: str = "data") -> None:
        self._folder_data = folder_data
        os.makedirs(self._folder_data, exist_ok=True)

    def _path_file(self, nama_file: str) -> str:
        return os.path.join(self._folder_data, nama_file)

    def muat_data(self, nama_file: str, default=None):
        """Membaca data dari file JSON. Mengembalikan default jika file tidak ada/rusak."""
        path = self._path_file(nama_file)
        if not os.path.exists(path):
            return [] if default is None else default

        try:
            with open(path, "r", encoding="utf-8") as file:
                return json.load(file)
        except (json.JSONDecodeError, OSError):
            print(f"[PERINGATAN] Gagal membaca {nama_file}, menggunakan data default.")
            return [] if default is None else default

    def simpan_data(self, nama_file: str, data) -> bool:
        """Menyimpan data ke file JSON dengan format rapi."""
        path = self._path_file(nama_file)
        try:
            with open(path, "w", encoding="utf-8") as file:
                json.dump(data, file, indent=4, ensure_ascii=False)
            return True
        except OSError as err:
            print(f"[ERROR] Gagal menyimpan data ke {nama_file}: {err}")
            return False
