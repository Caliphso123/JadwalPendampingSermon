
import customtkinter as ctk
from tkinter import messagebox

from database import (
    get_all_pendamping,
    add_pendamping,
    update_pendamping,
    toggle_status
)


class PendampingPage(ctk.CTkFrame):

    COLORS = {
        "white": "#FFFFFF",
        "text": "#202B3C",
        "secondary": "#8490A2",
        "border": "#E8ECF2",
        "primary": "#3269B1",
        "success": "#21865B",
        "danger": "#C34A4A",
        "background": "#F4F6FA"
    }

    CATEGORIES = {
        "Pendamping Reguler": "reguler",
        "Pdt. Runggun": "runggun",
        "Pdt. Tamu": "tamu"
    }

    CATEGORY_LABELS = {
        "reguler": "Pendamping Reguler",
        "runggun": "Pdt. Runggun",
        "tamu": "Pdt. Tamu"
    }

    def __init__(self, parent):
        super().__init__(parent, fg_color="transparent")

        self.pack(fill="both", expand=True)

        self.search_value = ctk.StringVar()
        self.category_filter = ctk.StringVar(value="Semua Kategori")

        self.create_header()
        self.create_statistics()
        self.create_toolbar()
        self.create_table()

        self.load_data()

    # ==========================================
    # HEADER
    # ==========================================

    def create_header(self):

        self.header = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )

        self.header.pack(fill="x", pady=(0, 15))

        ctk.CTkLabel(
            self.header,
            text="Manajemen Data Pendamping",
            font=("Arial", 17, "bold"),
            text_color=self.COLORS["text"]
        ).pack(anchor="w")

        ctk.CTkLabel(
            self.header,
            text="Kelola pendamping berdasarkan kategori pelayanan.",
            font=("Arial", 12),
            text_color=self.COLORS["secondary"]
        ).pack(anchor="w", pady=(5, 0))

    # ==========================================
    # STATISTIK
    # ==========================================

    def create_statistics(self):

        self.stats_frame = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )

        self.stats_frame.pack(fill="x", pady=(0, 20))

        self.stats_frame.grid_columnconfigure((0, 1), weight=1)

        self.total_label = self.create_stat_card(
            0, "TOTAL PENDAMPING"
        )

        self.active_label = self.create_stat_card(
            1, "PENDAMPING AKTIF"
        )

    def create_stat_card(self, column, title):

        card = ctk.CTkFrame(
            self.stats_frame,
            fg_color=self.COLORS["white"],
            corner_radius=10,
            border_width=1,
            border_color=self.COLORS["border"]
        )

        card.grid(
            row=0,
            column=column,
            sticky="ew",
            padx=(0, 8) if column == 0 else (8, 0)
        )

        ctk.CTkLabel(
            card,
            text=title,
            font=("Arial", 10, "bold"),
            text_color=self.COLORS["secondary"]
        ).pack(anchor="w", padx=18, pady=(15, 5))

        value = ctk.CTkLabel(
            card,
            text="0",
            font=("Arial", 25, "bold"),
            text_color=self.COLORS["text"]
        )

        value.pack(anchor="w", padx=18, pady=(0, 15))

        return value

    # ==========================================
    # TOOLBAR
    # ==========================================

    def create_toolbar(self):

        toolbar = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )

        toolbar.pack(fill="x", pady=(0, 15))

        toolbar.grid_columnconfigure(0, weight=1)

        self.search_entry = ctk.CTkEntry(
            toolbar,
            placeholder_text="Cari nama pendamping...",
            placeholder_text_color="#8490A2",
            text_color="#202B3C",
            fg_color="#FFFFFF",
            height=40,
            width=250,
            corner_radius=8,
            border_color="#E8ECF2"
        )

        self.search_entry.grid(
            row=0,
            column=0,
            sticky="w",
            padx=(0, 10)
        )

        self.search_entry.bind(
            "<KeyRelease>",
            lambda event: self.load_data()
        )

        self.category_menu = ctk.CTkOptionMenu(
            toolbar,
            values=[
                "Semua Kategori",
                "Pendamping Reguler",
                "Pdt. Runggun",
                "Pdt. Tamu"
            ],
            variable=self.category_filter,
            width=175,
            height=40,
            corner_radius=8,
            fg_color="#FFFFFF",
            button_color="#E8ECF2",
            button_hover_color="#D7E0ED",
            text_color=self.COLORS["text"],
            dropdown_fg_color="#FFFFFF",
            dropdown_text_color=self.COLORS["text"],
            command=lambda value: self.load_data()
        )

        self.category_menu.grid(
            row=0,
            column=1,
            padx=(0, 10)
        )

        add_button = ctk.CTkButton(
            toolbar,
            text="+ Tambah Pendamping",
            height=40,
            corner_radius=8,
            fg_color=self.COLORS["primary"],
            hover_color="#28558F",
            font=("Arial", 12, "bold"),
            command=self.open_add_form
        )

        add_button.grid(row=0, column=2)

    # ==========================================
    # TABEL
    # ==========================================

    def create_table(self):

        self.table_container = ctk.CTkFrame(
            self,
            fg_color=self.COLORS["white"],
            corner_radius=10,
            border_width=1,
            border_color=self.COLORS["border"]
        )

        self.table_container.pack(fill="both", expand=True)

        self.table_header = ctk.CTkFrame(
            self.table_container,
            fg_color="#F8F9FC",
            corner_radius=0,
            height=45
        )

        self.table_header.pack(fill="x")

        self.table_header.grid_columnconfigure(1, weight=1)

        headers = [
            ("NO", 0, 55),
            ("NAMA PENDAMPING", 1, 200),
            ("KATEGORI", 2, 175),
            ("STATUS", 3, 100),
            ("AKSI", 4, 180)
        ]

        for title, column, width in headers:

            label = ctk.CTkLabel(
                self.table_header,
                text=title,
                font=("Arial", 10, "bold"),
                text_color=self.COLORS["secondary"]
            )

            label.grid(
                row=0,
                column=column,
                padx=12,
                pady=14,
                sticky="w"
            )

            if column != 1:
                self.table_header.grid_columnconfigure(
                    column,
                    minsize=width
                )

        self.table_body = ctk.CTkScrollableFrame(
            self.table_container,
            fg_color="transparent",
            corner_radius=0
        )

        self.table_body.pack(
            fill="both",
            expand=True,
            padx=5,
            pady=5
        )

    # ==========================================
    # MEMUAT DATA
    # ==========================================

    def load_data(self):

        for widget in self.table_body.winfo_children():
            widget.destroy()

        data = get_all_pendamping()

        keyword = self.search_entry.get().strip().lower()
        selected_category = self.category_filter.get()

        filtered_data = []

        for item in data:

            nama_cocok = keyword in item["nama"].lower()

            kategori_cocok = (
                selected_category == "Semua Kategori"
                or self.CATEGORY_LABELS.get(item["kategori"])
                == selected_category
            )

            if nama_cocok and kategori_cocok:
                filtered_data.append(item)

        total = len(data)

        active = sum(
            1 for item in data
            if item["status"] == 1
        )

        self.total_label.configure(text=str(total))
        self.active_label.configure(text=str(active))

        if not filtered_data:

            ctk.CTkLabel(
                self.table_body,
                text="Tidak ada data pendamping yang ditemukan.",
                font=("Arial", 13),
                text_color=self.COLORS["secondary"]
            ).pack(pady=35)

            return

        for index, item in enumerate(filtered_data, start=1):
            self.create_table_row(index, item)

    # ==========================================
    # BARIS TABEL
    # ==========================================

    def create_table_row(self, index, item):

        row = ctk.CTkFrame(
            self.table_body,
            fg_color="transparent",
            height=55
        )

        row.pack(fill="x", pady=2)

        row.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(
            row,
            text=str(index),
            font=("Arial", 12),
            text_color=self.COLORS["secondary"]
        ).grid(row=0, column=0, padx=12, pady=12)

        # Awalan Pt./Dk. hanya untuk tampilan; nama di database tetap bersih.
        nama_tampilan = item["nama"]
        if item["kategori"] == "reguler":
            subkategori = (item["subkategori"] or "").lower()
            if subkategori in ("pt", "dk"):
                awalan = "Pt." if subkategori == "pt" else "Dk."
                if not nama_tampilan.lower().startswith(awalan.lower() + " "):
                    nama_tampilan = f"{awalan} {nama_tampilan}"

        ctk.CTkLabel(
            row,
            text=nama_tampilan,
            font=("Arial", 12, "bold"),
            text_color=self.COLORS["text"]
        ).grid(
            row=0,
            column=1,
            padx=12,
            pady=12,
            sticky="w"
        )

        kategori = self.CATEGORY_LABELS.get(
            item["kategori"],
            "Tidak diketahui"
        )
        if item["kategori"] == "reguler":
            klasifikasi = (item["subkategori"] or "Belum diatur").upper()
            kategori = f"Pendamping Reguler ({klasifikasi})"

        ctk.CTkLabel(
            row,
            text=kategori,
            font=("Arial", 11),
            text_color=self.COLORS["primary"]
        ).grid(
            row=0,
            column=2,
            padx=12,
            pady=12,
            sticky="w"
        )

        status_text = (
            "Aktif" if item["status"] == 1 else "Nonaktif"
        )

        status_color = (
            self.COLORS["success"]
            if item["status"] == 1
            else self.COLORS["secondary"]
        )

        ctk.CTkLabel(
            row,
            text=status_text,
            font=("Arial", 11, "bold"),
            text_color=status_color
        ).grid(
            row=0,
            column=3,
            padx=12,
            pady=12
        )

        actions = ctk.CTkFrame(
            row,
            fg_color="transparent"
        )

        actions.grid(
            row=0,
            column=4,
            padx=8,
            pady=8
        )

        ctk.CTkButton(
            actions,
            text="Edit",
            width=55,
            height=28,
            fg_color="#E8F0FC",
            hover_color="#D7E5F9",
            text_color=self.COLORS["primary"],
            command=lambda p=item: self.open_edit_form(p)
        ).pack(side="left", padx=3)

        ctk.CTkButton(
            actions,
            text="Nonaktifkan" if item["status"] == 1 else "Aktifkan",
            width=85,
            height=28,
            fg_color="#F1F3F6",
            hover_color="#E4E8ED",
            text_color=self.COLORS["text"],
            command=lambda p=item: self.change_status(p)
        ).pack(side="left", padx=3)

    # ==========================================
    # FORM TAMBAH / EDIT
    # ==========================================

    def open_add_form(self):
        self.open_form()

    def open_edit_form(self, item):
        self.open_form(item)

    def open_form(self, item=None):

        is_edit = item is not None

        dialog = ctk.CTkToplevel(self)

        dialog.title(
            "Edit Pendamping"
            if is_edit else "Tambah Pendamping"
        )

        dialog.geometry("420x500")
        dialog.resizable(False, False)

        dialog.transient(self.winfo_toplevel())
        dialog.grab_set()

        ctk.CTkLabel(
            dialog,
            text="Edit Data Pendamping" if is_edit else "Tambah Pendamping",
            font=("Arial", 20, "bold"),
            text_color=self.COLORS["text"]
        ).pack(anchor="w", padx=25, pady=(25, 8))

        ctk.CTkLabel(
            dialog,
            text="Masukkan nama dan kategori pendamping.",
            font=("Arial", 12),
            text_color=self.COLORS["secondary"]
        ).pack(anchor="w", padx=25)

        name_entry = ctk.CTkEntry(
            dialog,
            height=42,
            placeholder_text="Nama pendamping...",
            corner_radius=8
        )

        name_entry.pack(fill="x", padx=25, pady=(20, 15))

        if is_edit:
            name_entry.insert(0, item["nama"])

        ctk.CTkLabel(
            dialog,
            text="Kategori Pendamping",
            font=("Arial", 12, "bold"),
            text_color=self.COLORS["text"]
        ).pack(anchor="w", padx=25)

        category_options = list(self.CATEGORIES.keys())

        current_category = (
            self.CATEGORY_LABELS.get(item["kategori"], "Pendamping Reguler")
            if is_edit else "Pendamping Reguler"
        )
        category_var = ctk.StringVar(value=current_category)

        category_menu = ctk.CTkOptionMenu(
            dialog, values=category_options, variable=category_var,
            height=42, corner_radius=8,
            fg_color=self.COLORS["primary"],
            button_color="#28558F", button_hover_color="#244C80"
        )
        category_menu.pack(fill="x", padx=25, pady=(8, 15))

        subcategory_label = ctk.CTkLabel(
            dialog, text="Klasifikasi Pendamping Reguler",
            font=("Arial", 12, "bold"), text_color=self.COLORS["text"]
        )
        subcategory_var = ctk.StringVar(
            value=(item["subkategori"].upper() if is_edit and item["subkategori"] else "Pilih Pt/Dk")
        )
        subcategory_menu = ctk.CTkOptionMenu(
            dialog, values=["Pilih Pt/Dk", "Pt", "Dk"], variable=subcategory_var,
            height=42, corner_radius=8,
            fg_color=self.COLORS["primary"],
            button_color="#28558F", button_hover_color="#244C80"
        )

        def update_subcategory_visibility(_value=None):
            if category_var.get() == "Pendamping Reguler":
                if not subcategory_label.winfo_manager():
                    subcategory_label.pack(anchor="w", padx=25)
                    subcategory_menu.pack(fill="x", padx=25, pady=(8, 20))
            else:
                subcategory_label.pack_forget()
                subcategory_menu.pack_forget()

        category_menu.configure(command=update_subcategory_visibility)
        update_subcategory_visibility()

        def save():

            nama = name_entry.get().strip()
            kategori_label = category_var.get()
            kategori = self.CATEGORIES[kategori_label]
            subkategori = (
                subcategory_var.get().lower()
                if kategori == "reguler" and subcategory_var.get() in ("Pt", "Dk")
                else None
            )

            if not nama:
                messagebox.showwarning(
                    "Peringatan",
                    "Nama pendamping tidak boleh kosong.",
                    parent=dialog
                )
                return

            existing = get_all_pendamping()

            duplicate = any(
                p["nama"].strip().casefold() == nama.casefold()
                and (not is_edit or p["id"] != item["id"])
                for p in existing
            )

            if duplicate:
                messagebox.showwarning(
                    "Peringatan",
                    "Nama pendamping sudah terdaftar.",
                    parent=dialog
                )
                return

            try:
                if is_edit:
                    update_pendamping(
                        item["id"],
                        nama,
                        kategori,
                        subkategori
                    )
                else:
                    add_pendamping(nama, kategori, subkategori)

            except Exception as error:
                messagebox.showerror(
                    "Gagal",
                    f"Data tidak berhasil disimpan.\n\n{error}",
                    parent=dialog
                )
                return

            dialog.destroy()
            self.load_data()

        ctk.CTkButton(
            dialog,
            text="Simpan Perubahan" if is_edit else "Simpan Data",
            height=42,
            corner_radius=8,
            command=save
        ).pack(fill="x", padx=25, pady=(0, 25))

        # Pastikan dialog tampil terlebih dahulu
        dialog.update_idletasks()

        # Otomatis fokus ke kolom nama
        dialog.after(150, name_entry.focus_set)

        # Posisikan kursor di akhir teks
        dialog.after(200, lambda: name_entry.icursor("end"))

    # ==========================================
    # AKTIF / NONAKTIF
    # ==========================================

    def change_status(self, item):

        action = (
            "menonaktifkan"
            if item["status"] == 1
            else "mengaktifkan"
        )

        confirm = messagebox.askyesno(
            "Konfirmasi",
            f"Yakin ingin {action} pendamping {item['nama']}?",
            parent=self.winfo_toplevel()
        )

        if confirm:
            toggle_status(item["id"])
            self.load_data()
