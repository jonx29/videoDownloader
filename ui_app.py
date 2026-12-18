import os
import tkinter as tk
from tkinter import messagebox
import customtkinter as ctk
from downloader_core import DownloadManager, DOWNLOAD_FOLDER, detect_platform

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

BG_WINDOW = "#111318"
BG_PANEL = "#181B22"
BG_CARD = "#1E222B"
BORDER_COLOR = "#2B303C"
ACCENT_BLUE = "#2563EB"
ACCENT_BLUE_HOVER = "#1D4ED8"
SUCCESS_GREEN = "#10B981"
ERROR_RED = "#EF4444"
TEXT_MUTED = "#9CA3AF"
BTN_SECONDARY = "#272C37"
BTN_SECONDARY_HOVER = "#353C4B"


class DownloadCard(ctk.CTkFrame):
    def __init__(self, master, task_id, url, quality, on_copy, on_retry, on_cancel, on_open_file):
        super().__init__(
            master,
            fg_color=BG_CARD,
            border_width=1,
            border_color=BORDER_COLOR,
            corner_radius=10,
        )
        self.task_id = task_id
        self.url = url
        self.filepath = None
        self.on_open_file = on_open_file

        platform_name, platform_color = detect_platform(url)

        top_row = ctk.CTkFrame(self, fg_color="transparent")
        top_row.pack(fill="x", padx=12, pady=(10, 4))

        self.badge = ctk.CTkLabel(
            top_row,
            text=platform_name,
            fg_color=platform_color,
            text_color="white",
            font=("Segoe UI", 11, "bold"),
            corner_radius=6,
            padx=8,
            pady=2,
        )
        self.badge.pack(side="left", padx=(0, 8))

        self.quality_tag = ctk.CTkLabel(
            top_row,
            text=quality,
            fg_color="#2A2F3D",
            text_color="#D1D5DB",
            font=("Segoe UI", 10),
            corner_radius=6,
            padx=6,
            pady=2,
        )
        self.quality_tag.pack(side="left", padx=(0, 10))

        self.title_label = ctk.CTkLabel(
            top_row,
            text=self._truncate(url, 58),
            font=("Segoe UI", 13, "bold"),
            text_color="#F3F4F6",
            anchor="w",
        )
        self.title_label.pack(side="left", fill="x", expand=True)

        self.btn_cancel = ctk.CTkButton(
            top_row,
            text="✕",
            width=28,
            height=28,
            fg_color="transparent",
            hover_color="#3F1D24",
            text_color="#F87171",
            font=("Segoe UI", 13, "bold"),
            command=lambda: on_cancel(task_id),
        )
        self.btn_cancel.pack(side="right", padx=(4, 0))

        self.btn_copy = ctk.CTkButton(
            top_row,
            text="📋",
            width=28,
            height=28,
            fg_color="transparent",
            hover_color=BTN_SECONDARY_HOVER,
            font=("Segoe UI", 12),
            command=lambda: on_copy(url),
        )
        self.btn_copy.pack(side="right", padx=(4, 0))

        self.btn_retry = ctk.CTkButton(
            top_row,
            text="🔄",
            width=28,
            height=28,
            fg_color="transparent",
            hover_color=BTN_SECONDARY_HOVER,
            font=("Segoe UI", 12),
            command=lambda: on_retry(task_id),
        )

        self.btn_open = ctk.CTkButton(
            top_row,
            text="📂",
            width=28,
            height=28,
            fg_color="transparent",
            hover_color="#143D2F",
            font=("Segoe UI", 12),
            command=self._open_file,
        )

        self.progress_bar = ctk.CTkProgressBar(
            self,
            height=8,
            corner_radius=4,
            fg_color="#2D3340",
            progress_color=ACCENT_BLUE,
        )
        self.progress_bar.pack(fill="x", padx=12, pady=(4, 4))
        self.progress_bar.set(0)

        bottom_row = ctk.CTkFrame(self, fg_color="transparent")
        bottom_row.pack(fill="x", padx=12, pady=(0, 10))

        self.status_label = ctk.CTkLabel(
            bottom_row,
            text="En cola",
            font=("Segoe UI", 11),
            text_color=TEXT_MUTED,
            anchor="w",
        )
        self.status_label.pack(side="left", fill="x", expand=True)

        self.metrics_label = ctk.CTkLabel(
            bottom_row,
            text="0%",
            font=("Segoe UI", 11, "bold"),
            text_color="#D1D5DB",
            anchor="e",
        )
        self.metrics_label.pack(side="right")

    @staticmethod
    def _truncate(text: str, limit: int) -> str:
        return text if len(text) <= limit else text[: limit - 3] + "..."

    def _open_file(self):
        if self.filepath:
            self.on_open_file(self.filepath)

    def set_title(self, title: str):
        self.title_label.configure(text=self._truncate(title, 62))

    def set_status(self, text: str, color: str = TEXT_MUTED):
        self.status_label.configure(text=self._truncate(text, 75), text_color=color)

    def set_progress(self, fraction: float, speed: str = ""):
        self.progress_bar.configure(progress_color=ACCENT_BLUE)
        self.progress_bar.set(fraction)
        pct = int(fraction * 100)
        self.status_label.configure(text="Descargando...", text_color="#93C5FD")
        metrics = f"{pct}%  •  {speed}" if speed else f"{pct}%"
        self.metrics_label.configure(text=metrics, text_color="#E5E7EB")

    def set_complete(self, filepath: str | None):
        self.filepath = filepath
        self.progress_bar.configure(progress_color=SUCCESS_GREEN)
        self.progress_bar.set(1.0)
        self.status_label.configure(text="✓ Descarga completada", text_color=SUCCESS_GREEN)
        self.metrics_label.configure(text="100%", text_color=SUCCESS_GREEN)
        self.btn_retry.pack_forget()
        if filepath:
            self.btn_open.pack(side="right", padx=(4, 0))

    def set_error(self, err_msg: str):
        self.progress_bar.configure(progress_color=ERROR_RED)
        self.status_label.configure(text=f"✗ Error: {self._truncate(err_msg, 68)}", text_color=ERROR_RED)
        self.metrics_label.configure(text="Fallido", text_color=ERROR_RED)
        self.btn_open.pack_forget()
        self.btn_retry.pack(side="right", padx=(4, 0))

    def reset_for_retry(self):
        self.progress_bar.configure(progress_color=ACCENT_BLUE)
        self.progress_bar.set(0)
        self.status_label.configure(text="En cola (reintento)", text_color=TEXT_MUTED)
        self.metrics_label.configure(text="0%", text_color="#D1D5DB")
        self.btn_retry.pack_forget()
        self.btn_open.pack_forget()


class VideoDownloaderUI:
    def __init__(self, root: ctk.CTk):
        self.root = root
        self.root.title("Video Downloader GUI")
        self.root.geometry("920x700")
        self.root.minsize(820, 580)
        self.root.configure(fg_color=BG_WINDOW)

        self.cards: dict[str, DownloadCard] = {}
        self.url_var = tk.StringVar()
        self.quality_var = tk.StringVar(value="Mejor calidad")
        self.stats_var = tk.StringVar(value="En cola: 0  |  Activas: 0/3")
        self.toast_var = tk.StringVar(value="Listo para descargar")

        self.manager = DownloadManager(
            callbacks={
                "on_title": self._cb_title,
                "on_status": self._cb_status,
                "on_progress": self._cb_progress,
                "on_complete": self._cb_complete,
                "on_error": self._cb_error,
            }
        )

        self._build_ui()
        self._load_pending()
        self._refresh_stats()
        self.root.protocol("WM_DELETE_WINDOW", self._on_closing)

    def _build_ui(self):
        header = ctk.CTkFrame(self.root, fg_color="transparent")
        header.pack(fill="x", padx=24, pady=(18, 10))

        title_box = ctk.CTkFrame(header, fg_color="transparent")
        title_box.pack(side="left")
        ctk.CTkLabel(
            title_box,
            text="Video Downloader",
            font=("Segoe UI", 24, "bold"),
            text_color="#F9FAFB",
        ).pack(anchor="w")
        ctk.CTkLabel(
            title_box,
            text="Gestor de descargas simultáneas multiplataforma",
            font=("Segoe UI", 12),
            text_color=TEXT_MUTED,
        ).pack(anchor="w")

        cookies = self.manager.get_cookies_status()
        active_cookies = []
        if cookies["ph"]:
            active_cookies.append("PH")
        if cookies["yt"]:
            active_cookies.append("YT")
        cookie_text = f"● Cookies: {', '.join(active_cookies)}" if active_cookies else "○ Sin cookies"
        cookie_color = SUCCESS_GREEN if active_cookies else TEXT_MUTED

        ctk.CTkLabel(
            header,
            text=cookie_text,
            fg_color=BG_PANEL,
            text_color=cookie_color,
            font=("Segoe UI", 11, "bold"),
            corner_radius=8,
            padx=12,
            pady=6,
        ).pack(side="right", anchor="center")

        input_panel = ctk.CTkFrame(
            self.root,
            fg_color=BG_PANEL,
            border_width=1,
            border_color=BORDER_COLOR,
            corner_radius=12,
        )
        input_panel.pack(fill="x", padx=24, pady=(4, 14))

        entry = ctk.CTkEntry(
            input_panel,
            textvariable=self.url_var,
            placeholder_text="Pega aquí el enlace del video o audio...",
            height=42,
            fg_color=BG_WINDOW,
            border_color=BORDER_COLOR,
            font=("Segoe UI", 13),
        )
        entry.pack(side="left", fill="x", expand=True, padx=(12, 6), pady=12)
        entry.bind("<Return>", lambda _: self._add_download())

        ctk.CTkButton(
            input_panel,
            text="📋",
            width=42,
            height=42,
            fg_color=BTN_SECONDARY,
            hover_color=BTN_SECONDARY_HOVER,
            font=("Segoe UI", 15),
            command=self._paste_from_clipboard,
        ).pack(side="left", padx=(0, 8), pady=12)

        ctk.CTkOptionMenu(
            input_panel,
            variable=self.quality_var,
            values=["Mejor calidad", "1080p", "720p", "Solo Audio (MP3)"],
            width=155,
            height=42,
            fg_color=BTN_SECONDARY,
            button_color="#353C4B",
            button_hover_color="#434C5E",
            font=("Segoe UI", 12),
        ).pack(side="left", padx=(0, 8), pady=12)

        ctk.CTkButton(
            input_panel,
            text="Agregar a cola",
            width=140,
            height=42,
            fg_color=ACCENT_BLUE,
            hover_color=ACCENT_BLUE_HOVER,
            font=("Segoe UI", 13, "bold"),
            command=self._add_download,
        ).pack(side="right", padx=(0, 12), pady=12)

        self.scroll_frame = ctk.CTkScrollableFrame(
            self.root,
            fg_color=BG_PANEL,
            border_width=1,
            border_color=BORDER_COLOR,
            corner_radius=12,
        )
        self.scroll_frame.pack(fill="both", expand=True, padx=24, pady=(0, 12))

        self.empty_label = ctk.CTkLabel(
            self.scroll_frame,
            text="No hay descargas en la lista.\nPega un enlace arriba para comenzar.",
            font=("Segoe UI", 14),
            text_color=TEXT_MUTED,
            justify="center",
        )
        self.empty_label.pack(pady=140)

        footer = ctk.CTkFrame(self.root, fg_color="transparent")
        footer.pack(fill="x", padx=24, pady=(0, 16))

        ctk.CTkButton(
            footer,
            text="📁 Abrir Descargas",
            width=165,
            height=36,
            fg_color=BTN_SECONDARY,
            hover_color=BTN_SECONDARY_HOVER,
            font=("Segoe UI", 12),
            command=self._open_download_folder,
        ).pack(side="left", padx=(0, 8))

        ctk.CTkButton(
            footer,
            text="🧹 Limpiar completados",
            width=180,
            height=36,
            fg_color=BTN_SECONDARY,
            hover_color=BTN_SECONDARY_HOVER,
            font=("Segoe UI", 12),
            command=self._clear_completed,
        ).pack(side="left")

        ctk.CTkLabel(
            footer,
            textvariable=self.stats_var,
            font=("Segoe UI", 12, "bold"),
            text_color="#D1D5DB",
        ).pack(side="right")

        ctk.CTkLabel(
            footer,
            textvariable=self.toast_var,
            font=("Segoe UI", 11),
            text_color=TEXT_MUTED,
        ).pack(side="right", padx=(0, 18))

    def _paste_from_clipboard(self):
        try:
            text = self.root.clipboard_get().strip()
            if text:
                self.url_var.set(text)
        except Exception:
            pass

    def _add_download(self, url: str | None = None, save: bool = True):
        url = (url if url is not None else self.url_var.get()).strip()
        if not url or "http" not in url.lower():
            messagebox.showwarning("Enlace inválido", "Por favor pega una URL válida que empiece con http/https.")
            return

        quality = self.quality_var.get()
        task_id = self.manager.add_task(url, quality=quality, save=save)

        if self.empty_label.winfo_ismapped():
            self.empty_label.pack_forget()

        card = DownloadCard(
            self.scroll_frame,
            task_id=task_id,
            url=url,
            quality=quality,
            on_copy=self._copy_url,
            on_retry=self._retry_task,
            on_cancel=self._cancel_task,
            on_open_file=self._open_file,
        )
        card.pack(fill="x", padx=6, pady=6)
        self.cards[task_id] = card

        if save:
            self.url_var.set("")
            self.toast_var.set("Enlace agregado a la cola")

    def _load_pending(self):
        for url in self.manager.load_saved_urls():
            self._add_download(url=url, save=False)

    def _copy_url(self, url: str):
        self.root.clipboard_clear()
        self.root.clipboard_append(url)
        self.toast_var.set("URL copiada al portapapeles")

    def _retry_task(self, task_id: str):
        card = self.cards.get(task_id)
        if card:
            card.reset_for_retry()
            self.manager.retry_task(task_id)
            self.toast_var.set("Reintentando descarga...")

    def _cancel_task(self, task_id: str):
        self.manager.cancel_or_remove_task(task_id)
        card = self.cards.pop(task_id, None)
        if card:
            card.destroy()
        self._check_empty_state()
        self.toast_var.set("Descarga eliminada")

    def _clear_completed(self):
        removed_ids = self.manager.clear_completed()
        for tid in removed_ids:
            card = self.cards.pop(tid, None)
            if card:
                card.destroy()
        self._check_empty_state()
        self.toast_var.set(f"Se limpiaron {len(removed_ids)} completados")

    def _check_empty_state(self):
        if not self.cards:
            self.empty_label.pack(pady=140)

    def _open_download_folder(self):
        path = os.path.abspath(DOWNLOAD_FOLDER)
        os.startfile(path) if os.name == "nt" else os.system(f'xdg-open "{path}"')

    def _open_file(self, filepath: str):
        target = filepath if os.path.exists(filepath) else os.path.abspath(DOWNLOAD_FOLDER)
        os.startfile(target) if os.name == "nt" else os.system(f'xdg-open "{target}"')

    def _refresh_stats(self):
        queued, active, max_sim = self.manager.get_stats()
        self.stats_var.set(f"En cola: {queued}  |  Activas: {active}/{max_sim}")
        self.root.after(800, self._refresh_stats)

    def _on_closing(self):
        self.manager.save_queue()
        self.root.destroy()

    def _cb_title(self, task_id: str, title: str):
        self.root.after(0, lambda: self.cards[task_id].set_title(title) if task_id in self.cards else None)

    def _cb_status(self, task_id: str, text: str):
        self.root.after(0, lambda: self.cards[task_id].set_status(text) if task_id in self.cards else None)

    def _cb_progress(self, task_id: str, fraction: float, speed: str):
        self.root.after(0, lambda: self.cards[task_id].set_progress(fraction, speed) if task_id in self.cards else None)

    def _cb_complete(self, task_id: str, filepath: str | None):
        def update():
            if task_id in self.cards:
                self.cards[task_id].set_complete(filepath)
                self.toast_var.set("Descarga completada")
        self.root.after(0, update)

    def _cb_error(self, task_id: str, err_msg: str):
        def update():
            if task_id in self.cards:
                self.cards[task_id].set_error(err_msg)
                self.toast_var.set("Una descarga falló (puedes reintentar con 🔄)")
        self.root.after(0, update)