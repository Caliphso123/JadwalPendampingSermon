
import calendar
from datetime import datetime
import customtkinter as ctk
from tkinter import messagebox

from database import (
    get_jadwal,
    get_or_create_jadwal,
    get_detail_jadwal,
    get_all_pendamping,
    update_detail_jadwal,
    simpan_hasil_generator,
    update_status_jadwal
)

from generator import (
    rencanakan_jadwal_bulanan,
    validasi_jadwal_bulanan
)

class JadwalPage(ctk.CTkFrame):

    COLORS = {
        "white": "#FFFFFF",
        "text": "#202B3C",
        "secondary": "#8490A2",
        "border": "#E8ECF2",
        "primary": "#3269B1",
        "background": "#F4F6FA",
        "success": "#21865B",
        "warning": "#C58A2A",
        "danger": "#C94C4C",
    }

    MONTHS = [
        "Januari", "Februari", "Maret", "April",
        "Mei", "Juni", "Juli", "Agustus",
        "September", "Oktober", "November", "Desember"
    ]

    CATEGORY_LABELS = {
        "reguler": "Pendamping Reguler",
        "runggun": "Pdt. Runggun",
        "tamu": "Pdt. Tamu"
    }

    CATEGORY_OPTIONS = [
        "Pendamping Reguler",
        "Pdt. Runggun",
        "Pdt. Tamu"
    ]

    CATEGORY_VALUES = {
        "Pendamping Reguler": "reguler",
        "Pdt. Runggun": "runggun",
        "Pdt. Tamu": "tamu"
    }

    def __init__(self, parent):
        super().__init__(parent, fg_color="transparent")

        self.current_month = datetime.now().month
        self.current_year = datetime.now().year
        self.preview_result = None
        self.preview_month = None
        self.preview_year = None

        self.pack(fill="both", expand=True)

        self.create_filter()
        self.create_schedule_area()

        self.load_schedule()

    # ==================================================
    # FILTER BULAN DAN TAHUN
    # ==================================================

    
    def create_filter(self):

        filter_card = ctk.CTkFrame(
            self,
            fg_color=self.COLORS["white"],
            corner_radius=12,
            border_width=1,
            border_color=self.COLORS["border"]
        )

        filter_card.pack(fill="x", pady=(0, 18))

        ctk.CTkLabel(
            filter_card,
            text="Periode Jadwal",
            font=("Arial", 14, "bold"),
            text_color=self.COLORS["text"]
        ).pack(anchor="w", padx=20, pady=(18, 10))

        control_frame = ctk.CTkFrame(
            filter_card,
            fg_color="transparent"
        )

        control_frame.pack(
            fill="x",
            padx=20,
            pady=(0, 18)
        )

        # Dropdown bulan
        self.month_var = ctk.StringVar(
            value=self.MONTHS[self.current_month - 1]
        )

        self.month_menu = ctk.CTkOptionMenu(
            control_frame,
            values=self.MONTHS,
            variable=self.month_var,
            width=160,
            height=38,
            fg_color=self.COLORS["primary"],
            button_color="#28558F",
            button_hover_color="#214777",
            command=lambda _: self.load_schedule()
        )

        self.month_menu.pack(side="left", padx=(0, 12))

        # Dropdown tahun: current year -2 sampai +2
        self.year_options = [
            str(year)
            for year in range(
                datetime.now().year - 2,
                datetime.now().year + 3
            )
        ]

        self.year_var = ctk.StringVar(
            value=str(self.current_year)
        )

        self.year_menu = ctk.CTkOptionMenu(
            control_frame,
            values=self.year_options,
            variable=self.year_var,
            width=110,
            height=38,
            fg_color=self.COLORS["primary"],
            button_color="#28558F",
            button_hover_color="#214777",
            command=lambda _: self.load_schedule()
        )

        self.year_menu.pack(side="left", padx=(0, 12))



    # ==================================================
    # AREA JADWAL
    # ==================================================

    
    def create_schedule_area(self):

        self.schedule_card = ctk.CTkFrame(
            self,
            fg_color=self.COLORS["white"],
            corner_radius=12,
            border_width=1,
            border_color=self.COLORS["border"]
        )

        self.schedule_card.pack(
            fill="both",
            expand=True
        )

        # Atur pembagian baris kartu
        self.schedule_card.grid_columnconfigure(0, weight=1)
        self.schedule_card.grid_rowconfigure(2, weight=1)

        # HEADER
        header = ctk.CTkFrame(
            self.schedule_card,
            fg_color="transparent"
        )

        header.grid(
            row=0,
            column=0,
            sticky="ew",
            padx=20,
            pady=(18, 12)
        )

        self.period_label = ctk.CTkLabel(
            header,
            text="Jadwal Pelayanan",
            font=("Arial", 17, "bold"),
            text_color=self.COLORS["text"]
        )

        self.period_label.pack(side="left")

        self.status_label = ctk.CTkLabel(
            header,
            text="Belum dibuat",
            font=("Arial", 11, "bold"),
            text_color=self.COLORS["secondary"]
        )

        self.status_label.pack(side="right")

        # GARIS PEMISAH
        separator = ctk.CTkFrame(
            self.schedule_card,
            height=1,
            fg_color=self.COLORS["border"]
        )

        separator.grid(
            row=1,
            column=0,
            sticky="ew"
        )

        # TABEL JADWAL
        self.table_frame = ctk.CTkScrollableFrame(
            self.schedule_card,
            fg_color="transparent"
        )

        self.table_frame.grid(
            row=2,
            column=0,
            sticky="nsew",
            padx=15,
            pady=12
        )

        # FOOTER
        footer = ctk.CTkFrame(
            self.schedule_card,
            fg_color="transparent"
        )

        footer.grid(
            row=3,
            column=0,
            sticky="ew",
            padx=20,
            pady=(5, 18)
        )

        self.save_button = ctk.CTkButton(
            footer,
            text="Simpan Jadwal",
            height=38,
            width=130,
            state="disabled",
            fg_color="#21865B",
            hover_color="#176B47",
            command=self.save_generated_schedule
        )

        self.save_button.pack(
            side="right",
            padx=(10, 0)
        )

        self.generate_button = ctk.CTkButton(
            footer,
            text="Generate Jadwal",
            height=38,
            width=145,
            fg_color=self.COLORS["primary"],
            hover_color="#28558F",
            command=self.generate_schedule
        )

        self.generate_button.pack(side="right")

        self.finalize_button = ctk.CTkButton(
            footer,
            text="Finalisasi Jadwal",
            height=38,
            width=145,
            state="disabled",
            fg_color=self.COLORS["success"],
            hover_color="#176B47",
            command=self.finalize_schedule
        )

        self.finalize_button.pack(
            side="right",
            padx=(0, 10)
        )



    # ==================================================
    # MENGAMBIL SELURUH HARI SELASA
    # ==================================================

    def get_tuesdays(self, month, year):

        total_days = calendar.monthrange(year, month)[1]

        tuesdays = []

        for day in range(1, total_days + 1):

            tanggal = datetime(year, month, day)

            if tanggal.weekday() == 1:
                tuesdays.append(tanggal)

        return tuesdays

    def format_nama_pendamping(self, detail):
        if not detail:
            return "Belum dijadwalkan"

        nama = detail["nama_pendamping"]
        if detail["kategori"] == "reguler":
            try:
                subkategori = (detail["subkategori"] or "").lower()
            except (KeyError, IndexError):
                subkategori = ""
            awalan = {"pt": "Pt.", "dk": "Dk."}.get(subkategori)
            if awalan and not nama.casefold().startswith(
                (awalan + " ").casefold()
            ):
                return f"{awalan} {nama}"
        return nama

    # ==================================================
    # MEMUAT JADWAL
    # ==================================================

    def load_schedule(self):

        try:
            month = self.MONTHS.index(
                self.month_var.get()
            ) + 1

            year = int(self.year_var.get().strip())

            if year < 2000 or year > 2100:
                raise ValueError

        except ValueError:
            messagebox.showerror(
                "Input Tidak Valid",
                "Masukkan tahun antara 2000 sampai 2100."
            )
            return

        self.current_month = month
        self.current_year = year
        self.preview_result = None
        self.preview_month = None
        self.preview_year = None

        if hasattr(self, "save_button"):
            self.save_button.configure(state="disabled")

        self.period_label.configure(
            text=f"Jadwal {self.MONTHS[month - 1]} {year}"
        )

        for widget in self.table_frame.winfo_children():
            widget.destroy()

        jadwal = get_jadwal(month, year)

        self.current_jadwal_id = (
            jadwal["id"] if jadwal else None
        )

        # Atur tombol berdasarkan status jadwal
        # Atur tombol berdasarkan status jadwal
        if jadwal and jadwal["status"] == "final":

            self.generate_button.configure(state="disabled")
            self.save_button.configure(state="disabled")
            self.finalize_button.configure(state="disabled")

        elif jadwal:

            self.generate_button.configure(state="normal")
            self.finalize_button.configure(state="normal")

        else:

            self.generate_button.configure(state="normal")
            self.finalize_button.configure(state="disabled")

        detail_jadwal = []

        if jadwal:
            detail_jadwal = get_detail_jadwal(jadwal["id"])

            if jadwal["status"] == "final":
                self.status_label.configure(
                    text="FINAL",
                    text_color=self.COLORS["success"]
                )
            else:
                self.status_label.configure(
                    text="DRAFT",
                    text_color=self.COLORS["warning"]
                )

        else:
            self.status_label.configure(
                text="BELUM DIBUAT",
                text_color=self.COLORS["secondary"]
            )

        detail_map = {
            item["tanggal"]: item
            for item in detail_jadwal
        }

        # Header tabel
        header_frame = ctk.CTkFrame(
            self.table_frame,
            fg_color="#F4F6FA",
            corner_radius=8
        )

        header_frame.pack(fill="x", pady=(0, 8))

        columns = [
            "NO",
            "TANGGAL",
            "NAMA PENDAMPING",
            "KATEGORI",
            "STATUS",
            "AKSI"
        ]

        for index, title in enumerate(columns):

            header_frame.grid_columnconfigure(
                index,
                weight=1
            )

            ctk.CTkLabel(
                header_frame,
                text=title,
                font=("Arial", 10, "bold"),
                text_color=self.COLORS["secondary"]
            ).grid(
                row=0,
                column=index,
                sticky="w",
                padx=8,
                pady=13
            )

        # Isi tabel
        tuesdays = self.get_tuesdays(month, year)

        for index, tanggal in enumerate(tuesdays, start=1):

            tanggal_string = tanggal.strftime("%Y-%m-%d")

            detail = detail_map.get(tanggal_string)

            row = ctk.CTkFrame(
                self.table_frame,
                fg_color="#FFFFFF" if index % 2 else "#F9FAFC",
                corner_radius=8
            )

            row.pack(fill="x", pady=2)

            for column in range(len(columns)):
                row.grid_columnconfigure(column, weight=1)

            # Nomor
            ctk.CTkLabel(
                row,
                text=str(index),
                font=("Arial", 12),
                text_color=self.COLORS["text"]
            ).grid(
                row=0,
                column=0,
                sticky="w",
                padx=8,
                pady=15
            )

            # Tanggal
            ctk.CTkLabel(
                row,
                text=f"{tanggal.day:02d} {self.MONTHS[month - 1]} {year}",
                font=("Arial", 11),
                text_color=self.COLORS["text"]
            ).grid(
                row=0,
                column=1,
                sticky="w",
                padx=8,
                pady=15
            )

            # Nama
            nama = self.format_nama_pendamping(detail)

            ctk.CTkLabel(
                row,
                text=nama,
                font=("Arial", 11, "bold" if detail else "normal"),
                text_color=(
                    self.COLORS["text"]
                    if detail else self.COLORS["secondary"]
                )
            ).grid(
                row=0,
                column=2,
                sticky="w",
                padx=8,
                pady=15
            )

            # Kategori
            kategori = (
                self.CATEGORY_LABELS.get(
                    detail["kategori"],
                    detail["kategori"]
                )
                if detail else "-"
            )

            ctk.CTkLabel(
                row,
                text=kategori,
                font=("Arial", 10),
                text_color=self.COLORS["secondary"]
            ).grid(
                row=0,
                column=3,
                sticky="w",
                padx=8,
                pady=15
            )

            # Status
            status = (
                "Manual" if detail["dikunci_manual"]
                else "Otomatis"
            ) if detail else "Kosong"

            status_color = (
                self.COLORS["primary"]
                if detail and detail["dikunci_manual"]
                else self.COLORS["secondary"]
            )

            ctk.CTkLabel(
                row,
                text=status,
                font=("Arial", 10),
                text_color=status_color
            ).grid(
                row=0,
                column=4,
                sticky="w",
                padx=8,
                pady=15
            )

            # Tombol edit
            if detail:

                ctk.CTkButton(
                    row,
                    text="Edit",
                    width=55,
                    height=29,
                    corner_radius=6,
                    fg_color="#EAF1FA",
                    hover_color="#D8E5F5",
                    text_color=self.COLORS["primary"],
                    command=lambda item=detail: self.open_edit_dialog(item)
                ).grid(
                    row=0,
                    column=5,
                    padx=5,
                    pady=10
                )

            else:
                ctk.CTkLabel(
                    row,
                    text="-",
                    text_color=self.COLORS["secondary"]
                ).grid(
                    row=0,
                    column=5,
                    padx=8,
                    pady=15
                )


    # ==================================================
    # GENERATE JADWAL SEMENTARA
    # ==================================================

    
    
    def generate_schedule(self):

        try:
            # Periksa kembali status jadwal di database
            jadwal = get_jadwal(
                self.current_month,
                self.current_year
            )

            if jadwal and jadwal["status"] == "final":
                self.generate_button.configure(state="disabled")
                self.save_button.configure(state="disabled")

                messagebox.showwarning(
                    "Jadwal Sudah Final",
                    "Jadwal yang sudah FINAL tidak dapat "
                    "digenerate ulang."
                )
                return

            detail_jadwal = (
                get_detail_jadwal(self.current_jadwal_id)
                if self.current_jadwal_id
                else []
            )

            hasil = rencanakan_jadwal_bulanan(
                self.current_month,
                self.current_year,
                detail_jadwal
            )

            tanggal_pelayanan = self.get_tuesdays(
                self.current_month,
                self.current_year
            )

            validasi = validasi_jadwal_bulanan(
                hasil,
                tanggal_pelayanan
            )

            self.preview_result = hasil
            self.preview_month = self.current_month
            self.preview_year = self.current_year
            self.finalize_button.configure(state="disabled")

            self.render_schedule_preview(hasil)

            if validasi["valid"]:
                self.save_button.configure(state="normal")

                messagebox.showinfo(
                    "Validasi Berhasil",
                    "Jadwal berhasil dibuat dan lolos validasi."
                )

            else:
                self.save_button.configure(state="disabled")

                pesan = "\n".join(
                    f"- {item}"
                    for item in validasi["kesalahan"]
                )

                messagebox.showwarning(
                    "Jadwal Belum Valid",
                    "Jadwal tidak dapat disimpan.\n\n" + pesan
                )

        except Exception as error:
            self.save_button.configure(state="disabled")

            messagebox.showerror(
                "Gagal Generate Jadwal",
                f"Terjadi kesalahan:\n\n{error}"
            )




    # ==================================================
    # MENAMPILKAN PREVIEW JADWAL
    # ==================================================

    def render_schedule_preview(self, hasil):

        for widget in self.table_frame.winfo_children():
            widget.destroy()

        bulan = hasil["bulan"]
        tahun = hasil["tahun"]
        jadwal_hasil = hasil["jadwal"]

        self.period_label.configure(
            text=f"Pratinjau Jadwal {self.MONTHS[bulan - 1]} {tahun}"
        )

        self.status_label.configure(
            text="PRATINJAU",
            text_color=self.COLORS["primary"]
        )

        columns = [
            "NO",
            "TANGGAL",
            "NAMA PENDAMPING",
            "KATEGORI",
            "STATUS"
        ]

        header_frame = ctk.CTkFrame(
            self.table_frame,
            fg_color="#F4F6FA",
            corner_radius=8
        )

        header_frame.pack(fill="x", pady=(0, 8))

        for index, title in enumerate(columns):

            header_frame.grid_columnconfigure(
                index,
                weight=1
            )

            ctk.CTkLabel(
                header_frame,
                text=title,
                font=("Arial", 10, "bold"),
                text_color=self.COLORS["secondary"]
            ).grid(
                row=0,
                column=index,
                sticky="w",
                padx=8,
                pady=13
            )

        for index, (tanggal, detail) in enumerate(
            sorted(jadwal_hasil.items()),
            start=1
        ):

            row = ctk.CTkFrame(
                self.table_frame,
                fg_color="#FFFFFF" if index % 2 else "#F9FAFC",
                corner_radius=8
            )

            row.pack(fill="x", pady=2)

            for column in range(len(columns)):
                row.grid_columnconfigure(column, weight=1)

            tanggal_obj = datetime.strptime(
                tanggal,
                "%Y-%m-%d"
            )

            if detail is None:
                nama = "Belum dijadwalkan"
                kategori = "-"
                status = "Kosong"
                status_color = self.COLORS["danger"]

            else:
                nama = self.format_nama_pendamping(detail)

                kategori = self.CATEGORY_LABELS.get(
                    detail["kategori"],
                    detail["kategori"]
                )

                manual = detail.get("dikunci_manual", 0)

                status = "Manual" if manual else "Otomatis"

                status_color = (
                    self.COLORS["primary"]
                    if manual else self.COLORS["secondary"]
                )

            values = [
                str(index),
                f"{tanggal_obj.day:02d} {self.MONTHS[bulan - 1]} {tahun}",
                nama,
                kategori,
                status
            ]

            for column, value in enumerate(values):

                ctk.CTkLabel(
                    row,
                    text=value,
                    font=(
                        "Arial",
                        11,
                        "bold" if column == 2 else "normal"
                    ),
                    text_color=(
                        status_color if column == 4
                        else self.COLORS["text"]
                    )
                ).grid(
                    row=0,
                    column=column,
                    sticky="w",
                    padx=8,
                    pady=15
                )

        # Tampilkan peringatan generator jika ada
        peringatan = hasil.get("peringatan", [])

        if peringatan:

            warning_frame = ctk.CTkFrame(
                self.table_frame,
                fg_color="#FFF8E8",
                corner_radius=8
            )

            warning_frame.pack(
                fill="x",
                pady=(12, 5)
            )

            ctk.CTkLabel(
                warning_frame,
                text="PERHATIAN",
                font=("Arial", 11, "bold"),
                text_color=self.COLORS["warning"]
            ).pack(anchor="w", padx=12, pady=(10, 3))

            for pesan in peringatan:

                ctk.CTkLabel(
                    warning_frame,
                    text=f"• {pesan}",
                    font=("Arial", 10),
                    text_color=self.COLORS["text"],
                    wraplength=700,
                    justify="left"
                ).pack(anchor="w", padx=12, pady=3)

            ctk.CTkFrame(
                warning_frame,
                height=7,
                fg_color="transparent"
            ).pack()



    # ==================================================
    # MENYIMPAN HASIL GENERATOR
    # ==================================================

    
    def save_generated_schedule(self):

        if self.preview_result is None:
            messagebox.showwarning(
                "Belum Ada Jadwal",
                "Silakan generate jadwal terlebih dahulu."
            )
            return

        # Pastikan preview masih sesuai dengan periode yang dipilih
        if (
            self.preview_month != self.current_month
            or self.preview_year != self.current_year
        ):
            messagebox.showwarning(
                "Periode Berbeda",
                "Silakan generate ulang jadwal untuk periode ini."
            )
            return

        month = self.preview_month
        year = self.preview_year

        try:
            tanggal_pelayanan = self.get_tuesdays(month, year)

            validasi = validasi_jadwal_bulanan(
                self.preview_result,
                tanggal_pelayanan
            )

            if not validasi["valid"]:
                pesan = "\n".join(
                    f"- {item}"
                    for item in validasi["kesalahan"]
                )

                messagebox.showwarning(
                    "Jadwal Tidak Valid",
                    "Jadwal tidak dapat disimpan.\n\n" + pesan
                )
                return

            jadwal = get_jadwal(month, year)

            if jadwal and jadwal["status"] == "final":
                raise ValueError(
                    "Jadwal FINAL tidak boleh diubah oleh generator."
                )

            if jadwal is None:
                jadwal = get_or_create_jadwal(month, year)

            hasil_simpan = simpan_hasil_generator(
                jadwal["id"],
                self.preview_result["jadwal"]
            )

            self.preview_result = None
            self.preview_month = None
            self.preview_year = None

            self.save_button.configure(state="disabled")

            self.load_schedule()

            messagebox.showinfo(
                "Jadwal Berhasil Disimpan",
                (
                    "Jadwal berhasil disimpan sebagai DRAFT.\n\n"
                    f"Data otomatis dihapus: {hasil_simpan['dihapus']}\n"
                    f"Data baru ditambahkan: {hasil_simpan['ditambahkan']}\n"
                    f"Penugasan manual dipertahankan: "
                    f"{hasil_simpan['manual_dipertahankan']}"
                )
            )

        except Exception as error:
            messagebox.showerror(
                "Gagal Menyimpan",
                f"Terjadi kesalahan:\n\n{error}"
            )


        # ==================================================
# FINALISASI JADWAL
# ==================================================

    def finalize_schedule(self):

        try:
            # Pastikan jadwal sudah tersimpan
            if not self.current_jadwal_id:
                messagebox.showwarning(
                    "Jadwal Belum Tersimpan",
                    "Simpan jadwal terlebih dahulu sebelum finalisasi."
                )
                return

            jadwal = get_jadwal(
                self.current_month,
                self.current_year
            )

            if jadwal is None:
                raise ValueError("Jadwal tidak ditemukan.")

            if jadwal["status"] == "final":
                raise ValueError("Jadwal ini sudah berstatus FINAL.")

            # Ambil seluruh detail jadwal
            details = get_detail_jadwal(jadwal["id"])

            detail_map = {
                item["tanggal"]: item
                for item in details
            }

            tuesdays = self.get_tuesdays(
                self.current_month,
                self.current_year
            )

            if not tuesdays:
                raise ValueError("Tidak ditemukan tanggal pelayanan.")

            # Gunakan validator generator agar aturan pola Pt/Dk,
            # Pdt. Runggun, dan Pdt. Tamu sama dengan aturan database.
            hasil_validasi = {
                "jadwal": {
                    item["tanggal"]: dict(item)
                    for item in details
                },
                "kesalahan": [],
                "peringatan": []
            }

            validasi_pola = validasi_jadwal_bulanan(
                hasil_validasi,
                tuesdays
            )

            if not validasi_pola["valid"]:
                pesan = "\n".join(
                    f"- {item}"
                    for item in validasi_pola["kesalahan"]
                )
                raise ValueError(
                    "Jadwal belum memenuhi aturan pelayanan:\n\n" + pesan
                )

            # Periksa kelengkapan jadwal
            tanggal_kosong = []

            for tanggal in tuesdays:
                tanggal_string = tanggal.strftime("%Y-%m-%d")

                if tanggal_string not in detail_map:
                    tanggal_kosong.append(
                        tanggal.strftime("%d-%m-%Y")
                    )

            if tanggal_kosong:
                raise ValueError(
                    "Masih ada jadwal yang kosong:\n"
                    + "\n".join(tanggal_kosong)
                )

            # Periksa Selasa pertama
            tanggal_pertama = tuesdays[0].strftime("%Y-%m-%d")
            detail_pertama = detail_map[tanggal_pertama]

            if detail_pertama["kategori"] != "runggun":
                raise ValueError(
                    "Selasa pertama wajib diisi Pdt. Runggun."
                )

            # Periksa kategori seluruh jadwal
            for tanggal in tuesdays:

                tanggal_string = tanggal.strftime("%Y-%m-%d")
                detail = detail_map[tanggal_string]

                if detail["kategori"] not in (
                    "reguler", "runggun", "tamu"
                ):
                    raise ValueError(
                        f"Kategori tidak valid pada {tanggal_string}."
                    )

                if not detail["nama_pendamping"].strip():
                    raise ValueError(
                        f"Nama pendamping kosong pada {tanggal_string}."
                    )

            # Pdt. Runggun hanya boleh pada Selasa pertama
            for tanggal in tuesdays[1:]:

                tanggal_string = tanggal.strftime("%Y-%m-%d")
                detail = detail_map[tanggal_string]

                if detail["kategori"] == "runggun":
                    raise ValueError(
                        "Pdt. Runggun hanya boleh bertugas "
                        "pada Selasa pertama."
                    )

            # Harus ada tepat satu Pdt. Tamu
            jumlah_tamu = sum(
                1
                for tanggal in tuesdays[1:]
                if detail_map[
                    tanggal.strftime("%Y-%m-%d")
                ]["kategori"] == "tamu"
            )

            if jumlah_tamu != 1:
                raise ValueError(
                    "Jadwal harus memiliki tepat satu Pdt. Tamu "
                    "pada Selasa selain Selasa pertama."
                )

            # Konfirmasi pengguna
            konfirmasi = messagebox.askyesno(
                "Konfirmasi Finalisasi",
                (
                    f"Finalisasi jadwal "
                    f"{self.MONTHS[self.current_month - 1]} "
                    f"{self.current_year}?\n\n"
                    "Setelah difinalisasi:\n"
                    "• Jadwal tidak bisa digenerate ulang.\n"
                    "• Jadwal tetap bisa diedit manual.\n"
                    "• Perubahan manual tetap tercatat."
                )
            )

            if not konfirmasi:
                return

            # Ubah status menjadi FINAL
            update_status_jadwal(
                jadwal["id"],
                "final"
            )

            self.load_schedule()

            messagebox.showinfo(
                "Finalisasi Berhasil",
                "Jadwal berhasil difinalisasi."
            )

        except Exception as error:

            messagebox.showerror(
                "Gagal Finalisasi",
                str(error)
            )

    # ==================================================
    # MEMBUKA FORM EDIT
    # ==================================================

    
    def open_edit_dialog(self, detail):
        dialog = ctk.CTkToplevel(self)

        dialog.title("Edit Jadwal")
        dialog.geometry("440x460")
        dialog.resizable(False, False)
        dialog.configure(fg_color=self.COLORS["background"])

        dialog.transient(self.winfo_toplevel())
        dialog.grab_set()

        dialog.update_idletasks()

        x = dialog.winfo_screenwidth() // 2 - dialog.winfo_width() // 2
        y = dialog.winfo_screenheight() // 2 - dialog.winfo_height() // 2

        dialog.geometry(f"+{x}+{y}")

        form = ctk.CTkFrame(
            dialog,
            fg_color="white",
            corner_radius=12
        )
        form.pack(fill="both", expand=True, padx=20, pady=20)

        ctk.CTkLabel(
            form,
            text="Edit Jadwal Pelayanan",
            font=("Arial", 20, "bold"),
            text_color=self.COLORS["text"]
        ).pack(anchor="w", padx=20, pady=(20, 5))

        ctk.CTkLabel(
            form,
            text=f"Tanggal: {detail['tanggal']}",
            font=("Arial", 12),
            text_color="gray"
        ).pack(anchor="w", padx=20, pady=(0, 20))

        # Ambil seluruh data pendamping
        all_pendamping = get_all_pendamping()

        # Kategori awal
        kategori_awal = detail["kategori"]
        kategori_var = ctk.StringVar(
            value=self.CATEGORY_LABELS[kategori_wajib]
        )

        # Kategori mengikuti pola tetap berdasarkan urutan Selasa.
        tanggal = datetime.fromisoformat(
            detail["tanggal"]
        ).date()

        posisi_selasa = (tanggal.day - 1) // 7 + 1
        kategori_wajib = {
            1: "runggun",
            2: "reguler",
            3: "tamu",
            4: "reguler",
            5: "reguler"
        }.get(posisi_selasa)

        kategori_options = [
            label for label in self.CATEGORY_OPTIONS
            if self.CATEGORY_VALUES[label] == kategori_wajib
        ]

        # Kategori
        ctk.CTkLabel(
            form,
            text="Kategori Pendamping",
            font=("Arial", 12, "bold")
        ).pack(anchor="w", padx=20)

        category_menu = ctk.CTkOptionMenu(
            form,
            values=kategori_options,
            variable=kategori_var,
            width=360
        )
        category_menu.pack(padx=20, pady=(5, 15))

        # Area dropdown nama
        ctk.CTkLabel(
            form,
            text="Nama Pendamping",
            font=("Arial", 12, "bold")
        ).pack(anchor="w", padx=20)

        name_container = ctk.CTkFrame(
            form,
            fg_color="transparent"
        )
        name_container.pack(fill="x", padx=20, pady=(5, 5))

        selected_name_var = ctk.StringVar()
        name_entry = None

        
        def render_name_dropdown(*args):
            nonlocal name_entry

            for widget in name_container.winfo_children():
                widget.destroy()

            name_entry = None

            kategori = self.CATEGORY_VALUES[
                kategori_var.get()
            ]

            subkategori_wajib = None

            # Selasa kedua dan keempat harus berbeda kelas.
            if kategori == "reguler" and posisi_selasa in (2, 4):
                posisi_pasangan = 4 if posisi_selasa == 2 else 2

                if self.current_jadwal_id:
                    detail_lain = get_detail_jadwal(self.current_jadwal_id)
                    pasangan = next(
                        (
                            item for item in detail_lain
                            if (
                                (datetime.fromisoformat(item["tanggal"]).day - 1) // 7 + 1
                            ) == posisi_pasangan
                        ),
                        None
                    )

                    if pasangan:
                        try:
                            sub_pasangan = pasangan["subkategori"]
                        except (KeyError, IndexError):
                            sub_pasangan = None

                        if sub_pasangan in ("pt", "dk"):
                            subkategori_wajib = (
                                "dk" if sub_pasangan == "pt" else "pt"
                            )

            active_people = [
                person for person in all_pendamping
                if person["status"] == 1
                and person["kategori"] == kategori
                and (
                    subkategori_wajib is None
                    or person["subkategori"] == subkategori_wajib
                )
            ]

            active_people.sort(
                key=lambda person: person["nama"].casefold()
            )

            def format_person_name(person):
                if person["kategori"] == "reguler":
                    sub = (person["subkategori"] or "").lower()
                    prefix = {"pt": "Pt.", "dk": "Dk."}.get(sub)
                    if prefix:
                        return f"{prefix} {person['nama']}"
                return person["nama"]

            # Pdt. Tamu tetap bisa diisi manual
            if kategori == "tamu":
                name_entry = ctk.CTkEntry(
                    name_container,
                    height=38,
                    placeholder_text="Masukkan nama pendeta tamu"
                )
                name_entry.pack(fill="x")

                if detail["kategori"] == "tamu":
                    name_entry.insert(
                        0,
                        detail["nama_pendamping"]
                    )
                else:
                    name_entry.insert(0, "Pdt. Tamu")

                return

            # Jika tidak ada anggota aktif
            if not active_people:
                ctk.CTkLabel(
                    name_container,
                    text="Belum ada pendamping aktif pada kategori ini.",
                    text_color="red"
                ).pack(anchor="w")

                selected_name_var.set("")
                return

            names = [
                person["nama"] for person in active_people
            ]

            # Pertahankan pilihan lama jika masih sesuai kategori
            nama_awal = ""

            if detail["kategori"] == kategori:
                nama_awal = detail["nama_pendamping"]

            if nama_awal in names:
                selected_name_var.set(nama_awal)
            else:
                selected_name_var.set(names[0])

            # Tombol dropdown nama
            person_awal = next(
                (p for p in active_people if p["nama"] == selected_name_var.get()),
                active_people[0]
            )

            name_menu_button = ctk.CTkButton(
                name_container,
                text=format_person_name(person_awal),
                height=38,
                width=360,
                anchor="w",
                fg_color="#F0F3F8",
                hover_color="#E1E8F2",
                text_color=self.COLORS["text"],
                border_width=1,
                border_color=self.COLORS["border"]
            )

            name_menu_button.pack(fill="x")

            def open_name_dropdown():
                popup = ctk.CTkToplevel(dialog)

                popup.title("Pilih Pendamping")
                popup.resizable(False, False)
                popup.configure(
                    fg_color=self.COLORS["white"]
                )
                popup.transient(dialog)

                # Tinggi popup maksimal 240 pixel
                popup_height = min(
                    240,
                    65 + len(names) * 38
                )

                popup.geometry(
                    f"380x{popup_height}"
                )

                popup.update_idletasks()

                # Posisi popup tepat di bawah tombol dropdown
                x = name_menu_button.winfo_rootx()
                y = (
                    name_menu_button.winfo_rooty()
                    + name_menu_button.winfo_height()
                    + 5
                )

                popup.geometry(
                    f"380x{popup_height}+{x}+{y}"
                )

                ctk.CTkLabel(
                    popup,
                    text="Pilih Nama Pendamping",
                    font=("Arial", 13, "bold"),
                    text_color=self.COLORS["text"]
                ).pack(
                    anchor="w",
                    padx=12,
                    pady=(10, 5)
                )

                # Area daftar nama yang bisa di-scroll
                scroll_frame = ctk.CTkScrollableFrame(
                    popup,
                    width=350,
                    height=popup_height - 55,
                    fg_color="transparent"
                )

                scroll_frame.pack(
                    fill="both",
                    expand=True,
                    padx=8,
                    pady=(0, 8)
                )

                def select_name(person):
                    selected_name_var.set(person["nama"])

                    name_menu_button.configure(
                        text=format_person_name(person)
                    )

                    popup.destroy()

                for person in active_people:
                    nama = person["nama"]
                    ctk.CTkButton(
                        scroll_frame,
                        text=format_person_name(person),
                        anchor="w",
                        height=34,
                        fg_color=(
                            self.COLORS["primary"]
                            if nama == selected_name_var.get()
                            else "transparent"
                        ),
                        hover_color="#E1E8F2",
                        text_color=(
                            "white"
                            if nama == selected_name_var.get()
                            else self.COLORS["text"]
                        ),
                        command=lambda p=person: select_name(p)
                    ).pack(
                        fill="x",
                        pady=2
                    )

                popup.grab_set()

            name_menu_button.configure(
                command=open_name_dropdown
            )


        # Render awal
        render_name_dropdown()

        # Perbarui dropdown saat kategori berubah
        category_menu.configure(
            command=lambda pilihan: render_name_dropdown()
        )

        # Catatan
        ctk.CTkLabel(
            form,
            text="Nama pendamping mengikuti data aktif di database.\n"
                "Khusus Pdt. Tamu, nama dapat dimasukkan manual.",
            font=("Arial", 11),
            text_color="gray",
            justify="left"
        ).pack(anchor="w", padx=20, pady=(10, 15))

        # Tombol
        button_frame = ctk.CTkFrame(
            form,
            fg_color="transparent"
        )
        button_frame.pack(fill="x", padx=20, pady=(5, 20))

        def save_edit():
            kategori_label = kategori_var.get()
            kategori = self.CATEGORY_VALUES[kategori_label]

            if kategori == "tamu":
                nama = name_entry.get().strip()

                if not nama:
                    messagebox.showwarning(
                        "Validasi",
                        "Nama pendeta tamu tidak boleh kosong."
                    )
                    return

                matched_person = next(
                    (
                        person for person in all_pendamping
                        if person["status"] == 1
                        and person["kategori"] == "tamu"
                        and person["nama"].strip().casefold()
                        == nama.casefold()
                    ),
                    None
                )

                pendamping_id = (
                    matched_person["id"]
                    if matched_person else None
                )

            else:
                nama = selected_name_var.get().strip()

                if not nama:
                    messagebox.showwarning(
                        "Validasi",
                        "Pilih pendamping terlebih dahulu."
                    )
                    return

                matched_person = next(
                    (
                        person for person in all_pendamping
                        if person["status"] == 1
                        and person["kategori"] == kategori
                        and person["nama"] == nama
                    ),
                    None
                )

                if matched_person is None:
                    messagebox.showerror(
                        "Validasi",
                        "Pendamping tidak ditemukan dalam database."
                    )
                    return

                pendamping_id = matched_person["id"]

            try:
                update_detail_jadwal(
                    detail["id"],
                    pendamping_id,
                    nama,
                    kategori
                )

                messagebox.showinfo(
                    "Berhasil",
                    "Jadwal berhasil diperbarui."
                )

                dialog.destroy()
                self.load_schedule()

            except Exception as error:
                messagebox.showerror(
                    "Gagal Mengubah Jadwal",
                    str(error)
                )

        ctk.CTkButton(
            button_frame,
            text="Batal",
            width=100,
            fg_color="gray",
            hover_color="#666666",
            command=dialog.destroy
        ).pack(side="left")

        ctk.CTkButton(
            button_frame,
            text="Simpan Perubahan",
            width=160,
            command=save_edit
        ).pack(side="right")
