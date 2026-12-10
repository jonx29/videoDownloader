<h1 align="center">Video Downloader GUI</h1>
<p align="center">
  Aplicación de escritorio en Python con interfaz gráfica para descargar videos en cola usando <strong>yt-dlp</strong>.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.9+-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python" />
  <img src="https://img.shields.io/badge/Tkinter-GUI-FF6F00?style=for-the-badge" alt="Tkinter" />
  <img src="https://img.shields.io/badge/yt--dlp-Powered-red?style=for-the-badge" alt="yt-dlp" />
  <img src="https://img.shields.io/badge/FFmpeg-Required-007808?style=for-the-badge&logo=ffmpeg&logoColor=white" alt="FFmpeg" />
</p>

---

## Características

- **Cola de descargas (Queue):** Permite agregar múltiples URLs mientras hay una descarga activa.
- **Ejecución en segundo plano:** Usa hilos (`threading`) para evitar que la ventana se congele durante la descarga.
- **Soporte anti-bloqueo:** Compatible con `curl_cffi` (impersonation) y archivo `cookies.txt` para sitios con restricciones.
- **Registro en tiempo real:** Consola integrada en la interfaz para monitorear el estado de cada enlace.

## Requisitos previos

- **Python 3.9 o superior**
- **FFmpeg:** Descarga `ffmpeg.exe` desde [gyan.dev](https://www.gyan.dev/ffmpeg/builds/) y colócalo en la raíz del proyecto junto al script principal.

## Instalación y uso

1. **Clona el repositorio:**
   ```bash
   git clone [https://github.com/jonx29/videoDownloader.git](https://github.com/jonx29/videoDownloader.git)
   cd video-downloader

2. **Crea y activa un entorno virtual:**   
   ```bash
   python -m venv .venv

   # En Windows:
   .venv\Scripts\activate

3. **Instala las dependencias:**
   ```bash
   pip install yt-dlp curl_cffi

4. **Ejecuta la aplicación:**
   ```bash
   python main_descargas.py
   

## Uso con cookies (Opcional)
Si un sitio web bloquea la descarga con errores 403 o 410:

Exporta tus cookies del navegador en formato Netscape usando una extensión como Get cookies.txt LOCALLY.

Guarda el archivo como cookies.txt en la raíz del proyecto (este archivo está ignorado en `.gitignore` por seguridad).

