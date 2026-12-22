"""Class PenyimpananSupabase untuk akses database realtime Supabase via REST API."""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.parse
import urllib.request
from typing import Any

DEFAULT_TIMEOUT = 15


class SupabaseError(Exception):
    """Exception khusus ketika terjadi kendala komunikasi dengan Supabase."""

    def __init__(self, pesan: str, kode: str | None = None, detail: str | None = None) -> None:
        super().__init__(pesan)
        self.kode = kode
        self.detail = detail


def muat_env(env_path: str | None = None) -> dict[str, str]:
    """Membaca file .env secara manual menggunakan library standar Python (tanpa python-dotenv)."""
    if env_path is None:
        root_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        env_path = os.path.join(root_dir, ".env")

    hasil: dict[str, str] = {}
    if not os.path.isfile(env_path):
        return hasil

    try:
        with open(env_path, "r", encoding="utf-8-sig") as file:
            for baris in file:
                teks = baris.strip()
                if not teks or teks.startswith("#") or "=" not in teks:
                    continue
                if teks.startswith("export "):
                    teks = teks[7:].strip()
                kunci, nilai = teks.split("=", 1)
                kunci = kunci.strip()
                nilai = nilai.strip()
                if len(nilai) >= 2 and nilai[0] == nilai[-1] and nilai[0] in ("'", '"'):
                    nilai = nilai[1:-1]
                if kunci:
                    hasil[kunci] = nilai
    except OSError:
        return hasil

    return hasil


class PenyimpananSupabase:
    """Mengelola pembacaan dan penyimpanan data Mini SIAKAD secara realtime ke Supabase.

    Menggunakan library standar Python (os, urllib, json) terhadap Supabase PostgREST API
    sehingga tidak memerlukan instalasi library eksternal tambahan.
    """

    def __init__(
        self,
        url: str | None = None,
        api_key: str | None = None,
        timeout: int | None = None,
        env_path: str | None = None,
    ) -> None:
        env_data = muat_env(env_path)

        resolved_url = (
            url
            if url is not None
            else (os.environ.get("SUPABASE_URL") or env_data.get("SUPABASE_URL") or "")
        )
        resolved_key = (
            api_key
            if api_key is not None
            else (os.environ.get("SUPABASE_KEY") or env_data.get("SUPABASE_KEY") or "")
        )

        if timeout is not None:
            resolved_timeout = timeout
        else:
            raw_timeout = os.environ.get("REQUEST_TIMEOUT") or env_data.get("REQUEST_TIMEOUT")
            try:
                resolved_timeout = int(raw_timeout) if raw_timeout else DEFAULT_TIMEOUT
            except ValueError:
                resolved_timeout = DEFAULT_TIMEOUT

        self._base_url = resolved_url.strip().rstrip("/")
        self._rest_url = f"{self._base_url}/rest/v1" if self._base_url else ""
        self._api_key = resolved_key.strip()
        self._timeout = resolved_timeout

    @property
    def url(self) -> str:
        return self._base_url

    def _validasi_konfigurasi(self) -> None:
        if not self._base_url or not self._api_key:
            raise SupabaseError(
                "Konfigurasi SUPABASE_URL atau SUPABASE_KEY belum diatur di file '.env'. "
                "Salin '.env.example' menjadi '.env' lalu isi kredensial Supabase Anda.",
                kode="CONFIG_ERROR",
            )

    def _bangun_headers(self, prefer: str | None = None, kirim_json: bool = False) -> dict[str, str]:
        headers = {
            "apikey": self._api_key,
            "Accept": "application/json",
            "Cache-Control": "no-cache",
        }
        # Kompatibel dengan legacy anon JWT key maupun publishable key baru (sb_publishable_...)
        if self._api_key.startswith("eyJ"):
            headers["Authorization"] = f"Bearer {self._api_key}"
        if kirim_json:
            headers["Content-Type"] = "application/json"
        if prefer:
            headers["Prefer"] = prefer
        return headers

    def _bangun_query(
        self,
        filter_params: dict[str, Any] | None = None,
        select: str | None = None,
        order: str | None = None,
        limit: int | None = None,
    ) -> str:
        params: list[tuple[str, str]] = []
        if select:
            params.append(("select", select))
        if filter_params:
            for kolom, nilai in filter_params.items():
                nilai_str = str(nilai)
                # Jika caller belum memberi operator PostgREST (eq., ilike., dll.), pakai eq.
                if not any(
                    nilai_str.startswith(op)
                    for op in ("eq.", "neq.", "gt.", "gte.", "lt.", "lte.", "like.", "ilike.", "in.", "is.")
                ):
                    nilai_str = f"eq.{nilai_str}"
                params.append((kolom, nilai_str))
        if order:
            params.append(("order", order))
        if limit is not None:
            params.append(("limit", str(limit)))
        return urllib.parse.urlencode(params)

    def _kirim_request(
        self,
        method: str,
        tabel: str,
        query: str = "",
        payload: Any = None,
        prefer: str | None = None,
    ) -> Any:
        self._validasi_konfigurasi()

        endpoint = f"{self._rest_url}/{urllib.parse.quote(tabel)}"
        if query:
            endpoint = f"{endpoint}?{query}"

        data_bytes = None
        if payload is not None:
            data_bytes = json.dumps(payload, ensure_ascii=False).encode("utf-8")

        headers = self._bangun_headers(prefer=prefer, kirim_json=(payload is not None))
        request = urllib.request.Request(
            endpoint,
            data=data_bytes,
            headers=headers,
            method=method,
        )

        try:
            with urllib.request.urlopen(request, timeout=self._timeout) as response:
                body = response.read().decode("utf-8").strip()
                if not body:
                    return []
                return json.loads(body)
        except urllib.error.HTTPError as err:
            raw_body = ""
            try:
                raw_body = err.read().decode("utf-8")
            except Exception:
                pass
            raise self._parse_http_error(err.code, raw_body, tabel) from err
        except urllib.error.URLError as err:
            raise SupabaseError(
                "Tidak dapat terhubung ke server Supabase. Pastikan koneksi internet aktif.",
                kode="NETWORK_ERROR",
                detail=str(err.reason),
            ) from err
        except TimeoutError as err:
            raise SupabaseError(
                "Koneksi ke Supabase melebihi batas waktu (timeout).",
                kode="TIMEOUT",
                detail=str(err),
            ) from err
        except json.JSONDecodeError as err:
            raise SupabaseError(
                "Format respons dari Supabase tidak valid.",
                kode="JSON_ERROR",
                detail=str(err),
            ) from err

    @staticmethod
    def _parse_http_error(status_code: int, raw_body: str, tabel: str) -> SupabaseError:
        kode = str(status_code)
        pesan_server = raw_body
        try:
            parsed = json.loads(raw_body)
            kode = str(parsed.get("code") or status_code)
            pesan_server = parsed.get("message") or raw_body
        except Exception:
            pass

        if kode == "42501":
            return SupabaseError(
                f"Akses ke tabel '{tabel}' ditolak oleh Supabase (permission denied). "
                "Jalankan script 'database/schema.sql' di Supabase SQL Editor untuk membuka hak akses.",
                kode=kode,
                detail=pesan_server,
            )
        if kode == "PGRST205" or "Could not find the table" in pesan_server:
            return SupabaseError(
                f"Tabel '{tabel}' belum tersedia di Supabase. "
                "Jalankan script 'database/schema.sql' di Supabase SQL Editor terlebih dahulu.",
                kode=kode,
                detail=pesan_server,
            )
        return SupabaseError(
            f"Gagal mengakses Supabase (HTTP {status_code}): {pesan_server}",
            kode=kode,
            detail=raw_body,
        )

    def cek_koneksi(self) -> tuple[bool, str]:
        """Memeriksa koneksi realtime ke Supabase serta kesiapan tabel utama."""
        try:
            self._kirim_request(
                method="GET",
                tabel="users",
                query=self._bangun_query(select="username", limit=1),
            )
            self._kirim_request(
                method="GET",
                tabel="kelas_kuliah",
                query=self._bangun_query(select="kode_kelas", limit=1),
            )
            return True, f"Terhubung realtime ke Supabase ({self._base_url})"
        except SupabaseError as err:
            return False, str(err)

    def ambil_data(
        self,
        tabel: str,
        filter_params: dict[str, Any] | None = None,
        select: str = "*",
        order: str | None = None,
        limit: int | None = None,
    ) -> list[dict[str, Any]]:
        """Mengambil daftar baris secara realtime dari tabel Supabase."""
        query = self._bangun_query(
            filter_params=filter_params,
            select=select,
            order=order,
            limit=limit,
        )
        hasil = self._kirim_request("GET", tabel, query=query)
        return hasil if isinstance(hasil, list) else []

    def ambil_satu(
        self,
        tabel: str,
        filter_params: dict[str, Any],
        select: str = "*",
    ) -> dict[str, Any] | None:
        """Mengambil satu baris data secara realtime berdasarkan filter."""
        hasil = self.ambil_data(tabel, filter_params=filter_params, select=select, limit=1)
        return hasil[0] if hasil else None

    def tambah_data(self, tabel: str, payload: dict[str, Any] | list[dict[str, Any]]) -> list[dict[str, Any]]:
        """Menambahkan data baru ke tabel Supabase secara realtime."""
        hasil = self._kirim_request(
            "POST",
            tabel,
            payload=payload,
            prefer="return=representation",
        )
        return hasil if isinstance(hasil, list) else []

    def ubah_data(
        self,
        tabel: str,
        filter_params: dict[str, Any],
        payload: dict[str, Any],
    ) -> list[dict[str, Any]]:
        """Memperbarui data yang cocok dengan filter di tabel Supabase secara realtime."""
        query = self._bangun_query(filter_params=filter_params)
        hasil = self._kirim_request(
            "PATCH",
            tabel,
            query=query,
            payload=payload,
            prefer="return=representation",
        )
        return hasil if isinstance(hasil, list) else []

    def hapus_data(self, tabel: str, filter_params: dict[str, Any]) -> bool:
        """Menghapus data yang cocok dengan filter di tabel Supabase secara realtime."""
        query = self._bangun_query(filter_params=filter_params)
        self._kirim_request("DELETE", tabel, query=query)
        return True
