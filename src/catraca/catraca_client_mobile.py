import customtkinter as ctk
import cv2
import requests
import numpy as np
from PIL import Image, ImageDraw
import time
import threading
from datetime import datetime
import sys

from src.shared.config import Config


class CatracaMobileClient(ctk.CTk):
    def __init__(self):
        super().__init__()

        # 🔥 CONFIGURAÇÕES PRINCIPAIS PARA MOBILE 🔥
        self.MOBILE_WIDTH = 480  # Largura típica de mobile (ex: 480x800)
        self.MOBILE_HEIGHT = 800  # Altura típica de mobile
        self.VIDEO_WIDTH = 400  # Largura do vídeo reduzida
        self.VIDEO_HEIGHT = 300  # Altura do vídeo reduzida

        # Configuração da janela para proporção mobile
        self.title("Delta-Go Mobile")
        self.geometry(f"{self.MOBILE_WIDTH}x{self.MOBILE_HEIGHT}")
        self.attributes('-fullscreen', True)  # Mantém tela cheia mas com proporção mobile
        self.configure(fg_color="black")

        # Variáveis de estado
        self.verification_status = "standby"
        self.current_user = None
        self.last_verification_time = 0
        self.verification_cooldown = 3

        # Inicialização da câmera
        self.cap = self.initialize_camera()
        self.current_frame = None

        self.create_widgets()
        self.update_frame()
        self.update_clock()
        self.update_connection_status()

    def initialize_camera(self):
        """Inicialização da câmera otimizada para mobile"""
        print("Inicializando câmera para mobile...")

        for index in [1, 1]:
            try:
                cap = cv2.VideoCapture(index)

                # 🔥 CONFIGURAÇÕES OTIMIZADAS PARA MOBILE 🔥
                cap.set(cv2.CAP_PROP_FRAME_WIDTH, 320)  # Resolução menor para performance
                cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 240)
                cap.set(cv2.CAP_PROP_FPS, 15)

                ret, frame = cap.read()
                if ret and frame is not None:
                    print(f"✅ Câmera {index} inicializada para mobile")
                    return cap
                else:
                    cap.release()

            except Exception as e:
                print(f"Erro na câmera {index}: {e}")
                if 'cap' in locals():
                    cap.release()

        print("⚠️ Usando modo de demonstração para mobile")
        return None

    def create_widgets(self):
        """Cria interface otimizada para mobile"""
        # Frame principal com proporção vertical
        self.main_frame = ctk.CTkFrame(self, fg_color="black", corner_radius=0)
        self.main_frame.pack(fill="both", expand=True)

        # 🔥 LOGO - TOPO DA TELA 🔥
        self.logo_frame = ctk.CTkFrame(self.main_frame, fg_color="black", height=120)
        self.logo_frame.pack(fill="x", pady=10)
        self.logo_frame.pack_propagate(False)

        self.logo_label = ctk.CTkLabel(self.logo_frame,
                                       text="Delta-Go",
                                       font=ctk.CTkFont(size=28, weight="bold"))  # 🔥 FONTE REDUZIDA
        self.logo_label.pack(expand=True)

        self.catraca_label = ctk.CTkLabel(self.logo_frame,
                                          text="Mobile",
                                          font=ctk.CTkFont(size=18),  # 🔥 FONTE REDUZIDA
                                          text_color="#FF0000")
        self.catraca_label.pack(expand=True)

        # 🔥 CONTAINER DO VÍDEO - CENTRALIZADO VERTICALMENTE 🔥
        self.video_container = ctk.CTkFrame(self.main_frame, fg_color="black",
                                            width=self.VIDEO_WIDTH, height=self.VIDEO_HEIGHT)
        self.video_container.pack(expand=True, pady=5)  # 🔥 MENOS ESPAÇAMENTO
        self.video_container.pack_propagate(False)

        self.video_canvas = ctk.CTkCanvas(self.video_container,
                                          width=self.VIDEO_WIDTH,
                                          height=self.VIDEO_HEIGHT,
                                          bg="black", highlightthickness=0)
        self.video_canvas.pack()

        # 🔥 ÁREA DE STATUS - COMPACTA 🔥
        self.status_label = ctk.CTkLabel(self.main_frame, text="SISTEMA PRONTO",
                                         font=ctk.CTkFont(size=20, weight="bold"),  # 🔥 FONTE MENOR
                                         text_color="white")
        self.status_label.pack(pady=5)  # 🔥 MENOS ESPAÇAMENTO

        self.user_label = ctk.CTkLabel(self.main_frame, text="Aguardando reconhecimento",
                                       font=ctk.CTkFont(size=14),  # 🔥 FONTE MENOR
                                       text_color="lightblue")
        self.user_label.pack(pady=2)  # 🔥 MENOS ESPAÇAMENTO

        self.instruction_label = ctk.CTkLabel(self.main_frame,
                                              text="Posicione o rosto na área",
                                              font=ctk.CTkFont(size=12),  # 🔥 FONTE MENOR
                                              text_color="lightgray")
        self.instruction_label.pack(pady=5)

        # 🔥 BOTÃO MANUAL (OPCIONAL) - PARA TESTES EM MOBILE 🔥
        self.button_frame = ctk.CTkFrame(self.main_frame, fg_color="black", height=60)
        self.button_frame.pack(fill="x", pady=10)
        self.button_frame.pack_propagate(False)

        self.manual_verify_btn = ctk.CTkButton(self.button_frame,
                                               text="🔍 Verificar Agora",
                                               font=ctk.CTkFont(size=14),
                                               height=40,
                                               command=self.manual_verify)
        self.manual_verify_btn.pack(padx=50, pady=10, fill="x")

        # 🔥 BARRA DE STATUS INFERIOR - COMPACTA 🔥
        self.bottom_frame = ctk.CTkFrame(self.main_frame, fg_color="black", height=35)
        self.bottom_frame.pack(side="bottom", fill="x", pady=2)  # 🔥 MENOS ESPAÇO
        self.bottom_frame.pack_propagate(False)

        # Data e hora
        self.clock_label = ctk.CTkLabel(self.bottom_frame, text="",
                                        font=ctk.CTkFont(size=11),  # 🔥 FONTE MENOR
                                        text_color="white")
        self.clock_label.pack(side="left", padx=10)  # 🔥 MENOS PADDING

        # Status da conexão
        self.connection_label = ctk.CTkLabel(self.bottom_frame, text="",
                                             font=ctk.CTkFont(size=11),  # 🔥 FONTE MENOR
                                             text_color="white")
        self.connection_label.pack(side="right", padx=10)  # 🔥 MENOS PADDING

        # Indicador de câmera
        camera_status = "✅ Câmera" if self.cap else "❌ Câmera"
        self.camera_label = ctk.CTkLabel(self.bottom_frame, text=camera_status,
                                         font=ctk.CTkFont(size=11),  # 🔥 FONTE MENOR
                                         text_color="green" if self.cap else "red")
        self.camera_label.pack(side="right", padx=10)  # 🔥 MENOS PADDING

    def create_oval_mask(self, width, height):
        """Cria máscara oval otimizada para mobile"""
        mask = Image.new("L", (width, height), 0)
        draw = ImageDraw.Draw(mask)

        # 🔥 OVAL MAIS COMPACTO PARA MOBILE 🔥
        oval_size = min(width, height) - 40  # 🔥 MENOS MARGEM
        x1 = (width - oval_size) // 2
        y1 = (height - oval_size) // 2
        x2 = x1 + oval_size
        y2 = y1 + oval_size

        draw.ellipse([x1, y1, x2, y2], fill=255)
        return mask

    def update_frame(self):
        """Atualiza o frame otimizado para mobile"""
        try:
            if self.cap:
                ret, frame = self.cap.read()
                if ret and frame is not None:
                    frame = cv2.flip(frame, 1)
                    self.current_frame = frame

                    # Converter para PIL
                    cv2image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                    pil_image = Image.fromarray(cv2image)

                    # 🔥 REDIMENSIONAR PARA TAMANHO MOBILE 🔥
                    display_image = pil_image.resize((self.VIDEO_WIDTH, self.VIDEO_HEIGHT),
                                                     Image.Resampling.LANCZOS)
                    mask = self.create_oval_mask(self.VIDEO_WIDTH, self.VIDEO_HEIGHT)
                    masked_image = Image.new("RGBA", (self.VIDEO_WIDTH, self.VIDEO_HEIGHT), (0, 0, 0, 0))
                    masked_image.paste(display_image, (0, 0), mask=mask)

                    # Atualizar canvas
                    from PIL import ImageTk
                    self.photo = ImageTk.PhotoImage(masked_image)

                    self.video_canvas.delete("all")
                    self.video_canvas.create_image(self.VIDEO_WIDTH // 2, self.VIDEO_HEIGHT // 2,
                                                   image=self.photo)

                    # Verificação automática
                    self.auto_verification_check(frame)
                else:
                    self.show_fallback_image()
            else:
                self.show_fallback_image()

        except Exception as e:
            print(f"Erro ao atualizar frame: {e}")
            self.show_fallback_image()

        self.after(100, self.update_frame)

    def show_fallback_image(self):
        """Fallback image para mobile"""
        try:
            fallback_img = Image.new("RGB", (self.VIDEO_WIDTH, self.VIDEO_HEIGHT), color=(40, 40, 40))
            draw = ImageDraw.Draw(fallback_img)

            center_x, center_y = self.VIDEO_WIDTH // 2, self.VIDEO_HEIGHT // 2
            draw.ellipse([center_x - 30, center_y - 30, center_x + 30, center_y + 30],
                         outline="white", width=2)  # 🔥 ÍCONE MENOR

            from PIL import ImageTk
            self.fallback_photo = ImageTk.PhotoImage(fallback_img)
            self.video_canvas.delete("all")
            self.video_canvas.create_image(self.VIDEO_WIDTH // 2, self.VIDEO_HEIGHT // 2,
                                           image=self.fallback_photo)

        except Exception as e:
            print(f"Erro no fallback image: {e}")

    def manual_verify(self):
        """Verificação manual para mobile"""
        if self.current_frame is not None:
            self.verify_face(self.current_frame)

    # 🔥 MÉTODOS RESTANTES SÃO OS MESMOS (com ajustes de tamanho) 🔥
    def auto_verification_check(self, frame):
        if (self.verification_status == "standby" and
                time.time() - self.last_verification_time > self.verification_cooldown):
            if self.detect_face(frame):
                self.verify_face(frame)

    def detect_face(self, frame):
        try:
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            face_cascade = cv2.CascadeClassifier(
                cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
            )
            faces = face_cascade.detectMultiScale(gray, 1.1, 4, minSize=(80, 80))  # 🔥 DETECÇÃO MAIS SENSÍVEL
            return len(faces) > 0
        except:
            return False

    def verify_face(self, frame):
        if self.verification_status == "processing":
            return

        self.last_verification_time = time.time()
        self.verification_status = "processing"
        self.update_ui_status()

        thread = threading.Thread(target=self._verify_face_thread, args=(frame,))
        thread.daemon = True
        thread.start()

    def _verify_face_thread(self, frame):
        try:
            frame_resized = cv2.resize(frame, (240, 180))  # 🔥 IMAGEM MENOR PARA MOBILE
            _, buffer = cv2.imencode('.jpg', frame_resized, [cv2.IMWRITE_JPEG_QUALITY, 70])
            image_data = buffer.tobytes()

            files = {'file': ('image.jpg', image_data, 'image/jpeg')}

            response = requests.post(f"{Config.get_server_url()}/verify",
                                     files=files,
                                     timeout=10)

            if response.status_code == 200:
                result = response.json()

                if result.get("access"):
                    self.verification_status = "granted"
                    self.current_user = result.get("user", {})
                    print("🔊 Acesso liberado!")
                else:
                    self.verification_status = "denied"
                    print("🔊 Acesso negado")
            else:
                self.verification_status = "denied"

        except Exception as e:
            print(f"Erro na verificação: {e}")
            self.verification_status = "denied"

        self.after(0, self.update_ui_status)
        self.after(3000, self.reset_to_standby)

    def update_ui_status(self):
        status_config = {
            "standby": {
                "status_text": "SISTEMA PRONTO",
                "status_color": "white",
                "user_text": "Aguardando reconhecimento",
                "user_color": "lightblue",
                "instruction": "Posicione o rosto na área",
                "bg_color": "black",
                "border_color": "gray"
            },
            "processing": {
                "status_text": "VERIFICANDO...",
                "status_color": "yellow",
                "user_text": "Analisando identidade",
                "user_color": "yellow",
                "instruction": "Aguarde a verificação",
                "bg_color": "black",
                "border_color": "yellow"
            },
            "granted": {
                "status_text": "ACESSO LIBERADO",
                "status_color": "#00FF00",
                "user_text": self._get_user_display_name(),
                "user_color": "#00FF00",
                "instruction": "Acesso autorizado ✅",
                "bg_color": "#002200",
                "border_color": "#00FF00"
            },
            "denied": {
                "status_text": "ACESSO NEGADO",
                "status_color": "#FF0000",
                "user_text": "Usuário não autorizado",
                "user_color": "#FF0000",
                "instruction": "Tente novamente",
                "bg_color": "#220000",
                "border_color": "#FF0000"
            }
        }

        config = status_config.get(self.verification_status, status_config["standby"])

        self.status_label.configure(text=config["status_text"],
                                    text_color=config["status_color"])
        self.user_label.configure(text=config["user_text"],
                                  text_color=config["user_color"])
        self.instruction_label.configure(text=config["instruction"])
        self.main_frame.configure(fg_color=config["bg_color"])

        self.draw_oval_border(config["border_color"])

    def _get_user_display_name(self):
        if self.current_user and isinstance(self.current_user, dict):
            name = self.current_user.get('name', 'Usuário')
            # 🔥 NOME MAIS CURTO PARA MOBILE 🔥
            if len(name) > 15:
                name = name[:15] + "..."
            return f"Bem-vindo(a), {name}!"
        return "Acesso liberado!"

    def draw_oval_border(self, color):
        self.video_canvas.delete("border")

        oval_size = min(self.VIDEO_WIDTH, self.VIDEO_HEIGHT) - 40
        x1 = (self.VIDEO_WIDTH - oval_size) // 2
        y1 = (self.VIDEO_HEIGHT - oval_size) // 2
        x2 = x1 + oval_size
        y2 = y1 + oval_size

        border_width = 4  # 🔥 BORDA MAIS FINA
        self.video_canvas.create_oval(x1, y1, x2, y2,
                                      outline=color, width=border_width, tags="border")

    def reset_to_standby(self):
        self.verification_status = "standby"
        self.current_user = None
        self.update_ui_status()

    def update_clock(self):
        now = datetime.now()
        clock_text = now.strftime("%d/%m/%Y %H:%M:%S")
        self.clock_label.configure(text=clock_text)
        self.after(1000, self.update_clock)

    def update_connection_status(self):
        try:
            response = requests.get(f"{Config.get_server_url()}/health", timeout=3)
            connected = response.status_code == 200
            status_text = "✅ Online" if connected else "❌ Offline"
            color = "#00FF00" if connected else "#FF0000"
        except:
            status_text = "❌ Offline"
            color = "#FF0000"

        self.connection_label.configure(text=status_text, text_color=color)
        self.after(5000, self.update_connection_status)

    def on_closing(self):
        if self.cap:
            self.cap.release()
        cv2.destroyAllWindows()
        self.destroy()


def main():
    ctk.set_appearance_mode("Dark")
    ctk.set_default_color_theme("blue")

    try:
        app = CatracaMobileClient()
        app.protocol("WM_DELETE_WINDOW", app.on_closing)
        print("=" * 50)
        print("Delta-Go Mobile Catraca inicializada")
        print(f"Tamanho: 480x800 (Mobile)")
        print("Pressione Ctrl+C para sair")
        print("=" * 50)
        app.mainloop()
    except KeyboardInterrupt:
        print("\nSaindo...")
    except Exception as e:
        print(f"Erro fatal: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()