<h1 align="center">🎬 Video Downloader GUI</h1>
<p align="center">
  Aplicación de escritorio en Python con interfaz gráfica para descargar videos y audio en cola de múltiples plataformas usando <strong>yt-dlp</strong>.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.9+-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python" />
  <img src="https://img.shields.io/badge/CustomTkinter-GUI-1F6AA5?style=for-the-badge&logo=python&logoColor=white" alt="CustomTkinter" />
  <img src="https://img.shields.io/badge/yt--dlp-Powered-red?style=for-the-badge&logo=yt-dlp&logoColor=white" alt="yt-dlp" />
  <img src="https://img.shields.io/badge/FFmpeg-Required-007808?style=for-the-badge&logo=ffmpeg&logoColor=white" alt="FFmpeg" />
</p>

---

## Características

- **Descargas simultáneas con cola inteligente:** Permite descargar hasta **3 videos (o pistas de audio en el caso de SoundCloud) de forma simultánea**. Cualquier enlace adicional queda en cola y comienza automáticamente en cuanto finaliza una descarga activa.
- **Cola persistente:** Las descargas pendientes o fallidas se guardan automáticamente en `Descargas/queue.txt` para retomarse al volver a abrir la aplicación.
- **Soporte multiplataforma:** Probado y funcional en **YouTube, TikTok, X (Twitter), Reddit, Instagram, Facebook, Twitch, Vimeo, Dailymotion y SoundCloud**.
- **Configuración separada por dominio:** Aplica reglas, cabeceras y cookies de forma independiente según la plataforma para evitar conflictos entre sitios.
- **Ejecución en segundo plano:** Usa hilos (`threading`) para mantener la interfaz fluida sin congelamientos.
- **Soporte anti-bloqueo:** Compatible con `curl_cffi` (impersonation TLS), resolución de retos JS para YouTube y archivos de cookies (`cookies.txt` / `cookies_yt.txt`).

---

## Requisitos previos

- **Python 3.9 o superior**
- **FFmpeg:** Necesario para unir flujos de video y audio separados (como en YouTube o Reddit). Descarga `ffmpeg.exe` desde [gyan.dev](https://www.gyan.dev/ffmpeg/builds/) y colócalo en la raíz del proyecto junto a `main_descargas.py` (o agrégalo al `PATH` del sistema).
- **Runtime de JavaScript (Deno o Node.js):** Requerido por `yt-dlp` para resolver los retos dinámicos (`n challenge` / EJS) de YouTube.
  - En Windows puedes instalar Deno rápidamente desde la terminal:
    ```bash
    winget install DenoLand.Deno
    ```

---

## Instalación y uso

1. **Clona el repositorio:**
   ```bash
   git clone [https://github.com/jonx29/videoDownloader.git](https://github.com/jonx29/videoDownloader.git)
   cd videoDownloader
   
2. **Crea y activa un entorno virtual:**
   ```bash
   python -m venv .venv

   # En Windows (PowerShell):
   .venv\Scripts\activate
   
3. **Instala las dependencias:**
   ```bash
    pip install customtkinter "yt-dlp[default]" curl_cffi
   
4. **Ejecuta la aplicación:**
   ```bash
    python main_descargas.py

## Solución de problemas y actualización de librerías
Las plataformas de video actualizan constantemente sus sistemas anti-bots y formatos de streaming (errores HTTP 403, HTTP 410, SABR, falsos positivos de DRM o n challenge solving failed). Si una descarga falla en un sitio que antes funcionaba, actualiza las librerías dentro de tu entorno virtual (.venv):

1. **Actualización principal de yt-dlp con soporte completo (EJS / YouTube):**
   ```bash
    pip install -U "yt-dlp[default]"
   
2. **Si YouTube sigue fallando por cambios muy recientes (versión nightly):**
   ```bash
    pip install --upgrade --pre yt-dlp
    
   # Si Windows bloquea o corrompe una actualización anterior (reinstalación forzada):
   # (Cierra primero la aplicacion y cualquier proceso de Python activo).
    
   pip install --upgrade --force-reinstall yt-dlp

3. **Actualizar el módulo de suplantación de red (anti-bloqueo TLS):**
   ```bash
    pip install --upgrade curl_cffi

## Uso con cookies (Opcional)
Si un sitio web bloquea la descarga con errores 403, 410 o solicita verificación de edad/sesión:
1. Exporta tus cookies del navegador en formato Netscape usando una extensión como Get cookies.txt LOCALLY.
2. Guarda el archivo en la raíz del proyecto según la plataforma:
   - cookies.txt para Pornhub u otros sitios con restricciones.
   - cookies_yt.txt para videos de YouTube que requieran sesión o verificación de edad.

(Los archivos .txt están ignorados en .gitignore para proteger tus sesiones).
