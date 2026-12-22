-- ============================================================================
-- SCHEMA DATABASE MINI SIAKAD (SUPABASE REALTIME)
-- Universitas Teknologi Bandung - Tugas Besar PBO 1 (Kelompok 8)
-- Jalankan SELURUH script ini di Supabase Dashboard -> SQL Editor -> Run
-- ============================================================================

-- 1. Tabel Pengguna (Admin, Dosen, Mahasiswa)
CREATE TABLE IF NOT EXISTS public.users (
    id SERIAL PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    password VARCHAR(100) NOT NULL,
    nama VARCHAR(120) NOT NULL,
    role VARCHAR(20) NOT NULL CHECK (role IN ('admin', 'dosen', 'mahasiswa')),
    nidn VARCHAR(30),
    nim VARCHAR(30),
    prodi VARCHAR(100),
    angkatan INTEGER,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Pastikan semua kolom tersedia jika tabel public.users sudah dibuat sebelumnya
ALTER TABLE public.users ADD COLUMN IF NOT EXISTS username VARCHAR(50);
ALTER TABLE public.users ADD COLUMN IF NOT EXISTS password VARCHAR(100);
ALTER TABLE public.users ADD COLUMN IF NOT EXISTS nama VARCHAR(120);
ALTER TABLE public.users ADD COLUMN IF NOT EXISTS role VARCHAR(20);
ALTER TABLE public.users ADD COLUMN IF NOT EXISTS nidn VARCHAR(30);
ALTER TABLE public.users ADD COLUMN IF NOT EXISTS nim VARCHAR(30);
ALTER TABLE public.users ADD COLUMN IF NOT EXISTS prodi VARCHAR(100);
ALTER TABLE public.users ADD COLUMN IF NOT EXISTS angkatan INTEGER;
ALTER TABLE public.users ADD COLUMN IF NOT EXISTS created_at TIMESTAMPTZ DEFAULT NOW();

-- Pastikan username memiliki constraint UNIQUE agar ON CONFLICT bekerja
DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1
        FROM pg_constraint
        WHERE conrelid = 'public.users'::regclass
          AND contype = 'u'
          AND conname = 'users_username_key'
    ) THEN
        ALTER TABLE public.users ADD CONSTRAINT users_username_key UNIQUE (username);
    END IF;
EXCEPTION
    WHEN duplicate_table OR duplicate_object THEN NULL;
END $$;

-- 2. Tabel Mata Kuliah
CREATE TABLE IF NOT EXISTS public.mata_kuliah (
    kode VARCHAR(20) PRIMARY KEY,
    nama VARCHAR(120) NOT NULL,
    sks INTEGER NOT NULL CHECK (sks > 0),
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- 3. Tabel Kelas Perkuliahan & Jadwal Mengajar
CREATE TABLE IF NOT EXISTS public.kelas_kuliah (
    kode_kelas VARCHAR(30) PRIMARY KEY,
    kode_mk VARCHAR(20) NOT NULL REFERENCES public.mata_kuliah(kode) ON UPDATE CASCADE ON DELETE CASCADE,
    nama_kelas VARCHAR(50) NOT NULL,
    dosen_nidn VARCHAR(30) NOT NULL,
    kapasitas INTEGER NOT NULL DEFAULT 40 CHECK (kapasitas > 0),
    hari VARCHAR(20) NOT NULL,
    jam VARCHAR(30) NOT NULL,
    ruangan VARCHAR(50) NOT NULL,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- 4. Tabel KRS (Disiapkan untuk tahap pengembangan berikutnya)
CREATE TABLE IF NOT EXISTS public.krs (
    id SERIAL PRIMARY KEY,
    mahasiswa_nim VARCHAR(30) NOT NULL,
    kode_kelas VARCHAR(30) NOT NULL REFERENCES public.kelas_kuliah(kode_kelas) ON UPDATE CASCADE ON DELETE CASCADE,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE (mahasiswa_nim, kode_kelas)
);

-- 5. Tabel Nilai (Disiapkan untuk tahap pengembangan berikutnya)
CREATE TABLE IF NOT EXISTS public.nilai (
    id SERIAL PRIMARY KEY,
    mahasiswa_nim VARCHAR(30) NOT NULL,
    kode_kelas VARCHAR(30) NOT NULL REFERENCES public.kelas_kuliah(kode_kelas) ON UPDATE CASCADE ON DELETE CASCADE,
    kehadiran NUMERIC(5,2) DEFAULT 0,
    tugas NUMERIC(5,2) DEFAULT 0,
    uts NUMERIC(5,2) DEFAULT 0,
    uas NUMERIC(5,2) DEFAULT 0,
    nilai_akhir NUMERIC(5,2) DEFAULT 0,
    nilai_huruf VARCHAR(2) DEFAULT 'E',
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE (mahasiswa_nim, kode_kelas)
);

-- ============================================================================
-- HAK AKSES, RLS POLICY, & REALTIME SUPABASE
-- (Wajib agar Publishable API Key / role anon dapat SELECT/INSERT/UPDATE/DELETE)
-- ============================================================================
GRANT USAGE ON SCHEMA public TO anon, authenticated;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO anon, authenticated;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO anon, authenticated;

-- Aktifkan RLS + buat policy terbuka untuk anon & authenticated pada tiap tabel
ALTER TABLE public.users ENABLE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS "allow_all_users" ON public.users;
CREATE POLICY "allow_all_users" ON public.users
    FOR ALL TO anon, authenticated
    USING (true)
    WITH CHECK (true);

ALTER TABLE public.mata_kuliah ENABLE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS "allow_all_mata_kuliah" ON public.mata_kuliah;
CREATE POLICY "allow_all_mata_kuliah" ON public.mata_kuliah
    FOR ALL TO anon, authenticated
    USING (true)
    WITH CHECK (true);

ALTER TABLE public.kelas_kuliah ENABLE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS "allow_all_kelas_kuliah" ON public.kelas_kuliah;
CREATE POLICY "allow_all_kelas_kuliah" ON public.kelas_kuliah
    FOR ALL TO anon, authenticated
    USING (true)
    WITH CHECK (true);

ALTER TABLE public.krs ENABLE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS "allow_all_krs" ON public.krs;
CREATE POLICY "allow_all_krs" ON public.krs
    FOR ALL TO anon, authenticated
    USING (true)
    WITH CHECK (true);

ALTER TABLE public.nilai ENABLE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS "allow_all_nilai" ON public.nilai;
CREATE POLICY "allow_all_nilai" ON public.nilai
    FOR ALL TO anon, authenticated
    USING (true)
    WITH CHECK (true);

-- Aktifkan Supabase Realtime Publication untuk semua tabel Mini SIAKAD
DO $$
DECLARE
    tbl TEXT;
BEGIN
    FOREACH tbl IN ARRAY ARRAY['users', 'mata_kuliah', 'kelas_kuliah', 'krs', 'nilai']
    LOOP
        BEGIN
            EXECUTE format('ALTER PUBLICATION supabase_realtime ADD TABLE public.%I', tbl);
        EXCEPTION
            WHEN duplicate_object THEN NULL;
            WHEN undefined_object THEN NULL;
        END;
    END LOOP;
END $$;

-- ============================================================================
-- DATA AWAL (SEED DATA) UNTUK UJI COBA
-- ============================================================================

-- Akun Uji 3 Role (Admin, Dosen, Mahasiswa)
INSERT INTO public.users (username, password, nama, role, nidn, nim, prodi, angkatan)
VALUES
    ('admin', '123', 'Admin BAAK', 'admin', NULL, NULL, NULL, NULL),
    ('dosen1', '123', 'Erryck Norrys, S.Kom.', 'dosen', '0410018901', NULL, 'Teknik Informatika', NULL),
    ('dosen2', '123', 'Dr. Rina Kusuma, M.T.', 'dosen', '0415058502', NULL, 'Teknik Informatika', NULL),
    ('mhs1', '123', 'Budi Santoso', 'mahasiswa', NULL, '25552011001', 'Teknik Informatika', 2025)
ON CONFLICT (username) DO UPDATE SET
    password = EXCLUDED.password,
    nama = EXCLUDED.nama,
    role = EXCLUDED.role,
    nidn = EXCLUDED.nidn,
    nim = EXCLUDED.nim,
    prodi = EXCLUDED.prodi,
    angkatan = EXCLUDED.angkatan;

-- Data Contoh Mata Kuliah
INSERT INTO public.mata_kuliah (kode, nama, sks)
VALUES
    ('TIF201', 'Object Oriented Programming 1', 3),
    ('TIF202', 'Basis Data', 3),
    ('TIF203', 'Struktur Data', 3)
ON CONFLICT (kode) DO UPDATE SET
    nama = EXCLUDED.nama,
    sks = EXCLUDED.sks;

-- Data Contoh Kelas Perkuliahan & Jadwal Mengajar Dosen
INSERT INTO public.kelas_kuliah (kode_kelas, kode_mk, nama_kelas, dosen_nidn, kapasitas, hari, jam, ruangan)
VALUES
    ('KLS-OOP-25F', 'TIF201', 'TIF RP 25F', '0410018901', 35, 'Senin', '08:00 - 10:30', 'Lab Komputer 1'),
    ('KLS-OOP-25A', 'TIF201', 'TIF RP 25A', '0410018901', 40, 'Rabu', '10:30 - 13:00', 'R.302'),
    ('KLS-BD-25F', 'TIF202', 'TIF RP 25F', '0410018901', 35, 'Kamis', '13:00 - 15:30', 'Lab Basis Data'),
    ('KLS-SD-25F', 'TIF203', 'TIF RP 25F', '0415058502', 40, 'Selasa', '08:00 - 10:30', 'R.204')
ON CONFLICT (kode_kelas) DO UPDATE SET
    kode_mk = EXCLUDED.kode_mk,
    nama_kelas = EXCLUDED.nama_kelas,
    dosen_nidn = EXCLUDED.dosen_nidn,
    kapasitas = EXCLUDED.kapasitas,
    hari = EXCLUDED.hari,
    jam = EXCLUDED.jam,
    ruangan = EXCLUDED.ruangan;
