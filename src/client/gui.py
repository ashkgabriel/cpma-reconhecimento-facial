import customtkinter as ctk
from .facial_client import FacialRecognitionClient

def main():
    """Função principal para iniciar o cliente"""
    ctk.set_appearance_mode("Dark")
    ctk.set_default_color_theme("blue")
    
    app = FacialRecognitionClient()
    app.protocol("WM_DELETE_WINDOW", app.on_closing)
    app.mainloop()

if __name__ == "__main__":
    main()