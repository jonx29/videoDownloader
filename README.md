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

- **Descargas simultáneas con cola inteligente:** Permite descargar hasta **3 videos (o pistas de audio) de forma simultánea**. Los enlaces adicionales quedan en cola y arrancan automáticamente al liberarse un espacio.
- **Selector de calidad y formato:** Permite elegir antes de encolar entre **Mejor calidad**, **1080p**, **720p** o **Solo Audio (MP3)**.
- **Interfaz moderna basada en tarjetas:** Muestra el título real del video, etiqueta de plataforma, barra de progreso visual, velocidad de descarga (MB/s), botón de pegado rápido y acceso directo al archivo al finalizar.
- **Control total por descarga:** Soporta **cancelación real** de descargas activas, **reintento en un clic** ante errores y cola persistente en `Descargas/queue.txt`.
- **Configuración separada por dominio:** Aplica reglas, cabeceras y cookies (`cookies.txt` / `cookies_yt.txt`) de forma independiente según el sitio, con indicador visual de estado en la interfaz.
- **Soporte anti-bloqueo:** Compatible con `curl_cffi` (impersonation TLS) y resolución de retos JS (`Deno` / `Node.js`) para YouTube.

---

## Estructura del proyecto

```text
videoDownloader/
├── main_descargas.py   # Punto de entrada de la aplicación
├── ui_app.py           # Interfaz gráfica en CustomTkinter (Frontend)
├── downloader_core.py  # Motor de descargas, cola y hilos con yt-dlp (Backend)
├── Descargas/          # Carpeta generada automáticamente para videos y queue.txt
└── README.md
```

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
