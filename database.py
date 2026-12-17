import os
import sqlite3
from pathlib import Path
import calendar
from datetime import datetime, date
import sys


# ==================================================
# KONFIGURASI DATABASE
# ==================================================

APP_NAME = "JadwalPendampingSermon"

if getattr(sys, "frozen", False):
    LOCAL_APP_DATA = Path(
        os.environ.get(
            "LOCALAPPDATA",
            Path.home() / "AppData" / "Local"
        )
    )

    DATABASE_DIR = LOCAL_APP_DATA / APP_NAME

else:
    BASE_DIR = Path(__file__).resolve().parent
    DATABASE_DIR = BASE_DIR / "database"

DATABASE_FILE = DATABASE_DIR / "jadwal_pendamping.db"


# ==================================================
# KONEKSI DATABASE
# ==================================================

def get_connection():
    DATABASE_DIR.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(DATABASE_FILE)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")

    return connection


# ==================================================
# INISIALISASI DATABASE
# ==================================================

def init_db():
    connection = get_connection()
    cursor = connection.cursor()

    try:
        # ==========================================
        # TABEL PENDAMPING
        # ==========================================

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS pendamping (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nama TEXT NOT NULL,
                status INTEGER NOT NULL DEFAULT 1,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
        """)

        cursor.execute("PRAGMA table_info(pendamping)")
        columns = [row["name"] for row in cursor.fetchall()]

        if "kategori" not in columns:
            cursor.execute("""
                ALTER TABLE pendamping
                ADD COLUMN kategori TEXT NOT NULL DEFAULT 'reguler'
            """)

        cursor.execute("PRAGMA table_info(pendamping)")
        columns = [row["name"] for row in cursor.fetchall()]

        if "subkategori" not in columns:
            cursor.execute("""
                ALTER TABLE pendamping
                ADD COLUMN subkategori TEXT
            """)

        # Klasifikasi hanya berlaku untuk pendamping reguler.
        cursor.execute("""
            UPDATE pendamping
            SET subkategori = NULL
            WHERE kategori IN ('runggun', 'tamu')
        """)

        # ==========================================
        # TABEL KETERSEDIAAN
        # ==========================================

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS ketersediaan (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                pendamping_id INTEGER NOT NULL,
                tanggal TEXT NOT NULL,
                created_at TEXT NOT NULL,

                FOREIGN KEY (pendamping_id)
                    REFERENCES pendamping(id)
                    ON DELETE CASCADE,

                UNIQUE (pendamping_id, tanggal)
            )
        """)

        # ==========================================
        # TABEL JADWAL BULANAN
        # ==========================================

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS jadwal_bulanan (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                bulan INTEGER NOT NULL,
                tahun INTEGER NOT NULL,
                status TEXT NOT NULL DEFAULT 'draft',
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL,

                UNIQUE (bulan, tahun),

                CHECK (bulan BETWEEN 1 AND 12),
                CHECK (status IN ('draft', 'final'))
            )
        """)

        # ==========================================
        # TABEL DETAIL JADWAL
        # ==========================================

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS jadwal_detail (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                jadwal_id INTEGER NOT NULL,
                tanggal TEXT NOT NULL,
                pendamping_id INTEGER,
                nama_pendamping TEXT NOT NULL,
                kategori TEXT NOT NULL,
                dikunci_manual INTEGER NOT NULL DEFAULT 0,
                updated_at TEXT NOT NULL,

                FOREIGN KEY (jadwal_id)
                    REFERENCES jadwal_bulanan(id)
                    ON DELETE CASCADE,

                FOREIGN KEY (pendamping_id)
                    REFERENCES pendamping(id)
                    ON DELETE SET NULL,

                UNIQUE (jadwal_id, tanggal),

                CHECK (
                    kategori IN ('reguler', 'runggun', 'tamu')
                ),

                CHECK (
                    dikunci_manual IN (0, 1)
                )
            )
        """)

        # ==========================================
        # TABEL RIWAYAT PERUBAHAN
        # ==========================================

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS riwayat_perubahan (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                jadwal_detail_id INTEGER NOT NULL,
                nama_sebelumnya TEXT NOT NULL,
                nama_baru TEXT NOT NULL,
                waktu_perubahan TEXT NOT NULL,

                FOREIGN KEY (jadwal_detail_id)
                    REFERENCES jadwal_detail(id)
                    ON DELETE CASCADE
            )
        """)

        connection.commit()

        print("Database berhasil diinisialisasi!")

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


# ==================================================
# MENGAMBIL SEMUA DATA PENDAMPING
# ==================================================

def get_all_pendamping():
    connection = get_connection()

    try:
        cursor = connection.cursor()
        cursor.execute("""
            SELECT *
            FROM pendamping
            ORDER BY nama ASC
        """)

        return cursor.fetchall()

    finally:
        connection.close()


# ==================================================
# MENGAMBIL PENDAMPING AKTIF
# ==================================================

def get_active_pendamping():
    connection = get_connection()

    try:
        cursor = connection.cursor()
        cursor.execute("""
            SELECT *
            FROM pendamping
            WHERE status = 1
            AND kategori = 'reguler'
            ORDER BY nama ASC
        """)

        return cursor.fetchall()

    finally:
        connection.close()



# ==================================================
# MENAMBAHKAN DATA PENDAMPING
# ==================================================

def _validasi_kategori_pendamping(kategori, subkategori):
    kategori = (kategori or "").strip().lower()
    subkategori = (subkategori or "").strip().lower() or None

    if kategori not in ("reguler", "runggun", "tamu"):
        raise ValueError("Kategori pendamping tidak valid.")

    if kategori == "reguler" and subkategori not in ("pt", "dk"):
        raise ValueError("Pendamping reguler wajib diklasifikasikan sebagai Pt atau Dk.")

    if kategori != "reguler":
        subkategori = None

    return kategori, subkategori


def add_pendamping(nama, kategori="reguler", subkategori=None):
    nama = (nama or "").strip()
    if not nama:
        raise ValueError("Nama pendamping tidak boleh kosong.")

    kategori, subkategori = _validasi_kategori_pendamping(
        kategori, subkategori
    )

    connection = get_connection()
    try:
        now = datetime.now().isoformat(timespec="seconds")
        connection.execute("""
            INSERT INTO pendamping (
                nama, kategori, subkategori, status, created_at, updated_at
            ) VALUES (?, ?, ?, 1, ?, ?)
        """, (nama, kategori, subkategori, now, now))
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()



# ==================================================
# MENGUBAH DATA PENDAMPING
# ==================================================

def update_pendamping(pendamping_id, nama, kategori=None, subkategori=None):
    nama = (nama or "").strip()
    if not nama:
        raise ValueError("Nama pendamping tidak boleh kosong.")

    connection = get_connection()
    try:
        cursor = connection.cursor()
        if kategori is None:
            cursor.execute("""
                UPDATE pendamping
                SET nama = ?, updated_at = ?
                WHERE id = ?
            """, (nama, datetime.now().isoformat(timespec="seconds"), pendamping_id))
        else:
            kategori, subkategori = _validasi_kategori_pendamping(
                kategori, subkategori
            )
            cursor.execute("""
                UPDATE pendamping
                SET nama = ?, kategori = ?, subkategori = ?, updated_at = ?
                WHERE id = ?
            """, (nama, kategori, subkategori,
                  datetime.now().isoformat(timespec="seconds"), pendamping_id))
        if cursor.rowcount == 0:
            raise ValueError("Pendamping tidak ditemukan.")
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()



# ==================================================
# MENGUBAH STATUS PENDAMPING
# ==================================================


def toggle_status(pendamping_id):
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT id
            FROM pendamping
            WHERE id = ?
        """, (pendamping_id,))

        pendamping = cursor.fetchone()

        if pendamping is None:
            raise ValueError(
                "Pendamping tidak ditemukan."
            )

        now = datetime.now().isoformat(timespec="seconds")

        cursor.execute("""
            UPDATE pendamping
            SET status = CASE
                WHEN status = 1 THEN 0
                ELSE 1
            END,
            updated_at = ?
            WHERE id = ?
        """, (now, pendamping_id))

        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()



# ==================================================
# MENGHAPUS DATA PENDAMPING
# ==================================================


def delete_pendamping(pendamping_id):
    connection = get_connection()

    try:
        cursor = connection.cursor()

        # Pastikan pendamping tersedia
        cursor.execute("""
            SELECT id, nama
            FROM pendamping
            WHERE id = ?
        """, (pendamping_id,))

        pendamping = cursor.fetchone()

        if pendamping is None:
            raise ValueError(
                "Pendamping tidak ditemukan."
            )

        # Periksa apakah pernah digunakan dalam jadwal
        cursor.execute("""
            SELECT COUNT(*) AS total
            FROM jadwal_detail
            WHERE pendamping_id = ?
        """, (pendamping_id,))

        jumlah_jadwal = cursor.fetchone()["total"]

        if jumlah_jadwal > 0:
            raise ValueError(
                f"{pendamping['nama']} sudah pernah digunakan "
                "dalam jadwal. Pendamping tidak dapat dihapus. "
                "Gunakan fitur Nonaktifkan."
            )

        # Hapus jika belum pernah digunakan
        cursor.execute("""
            DELETE FROM pendamping
            WHERE id = ?
        """, (pendamping_id,))

        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()



# ==================================================
# MENGAMBIL DATA KETIDAKTERSEDIAAN
# ==================================================

def get_unavailable_dates(month, year):
    connection = get_connection()

    try:
        periode = f"{year:04d}-{month:02d}"

        cursor = connection.cursor()
        cursor.execute("""
            SELECT pendamping_id, tanggal
            FROM ketersediaan
            WHERE substr(tanggal, 1, 7) = ?
        """, (periode,))

        return cursor.fetchall()

    finally:
        connection.close()


# ==================================================
# MENGATUR KETIDAKTERSEDIAAN
# ==================================================

def set_unavailability(pendamping_id, tanggal, unavailable):
    try:
        tanggal_obj = datetime.strptime(tanggal, "%Y-%m-%d")
    except ValueError:
        raise ValueError("Format tanggal tidak valid.")

    if tanggal_obj.weekday() != 1:
        raise ValueError("Ketersediaan hanya dicatat untuk hari Selasa.")

    connection = get_connection()

    try:
        if unavailable:
            now = datetime.now().isoformat(timespec="seconds")

            connection.execute("""
                INSERT OR IGNORE INTO ketersediaan
                (pendamping_id, tanggal, created_at)
                VALUES (?, ?, ?)
            """, (pendamping_id, tanggal, now))

        else:
            connection.execute("""
                DELETE FROM ketersediaan
                WHERE pendamping_id = ?
                AND tanggal = ?
            """, (pendamping_id, tanggal))

        connection.commit()

    finally:
        connection.close()



# ==================================================
# MEMBUAT / MENGAMBIL JADWAL BULANAN
# ==================================================

def get_or_create_jadwal(bulan, tahun):
    if not 1 <= bulan <= 12:
        raise ValueError("Bulan tidak valid.")

    if tahun < 2000:
        raise ValueError("Tahun tidak valid.")

    connection = get_connection()

    try:
        now = datetime.now().isoformat(timespec="seconds")

        connection.execute("""
            INSERT OR IGNORE INTO jadwal_bulanan (
                bulan,
                tahun,
                status,
                created_at,
                updated_at
            )
            VALUES (?, ?, 'draft', ?, ?)
        """, (bulan, tahun, now, now))

        connection.commit()

        cursor = connection.cursor()
        cursor.execute("""
            SELECT *
            FROM jadwal_bulanan
            WHERE bulan = ? AND tahun = ?
        """, (bulan, tahun))

        return cursor.fetchone()

    finally:
        connection.close()


# ==================================================
# MENGAMBIL JADWAL BULANAN
# ==================================================

def get_jadwal(bulan, tahun):
    connection = get_connection()

    try:
        cursor = connection.cursor()
        cursor.execute("""
            SELECT *
            FROM jadwal_bulanan
            WHERE bulan = ? AND tahun = ?
        """, (bulan, tahun))

        return cursor.fetchone()

    finally:
        connection.close()


# ==================================================
# MENGAMBIL DETAIL JADWAL
# ==================================================

def get_detail_jadwal(jadwal_id):
    connection = get_connection()

    try:
        cursor = connection.cursor()
        cursor.execute("""
            SELECT
                jd.*,
                p.subkategori AS subkategori
            FROM jadwal_detail jd
            LEFT JOIN pendamping p
                ON p.id = jd.pendamping_id
            WHERE jd.jadwal_id = ?
            ORDER BY jd.tanggal ASC
        """, (jadwal_id,))

        return cursor.fetchall()

    finally:
        connection.close()


# ==================================================
# MENAMBAHKAN DETAIL JADWAL
# ==================================================

def add_detail_jadwal(
    jadwal_id,
    tanggal,
    pendamping_id,
    nama_pendamping,
    kategori,
    dikunci_manual=False
):
    if kategori not in ("reguler", "runggun", "tamu"):
        raise ValueError("Kategori jadwal tidak valid.")

    try:
        datetime.strptime(tanggal, "%Y-%m-%d")
    except ValueError:
        raise ValueError("Format tanggal tidak valid.")

    connection = get_connection()

    try:
        now = datetime.now().isoformat(timespec="seconds")

        connection.execute("""
            INSERT INTO jadwal_detail (
                jadwal_id,
                tanggal,
                pendamping_id,
                nama_pendamping,
                kategori,
                dikunci_manual,
                updated_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            jadwal_id,
            tanggal,
            pendamping_id,
            nama_pendamping.strip(),
            kategori,
            1 if dikunci_manual else 0,
            now
        ))

        connection.commit()

    finally:
        connection.close()


# ==================================================
# MENGEDIT DETAIL JADWAL
# ==================================================



def update_detail_jadwal(
    detail_id,
    pendamping_id,
    nama_pendamping,
    kategori
):
    if kategori not in ("reguler", "runggun", "tamu"):
        raise ValueError("Kategori jadwal tidak valid.")

    nama_pendamping = nama_pendamping.strip()

    if not nama_pendamping:
        raise ValueError("Nama pendamping tidak boleh kosong.")

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT jd.*, jb.status AS status_jadwal
            FROM jadwal_detail jd
            JOIN jadwal_bulanan jb
                ON jd.jadwal_id = jb.id
            WHERE jd.id = ?
        """, (detail_id,))

        detail_lama = cursor.fetchone()

        if detail_lama is None:
            raise ValueError("Detail jadwal tidak ditemukan.")

        # Validasi kategori berdasarkan urutan Selasa dalam bulan.
        tanggal = datetime.fromisoformat(
            detail_lama["tanggal"]
        ).date()

        posisi_selasa = (tanggal.day - 1) // 7 + 1
        kategori_wajib = {
            1: "runggun",
            2: "reguler",
            3: "tamu",
            4: "reguler",
            5: "reguler"
        }.get(posisi_selasa)

        if kategori != kategori_wajib:
            label_wajib = {
                "runggun": "Pdt. Runggun",
                "reguler": "Pendamping Reguler (Pt/Dk)",
                "tamu": "Pdt. Tamu"
            }.get(kategori_wajib, "kategori yang sesuai")

            raise ValueError(
                f"Selasa ke-{posisi_selasa} wajib diisi {label_wajib}."
            )

        # Validasi identitas pendamping
        if kategori in ("reguler", "runggun"):

            if pendamping_id is None:
                raise ValueError(
                    "Pendamping wajib dipilih dari Data Pendamping."
                )

        if pendamping_id is not None:

            cursor.execute("""
                SELECT id, nama, kategori, subkategori, status
                FROM pendamping
                WHERE id = ?
            """, (pendamping_id,))

            person = cursor.fetchone()

            if person is None:
                raise ValueError(
                    "Pendamping tidak ditemukan dalam database."
                )

            if person["status"] != 1:
                raise ValueError(
                    "Pendamping tersebut sudah tidak aktif."
                )

            if person["kategori"] != kategori:
                raise ValueError(
                    "Kategori pendamping tidak sesuai dengan kategori jadwal."
                )

            if kategori == "reguler" and person["subkategori"] not in ("pt", "dk"):
                raise ValueError(
                    "Pendamping reguler belum diklasifikasikan sebagai Pt atau Dk."
                )

            if (
                person["nama"].strip().casefold()
                != nama_pendamping.casefold()
            ):
                raise ValueError(
                    "Nama pendamping tidak sesuai dengan data database."
                )

        # Selasa kedua dan keempat harus terdiri dari satu Pt dan satu Dk.
        if kategori == "reguler" and posisi_selasa in (2, 4):
            posisi_pasangan = 4 if posisi_selasa == 2 else 2
            cursor.execute("""
                SELECT jd.tanggal, p.subkategori
                FROM jadwal_detail jd
                LEFT JOIN pendamping p ON p.id = jd.pendamping_id
                WHERE jd.jadwal_id = ?
            """, (detail_lama["jadwal_id"],))

            for pasangan in cursor.fetchall():
                tanggal_pasangan = datetime.fromisoformat(
                    pasangan["tanggal"]
                ).date()
                if (tanggal_pasangan.day - 1) // 7 + 1 == posisi_pasangan:
                    if pasangan["subkategori"] in ("pt", "dk"):
                        if person["subkategori"] == pasangan["subkategori"]:
                            raise ValueError(
                                "Selasa kedua dan keempat harus berbeda: "
                                "satu Pt dan satu Dk."
                            )
                    break

        now = datetime.now().isoformat(timespec="seconds")

        # Simpan riwayat perubahan nama
        if detail_lama["nama_pendamping"] != nama_pendamping:

            cursor.execute("""
                INSERT INTO riwayat_perubahan (
                    jadwal_detail_id,
                    nama_sebelumnya,
                    nama_baru,
                    waktu_perubahan
                )
                VALUES (?, ?, ?, ?)
            """, (
                detail_id,
                detail_lama["nama_pendamping"],
                nama_pendamping,
                now
            ))

        # Simpan perubahan jadwal
        cursor.execute("""
            UPDATE jadwal_detail
            SET pendamping_id = ?,
                nama_pendamping = ?,
                kategori = ?,
                dikunci_manual = 1,
                updated_at = ?
            WHERE id = ?
        """, (
            pendamping_id,
            nama_pendamping,
            kategori,
            now,
            detail_id
        ))

        # Jika jadwal FINAL, wajib validasi ulang
        if detail_lama["status_jadwal"] == "final":

            validasi_jadwal_final(
                detail_lama["jadwal_id"],
                connection=connection
            )

        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()




# ==================================================
# MENGAMBIL RIWAYAT PERUBAHAN
# ==================================================

def get_riwayat_perubahan(detail_id):
    connection = get_connection()

    try:
        cursor = connection.cursor()
        cursor.execute("""
            SELECT *
            FROM riwayat_perubahan
            WHERE jadwal_detail_id = ?
            ORDER BY waktu_perubahan DESC
        """, (detail_id,))

        return cursor.fetchall()

    finally:
        connection.close()




def validasi_jadwal_final(jadwal_id, connection=None):
    """
    Memastikan jadwal memenuhi seluruh aturan
    sebelum difinalisasi atau setelah diedit.
    
    Bisa menggunakan koneksi yang sudah terbuka
    agar validasi dan perubahan berada dalam satu transaksi.
    """

    koneksi_sendiri = connection is None

    if koneksi_sendiri:
        connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT *
            FROM jadwal_bulanan
            WHERE id = ?
        """, (jadwal_id,))

        jadwal = cursor.fetchone()

        if jadwal is None:
            raise ValueError("Jadwal tidak ditemukan.")

        bulan = jadwal["bulan"]
        tahun = jadwal["tahun"]

        # Tentukan seluruh tanggal Selasa
        jumlah_hari = calendar.monthrange(tahun, bulan)[1]

        tuesdays = [
            date(tahun, bulan, hari).isoformat()
            for hari in range(1, jumlah_hari + 1)
            if date(tahun, bulan, hari).weekday() == 1
        ]

        if not tuesdays:
            raise ValueError(
                "Tidak ditemukan tanggal pelayanan."
            )

        # Ambil seluruh detail jadwal
        cursor.execute("""
            SELECT *
            FROM jadwal_detail
            WHERE jadwal_id = ?
            ORDER BY tanggal
        """, (jadwal_id,))

        details = cursor.fetchall()

        detail_map = {
            detail["tanggal"]: detail
            for detail in details
        }

        # Periksa tanggal tambahan
        tanggal_tidak_valid = [
            tanggal
            for tanggal in detail_map
            if tanggal not in tuesdays
        ]

        if tanggal_tidak_valid:
            raise ValueError(
                "Terdapat tanggal yang bukan jadwal Selasa:\n"
                + "\n".join(tanggal_tidak_valid)
            )

        # Periksa slot kosong
        tanggal_kosong = [
            tanggal
            for tanggal in tuesdays
            if tanggal not in detail_map
        ]

        if tanggal_kosong:
            raise ValueError(
                "Masih ada slot jadwal yang belum dibuat:\n"
                + "\n".join(tanggal_kosong)
            )

        # Periksa seluruh detail jadwal
        for tanggal in tuesdays:

            detail = detail_map[tanggal]

            nama = detail["nama_pendamping"]
            kategori = detail["kategori"]
            pendamping_id = detail["pendamping_id"]

            if not nama or not nama.strip():
                raise ValueError(
                    f"Nama pendamping kosong pada {tanggal}."
                )

            if kategori not in (
                "reguler", "runggun", "tamu"
            ):
                raise ValueError(
                    f"Kategori tidak valid pada {tanggal}."
                )

            # Reguler dan runggun wajib memiliki ID
            if kategori in ("reguler", "runggun"):
                if pendamping_id is None:
                    raise ValueError(
                        f"Pendamping belum dipilih dari database pada {tanggal}."
                    )

            # Jika memiliki ID, periksa identitasnya
            if pendamping_id is not None:

                cursor.execute("""
                    SELECT id, nama, kategori, subkategori, status
                    FROM pendamping
                    WHERE id = ?
                """, (pendamping_id,))

                person = cursor.fetchone()

                if person is None:
                    raise ValueError(
                        f"Pendamping tidak ditemukan pada {tanggal}."
                    )

                if person["status"] != 1:
                    raise ValueError(
                        f"Pendamping nonaktif digunakan pada {tanggal}."
                    )

                if person["kategori"] != kategori:
                    raise ValueError(
                        f"Kategori pendamping tidak sesuai pada {tanggal}."
                    )

                if kategori == "reguler" and person["subkategori"] not in ("pt", "dk"):
                    raise ValueError(
                        f"Klasifikasi Pt/Dk belum diatur pada {tanggal}."
                    )

                if (
                    person["nama"].strip().casefold()
                    != nama.strip().casefold()
                ):
                    raise ValueError(
                        f"Nama pendamping tidak sesuai dengan database pada {tanggal}."
                    )

                # Periksa ketersediaan pendamping
                cursor.execute("""
                    SELECT id
                    FROM ketersediaan
                    WHERE pendamping_id = ?
                    AND tanggal = ?
                """, (pendamping_id, tanggal))

                tidak_tersedia = cursor.fetchone()

                if tidak_tersedia is not None:
                    raise ValueError(
                        f"{nama} tercatat tidak tersedia pada {tanggal}."
                    )

        # Pola pelayanan bulanan:
        # 1) Selasa pertama: Pdt. Runggun
        # 2) Selasa kedua: pendamping reguler
        # 3) Selasa ketiga: Pdt. Tamu
        # 4) Selasa keempat: pendamping reguler
        # 5) Selasa kelima (jika ada): pendamping reguler
        if len(tuesdays) < 4:
            raise ValueError("Bulan pelayanan harus memiliki minimal empat hari Selasa.")

        kategori_pertama = detail_map[tuesdays[0]]["kategori"]
        if kategori_pertama != "runggun":
            raise ValueError("Selasa pertama wajib diisi Pdt. Runggun.")

        if detail_map[tuesdays[1]]["kategori"] != "reguler":
            raise ValueError("Selasa kedua wajib diisi pendamping reguler (Pt/Dk).")

        if detail_map[tuesdays[2]]["kategori"] != "tamu":
            raise ValueError("Selasa ketiga wajib diisi Pdt. Tamu.")

        if detail_map[tuesdays[3]]["kategori"] != "reguler":
            raise ValueError("Selasa keempat wajib diisi pendamping reguler (Pt/Dk).")

        if len(tuesdays) >= 5 and detail_map[tuesdays[4]]["kategori"] != "reguler":
            raise ValueError("Selasa kelima wajib diisi pendamping reguler (Pt/Dk).")

        # Selasa kedua dan keempat harus mewakili Pt dan Dk.
        subkategori_minggu_2_4 = []
        for tanggal in (tuesdays[1], tuesdays[3]):
            detail = detail_map[tanggal]
            cursor.execute("SELECT subkategori FROM pendamping WHERE id = ?",
                           (detail["pendamping_id"],))
            row = cursor.fetchone()
            subkategori_minggu_2_4.append(row["subkategori"] if row else None)

        if set(subkategori_minggu_2_4) != {"pt", "dk"}:
            raise ValueError(
                "Selasa kedua dan keempat harus terdiri dari satu Penatua (Pt) "
                "dan satu Diaken (Dk)."
            )

        # Selasa kelima boleh Pt atau Dk, dan sudah diperiksa pada validasi identitas.

        return True

    finally:
        if koneksi_sendiri:
            connection.close()




# ==================================================
# MENGUBAH STATUS JADWAL
# ==================================================



def update_status_jadwal(jadwal_id, status):

    if status not in ("draft", "final"):
        raise ValueError("Status jadwal tidak valid.")

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT status
            FROM jadwal_bulanan
            WHERE id = ?
        """, (jadwal_id,))

        jadwal = cursor.fetchone()

        if jadwal is None:
            raise ValueError("Jadwal tidak ditemukan.")

        # Jadwal FINAL tidak boleh dikembalikan menjadi DRAFT
        if jadwal["status"] == "final" and status == "draft":
            raise ValueError(
                "Jadwal yang sudah FINAL tidak dapat "
                "dikembalikan menjadi DRAFT."
            )

        # Validasi sebelum finalisasi
        if status == "final":

            validasi_jadwal_final(
                jadwal_id,
                connection=connection
            )

        now = datetime.now().isoformat(timespec="seconds")

        cursor.execute("""
            UPDATE jadwal_bulanan
            SET status = ?,
                updated_at = ?
            WHERE id = ?
        """, (status, now, jadwal_id))

        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()




# ==================================================
# MENGAMBIL JADWAL BERDASARKAN PERIODE
# ==================================================

def get_all_jadwal():
    connection = get_connection()

    try:
        cursor = connection.cursor()
        cursor.execute("""
            SELECT *
            FROM jadwal_bulanan
            ORDER BY tahun DESC, bulan DESC
        """)

        return cursor.fetchall()

    finally:
        connection.close()




def hapus_jadwal_otomatis(jadwal_id):
    """
    Menghapus seluruh jadwal otomatis pada satu jadwal bulanan.
    Jadwal yang dikunci manual tetap dipertahankan.
    """

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT status
            FROM jadwal_bulanan
            WHERE id = ?
        """, (jadwal_id,))

        jadwal = cursor.fetchone()

        if jadwal is None:
            raise ValueError("Jadwal bulanan tidak ditemukan.")

        if jadwal["status"] == "final":
            raise ValueError(
                "Jadwal FINAL tidak boleh digenerate ulang."
            )

        cursor.execute("""
            DELETE FROM jadwal_detail
            WHERE jadwal_id = ?
              AND dikunci_manual = 0
        """, (jadwal_id,))

        jumlah_dihapus = cursor.rowcount

        connection.commit()

        return jumlah_dihapus

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()



def get_active_pendamping_by_kategori(kategori, subkategori=None):
    """
    Mengambil seluruh pendamping aktif berdasarkan kategori.
    Kategori: reguler, runggun, atau tamu.
    """

    if kategori not in ("reguler", "runggun", "tamu"):
        raise ValueError("Kategori pendamping tidak valid.")

    connection = get_connection()

    try:
        cursor = connection.cursor()

        if kategori == "reguler" and subkategori is not None:
            subkategori = subkategori.strip().lower()
            if subkategori not in ("pt", "dk"):
                raise ValueError("Subkategori reguler harus Pt atau Dk.")
            cursor.execute("""
                SELECT * FROM pendamping
                WHERE status = 1 AND kategori = 'reguler'
                  AND subkategori = ?
                ORDER BY nama ASC
            """, (subkategori,))
        else:
            cursor.execute("""
                SELECT * FROM pendamping
                WHERE status = 1 AND kategori = ?
                ORDER BY nama ASC
            """, (kategori,))

        return cursor.fetchall()

    finally:
        connection.close()


def get_riwayat_penugasan():
    """
    Mengambil riwayat penugasan dari jadwal yang sudah FINAL.
    Digunakan untuk perhitungan pemerataan jadwal.
    """

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                jd.id,
                jd.tanggal,
                jd.pendamping_id,
                jd.nama_pendamping,
                jd.kategori,
                p.subkategori,
                jb.bulan,
                jb.tahun
            FROM jadwal_detail jd
            JOIN jadwal_bulanan jb
                ON jd.jadwal_id = jb.id
            LEFT JOIN pendamping p ON p.id = jd.pendamping_id
            WHERE jb.status = 'final'
            ORDER BY jd.tanggal ASC
        """)

        return cursor.fetchall()

    finally:
        connection.close()




def simpan_hasil_generator(jadwal_id, hasil_jadwal):
    """
    Menyimpan hasil generator ke database.

    Ketentuan:
    - Jadwal FINAL tidak boleh digenerate ulang.
    - Penugasan manual dipertahankan.
    - Jadwal otomatis lama dihapus.
    - Hasil generator harus sesuai bulan dan tahun jadwal.
    - Semua hasil generator disimpan sebagai otomatis.
    - Seluruh proses menggunakan satu transaksi.
    """

    connection = get_connection()

    try:
        cursor = connection.cursor()

        # ==========================================
        # 1. PERIKSA JADWAL
        # ==========================================

        cursor.execute("""
            SELECT bulan, tahun, status
            FROM jadwal_bulanan
            WHERE id = ?
        """, (jadwal_id,))

        jadwal = cursor.fetchone()

        if jadwal is None:
            raise ValueError(
                "Jadwal bulanan tidak ditemukan."
            )

        if jadwal["status"] == "final":
            raise ValueError(
                "Jadwal FINAL tidak boleh digenerate ulang."
            )

        bulan = jadwal["bulan"]
        tahun = jadwal["tahun"]

        # ==========================================
        # 2. AMBIL TANGGAL SELASA YANG VALID
        # ==========================================

        jumlah_hari = calendar.monthrange(
            tahun, bulan
        )[1]

        tanggal_selasa = {
            date(tahun, bulan, hari).isoformat()
            for hari in range(1, jumlah_hari + 1)
            if date(tahun, bulan, hari).weekday() == 1
        }

        # ==========================================
        # 3. CATAT TANGGAL MANUAL
        # ==========================================

        cursor.execute("""
            SELECT tanggal
            FROM jadwal_detail
            WHERE jadwal_id = ?
              AND dikunci_manual = 1
        """, (jadwal_id,))

        tanggal_manual = {
            row["tanggal"]
            for row in cursor.fetchall()
        }

        # Pastikan tanggal manual memang valid
        tanggal_manual_tidak_valid = (
            tanggal_manual - tanggal_selasa
        )

        if tanggal_manual_tidak_valid:
            raise ValueError(
                "Terdapat penugasan manual di luar hari Selasa:\n"
                + "\n".join(sorted(tanggal_manual_tidak_valid))
            )

        # ==========================================
        # 4. HAPUS JADWAL OTOMATIS LAMA
        # ==========================================

        cursor.execute("""
            DELETE FROM jadwal_detail
            WHERE jadwal_id = ?
              AND dikunci_manual = 0
        """, (jadwal_id,))

        jumlah_dihapus = cursor.rowcount

        # ==========================================
        # 5. SIMPAN HASIL GENERATOR
        # ==========================================

        jumlah_ditambahkan = 0

        now = datetime.now().isoformat(
            timespec="seconds"
        )

        for tanggal, item in sorted(
            hasil_jadwal.items()
        ):

            if item is None:
                continue

            # Validasi tanggal
            if tanggal not in tanggal_selasa:
                raise ValueError(
                    f"Tanggal {tanggal} bukan hari Selasa "
                    "dalam jadwal bulan ini."
                )

            # Tanggal manual tidak boleh ditimpa
            if tanggal in tanggal_manual:
                continue

            kategori = item.get("kategori")
            nama = item.get("nama_pendamping", "").strip()
            pendamping_id = item.get("pendamping_id")

            if kategori not in (
                "reguler", "runggun", "tamu"
            ):
                raise ValueError(
                    f"Kategori tidak valid pada {tanggal}."
                )

            if not nama:
                raise ValueError(
                    f"Nama pendamping kosong pada {tanggal}."
                )

            # Reguler dan runggun wajib memiliki ID
            if kategori in ("reguler", "runggun"):
                if pendamping_id is None:
                    raise ValueError(
                        f"Pendamping belum dipilih pada {tanggal}."
                    )

            # Jika memiliki ID, periksa identitasnya
            if pendamping_id is not None:

                cursor.execute("""
                    SELECT nama, kategori, subkategori, status
                    FROM pendamping
                    WHERE id = ?
                """, (pendamping_id,))

                person = cursor.fetchone()

                if person is None:
                    raise ValueError(
                        f"Pendamping tidak ditemukan pada {tanggal}."
                    )

                if person["status"] != 1:
                    raise ValueError(
                        f"Pendamping nonaktif digunakan pada {tanggal}."
                    )

                if person["kategori"] != kategori:
                    raise ValueError(
                        f"Kategori pendamping tidak sesuai pada {tanggal}."
                    )

                if kategori == "reguler" and person["subkategori"] not in ("pt", "dk"):
                    raise ValueError(
                        f"Klasifikasi Pt/Dk belum diatur pada {tanggal}."
                    )

                if (
                    person["nama"].strip().casefold()
                    != nama.casefold()
                ):
                    raise ValueError(
                        f"Nama pendamping tidak sesuai database pada {tanggal}."
                    )

            # Simpan sebagai jadwal otomatis
            cursor.execute("""
                INSERT INTO jadwal_detail (
                    jadwal_id,
                    tanggal,
                    pendamping_id,
                    nama_pendamping,
                    kategori,
                    dikunci_manual,
                    updated_at
                )
                VALUES (?, ?, ?, ?, ?, 0, ?)
            """, (
                jadwal_id,
                tanggal,
                pendamping_id,
                nama,
                kategori,
                now
            ))

            jumlah_ditambahkan += 1

        # ==========================================
        # 5B. PASTIKAN SEMUA SELASA TERISI
        # ==========================================

        tanggal_hasil = {
            tanggal
            for tanggal, item in hasil_jadwal.items()
            if item is not None
        }

        tanggal_wajib = tanggal_selasa - tanggal_manual

        tanggal_belum_terisi = (
            tanggal_wajib - tanggal_hasil
        )

        if tanggal_belum_terisi:
            raise ValueError(
                "Hasil generator belum mencakup semua tanggal Selasa:\n"
                + "\n".join(sorted(tanggal_belum_terisi))
            )

        # ==========================================
        # 6. PERBARUI WAKTU JADWAL
        # ==========================================

        cursor.execute("""
            UPDATE jadwal_bulanan
            SET updated_at = ?
            WHERE id = ?
        """, (now, jadwal_id))

        connection.commit()

        return {
            "dihapus": jumlah_dihapus,
            "ditambahkan": jumlah_ditambahkan,
            "manual_dipertahankan": len(tanggal_manual)
        }

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()
