import customtkinter as ctk
from ui_app import VideoDownloaderUI

if __name__ == "__main__":
    root = ctk.CTk()
    app = VideoDownloaderUI(root)
    root.mainloop()