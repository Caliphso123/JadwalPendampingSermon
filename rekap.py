
import calendar
from datetime import datetime
import customtkinter as ctk
from tkinter import messagebox

from database import (
    get_all_jadwal,
    get_detail_jadwal
)


class RekapPage(ctk.CTkFrame):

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

    def __init__(self, parent):
        super().__init__(parent, fg_color="transparent")

        self.pack(fill="both", expand=True)

        self.create_summary()
        self.create_rekap_area()

        self.load_rekap()

    # ==================================================
    # RINGKASAN
    # ==================================================

    def create_summary(self):

        summary_frame = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )

        summary_frame.pack(
            fill="x",
            pady=(0, 18)
        )

        summary_frame.grid_columnconfigure(
            (0, 1, 2),
            weight=1
        )

        self.total_label = self.create_stat_card(
            summary_frame,
            0,
            "TOTAL JADWAL",
            "0",
            self.COLORS["primary"]
        )

        self.final_label = self.create_stat_card(
            summary_frame,
            1,
            "JADWAL FINAL",
            "0",
            self.COLORS["success"]
        )

        self.draft_label = self.create_stat_card(
            summary_frame,
            2,
            "JADWAL DRAFT",
            "0",
            self.COLORS["warning"]
        )

    def create_stat_card(
        self,
        parent,
        column,
        title,
        value,
        color
    ):

        card = ctk.CTkFrame(
            parent,
            fg_color=self.COLORS["white"],
            corner_radius=12,
            border_width=1,
            border_color=self.COLORS["border"]
        )

        card.grid(
            row=0,
            column=column,
            sticky="ew",
            padx=(0 if column == 0 else 6, 0 if column == 2 else 6)
        )

        ctk.CTkLabel(
            card,
            text=title,
            font=("Arial", 10, "bold"),
            text_color=self.COLORS["secondary"]
        ).pack(
            anchor="w",
            padx=16,
            pady=(15, 5)
        )

        value_label = ctk.CTkLabel(
            card,
            text=value,
            font=("Arial", 24, "bold"),
            text_color=color
        )

        value_label.pack(
            anchor="w",
            padx=16,
            pady=(0, 15)
        )

        return value_label

    # ==================================================
    # AREA REKAP
    # ==================================================

    def create_rekap_area(self):

        self.rekap_card = ctk.CTkFrame(
            self,
            fg_color=self.COLORS["white"],
            corner_radius=12,
            border_width=1,
            border_color=self.COLORS["border"]
        )

        self.rekap_card.pack(
            fill="both",
            expand=True
        )

        self.rekap_card.grid_columnconfigure(0, weight=1)
        self.rekap_card.grid_rowconfigure(1, weight=1)

        # Header
        header = ctk.CTkFrame(
            self.rekap_card,
            fg_color="transparent"
        )

        header.grid(
            row=0,
            column=0,
            sticky="ew",
            padx=20,
            pady=18
        )

        ctk.CTkLabel(
            header,
            text="Riwayat Jadwal Pelayanan",
            font=("Arial", 17, "bold"),
            text_color=self.COLORS["text"]
        ).pack(side="left")

        ctk.CTkButton(
            header,
            text="Refresh",
            width=90,
            height=32,
            fg_color="#EAF1FA",
            hover_color="#D8E5F5",
            text_color=self.COLORS["primary"],
            command=self.load_rekap
        ).pack(side="right")

        separator = ctk.CTkFrame(
            self.rekap_card,
            height=1,
            fg_color=self.COLORS["border"]
        )

        separator.grid(
            row=0,
            column=0,
            sticky="sew"
        )

        self.table_frame = ctk.CTkScrollableFrame(
            self.rekap_card,
            fg_color="transparent"
        )

        self.table_frame.grid(
            row=1,
            column=0,
            sticky="nsew",
            padx=15,
            pady=12
        )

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
    # MEMUAT DATA REKAP
    # ==================================================

    def load_rekap(self):

        for widget in self.table_frame.winfo_children():
            widget.destroy()

        jadwal_list = get_all_jadwal()

        total_jadwal = len(jadwal_list)

        total_final = sum(
            1 for jadwal in jadwal_list
            if jadwal["status"] == "final"
        )

        total_draft = sum(
            1 for jadwal in jadwal_list
            if jadwal["status"] == "draft"
        )

        self.total_label.configure(
            text=str(total_jadwal)
        )

        self.final_label.configure(
            text=str(total_final)
        )

        self.draft_label.configure(
            text=str(total_draft)
        )

        if not jadwal_list:

            ctk.CTkLabel(
                self.table_frame,
                text="Belum ada riwayat jadwal.",
                font=("Arial", 13),
                text_color=self.COLORS["secondary"]
            ).pack(
                pady=50
            )

            return

        # Header tabel
        header = ctk.CTkFrame(
            self.table_frame,
            fg_color="#F4F6FA",
            corner_radius=8
        )

        header.pack(
            fill="x",
            pady=(0, 8)
        )

        columns = [
            "NO",
            "PERIODE",
            "JUMLAH TERISI",
            "JUMLAH KOSONG",
            "STATUS",
            "AKSI"
        ]

        for index, title in enumerate(columns):

            header.grid_columnconfigure(
                index,
                weight=1
            )

            ctk.CTkLabel(
                header,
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
        for index, jadwal in enumerate(
            jadwal_list,
            start=1
        ):

            details = get_detail_jadwal(jadwal["id"])

            total_hari = len([
                day
                for day in range(
                    1,
                    calendar.monthrange(
                        jadwal["tahun"],
                        jadwal["bulan"]
                    )[1] + 1
                )
                if datetime(
                    jadwal["tahun"],
                    jadwal["bulan"],
                    day
                ).weekday() == 1
            ])

            terisi = len(details)
            kosong = max(total_hari - terisi, 0)

            row = ctk.CTkFrame(
                self.table_frame,
                fg_color=(
                    "#FFFFFF" if index % 2 else "#F9FAFC"
                ),
                corner_radius=8
            )

            row.pack(
                fill="x",
                pady=2
            )

            for column in range(len(columns)):
                row.grid_columnconfigure(
                    column,
                    weight=1
                )

            values = [
                str(index),
                f"{self.MONTHS[jadwal['bulan'] - 1]} {jadwal['tahun']}",
                str(terisi),
                str(kosong)
            ]

            for column, value in enumerate(values):

                ctk.CTkLabel(
                    row,
                    text=value,
                    font=("Arial", 11),
                    text_color=self.COLORS["text"]
                ).grid(
                    row=0,
                    column=column,
                    sticky="w",
                    padx=8,
                    pady=15
                )

            # Status
            is_final = jadwal["status"] == "final"

            ctk.CTkLabel(
                row,
                text="FINAL" if is_final else "DRAFT",
                font=("Arial", 10, "bold"),
                text_color=(
                    self.COLORS["success"]
                    if is_final
                    else self.COLORS["warning"]
                )
            ).grid(
                row=0,
                column=4,
                sticky="w",
                padx=8,
                pady=15
            )

            # Tombol detail
            ctk.CTkButton(
                row,
                text="Detail",
                width=65,
                height=29,
                corner_radius=6,
                fg_color="#EAF1FA",
                hover_color="#D8E5F5",
                text_color=self.COLORS["primary"],
                command=lambda item=jadwal: self.show_detail(item)
            ).grid(
                row=0,
                column=5,
                padx=5,
                pady=10
            )

    # ==================================================
    # DETAIL REKAP
    # ==================================================

    def show_detail(self, jadwal):

        dialog = ctk.CTkToplevel(self)

        bulan = jadwal["bulan"]
        tahun = jadwal["tahun"]

        dialog.title("Detail Rekap Jadwal")
        dialog.geometry("850x570")
        dialog.minsize(700, 450)
        dialog.configure(
            fg_color=self.COLORS["background"]
        )

        dialog.transient(self.winfo_toplevel())

        dialog.update_idletasks()

        x = (
            dialog.winfo_screenwidth() // 2
            - dialog.winfo_width() // 2
        )

        y = (
            dialog.winfo_screenheight() // 2
            - dialog.winfo_height() // 2
        )

        dialog.geometry(f"+{x}+{y}")

        details = get_detail_jadwal(jadwal["id"])

        detail_map = {
            item["tanggal"]: item
            for item in details
        }

        # Header
        header = ctk.CTkFrame(
            dialog,
            fg_color=self.COLORS["white"],
            corner_radius=12
        )

        header.pack(
            fill="x",
            padx=18,
            pady=(18, 10)
        )

        ctk.CTkLabel(
            header,
            text=(
                f"Jadwal {self.MONTHS[bulan - 1]} {tahun}"
            ),
            font=("Arial", 19, "bold"),
            text_color=self.COLORS["text"]
        ).pack(
            anchor="w",
            padx=18,
            pady=(15, 5)
        )

        ctk.CTkLabel(
            header,
            text=(
                "Status: "
                + jadwal["status"].upper()
            ),
            font=("Arial", 11, "bold"),
            text_color=(
                self.COLORS["success"]
                if jadwal["status"] == "final"
                else self.COLORS["warning"]
            )
        ).pack(
            anchor="w",
            padx=18,
            pady=(0, 15)
        )

        # Tabel detail
        table = ctk.CTkFrame(
            dialog,
            fg_color=self.COLORS["white"],
            corner_radius=12
        )

        table.pack(
            fill="both",
            expand=True,
            padx=18,
            pady=(0, 18)
        )

        scroll = ctk.CTkScrollableFrame(
            table,
            fg_color="transparent"
        )

        scroll.pack(
            fill="both",
            expand=True,
            padx=12,
            pady=12
        )

        columns = [
            "NO",
            "TANGGAL",
            "NAMA PENDAMPING",
            "KATEGORI",
            "STATUS"
        ]

        header_row = ctk.CTkFrame(
            scroll,
            fg_color="#F4F6FA",
            corner_radius=8
        )

        header_row.pack(
            fill="x",
            pady=(0, 8)
        )

        for column, title in enumerate(columns):

            header_row.grid_columnconfigure(
                column,
                weight=1
            )

            ctk.CTkLabel(
                header_row,
                text=title,
                font=("Arial", 10, "bold"),
                text_color=self.COLORS["secondary"]
            ).grid(
                row=0,
                column=column,
                sticky="w",
                padx=8,
                pady=12
            )

        # Seluruh hari Selasa
        total_days = calendar.monthrange(
            tahun,
            bulan
        )[1]

        tuesdays = [
            datetime(tahun, bulan, day)
            for day in range(1, total_days + 1)
            if datetime(tahun, bulan, day).weekday() == 1
        ]

        for index, tanggal in enumerate(
            tuesdays,
            start=1
        ):

            tanggal_string = tanggal.strftime("%Y-%m-%d")
            detail = detail_map.get(tanggal_string)

            if detail:

                nama = self.format_nama_pendamping(detail)

                kategori = self.CATEGORY_LABELS.get(
                    detail["kategori"],
                    detail["kategori"]
                )

                status = (
                    "Manual"
                    if detail["dikunci_manual"]
                    else "Otomatis"
                )

                status_color = (
                    self.COLORS["primary"]
                    if detail["dikunci_manual"]
                    else self.COLORS["secondary"]
                )

            else:

                nama = "Belum dijadwalkan"
                kategori = "-"
                status = "Kosong"
                status_color = self.COLORS["danger"]

            row = ctk.CTkFrame(
                scroll,
                fg_color=(
                    "#FFFFFF" if index % 2 else "#F9FAFC"
                ),
                corner_radius=8
            )

            row.pack(
                fill="x",
                pady=2
            )

            for column in range(len(columns)):
                row.grid_columnconfigure(
                    column,
                    weight=1
                )

            values = [
                str(index),
                tanggal.strftime(
                    "%d %B %Y"
                ),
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
                        status_color
                        if column == 4
                        else self.COLORS["text"]
                    )
                ).grid(
                    row=0,
                    column=column,
                    sticky="w",
                    padx=8,
                    pady=14
                )
