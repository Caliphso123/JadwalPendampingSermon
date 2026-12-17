
import calendar
from datetime import date
import customtkinter as ctk
from tkinter import messagebox

from database import (
    get_active_pendamping,
    get_unavailable_dates,
    set_unavailability
)


class KetersediaanPage(ctk.CTkFrame):

    COLORS = {
        "background": "#F4F6FA",
        "white": "#FFFFFF",
        "text": "#202B3C",
        "secondary": "#8490A2",
        "border": "#E8ECF2",
        "primary": "#3269B1",
        "success": "#21865B",
        "danger": "#C94C4C"
    }

    MONTHS = [
        "Januari", "Februari", "Maret", "April",
        "Mei", "Juni", "Juli", "Agustus",
        "September", "Oktober", "November", "Desember"
    ]

    def __init__(self, parent):
        super().__init__(
            parent,
            fg_color="transparent"
        )

        self.pack(fill="both", expand=True)

        today = date.today()

        self.selected_month = ctk.StringVar(
            value=self.MONTHS[today.month - 1]
        )

        self.selected_year = ctk.StringVar(
            value=str(today.year)
        )

        self.create_header()
        self.create_filter()
        self.create_table()

        self.load_data()

    def create_header(self):

        header = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )

        header.pack(fill="x", pady=(0, 20))

        ctk.CTkLabel(
            header,
            text="Ketersediaan Pendamping",
            font=("Arial", 23, "bold"),
            text_color=self.COLORS["text"]
        ).pack(anchor="w")

        ctk.CTkLabel(
            header,
            text=(
                "Atur tanggal Selasa ketika pendamping "
                "tidak dapat mengikuti pelayanan sermon."
            ),
            font=("Arial", 12),
            text_color=self.COLORS["secondary"]
        ).pack(anchor="w", pady=(6, 0))

    def create_filter(self):

        filter_card = ctk.CTkFrame(
            self,
            fg_color=self.COLORS["white"],
            corner_radius=12,
            border_width=1,
            border_color=self.COLORS["border"]
        )

        filter_card.pack(fill="x", pady=(0, 18))

        filter_card.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(
            filter_card,
            text="Pilih Periode",
            font=("Arial", 13, "bold"),
            text_color=self.COLORS["text"]
        ).grid(
            row=0,
            column=0,
            padx=20,
            pady=18,
            sticky="w"
        )

        month_menu = ctk.CTkOptionMenu(
            filter_card,
            values=self.MONTHS,
            variable=self.selected_month,
            width=150,
            height=36,
            command=lambda value: self.load_data()
        )

        month_menu.grid(
            row=0,
            column=1,
            padx=8,
            pady=18,
            sticky="w"
        )

        current_year = date.today().year

        year_menu = ctk.CTkOptionMenu(
            filter_card,
            values=[
                str(year)
                for year in range(current_year - 2, current_year + 6)
            ],
            variable=self.selected_year,
            width=110,
            height=36,
            command=lambda value: self.load_data()
        )

        year_menu.grid(
            row=0,
            column=2,
            padx=(8, 20),
            pady=18,
            sticky="w"
        )

    def create_table(self):

        self.table_card = ctk.CTkFrame(
            self,
            fg_color=self.COLORS["white"],
            corner_radius=12,
            border_width=1,
            border_color=self.COLORS["border"]
        )

        self.table_card.pack(
            fill="both",
            expand=True
        )

        ctk.CTkLabel(
            self.table_card,
            text="Daftar Ketersediaan",
            font=("Arial", 16, "bold"),
            text_color=self.COLORS["text"]
        ).pack(
            anchor="w",
            padx=20,
            pady=(20, 5)
        )

        ctk.CTkLabel(
            self.table_card,
            text="Centang tanggal jika pendamping tidak tersedia.",
            font=("Arial", 11),
            text_color=self.COLORS["secondary"]
        ).pack(
            anchor="w",
            padx=20,
            pady=(0, 15)
        )

        self.table = ctk.CTkScrollableFrame(
            self.table_card,
            fg_color="transparent"
        )

        self.table.pack(
            fill="both",
            expand=True,
            padx=15,
            pady=(0, 15)
        )

    def get_tuesdays(self, month, year):

        month_calendar = calendar.monthcalendar(
            year,
            month
        )

        tuesdays = []

        for week in month_calendar:
            tuesday = week[calendar.TUESDAY]

            if tuesday != 0:
                tuesdays.append(tuesday)

        return tuesdays

    def load_data(self):

        # Bersihkan isi tabel sebelumnya
        for widget in self.table.winfo_children():
            widget.destroy()

        month = self.MONTHS.index(
            self.selected_month.get()
        ) + 1

        year = int(self.selected_year.get())

        tuesdays = self.get_tuesdays(month, year)

        pendamping_list = get_active_pendamping()

        unavailable_data = get_unavailable_dates(
            month,
            year
        )

        unavailable_set = {
            (row["pendamping_id"], row["tanggal"])
            for row in unavailable_data
        }

        # Header tabel
        self.table.grid_columnconfigure(
            0,
            minsize=220,
            weight=1
        )

        ctk.CTkLabel(
            self.table,
            text="NAMA PENDAMPING",
            font=("Arial", 11, "bold"),
            text_color=self.COLORS["secondary"],
            anchor="w"
        ).grid(
            row=0,
            column=0,
            padx=12,
            pady=15,
            sticky="w"
        )

        for index, day in enumerate(tuesdays):

            tanggal = f"{year}-{month:02d}-{day:02d}"

            ctk.CTkLabel(
                self.table,
                text=f"Selasa\n{day}",
                font=("Arial", 11, "bold"),
                text_color=self.COLORS["text"],
                justify="center",
                width=75
            ).grid(
                row=0,
                column=index + 1,
                padx=4,
                pady=10
            )

        # Garis pemisah
        ctk.CTkFrame(
            self.table,
            height=1,
            fg_color=self.COLORS["border"]
        ).grid(
            row=1,
            column=0,
            columnspan=len(tuesdays) + 1,
            sticky="ew",
            pady=(0, 5)
        )

        if not pendamping_list:

            ctk.CTkLabel(
                self.table,
                text="Belum ada pendamping aktif.",
                font=("Arial", 12),
                text_color=self.COLORS["secondary"]
            ).grid(
                row=2,
                column=0,
                columnspan=len(tuesdays) + 1,
                pady=35
            )

            return

        # Baris setiap pendamping
        for row_index, pendamping in enumerate(
            pendamping_list,
            start=2
        ):

            pendamping_id = pendamping["id"]

            ctk.CTkLabel(
                self.table,
                text=pendamping["nama"],
                font=("Arial", 12),
                text_color=self.COLORS["text"],
                anchor="w"
            ).grid(
                row=row_index,
                column=0,
                padx=12,
                pady=13,
                sticky="w"
            )

            for col_index, day in enumerate(tuesdays):

                tanggal = f"{year}-{month:02d}-{day:02d}"

                is_unavailable = (
                    pendamping_id,
                    tanggal
                ) in unavailable_set

                checkbox = ctk.CTkCheckBox(
                    self.table,
                    text="",
                    width=20,
                    checkbox_width=20,
                    checkbox_height=20,
                    fg_color=self.COLORS["primary"],
                    hover_color="#244F89",
                    border_color=self.COLORS["secondary"],
                    command=lambda
                        cb=None,
                        pid=pendamping_id,
                        tgl=tanggal: self.save_availability(
                            checkbox=cb,
                            pendamping_id=pid,
                            tanggal=tgl
                        )
                )

                # Simpan referensi checkbox untuk callback
                checkbox.configure(
                    command=lambda
                        cb=checkbox,
                        pid=pendamping_id,
                        tgl=tanggal: self.save_availability(
                            checkbox=cb,
                            pendamping_id=pid,
                            tanggal=tgl
                        )
                )

                if is_unavailable:
                    checkbox.select()

                checkbox.grid(
                    row=row_index,
                    column=col_index + 1,
                    padx=25,
                    pady=10
                )

    def save_availability(
        self,
        checkbox,
        pendamping_id,
        tanggal
    ):

        unavailable = checkbox.get() == 1

        try:

            set_unavailability(
                pendamping_id,
                tanggal,
                unavailable
            )

        except Exception as error:

            # Kembalikan checkbox jika penyimpanan gagal
            if unavailable:
                checkbox.deselect()
            else:
                checkbox.select()

            messagebox.showerror(
                "Gagal Menyimpan",
                f"Ketersediaan gagal disimpan.\n\n{error}"
            )

            return
