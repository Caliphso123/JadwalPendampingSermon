import customtkinter as ctk
from datetime import datetime

from pendamping import PendampingPage
from ketersediaan import KetersediaanPage
from jadwal import JadwalPage
from rekap import RekapPage
from version import APP_VERSION

from database import (
    get_all_pendamping,
    get_all_jadwal,
    get_detail_jadwal,
    init_db
)


import sys
from pathlib import Path

def resource_path(relative_path):
    try:
        base_path = Path(sys._MEIPASS)
    except AttributeError:
        base_path = Path(__file__).resolve().parent

    return base_path / relative_path

# ==================================================
# KONFIGURASI APLIKASI
# ==================================================

ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")


class JadwalPendampingApp(ctk.CTk):

    # Warna aplikasi
    COLORS = {
        "sidebar": "#17243A",
        "sidebar_hover": "#263751",
        "sidebar_active": "#315B91",
        "primary": "#3269B1",
        "background": "#F4F6FA",
        "white": "#FFFFFF",
        "text": "#202B3C",
        "secondary": "#8490A2",
        "border": "#E8ECF2",
        "success": "#21865B",
    }

    def __init__(self):
        super().__init__()

        # Window
        self.title("Jadwal Pendamping Sermon")
        self.iconbitmap(str(resource_path("assets/logo.ico")))
        self.geometry("1200x760")
        self.minsize(1000, 650)
        self.configure(fg_color=self.COLORS["background"])

        self.active_page = "Dashboard"
        self.nav_buttons = {}

        # Layout utama
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.create_sidebar()
        self.create_main_area()

        self.show_page("Dashboard")

    # ==================================================
    # SIDEBAR
    # ==================================================

    def create_sidebar(self):

        self.sidebar = ctk.CTkFrame(
            self,
            width=245,
            corner_radius=0,
            fg_color=self.COLORS["sidebar"]
        )

        self.sidebar.grid(
            row=0,
            column=0,
            sticky="nsew"
        )

        self.sidebar.grid_propagate(False)

        self.sidebar.grid_rowconfigure(5, weight=1)

        # Logo
        logo_frame = ctk.CTkFrame(
            self.sidebar,
            fg_color="transparent"
        )

        logo_frame.pack(
            fill="x",
            padx=24,
            pady=(30, 35)
        )

        logo_icon = ctk.CTkLabel(
            logo_frame,
            text="◈",
            font=("Arial", 30, "bold"),
            text_color="#77A9ED"
        )

        logo_icon.pack(anchor="w")

        logo_title = ctk.CTkLabel(
            logo_frame,
            text="JADWAL PENDAMPING",
            font=("Arial", 15, "bold"),
            text_color="#FFFFFF"
        )

        logo_title.pack(anchor="w", pady=(5, 0))

        logo_subtitle = ctk.CTkLabel(
            logo_frame,
            text="SERMON MANAGEMENT",
            font=("Arial", 10),
            text_color="#93A3BA"
        )

        logo_subtitle.pack(anchor="w", pady=(3, 0))

        # Label navigasi
        nav_label = ctk.CTkLabel(
            self.sidebar,
            text="MENU UTAMA",
            font=("Arial", 10, "bold"),
            text_color="#8191A9"
        )

        nav_label.pack(
            anchor="w",
            padx=25,
            pady=(0, 12)
        )

        # Menu
        menus = [
            ("▦", "Dashboard"),
            ("♙", "Data Pendamping"),
            ("▣", "Ketersediaan"),
            ("▤", "Buat Jadwal"),
            ("▥", "Rekap Jadwal")
        ]

        for icon, name in menus:

            button = ctk.CTkButton(
                self.sidebar,
                text=f"   {icon}     {name}",
                height=45,
                corner_radius=8,
                anchor="w",
                font=("Arial", 13),
                fg_color="transparent",
                hover_color=self.COLORS["sidebar_hover"],
                text_color="#C5D0DF",
                command=lambda page=name: self.show_page(page)
            )

            button.pack(
                fill="x",
                padx=14,
                pady=4
            )

            self.nav_buttons[name] = button

        # Footer sidebar
        footer = ctk.CTkFrame(
            self.sidebar,
            fg_color="transparent"
        )

        footer.pack(
            side="bottom",
            fill="x",
            padx=22,
            pady=22
        )

        footer_line = ctk.CTkFrame(
            footer,
            height=1,
            fg_color="#35445A"
        )

        footer_line.pack(fill="x", pady=(0, 15))

        footer_title = ctk.CTkLabel(
            footer,
            text="Jadwal Pendamping Sermon",
            font=("Arial", 11, "bold"),
            text_color="#FFFFFF"
        )

        footer_title.pack(anchor="w")

        footer_version = ctk.CTkLabel(
            footer,
            text=f"Desktop Application • v{APP_VERSION}",
            font=("Arial", 10),
            text_color="#8191A9"
        )

        footer_version.pack(anchor="w", pady=(4, 0))

    # ==================================================
    # AREA UTAMA
    # ==================================================

    def create_main_area(self):

        self.main_area = ctk.CTkFrame(
            self,
            fg_color=self.COLORS["background"],
            corner_radius=0
        )

        self.main_area.grid(
            row=0,
            column=1,
            sticky="nsew"
        )

        self.main_area.grid_rowconfigure(1, weight=1)
        self.main_area.grid_columnconfigure(0, weight=1)

        # Topbar
        self.topbar = ctk.CTkFrame(
            self.main_area,
            height=75,
            corner_radius=0,
            fg_color=self.COLORS["white"]
        )

        self.topbar.grid(
            row=0,
            column=0,
            sticky="ew"
        )

        self.topbar.grid_propagate(False)

        self.topbar.grid_columnconfigure(0, weight=1)

        self.breadcrumb = ctk.CTkLabel(
            self.topbar,
            text="Halaman Utama  /  Dashboard",
            font=("Arial", 12),
            text_color=self.COLORS["secondary"]
        )

        self.breadcrumb.grid(
            row=0,
            column=0,
            sticky="w",
            padx=30,
            pady=25
        )

        self.topbar_badge = ctk.CTkLabel(
            self.topbar,
            text="●  SYSTEM READY",
            font=("Arial", 10, "bold"),
            text_color=self.COLORS["success"]
        )

        self.topbar_badge.grid(
            row=0,
            column=1,
            padx=30
        )

        # Konten halaman
        self.content = ctk.CTkFrame(
            self.main_area,
            fg_color="transparent",
            corner_radius=0
        )

        self.content.grid(
            row=1,
            column=0,
            sticky="nsew",
            padx=30,
            pady=25
        )

    # ==================================================
    # NAVIGASI HALAMAN
    # ==================================================

    def show_page(self, page):

        self.active_page = page

        # Update tombol sidebar
        for name, button in self.nav_buttons.items():

            if name == page:

                button.configure(
                    fg_color=self.COLORS["sidebar_active"],
                    text_color="#FFFFFF",
                    hover_color=self.COLORS["sidebar_active"]
                )

            else:

                button.configure(
                    fg_color="transparent",
                    text_color="#C5D0DF",
                    hover_color=self.COLORS["sidebar_hover"]
                )

        # Update breadcrumb
        self.breadcrumb.configure(
            text=f"Halaman Utama  /  {page}"
        )

        # Bersihkan halaman lama
        for widget in self.content.winfo_children():
            widget.destroy()

        # Judul halaman
        title = ctk.CTkLabel(
            self.content,
            text=page,
            font=("Arial", 27, "bold"),
            text_color=self.COLORS["text"]
        )

        title.pack(anchor="w")

        descriptions = {
            "Dashboard": "Ringkasan sistem penjadwalan pendamping sermon.",
            "Data Pendamping": "Kelola informasi dan data pendamping.",
            "Ketersediaan": "Atur ketersediaan pendamping untuk pelayanan.",
            "Buat Jadwal": "Buat jadwal pelayanan secara otomatis.",
            "Rekap Jadwal": "Lihat dan cetak hasil jadwal pelayanan."
        }

        description = ctk.CTkLabel(
            self.content,
            text=descriptions[page],
            font=("Arial", 13),
            text_color=self.COLORS["secondary"]
        )

        description.pack(anchor="w", pady=(5, 25))

        # Konten halaman
        if page == "Dashboard":
            self.show_dashboard()

        elif page == "Data Pendamping":
                self.pendamping_page = PendampingPage(self.content) 

        elif page == "Ketersediaan":
            self.ketersediaan_page = KetersediaanPage(self.content) 

        elif page == "Buat Jadwal":
            self.jadwal_page = JadwalPage(self.content) 

        elif page == "Rekap Jadwal":
            self.rekap_page = RekapPage(self.content) 

        else:
            self.show_placeholder(page)

    # ==================================================
    # DASHBOARD
    # ==================================================

    
    
    def show_dashboard(self):

        # ==============================================
        # AMBIL DATA DATABASE
        # ==============================================

        pendamping_data = get_all_pendamping()
        jadwal_data = get_all_jadwal()

        total_pendamping = len(pendamping_data)

        pendamping_aktif = sum(
            1 for data in pendamping_data
            if data["status"] == 1
        )

        sekarang = datetime.now()
        bulan_sekarang = sekarang.month
        tahun_sekarang = sekarang.year

        nama_bulan = [
            "Januari", "Februari", "Maret", "April",
            "Mei", "Juni", "Juli", "Agustus",
            "September", "Oktober", "November", "Desember"
        ]

        # Jadwal bulan ini
        jadwal_bulan_ini = next(
            (
                jadwal for jadwal in jadwal_data
                if jadwal["bulan"] == bulan_sekarang
                and jadwal["tahun"] == tahun_sekarang
            ),
            None
        )

        jumlah_sesi = 0

        if jadwal_bulan_ini:
            detail_bulan_ini = get_detail_jadwal(
                jadwal_bulan_ini["id"]
            )

            jumlah_sesi = len(detail_bulan_ini)

        # Jumlah jadwal final
        jumlah_final = sum(
            1 for jadwal in jadwal_data
            if jadwal["status"] == "final"
        )

        # ==============================================
        # WELCOME CARD
        # ==============================================

        welcome = ctk.CTkFrame(
            self.content,
            fg_color=self.COLORS["sidebar"],
            corner_radius=12,
            height=145
        )

        welcome.pack(fill="x", pady=(0, 22))
        welcome.pack_propagate(False)

        ctk.CTkLabel(
            welcome,
            text="Selamat Datang!",
            font=("Arial", 24, "bold"),
            text_color="#FFFFFF"
        ).pack(anchor="w", padx=28, pady=(27, 8))

        ctk.CTkLabel(
            welcome,
            text=(
                "Kelola pendamping dan jadwal pelayanan sermon "
                "dengan lebih mudah dan terorganisir."
            ),
            font=("Arial", 13),
            text_color="#C5D0DF"
        ).pack(anchor="w", padx=28)

        # ==============================================
        # STATISTIK
        # ==============================================

        ctk.CTkLabel(
            self.content,
            text="Ringkasan Sistem",
            font=("Arial", 17, "bold"),
            text_color=self.COLORS["text"]
        ).pack(anchor="w", pady=(0, 13))

        stats_frame = ctk.CTkFrame(
            self.content,
            fg_color="transparent"
        )

        stats_frame.pack(fill="x")

        stats_frame.grid_columnconfigure(
            (0, 1, 2, 3),
            weight=1
        )

        statistics = [
            (
                "TOTAL PENDAMPING",
                str(total_pendamping),
                "Data terdaftar"
            ),
            (
                "PENDAMPING AKTIF",
                str(pendamping_aktif),
                "Siap bertugas"
            ),
            (
                "JADWAL BULAN INI",
                str(jumlah_sesi),
                nama_bulan[bulan_sekarang - 1]
            ),
            (
                "JADWAL FINAL",
                str(jumlah_final),
                "Sudah difinalisasi"
            )
        ]

        for index, (title, value, subtitle) in enumerate(statistics):

            card = ctk.CTkFrame(
                stats_frame,
                fg_color=self.COLORS["white"],
                corner_radius=12,
                border_width=1,
                border_color=self.COLORS["border"]
            )

            card.grid(
                row=0,
                column=index,
                sticky="nsew",
                padx=(0 if index == 0 else 6,
                    6 if index < 3 else 0)
            )

            ctk.CTkLabel(
                card,
                text=title,
                font=("Arial", 9, "bold"),
                text_color=self.COLORS["secondary"]
            ).pack(anchor="w", padx=13, pady=(18, 7))

            ctk.CTkLabel(
                card,
                text=value,
                font=("Arial", 28, "bold"),
                text_color=self.COLORS["text"]
            ).pack(anchor="w", padx=13)

            ctk.CTkLabel(
                card,
                text=subtitle,
                font=("Arial", 10),
                text_color=self.COLORS["secondary"]
            ).pack(anchor="w", padx=13, pady=(5, 17))

        # ==============================================
        # JADWAL TERBARU
        # ==============================================

        latest_frame = ctk.CTkFrame(
            self.content,
            fg_color=self.COLORS["white"],
            corner_radius=12,
            border_width=1,
            border_color=self.COLORS["border"]
        )

        latest_frame.pack(fill="x", pady=(22, 0))

        header = ctk.CTkFrame(
            latest_frame,
            fg_color="transparent"
        )

        header.pack(
            fill="x",
            padx=20,
            pady=(17, 12)
        )

        ctk.CTkLabel(
            header,
            text="Jadwal Terbaru",
            font=("Arial", 16, "bold"),
            text_color=self.COLORS["text"]
        ).pack(side="left")

        ctk.CTkButton(
            header,
            text="Lihat Rekap",
            width=100,
            height=30,
            corner_radius=7,
            font=("Arial", 11),
            fg_color=self.COLORS["primary"],
            hover_color=self.COLORS["sidebar_active"],
            command=lambda: self.show_page("Rekap Jadwal")
        ).pack(side="right")

        # Garis pemisah
        ctk.CTkFrame(
            latest_frame,
            height=1,
            fg_color=self.COLORS["border"]
        ).pack(fill="x", padx=20)

        # Tampilkan maksimal 3 jadwal terbaru
        jadwal_terbaru = jadwal_data[:3]

        if not jadwal_terbaru:

            ctk.CTkLabel(
                latest_frame,
                text="Belum ada jadwal yang tersimpan.",
                font=("Arial", 12),
                text_color=self.COLORS["secondary"]
            ).pack(pady=25)

        else:

            for jadwal in jadwal_terbaru:

                row = ctk.CTkFrame(
                    latest_frame,
                    fg_color="transparent"
                )

                row.pack(
                    fill="x",
                    padx=20,
                    pady=10
                )

                bulan = jadwal["bulan"]
                tahun = jadwal["tahun"]

                periode = (
                    f"{nama_bulan[bulan - 1]} {tahun}"
                )

                status = jadwal["status"].lower()

                if status == "final":
                    status_text = "FINAL"
                    status_color = self.COLORS["success"]
                else:
                    status_text = "DRAFT"
                    status_color = "#C58A28"

                jumlah_detail = len(
                    get_detail_jadwal(jadwal["id"])
                )

                ctk.CTkLabel(
                    row,
                    text=periode,
                    font=("Arial", 12, "bold"),
                    text_color=self.COLORS["text"]
                ).pack(side="left")

                ctk.CTkLabel(
                    row,
                    text=f"{jumlah_detail} sesi",
                    font=("Arial", 11),
                    text_color=self.COLORS["secondary"]
                ).pack(side="left", padx=20)

                ctk.CTkLabel(
                    row,
                    text=status_text,
                    font=("Arial", 10, "bold"),
                    text_color=status_color
                ).pack(side="right")

                ctk.CTkFrame(
                    latest_frame,
                    height=1,
                    fg_color=self.COLORS["border"]
                ).pack(fill="x", padx=20)



    # ==================================================
    # HALAMAN SEMENTARA
    # ==================================================

    def show_placeholder(self, page):

        frame = ctk.CTkFrame(
            self.content,
            fg_color=self.COLORS["white"],
            corner_radius=12,
            border_width=1,
            border_color=self.COLORS["border"]
        )

        frame.pack(fill="x")

        ctk.CTkLabel(
            frame,
            text="Halaman " + page,
            font=("Arial", 18, "bold"),
            text_color=self.COLORS["text"]
        ).pack(anchor="w", padx=25, pady=(25, 10))

        ctk.CTkLabel(
            frame,
            text="Fitur halaman ini akan dikembangkan pada tahap berikutnya.",
            font=("Arial", 13),
            text_color=self.COLORS["secondary"]
        ).pack(anchor="w", padx=25, pady=(0, 25))


# ==================================================
# MENJALANKAN APLIKASI
# ==================================================

if __name__ == "__main__":

    # Siapkan database dan tabel jika belum tersedia
    init_db()

    # Jalankan aplikasi
    app = JadwalPendampingApp()
    app.mainloop()
