import os
import re
import time
import uuid
import queue
import threading
from urllib.parse import urlparse
import yt_dlp

DOWNLOAD_FOLDER = "Descargas"
TEMP_FOLDER = os.path.join(DOWNLOAD_FOLDER, "temp")
QUEUE_FILE = os.path.join(DOWNLOAD_FOLDER, "queue.txt")
COOKIES_PH_FILE = "cookies.txt"
COOKIES_YT_FILE = "cookies_yt.txt"
MAX_SIMULTANEOUS_DOWNLOADS = 3

ANSI_RE = re.compile(r"\x1b\[[0-9;]*m")


class DownloadCancelledError(Exception):
    """Excepción interna para detener una descarga cancelada por el usuario."""


def detect_platform(url: str) -> tuple[str, str]:
    """Devuelve (nombre_plataforma, color_hex) según el dominio."""
    domain = urlparse(url).netloc.lower()
    platforms = [
        (("youtube.com", "youtu.be"), ("YouTube", "#DC2626")),
        (("tiktok.com",), ("TikTok", "#E11D48")),
        (("x.com", "twitter.com"), ("X / Twitter", "#0EA5E9")),
        (("pornhub.com",), ("PornHub", "#EA580C")),
        (("reddit.com", "redd.it"), ("Reddit", "#F97316")),
        (("instagram.com",), ("Instagram", "#DB2777")),
        (("facebook.com", "fb.watch"), ("Facebook", "#2563EB")),
        (("twitch.tv",), ("Twitch", "#7C3AED")),
        (("soundcloud.com",), ("SoundCloud", "#EA580C")),
        (("vimeo.com",), ("Vimeo", "#0284C7")),
    ]
    for domains, info in platforms:
        if any(d in domain for d in domains):
            return info
    return ("Web", "#4B5563")


class DownloadManager:
    def __init__(self, callbacks: dict):
        os.makedirs(DOWNLOAD_FOLDER, exist_ok=True)
        os.makedirs(TEMP_FOLDER, exist_ok=True)

        self.callbacks = callbacks
        self.download_queue = queue.Queue()
        self.active_downloads = 0
        self.lock = threading.Lock()

        # task_id -> {"url": str, "quality": str, "status": str, "title": str, "filepath": str | None}
        self.tasks = {}
        self.cancelled_tasks = set()

        threading.Thread(target=self._manager_loop, daemon=True).start()

    def _emit(self, event: str, *args):
        cb = self.callbacks.get(event)
        if cb:
            cb(*args)

    def get_cookies_status(self) -> dict:
        return {
            "ph": os.path.exists(COOKIES_PH_FILE),
            "yt": os.path.exists(COOKIES_YT_FILE),
        }

    def get_stats(self) -> tuple[int, int, int]:
        queued = sum(1 for t in self.tasks.values() if t["status"] == "En cola")
        with self.lock:
            active = self.active_downloads
        return queued, active, MAX_SIMULTANEOUS_DOWNLOADS

    def add_task(self, url: str, quality: str = "Mejor calidad", save: bool = True) -> str:
        task_id = uuid.uuid4().hex[:10]
        self.tasks[task_id] = {
            "url": url,
            "quality": quality,
            "status": "En cola",
            "title": url,
            "filepath": None,
        }
        self.download_queue.put(task_id)
        if save:
            self.save_queue()
        return task_id

    def retry_task(self, task_id: str):
        task = self.tasks.get(task_id)
        if not task:
            return
        self.cancelled_tasks.discard(task_id)
        task["status"] = "En cola"
        self.download_queue.put(task_id)
        self.save_queue()

    def cancel_or_remove_task(self, task_id: str):
        self.cancelled_tasks.add(task_id)
        self.tasks.pop(task_id, None)
        self.save_queue()

    def clear_completed(self) -> list[str]:
        removed = [tid for tid, t in list(self.tasks.items()) if t["status"] == "Completado"]
        for tid in removed:
            self.tasks.pop(tid, None)
        self.save_queue()
        return removed

    def load_saved_urls(self) -> list[str]:
        if not os.path.exists(QUEUE_FILE):
            return []
        urls = []
        try:
            with open(QUEUE_FILE, "r", encoding="utf-8") as f:
                for line in f:
                    url = line.strip()
                    if url:
                        urls.append(url)
        except Exception:
            pass
        return urls

    def save_queue(self):
        try:
            with open(QUEUE_FILE, "w", encoding="utf-8") as f:
                for task in self.tasks.values():
                    if task["status"] != "Completado":
                        f.write(task["url"] + "\n")
        except Exception:
            pass

    def _manager_loop(self):
        while True:
            with self.lock:
                if self.active_downloads >= MAX_SIMULTANEOUS_DOWNLOADS:
                    time.sleep(0.5)
                    continue
            try:
                task_id = self.download_queue.get(timeout=0.8)
            except queue.Empty:
                continue

            if task_id in self.cancelled_tasks or task_id not in self.tasks:
                self.download_queue.task_done()
                continue

            with self.lock:
                self.active_downloads += 1
            threading.Thread(target=self._download_worker, args=(task_id,), daemon=True).start()

    def _build_ydl_opts(self, url: str, quality: str, progress_hook) -> dict:
        domain = urlparse(url).netloc.lower()

        opts = {
            "outtmpl": "%(title)s.%(ext)s",
            "paths": {"home": DOWNLOAD_FOLDER, "temp": TEMP_FOLDER},
            "progress_hooks": [progress_hook],
            "quiet": False,
            "noplaylist": True,
            "restrictfilenames": True,
            "retries": 15,
            "fragment_retries": 15,
            "abort_on_unavailable_fragment": False,
            "skip_unavailable_fragments": True,
        }

        # Selector de calidad / formato
        if quality == "Solo Audio (MP3)":
            opts["format"] = "bestaudio/best"
            opts["postprocessors"] = [
                {
                    "key": "FFmpegExtractAudio",
                    "preferredcodec": "mp3",
                    "preferredquality": "192",
                }
            ]
        elif quality == "1080p":
            opts["format"] = "bv*[height<=1080]+ba/b[height<=1080]/b"
            opts["merge_output_format"] = "mp4"
        elif quality == "720p":
            opts["format"] = "bv*[height<=720]+ba/b[height<=720]/b"
            opts["merge_output_format"] = "mp4"
        else:
            opts["format"] = "bv*+ba/b"
            opts["merge_output_format"] = "mp4"

        # Reglas específicas por dominio
        if "youtube.com" in domain or "youtu.be" in domain:
            opts["js_runtimes"] = {"deno": {}, "node": {}}
            if os.path.exists(COOKIES_YT_FILE):
                opts["cookiefile"] = COOKIES_YT_FILE
        elif "pornhub.com" in domain:
            opts["sleep_interval"] = 2
            if os.path.exists(COOKIES_PH_FILE):
                opts["cookiefile"] = COOKIES_PH_FILE
        elif any(site in domain for site in ("tiktok.com", "x.com", "twitter.com")):
            opts["sleep_interval"] = 1

        return opts

    def _download_worker(self, task_id: str):
        task = self.tasks.get(task_id)
        if not task:
            with self.lock:
                self.active_downloads -= 1
            self.download_queue.task_done()
            return

        url = task["url"]
        quality = task["quality"]
        title_emitted = False

        def progress_hook(d):
            nonlocal title_emitted
            if task_id in self.cancelled_tasks:
                raise DownloadCancelledError()

            if not title_emitted:
                info_dict = d.get("info_dict") or {}
                title = info_dict.get("title")
                if title:
                    title_emitted = True
                    task["title"] = title
                    self._emit("on_title", task_id, title)

            if d["status"] == "downloading":
                total = d.get("total_bytes") or d.get("total_bytes_estimate")
                downloaded = d.get("downloaded_bytes") or 0
                if total and total > 0:
                    fraction = min(1.0, max(0.0, downloaded / total))
                else:
                    raw = ANSI_RE.sub("", d.get("_percent_str", "0")).replace("%", "").strip()
                    try:
                        fraction = min(1.0, max(0.0, float(raw) / 100.0))
                    except ValueError:
                        fraction = 0.0

                speed = ANSI_RE.sub("", d.get("_speed_str", "")).strip()
                task["status"] = "Descargando"
                self._emit("on_progress", task_id, fraction, speed)

            elif d["status"] == "finished":
                task["status"] = "Procesando"
                self._emit("on_status", task_id, "Procesando archivo...")

        ydl_opts = self._build_ydl_opts(url, quality, progress_hook)

        try:
            task["status"] = "Iniciando"
            self._emit("on_status", task_id, "Iniciando descarga...")

            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=True)
                if info:
                    title = info.get("title") or task["title"]
                    task["title"] = title
                    self._emit("on_title", task_id, title)
                    filepath = ydl.prepare_filename(info)
                    if quality == "Solo Audio (MP3)":
                        filepath = os.path.splitext(filepath)[0] + ".mp3"
                    elif os.path.exists(os.path.splitext(filepath)[0] + ".mp4"):
                        filepath = os.path.splitext(filepath)[0] + ".mp4"
                    task["filepath"] = filepath

            if task_id not in self.cancelled_tasks:
                task["status"] = "Completado"
                self._emit("on_complete", task_id, task["filepath"])

        except DownloadCancelledError:
            pass
        except Exception as e:
            if task_id not in self.cancelled_tasks and task_id in self.tasks:
                task["status"] = "Error"
                clean_err = ANSI_RE.sub("", str(e)).strip()
                self._emit("on_error", task_id, clean_err)
        finally:
            with self.lock:
                self.active_downloads -= 1
            self.download_queue.task_done()
            self.save_queue()