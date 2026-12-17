import calendar
from datetime import date, timedelta

from database import (
    get_active_pendamping_by_kategori,
    get_unavailable_dates,
    get_riwayat_penugasan
)


# ==================================================
# DATA DASAR
# ==================================================

def get_data_generator(bulan, tahun):
    """Mengambil data pendamping aktif, ketersediaan, dan riwayat FINAL."""
    return {
        "reguler": [
            dict(row)
            for row in get_active_pendamping_by_kategori("reguler")
        ],
        "runggun": [
            dict(row)
            for row in get_active_pendamping_by_kategori("runggun")
        ],
        "tamu": [
            dict(row)
            for row in get_active_pendamping_by_kategori("tamu")
        ],
        "ketersediaan": [
            dict(row)
            for row in get_unavailable_dates(bulan, tahun)
        ],
        "riwayat": [
            dict(row)
            for row in get_riwayat_penugasan()
        ]
    }


def get_all_tuesdays(bulan, tahun):
    if not 1 <= bulan <= 12:
        raise ValueError("Bulan harus antara 1 sampai 12.")
    if tahun < 2000:
        raise ValueError("Tahun tidak valid.")

    jumlah_hari = calendar.monthrange(tahun, bulan)[1]
    return [
        date(tahun, bulan, hari)
        for hari in range(1, jumlah_hari + 1)
        if date(tahun, bulan, hari).weekday() == 1
    ]


def siapkan_data_generator(bulan, tahun):
    data = get_data_generator(bulan, tahun)
    return {
        **data,
        "tanggal_pelayanan": get_all_tuesdays(bulan, tahun)
    }


# ==================================================
# PEMERIKSAAN KETERSEDIAAN DAN RIWAYAT
# ==================================================

def cek_ketersediaan(pendamping_id, tanggal, ketersediaan):
    tanggal_str = tanggal.isoformat() if hasattr(tanggal, "isoformat") else str(tanggal)[:10]
    return not any(
        item["pendamping_id"] == pendamping_id
        and str(item["tanggal"])[:10] == tanggal_str
        for item in ketersediaan
    )


def cek_jarak_pelayanan(pendamping_id, tanggal, riwayat):
    tanggal_obj = (
        tanggal if isinstance(tanggal, date)
        else date.fromisoformat(str(tanggal)[:10])
    )
    tanggal_sebelumnya = (tanggal_obj - timedelta(days=7)).isoformat()

    return not any(
        item.get("pendamping_id") == pendamping_id
        and item.get("kategori") == "reguler"
        and str(item.get("tanggal", ""))[:10] == tanggal_sebelumnya
        for item in riwayat
    )


def hitung_riwayat_reguler(daftar_reguler, riwayat):
    jumlah = {p["id"]: 0 for p in daftar_reguler}
    for item in riwayat:
        pid = item.get("pendamping_id")
        if item.get("kategori") == "reguler" and pid in jumlah:
            jumlah[pid] += 1
    return jumlah


def urutkan_kandidat_reguler(daftar_reguler, jumlah_pelayanan):
    return sorted(
        daftar_reguler,
        key=lambda p: (
            jumlah_pelayanan.get(p["id"], 0),
            p["nama"].casefold()
        )
    )


# ==================================================
# PEMILIHAN PENDAMPING
# ==================================================

def pilih_pdt_runggun(daftar_runggun, riwayat):
    if not daftar_runggun:
        raise ValueError(
            "Tidak ada Pdt. Runggun aktif. Aktifkan minimal satu Pdt. Runggun."
        )

    jumlah = {p["id"]: 0 for p in daftar_runggun}
    for item in riwayat:
        pid = item.get("pendamping_id")
        if item.get("kategori") == "runggun" and pid in jumlah:
            jumlah[pid] += 1

    return min(
        daftar_runggun,
        key=lambda p: (jumlah[p["id"]], p["nama"].casefold())
    )


def pilih_pdt_runggun_tersedia(daftar_runggun, tanggal, ketersediaan, riwayat):
    tersedia = [
        p for p in daftar_runggun
        if cek_ketersediaan(p["id"], tanggal, ketersediaan)
    ]
    return pilih_pdt_runggun(tersedia, riwayat) if tersedia else None


def pilih_pdt_tamu(daftar_tamu, riwayat, bulan, tahun):
    if not daftar_tamu:
        return {"id": None, "nama": "Pdt. Tamu", "kategori": "tamu"}

    riwayat_tamu = [
        item for item in riwayat
        if item.get("kategori") == "tamu"
        and item.get("pendamping_id") is not None
    ]

    bulan_sekarang = tahun * 12 + bulan
    bulan_terakhir = {}
    for item in riwayat_tamu:
        nama = item.get("nama_pendamping", "").strip()
        angka = int(item.get("tahun", 0)) * 12 + int(item.get("bulan", 0))
        if nama and (nama not in bulan_terakhir or angka > bulan_terakhir[nama]):
            bulan_terakhir[nama] = angka

    kandidat = [
        p for p in daftar_tamu
        if bulan_terakhir.get(p["nama"]) != bulan_sekarang - 1
    ] or daftar_tamu

    return min(
        kandidat,
        key=lambda p: (
            bulan_terakhir.get(p["nama"], 0),
            p["nama"].casefold()
        )
    )


def pilih_pdt_tamu_tersedia(
    daftar_tamu, tanggal, ketersediaan, riwayat, bulan, tahun
):
    tersedia = [
        p for p in daftar_tamu
        if cek_ketersediaan(p["id"], tanggal, ketersediaan)
    ]
    if not tersedia:
        return {"id": None, "nama": "Pdt. Tamu", "kategori": "tamu"}
    return pilih_pdt_tamu(tersedia, riwayat, bulan, tahun)


def _pilih_reguler(
    daftar_reguler,
    subkategori,
    tanggal,
    ketersediaan,
    riwayat_kerja,
    jumlah_pelayanan
):
    kandidat = [
        p for p in daftar_reguler
        if p.get("subkategori") == subkategori
        and cek_ketersediaan(p["id"], tanggal, ketersediaan)
    ]

    if not kandidat:
        return None

    kandidat_tidak_berurutan = [
        p for p in kandidat
        if cek_jarak_pelayanan(p["id"], tanggal, riwayat_kerja)
    ]
    if kandidat_tidak_berurutan:
        kandidat = kandidat_tidak_berurutan

    return min(
        kandidat,
        key=lambda p: (
            jumlah_pelayanan.get(p["id"], 0),
            p["nama"].casefold()
        )
    )


def _item_pendamping(person, kategori, manual=False):
    if person is None:
        if kategori == "reguler":
            return {
                "pendamping_id": None,
                "nama_pendamping": "Pendamping Reguler belum tersedia",
                "kategori": "reguler",
                "subkategori": None,
                "dikunci_manual": 0
            }
        if kategori == "runggun":
            return {
                "pendamping_id": None,
                "nama_pendamping": "Pdt. Runggun",
                "kategori": "runggun",
                "subkategori": None,
                "dikunci_manual": 0
            }
        return {
            "pendamping_id": None,
            "nama_pendamping": "Pdt. Tamu",
            "kategori": "tamu",
            "subkategori": None,
            "dikunci_manual": 0
        }

    return {
        "pendamping_id": person["id"],
        "nama_pendamping": person["nama"],
        "kategori": kategori,
        "subkategori": person.get("subkategori"),
        "dikunci_manual": 1 if manual else 0
    }


# ==================================================
# PENUGASAN MANUAL
# ==================================================

def ambil_penugasan_manual(detail_jadwal):
    return {
        str(item["tanggal"])[:10]: dict(item)
        for item in detail_jadwal
        if item.get("dikunci_manual") == 1
    }


# Kompatibilitas untuk pemanggilan lama dari pengujian atau modul lain.
def buat_jadwal_reguler(
    daftar_reguler,
    tanggal_pelayanan,
    ketersediaan,
    riwayat,
    penugasan_manual=None
):
    if penugasan_manual is None:
        penugasan_manual = {}

    hasil = {}
    jumlah = hitung_riwayat_reguler(daftar_reguler, riwayat)
    riwayat_kerja = list(riwayat)

    for tanggal, item in penugasan_manual.items():
        tanggal_str = str(tanggal)[:10]
        hasil[tanggal_str] = item
        if item.get("kategori") == "reguler" and item.get("pendamping_id") in jumlah:
            jumlah[item["pendamping_id"]] += 1
            riwayat_kerja.append({
                "pendamping_id": item["pendamping_id"],
                "kategori": "reguler",
                "tanggal": tanggal_str
            })

    for tanggal in tanggal_pelayanan:
        tanggal_str = tanggal.isoformat()
        if tanggal_str in penugasan_manual:
            continue

        kandidat = [
            p for p in daftar_reguler
            if cek_ketersediaan(p["id"], tanggal, ketersediaan)
        ]
        if not kandidat:
            hasil[tanggal_str] = None
            continue

        berjeda = [
            p for p in kandidat
            if cek_jarak_pelayanan(p["id"], tanggal, riwayat_kerja)
        ]
        if berjeda:
            kandidat = berjeda

        terpilih = min(
            kandidat,
            key=lambda p: (jumlah.get(p["id"], 0), p["nama"].casefold())
        )
        hasil[tanggal_str] = _item_pendamping(terpilih, "reguler")
        jumlah[terpilih["id"]] += 1
        riwayat_kerja.append({
            "pendamping_id": terpilih["id"],
            "kategori": "reguler",
            "tanggal": tanggal_str
        })

    return hasil


# Fungsi lama tetap disediakan, tetapi posisi Pdt. Tamu kini tetap Selasa ketiga.
def pilih_tanggal_pdt_tamu(
    tanggal_pelayanan,
    daftar_reguler,
    daftar_tamu,
    ketersediaan,
    riwayat,
    bulan,
    tahun
):
    if len(tanggal_pelayanan) < 3:
        raise ValueError("Bulan ini tidak memiliki Selasa ketiga.")
    return {"tanggal": tanggal_pelayanan[2], "posisi_minggu": 3}


# ==================================================
# GENERATOR JADWAL BULANAN
# ==================================================

def rencanakan_jadwal_bulanan(bulan, tahun, detail_jadwal=None):
    detail_jadwal = [dict(row) for row in (detail_jadwal or [])]
    data = siapkan_data_generator(bulan, tahun)

    tuesdays = data["tanggal_pelayanan"]
    reguler = data["reguler"]
    runggun = data["runggun"]
    tamu = data["tamu"]
    ketersediaan = data["ketersediaan"]
    riwayat = data["riwayat"]

    if len(tuesdays) < 4:
        raise ValueError("Bulan pelayanan harus memiliki minimal empat hari Selasa.")

    manual = ambil_penugasan_manual(detail_jadwal)
    hasil = {}
    peringatan = []
    kesalahan = []

    # Semua penugasan manual dipertahankan, tetapi pola posisinya diperiksa.
    expected = {
        1: "runggun",
        2: "reguler",
        3: "tamu",
        4: "reguler",
        5: "reguler"
    }

    for tanggal_str, item in manual.items():
        try:
            tanggal_obj = date.fromisoformat(tanggal_str)
        except ValueError:
            kesalahan.append(f"Tanggal manual tidak valid: {tanggal_str}.")
            hasil[tanggal_str] = item
            continue

        posisi = (tanggal_obj.day - 1) // 7 + 1
        if tanggal_obj not in tuesdays:
            kesalahan.append(f"Penugasan manual {tanggal_str} bukan hari Selasa bulan ini.")
        elif item.get("kategori") != expected.get(posisi):
            kesalahan.append(
                f"Penugasan manual pada Selasa ke-{posisi} harus "
                f"berkategori {expected.get(posisi)}."
            )
        hasil[tanggal_str] = item

        pid = item.get("pendamping_id")
        if pid is not None and not cek_ketersediaan(pid, tanggal_obj, ketersediaan):
            kesalahan.append(
                f"{item.get('nama_pendamping', 'Pendamping')} dikunci pada "
                f"{tanggal_str}, tetapi tercatat tidak tersedia."
            )

    # Siapkan penghitung pemerataan dari seluruh jadwal FINAL.
    jumlah = hitung_riwayat_reguler(reguler, riwayat)
    riwayat_kerja = list(riwayat)

    # Tambahkan penugasan manual bulan ini ke penghitung dan jarak pelayanan.
    for tanggal_str, item in manual.items():
        if item.get("kategori") == "reguler" and item.get("pendamping_id") in jumlah:
            jumlah[item["pendamping_id"]] += 1
            riwayat_kerja.append({
                "pendamping_id": item["pendamping_id"],
                "kategori": "reguler",
                "tanggal": tanggal_str
            })

    # Pilih kelas untuk Selasa kedua dan keempat agar satu Pt dan satu Dk.
    sub_manual = {}
    for posisi in (2, 4):
        tanggal_str = tuesdays[posisi - 1].isoformat()
        item = manual.get(tanggal_str)
        if item and item.get("kategori") == "reguler":
            sub = item.get("subkategori")
            if sub not in ("pt", "dk") and item.get("pendamping_id") is not None:
                sub = next(
                    (
                        p.get("subkategori") for p in reguler
                        if p["id"] == item.get("pendamping_id")
                    ),
                    None
                )
            if sub in ("pt", "dk"):
                sub_manual[posisi] = sub
            else:
                kesalahan.append(
                    f"Pendamping manual pada Selasa ke-{posisi} belum memiliki klasifikasi Pt/Dk."
                )

    if 2 in sub_manual and 4 in sub_manual:
        if sub_manual[2] == sub_manual[4]:
            kesalahan.append(
                "Selasa kedua dan keempat harus terdiri dari satu Pt dan satu Dk."
            )
        sub_minggu_2 = sub_manual[2]
        sub_minggu_4 = sub_manual[4]
    elif 2 in sub_manual:
        sub_minggu_2 = sub_manual[2]
        sub_minggu_4 = "dk" if sub_minggu_2 == "pt" else "pt"
    elif 4 in sub_manual:
        sub_minggu_4 = sub_manual[4]
        sub_minggu_2 = "dk" if sub_minggu_4 == "pt" else "pt"
    else:
        total_pt = sum(
            jumlah.get(p["id"], 0) for p in reguler if p.get("subkategori") == "pt"
        )
        total_dk = sum(
            jumlah.get(p["id"], 0) for p in reguler if p.get("subkategori") == "dk"
        )
        # Kelas dengan akumulasi pelayanan lebih sedikit ditempatkan lebih dulu.
        sub_minggu_2, sub_minggu_4 = (
            ("pt", "dk") if total_pt <= total_dk else ("dk", "pt")
        )

    # Slot 1: Pdt. Runggun.
    tgl1 = tuesdays[0]
    key1 = tgl1.isoformat()
    if key1 not in manual:
        person = pilih_pdt_runggun_tersedia(runggun, tgl1, ketersediaan, riwayat)
        hasil[key1] = _item_pendamping(person, "runggun")
        if person is None:
            peringatan.append(f"Pdt. Runggun belum tersedia pada {key1}.")

    # Slot 2: reguler, dengan kelas Pt atau Dk yang ditentukan.
    for posisi, subkategori in ((2, sub_minggu_2), (4, sub_minggu_4)):
        tanggal = tuesdays[posisi - 1]
        key = tanggal.isoformat()
        if key in manual:
            continue

        person = _pilih_reguler(
            reguler, subkategori, tanggal, ketersediaan,
            riwayat_kerja, jumlah
        )
        hasil[key] = _item_pendamping(person, "reguler")
        if person is None:
            peringatan.append(
                f"Tidak ada pendamping {subkategori.upper()} yang tersedia pada {key}."
            )
        else:
            jumlah[person["id"]] = jumlah.get(person["id"], 0) + 1
            riwayat_kerja.append({
                "pendamping_id": person["id"],
                "kategori": "reguler",
                "tanggal": key
            })

    # Slot 3: Pdt. Tamu.
    tgl3 = tuesdays[2]
    key3 = tgl3.isoformat()
    if key3 not in manual:
        person = pilih_pdt_tamu_tersedia(
            tamu, tgl3, ketersediaan, riwayat, bulan, tahun
        )
        hasil[key3] = _item_pendamping(person, "tamu")
        if person["id"] is None:
            peringatan.append(
                f"Tidak ada Pdt. Tamu yang tersedia pada {key3}; "
                "slot menggunakan nama default Pdt. Tamu."
            )

    # Slot 5 (jika ada): reguler Pt/Dk, bebas kelas.
    if len(tuesdays) >= 5:
        tgl5 = tuesdays[4]
        key5 = tgl5.isoformat()
        if key5 not in manual:
            kandidat = [
                p for p in reguler
                if cek_ketersediaan(p["id"], tgl5, ketersediaan)
            ]
            berjeda = [
                p for p in kandidat
                if cek_jarak_pelayanan(p["id"], tgl5, riwayat_kerja)
            ]
            if berjeda:
                kandidat = berjeda

            person = min(
                kandidat,
                key=lambda p: (jumlah.get(p["id"], 0), p["nama"].casefold())
            ) if kandidat else None

            hasil[key5] = _item_pendamping(person, "reguler")
            if person is None:
                peringatan.append(f"Tidak ada pendamping reguler yang tersedia pada {key5}.")
            else:
                jumlah[person["id"]] = jumlah.get(person["id"], 0) + 1
                riwayat_kerja.append({
                    "pendamping_id": person["id"],
                    "kategori": "reguler",
                    "tanggal": key5
                })

    # Tambahkan slot manual yang sudah ada, termasuk jika manualnya salah posisi.
    for tanggal in tuesdays:
        key = tanggal.isoformat()
        if key not in hasil:
            hasil[key] = None
            peringatan.append(f"Belum ada pendamping untuk {key}.")

    return {
        "bulan": bulan,
        "tahun": tahun,
        "status": "rencana",
        "jadwal": hasil,
        "kesalahan": kesalahan,
        "peringatan": peringatan
    }


# ==================================================
# VALIDASI PREVIEW
# ==================================================

def validasi_jadwal_bulanan(hasil_jadwal, tanggal_pelayanan):
    kesalahan = list(hasil_jadwal.get("kesalahan", []))
    peringatan = list(hasil_jadwal.get("peringatan", []))
    jadwal = {
        str(tanggal)[:10]: item
        for tanggal, item in hasil_jadwal.get("jadwal", {}).items()
    }
    tuesdays = [str(t)[:10] for t in tanggal_pelayanan]

    if len(tuesdays) < 4:
        kesalahan.append("Bulan pelayanan harus memiliki minimal empat hari Selasa.")
        return {"valid": False, "kesalahan": kesalahan, "peringatan": peringatan}

    tambahan = set(jadwal) - set(tuesdays)
    for tanggal in sorted(tambahan):
        kesalahan.append(f"Terdapat tanggal di luar jadwal pelayanan: {tanggal}.")

    for idx, tanggal in enumerate(tuesdays, start=1):
        item = jadwal.get(tanggal)
        if item is None:
            kesalahan.append(f"Tidak ada penugasan pada Selasa ke-{idx} ({tanggal}).")
            continue

        kategori_wajib = {
            1: "runggun",
            2: "reguler",
            3: "tamu",
            4: "reguler",
            5: "reguler"
        }[idx]

        kategori = item.get("kategori")
        nama = item.get("nama_pendamping", "")
        pid = item.get("pendamping_id")

        if kategori != kategori_wajib:
            kesalahan.append(
                f"Selasa ke-{idx} wajib berkategori {kategori_wajib}, "
                f"bukan {kategori}."
            )

        if not isinstance(nama, str) or not nama.strip():
            kesalahan.append(f"Nama pendamping pada {tanggal} belum diisi.")

        if kategori in ("reguler", "runggun") and pid is None:
            kesalahan.append(
                f"Pendamping pada Selasa ke-{idx} belum dipilih dari Data Pendamping."
            )

        if kategori == "reguler" and item.get("subkategori") not in ("pt", "dk"):
            kesalahan.append(
                f"Pendamping reguler pada Selasa ke-{idx} belum memiliki klasifikasi Pt/Dk."
            )

    # Slot kedua dan keempat wajib mewakili dua kelas berbeda.
    if len(tuesdays) >= 4:
        item2 = jadwal.get(tuesdays[1])
        item4 = jadwal.get(tuesdays[3])
        sub2 = item2.get("subkategori") if item2 else None
        sub4 = item4.get("subkategori") if item4 else None
        if sub2 not in ("pt", "dk") or sub4 not in ("pt", "dk") or {sub2, sub4} != {"pt", "dk"}:
            kesalahan.append(
                "Selasa kedua dan keempat harus terdiri dari satu Pt dan satu Dk."
            )

    jumlah_tamu = sum(
        1 for tanggal in tuesdays
        if jadwal.get(tanggal) is not None
        and jadwal[tanggal].get("kategori") == "tamu"
    )
    if jumlah_tamu != 1:
        kesalahan.append("Jadwal harus memiliki tepat satu Pdt. Tamu, yaitu pada Selasa ketiga.")

    return {
        "valid": len(kesalahan) == 0,
        "kesalahan": kesalahan,
        "peringatan": peringatan
    }
