import customtkinter as ctk
import cv2
import requests
import json
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import time
import threading
from datetime import datetime
import os

from src.shared.config import Config


class CatracaClient(ctk.CTk):
    def __init__(self):
        super().__init__()

        # Configuração da janela para modo tela cheia (ideal para catraca)
        self.title("Delta-Go Catraca")
        self.attributes('-fullscreen', True)  # Tela cheia
        self.configure(fg_color="black")  # Fundo preto para melhor contraste

        # Variáveis de estado
        self.verification_status = "standby"  # standby, processing, granted, denied
        self.current_user = None
        self.last_verification_time = 0
        self.verification_cooldown = 3  # segundos entre verificações

        # Configuração da câmera
        self.cap = cv2.VideoCapture(Config.CAMERA_INDEX)
        if not self.cap.isOpened():
            self.cap = cv2.VideoCapture(1)
        if not self.cap.isOpened():
            self.show_error_state("Erro: Câmera não detectada")
            self.cap = None
        else:
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

        # Conexão com servidor
        self.server_connected = self.test_server_connection()

        self.create_widgets()
        self.update_frame()
        self.update_clock()

    def create_widgets(self):
        # Frame principal que ocupa toda a tela
        self.main_frame = ctk.CTkFrame(self, fg_color="black", corner_radius=0)
        self.main_frame.pack(fill="both", expand=True)

        # Container do vídeo (centralizado)
        self.video_container = ctk.CTkFrame(self.main_frame, fg_color="black", width=800, height=600)
        self.video_container.pack(expand=True, pady=50)
        self.video_container.pack_propagate(False)

        # Canvas para exibição do vídeo com moldura oval
        self.video_canvas = ctk.CTkCanvas(self.video_container, width=800, height=600,
                                          bg="black", highlightthickness=0)
        self.video_canvas.pack()

        # Labels de status
        self.status_label = ctk.CTkLabel(self.main_frame, text="",
                                         font=ctk.CTkFont(size=28, weight="bold"),
                                         text_color="white")
        self.status_label.pack(pady=10)

        self.user_label = ctk.CTkLabel(self.main_frame, text="",
                                       font=ctk.CTkFont(size=24),
                                       text_color="white")
        self.user_label.pack(pady=5)

        self.instruction_label = ctk.CTkLabel(self.main_frame,
                                              text="Posicione seu rosto na área destacada",
                                              font=ctk.CTkFont(size=18),
                                              text_color="lightgray")
        self.instruction_label.pack(pady=20)

        # Barra de status inferior
        self.bottom_frame = ctk.CTkFrame(self.main_frame, fg_color="black", height=50)
        self.bottom_frame.pack(side="bottom", fill="x", pady=10)
        self.bottom_frame.pack_propagate(False)

        # Data e hora
        self.clock_label = ctk.CTkLabel(self.bottom_frame, text="",
                                        font=ctk.CTkFont(size=16),
                                        text_color="white")
        self.clock_label.pack(side="left", padx=20)

        # Status da conexão
        self.connection_label = ctk.CTkLabel(self.bottom_frame, text="",
                                             font=ctk.CTkFont(size=16),
                                             text_color="white")
        self.connection_label.pack(side="right", padx=20)

        self.update_connection_status()

    def create_oval_mask(self, width, height):
        """Cria máscara oval para o vídeo"""
        mask = Image.new("L", (width, height), 0)
        draw = ImageDraw.Draw(mask)

        # Desenha oval centralizado
        oval_size = min(width, height) - 100
        x1 = (width - oval_size) // 2
        y1 = (height - oval_size) // 2
        x2 = x1 + oval_size
        y2 = y1 + oval_size

        draw.ellipse([x1, y1, x2, y2], fill=255)
        return mask

    def update_frame(self):
        """Atualiza o frame da câmera"""
        if self.cap and self.verification_status != "processing":
            ret, frame = self.cap.read()
            if ret:
                # Espelhar a imagem
                frame = cv2.flip(frame, 1)

                # Converter para PIL Image
                cv2image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                pil_image = Image.fromarray(cv2image)

                # Redimensionar para o canvas
                display_image = pil_image.resize((800, 600), Image.Resampling.LANCZOS)

                # Aplicar máscara oval
                mask = self.create_oval_mask(800, 600)
                masked_image = Image.new("RGBA", (800, 600), (0, 0, 0, 0))
                masked_image.paste(display_image, (0, 0), mask=mask)

                # Converter para PhotoImage
                self.photo = ctk.CTkImage(light_image=masked_image, dark_image=masked_image, size=(800, 600))

                # Atualizar canvas
                self.video_canvas.delete("all")
                self.video_canvas.create_image(400, 300, image=self.photo)

                # Desenhar moldura baseada no status
                self.draw_frame_border()

                # Verificação automática no modo standby
                if self.verification_status == "standby":
                    current_time = time.time()
                    if current_time - self.last_verification_time > self.verification_cooldown:
                        self.auto_verify_face(frame)

        self.after(50, self.update_frame)

    def draw_frame_border(self):
        """Desenha a borda ao redor do oval baseada no status"""
        oval_size = min(800, 600) - 100
        x1 = (800 - oval_size) // 2
        y1 = (600 - oval_size) // 2
        x2 = x1 + oval_size
        y2 = y1 + oval_size

        border_width = 8
        colors = {
            "standby": "gray",
            "processing": "yellow",
            "granted": "green",
            "denied": "red"
        }

        color = colors.get(self.verification_status, "gray")
        self.video_canvas.create_oval(x1, y1, x2, y2,
                                      outline=color, width=border_width)

    def auto_verify_face(self, frame):
        """Verificação facial automática quando detecta movimento/rosto"""
        try:
            # Detecção simples de rosto para evitar verificações desnecessárias
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
            faces = face_cascade.detectMultiScale(gray, 1.1, 4, minSize=(100, 100))

            if len(faces) > 0:
                self.verify_face(frame)
        except:
            pass

    def verify_face(self, frame):
        """Executa a verificação facial em thread separada"""
        if self.verification_status == "processing":
            return

        self.last_verification_time = time.time()
        self.verification_status = "processing"
        self.update_ui_status()

        # Thread para não travar a interface
        thread = threading.Thread(target=self._verify_face_thread, args=(frame,))
        thread.daemon = True
        thread.start()

    def _verify_face_thread(self, frame):
        """Thread de verificação facial"""
        try:
            # Preparar imagem para envio
            frame_resized = cv2.resize(frame, (320, 240))
            _, buffer = cv2.imencode('.jpg', frame_resized)
            image_data = buffer.tobytes()

            files = {'file': ('image.jpg', image_data, 'image/jpeg')}

            response = requests.post(f"{Config.get_server_url()}/verify", files=files, timeout=10)
            response.raise_for_status()
            result = response.json()

            if result.get("access"):
                user = result.get("user", {})
                self.verification_status = "granted"
                self.current_user = user

                # Feedback sonoro (simulado)
                self.play_sound("granted")
            else:
                self.verification_status = "denied"
                self.play_sound("denied")

        except Exception as e:
            print(f"Erro na verificação: {e}")
            self.verification_status = "denied"

        # Atualizar UI na thread principal
        self.after(0, self.update_ui_status)

        # Voltar para standby após delay
        self.after(3000, self.reset_to_standby)

    def update_ui_status(self):
        """Atualiza a interface baseada no status atual"""
        status_config = {
            "standby": {
                "text": "Delta-Go Catraca",
                "user_text": "Sistema Pronto",
                "instruction": "Posicione seu rosto na área destacada",
                "bg_color": "black"
            },
            "processing": {
                "text": "VERIFICANDO...",
                "user_text": "Analisando rosto",
                "instruction": "Aguarde a verificação",
                "bg_color": "black"
            },
            "granted": {
                "text": "ACESSO LIBERADO",
                "user_text": f"Bem-vindo(a), {self.current_user.get('name', 'Usuário')}!",
                "instruction": "Acesso autorizado",
                "bg_color": "#006400"  # Verde escuro
            },
            "denied": {
                "text": "ACESSO NEGADO",
                "user_text": "Usuário não autorizado",
                "instruction": "Tente novamente ou contate o administrador",
                "bg_color": "#8B0000"  # Vermelho escuro
            }
        }

        config = status_config.get(self.verification_status, status_config["standby"])

        self.status_label.configure(text=config["text"])
        self.user_label.configure(text=config["user_text"])
        self.instruction_label.configure(text=config["instruction"])
        self.main_frame.configure(fg_color=config["bg_color"])

        # Efeitos visuais especiais
        if self.verification_status == "granted":
            self.status_label.configure(text_color="#00FF00")  # Verde brilhante
        elif self.verification_status == "denied":
            self.status_label.configure(text_color="#FF0000")  # Vermelho brilhante
        else:
            self.status_label.configure(text_color="white")

    def reset_to_standby(self):
        """Volta para o estado standby"""
        self.verification_status = "standby"
        self.current_user = None
        self.update_ui_status()

    def update_clock(self):
        """Atualiza relógio em tempo real"""
        now = datetime.now()
        clock_text = now.strftime("%d/%m/%Y %H:%M:%S")
        self.clock_label.configure(text=clock_text)
        self.after(1000, self.update_clock)

    def update_connection_status(self):
        """Atualiza status da conexão"""
        if self.server_connected:
            self.connection_label.configure(text="✅ Conectado", text_color="#00FF00")
        else:
            self.connection_label.configure(text="❌ Servidor Offline", text_color="#FF0000")

    def test_server_connection(self):
        """Testa conexão com o servidor"""
        try:
            response = requests.get(f"{Config.get_server_url()}/health", timeout=5)
            return response.status_code == 200
        except:
            return False

    def play_sound(self, sound_type):
        """Reproduz feedback sonoro (implementação básica)"""
        # Em uma implementação real, você usaria uma biblioteca de áudio
        # Por enquanto, apenas simula com print
        sounds = {
            "granted": "🔊 Beep de acesso liberado",
            "denied": "🔊 Beep de acesso negado"
        }
        print(sounds.get(sound_type, ""))

    def show_error_state(self, message):
        """Mostra estado de erro"""
        error_label = ctk.CTkLabel(self, text=message,
                                   font=ctk.CTkFont(size=24, weight="bold"),
                                   text_color="red")
        error_label.pack(expand=True)

    def on_closing(self):
        """Função de cleanup"""
        if self.cap:
            self.cap.release()
        self.destroy()


def main():
    """Função principal para iniciar o cliente de catraca"""
    ctk.set_appearance_mode("Dark")
    ctk.set_default_color_theme("blue")

    app = CatracaClient()
    app.protocol("WM_DELETE_WINDOW", app.on_closing)
    app.mainloop()


if __name__ == "__main__":
    main()