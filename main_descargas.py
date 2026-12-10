import customtkinter as ctk
import tkinter as tk
from tkinter import messagebox, ttk
import threading
import queue
import os
import yt_dlp
import time
import shutil

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

DOWNLOAD_FOLDER = "Descargas"
TEMP_FOLDER = os.path.join(DOWNLOAD_FOLDER, "temp")
QUEUE_FILE = os.path.join(DOWNLOAD_FOLDER, "queue.txt")
MAX_SIMULTANEOUS_DOWNLOADS = 3


class VideoDownloaderApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Multi Downloader YT/X/PH - Mejorado")
        self.root.geometry("860x720")
        self.root.resizable(False, False)

        os.makedirs(DOWNLOAD_FOLDER, exist_ok=True)
        os.makedirs(TEMP_FOLDER, exist_ok=True)

        self.download_queue = queue.Queue()
        self.active_downloads = 0
        self.lock = threading.Lock()
        self.full_urls = {}  # item_id → url completa
        self.current_url = tk.StringVar()
        self.status_var = tk.StringVar(value="Listo para descargar...")

        self.create_widgets()
        self.load_pending_queue()  # carga cola + errores anteriores
        self.start_download_manager()

        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)

    def create_widgets(self):
        ctk.CTkLabel(self.root, text="Descargador Múltiple Mejorado", font=("Segoe UI", 26, "bold")).pack(pady=18)

        # URL + botón
        frame_url = ctk.CTkFrame(self.root)
        frame_url.pack(padx=25, pady=12, fill="x")
        ctk.CTkEntry(frame_url, textvariable=self.current_url, placeholder_text="Pega aquí el link...", height=48,
                     font=("Segoe UI", 14)).pack(side="left", padx=10, fill="x", expand=True)
        ctk.CTkButton(frame_url, text="Agregar a cola", command=self.add_to_queue, width=170, height=48).pack(
            side="right", padx=10)

        # Treeview
        self.tree = ttk.Treeview(self.root, columns=("URL", "Estado", "Progreso"), show="headings", height=20)
        self.tree.heading("URL", text="URL")
        self.tree.heading("Estado", text="Estado")
        self.tree.heading("Progreso", text="Progreso")
        self.tree.column("URL", width=440, anchor="w")
        self.tree.column("Estado", width=160, anchor="center")
        self.tree.column("Progreso", width=200, anchor="center")
        self.tree.pack(padx=25, pady=12, fill="both", expand=True)

        # Menú clic derecho
        self.context_menu = tk.Menu(self.root, tearoff=0)
        self.context_menu.add_command(label="📋 Copiar URL", command=self.copy_selected_url)
        self.context_menu.add_command(label="🗑️ Eliminar / Cancelar", command=self.delete_selected_item)
        self.tree.bind("<Button-3>", self.show_context_menu)

        # Botones inferiores
        btn_frame = ctk.CTkFrame(self.root)
        btn_frame.pack(pady=12, padx=25, fill="x")
        ctk.CTkButton(btn_frame, text="📁 Abrir carpeta Descargas", command=self.open_download_folder, width=300).pack(
            side="left", padx=8)
        ctk.CTkButton(btn_frame, text="🧹 Limpiar Completados", command=self.clear_completed, fg_color="#00C853",
                      width=220).pack(side="right", padx=8)

        # Status bar
        ctk.CTkLabel(self.root, textvariable=self.status_var, height=32, fg_color="gray20").pack(fill="x", padx=25)

    # ==================== BARRA DE PROGRESO VERDE Y MÁS BONITA ====================
    def create_progress_bar(self, percent: int):
        percent = max(0, min(100, int(percent or 0)))
        filled = int(percent / 5)  # 20 bloques para más precisión
        bar = "🟩" * filled + "⬜" * (20 - filled)  # verde oscuro + blanco
        return f"{bar} {percent:3d}%"

    def show_context_menu(self, event):
        item = self.tree.identify_row(event.y)
        if item:
            self.tree.selection_set(item)
            self.selected_item = item
            self.context_menu.tk_popup(event.x_root, event.y_root)

    # ==================== COPIAR URL (AHORA FUNCIONA 100%) ====================
    def copy_selected_url(self):
        selected = self.tree.selection()
        if selected:
            item_id = selected[0]
            url = self.full_urls.get(item_id, "")
            if url:
                self.root.clipboard_clear()
                self.root.clipboard_append(url)
                self.status_var.set("✅ URL copiada al portapapeles")

    def delete_selected_item(self):
        selected = self.tree.selection()
        if not selected: return
        item_id = selected[0]
        estado = self.tree.set(item_id, "Estado")
        url = self.full_urls.get(item_id, "")

        if estado == "En cola" or "✗" in estado:
            self.tree.delete(item_id)
            if item_id in self.full_urls: del self.full_urls[item_id]
            if url: self.remove_from_queue_file(url)
            self.status_var.set("✅ Eliminado")
        else:
            self.tree.delete(item_id)
            if item_id in self.full_urls: del self.full_urls[item_id]
            self.status_var.set("✅ Eliminado de la lista (descarga sigue en segundo plano)")

    def add_to_queue(self):
        url = self.current_url.get().strip()
        if not url or "http" not in url.lower():
            messagebox.showwarning("Atención", "Pega un link válido")
            return

        display_url = url[:68] + "..." if len(url) > 68 else url
        item_id = self.tree.insert("", "end", values=(display_url, "En cola", self.create_progress_bar(0)))

        self.full_urls[item_id] = url
        self.download_queue.put((url, item_id))
        self.save_queue_to_file()

        self.current_url.set("")
        self.status_var.set(f"✅ Agregado | Pendientes: {self.download_queue.qsize()}")

    def load_pending_queue(self):
        if not os.path.exists(QUEUE_FILE): return
        try:
            with open(QUEUE_FILE, "r", encoding="utf-8") as f:
                for line in f:
                    url = line.strip()
                    if url:
                        display_url = url[:68] + "..." if len(url) > 68 else url
                        item_id = self.tree.insert("", "end",
                                                   values=(display_url, "En cola", self.create_progress_bar(0)))
                        self.full_urls[item_id] = url
                        self.download_queue.put((url, item_id))
        except:
            pass

    # ==================== GUARDA ERRORES EN QUEUE.TXT ====================
    def save_queue_to_file(self):
        try:
            with open(QUEUE_FILE, "w", encoding="utf-8") as f:
                for child in self.tree.get_children():
                    estado = self.tree.set(child, "Estado")
                    if estado != "✓ Completado":  # guarda En cola + Errores
                        url = self.full_urls.get(child, "")
                        if url:
                            f.write(url + "\n")
        except:
            pass

    def remove_from_queue_file(self, url_to_remove):
        try:
            if os.path.exists(QUEUE_FILE):
                with open(QUEUE_FILE, "r", encoding="utf-8") as f:
                    lines = f.readlines()
                with open(QUEUE_FILE, "w", encoding="utf-8") as f:
                    for line in lines:
                        if line.strip() != url_to_remove:
                            f.write(line)
        except:
            pass

    def clear_completed(self):
        deleted = 0
        for item in list(self.tree.get_children()):
            if self.tree.set(item, "Estado") == "✓ Completado":
                self.tree.delete(item)
                if item in self.full_urls: del self.full_urls[item]
                deleted += 1
        self.status_var.set(f"🧹 Se limpiaron {deleted} descargas completadas")

    def on_closing(self):
        self.save_queue_to_file()
        self.root.destroy()

    def start_download_manager(self):
        def manager():
            while True:
                with self.lock:
                    if self.active_downloads >= MAX_SIMULTANEOUS_DOWNLOADS:
                        time.sleep(0.8)
                        continue
                try:
                    url, item_id = self.download_queue.get(timeout=1)
                except queue.Empty:
                    time.sleep(0.5)
                    continue

                with self.lock:
                    self.active_downloads += 1
                threading.Thread(target=self.download_video, args=(url, item_id), daemon=True).start()

        threading.Thread(target=manager, daemon=True).start()
        self.root.after(1000, self.update_status)

    def download_video(self, url, item_id):
        def progress_hook(d):
            if d['status'] == 'downloading':
                try:
                    p = int(float(d.get('_percent_str', '0').replace('%', '')))
                    self.root.after(0, lambda p=p: self.tree.set(item_id, "Progreso", self.create_progress_bar(p)))
                    self.root.after(0, lambda: self.tree.set(item_id, "Estado", "Descargando"))
                except:
                    pass

        ydl_opts = {
            'outtmpl': '%(title)s.%(ext)s',
            'paths': {'home': DOWNLOAD_FOLDER, 'temp': TEMP_FOLDER},
            'progress_hooks': [progress_hook],
            'quiet': False,
            'retries': 25,
            'fragment_retries': 25,
            'abort_on_unavailable_fragment': False,
            'skip_unavailable_fragments': True,
            'format': 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best',
            'extractor_args': {'youtube': {'player_client': ['android', 'web']}},
            'sleep_interval': 3,
            'http_headers': {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
        }

        try:
            self.root.after(0, lambda: self.tree.set(item_id, "Estado", "Iniciando..."))
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download([url])

            self.root.after(0, lambda: self.tree.set(item_id, "Estado", "✓ Completado"))
            self.root.after(0, lambda: self.tree.set(item_id, "Progreso", "✅ Listo"))
            self.status_var.set("✅ Descarga completada")

        except Exception as e:
            self.root.after(0, lambda: self.tree.set(item_id, "Estado", "✗ Error (se guardará para reintento)"))
            self.root.after(0, lambda: self.tree.set(item_id, "Progreso", "❌ Fallido"))
            messagebox.showerror("Error", f"Error al descargar:\n{str(e)[:200]}")

        finally:
            with self.lock:
                self.active_downloads -= 1
            self.download_queue.task_done()
            self.save_queue_to_file()  # guarda todo menos los completados

    def update_status(self):
        self.status_var.set(
            f"En cola: {self.download_queue.qsize()} | Activas: {self.active_downloads}/{MAX_SIMULTANEOUS_DOWNLOADS}")
        self.root.after(1500, self.update_status)

    def open_download_folder(self):
        path = os.path.abspath(DOWNLOAD_FOLDER)
        os.startfile(path) if os.name == 'nt' else os.system(f'xdg-open "{path}"')


if __name__ == "__main__":
    root = ctk.CTk()
    app = VideoDownloaderApp(root)
    root.mainloop()