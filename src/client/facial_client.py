import customtkinter as ctk
import cv2
import requests
import json
import numpy as np
from PIL import Image

from .widgets.oval_video_frame import OvalVideoFrame
from src.shared.config import Config

class FacialRecognitionClient(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title(Config.WINDOW_TITLE)
        self.geometry("1000x700")
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Variáveis de estado
        self.verification_status = "idle"  # idle, processing, granted, denied
        self.current_user = None

        self.create_widgets()

        self.cap = cv2.VideoCapture(Config.CAMERA_INDEX)  # Inicia a captura da webcam
        if not self.cap.isOpened():
            # Tenta outra câmera se a padrão falhar
            self.cap = cv2.VideoCapture(1)
        if not self.cap.isOpened():
            self.show_message("Erro: Não foi possível acessar a webcam.", "red")
            self.cap = None
        else:
            # Configurar resolução da câmera para melhor qualidade
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

        self.update_frame()  # Inicia o loop para atualizar a webcam

    def create_widgets(self):
        # Frame da barra lateral
        self.sidebar_frame = ctk.CTkFrame(self, width=220, corner_radius=0)
        self.sidebar_frame.grid(row=0, column=0, sticky="nsew")
        self.sidebar_frame.grid_rowconfigure(5, weight=1)

        # Título da barra lateral
        self.logo_label = ctk.CTkLabel(self.sidebar_frame, text="Controle de Acesso",
                                       font=ctk.CTkFont(size=22, weight="bold"))
        self.logo_label.grid(row=0, column=0, padx=20, pady=(30, 20))

        # Botões de navegação
        button_font = ctk.CTkFont(size=14)
        
        self.register_button = ctk.CTkButton(self.sidebar_frame, text="Registrar Novo Usuário",
                                             font=button_font, height=40,
                                             command=self.show_register_frame)
        self.register_button.grid(row=1, column=0, padx=20, pady=10)

        self.verify_button = ctk.CTkButton(self.sidebar_frame, text="Verificar Acesso", 
                                          font=button_font, height=40,
                                          command=self.show_verify_frame)
        self.verify_button.grid(row=2, column=0, padx=20, pady=10)

        # Status do sistema
        self.status_frame = ctk.CTkFrame(self.sidebar_frame)
        self.status_frame.grid(row=4, column=0, padx=20, pady=20, sticky="ew")
        
        self.status_label = ctk.CTkLabel(self.status_frame, text="Status: Pronto", 
                                        font=ctk.CTkFont(size=12))
        self.status_label.pack(padx=10, pady=10)

        # Frame de exibição principal
        self.main_frame = ctk.CTkFrame(self)
        self.main_frame.grid(row=0, column=1, sticky="nsew", padx=20, pady=20)
        self.main_frame.grid_rowconfigure(0, weight=1)
        self.main_frame.grid_columnconfigure(0, weight=1)

        # Frame de visualização da webcam com máscara oval
        self.video_container = ctk.CTkFrame(self.main_frame)
        self.video_container.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
        self.video_container.grid_rowconfigure(0, weight=1)
        self.video_container.grid_columnconfigure(0, weight=1)

        # Widget de vídeo oval personalizado
        self.oval_video_frame = OvalVideoFrame(self.video_container, width=500, height=400)
        self.oval_video_frame.pack(expand=True)

        # Frame de informações do usuário
        self.user_info_frame = ctk.CTkFrame(self.main_frame, height=100)
        self.user_info_frame.grid(row=1, column=0, sticky="ew", padx=10, pady=(0, 10))
        self.user_info_frame.grid_columnconfigure(0, weight=1)
        
        self.user_name_label = ctk.CTkLabel(self.user_info_frame, text="Aguardando verificação...",
                                           font=ctk.CTkFont(size=16, weight="bold"))
        self.user_name_label.pack(pady=15)

        # Frame de mensagens
        self.message_label = ctk.CTkLabel(self.main_frame, text="", 
                                         font=ctk.CTkFont(size=14))
        self.message_label.grid(row=2, column=0, pady=(0, 10))

        # Frame de controles
        self.controls_frame = ctk.CTkFrame(self.main_frame)
        self.controls_frame.grid(row=3, column=0, sticky="ew", padx=10, pady=(0, 10))

        self.register_ui_frame = None
        self.verify_ui_frame = None
        self.show_verify_frame()  # Mostra o frame de verificação por padrão

    def update_frame(self):
        if self.cap:
            ret, frame = self.cap.read()
            if ret:
                # Espelhar a imagem para efeito espelho
                frame = cv2.flip(frame, 1)
                
                cv2image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                img = Image.fromarray(cv2image)
                
                # Atualizar o widget de vídeo oval
                self.oval_video_frame.update_video(img)
                self.current_frame = frame
                
                # Atualizar a borda baseada no status
                self.update_border_color()
        
        self.after(50, self.update_frame)  # Atualiza a cada 50ms (20fps)

    def update_border_color(self):
        """Atualiza a cor da borda baseada no status atual"""
        if self.verification_status == "idle":
            self.oval_video_frame.update_border("gray", 4)
        elif self.verification_status == "processing":
            self.oval_video_frame.update_border("yellow", 6)
        elif self.verification_status == "granted":
            self.oval_video_frame.update_border("green", 8)
        elif self.verification_status == "denied":
            self.oval_video_frame.update_border("red", 8)

    def capture_frame_to_bytes(self):
        if self.cap and hasattr(self, 'current_frame'):
            # Redimensionar a imagem para melhor performance
            frame_resized = cv2.resize(self.current_frame, (320, 240))
            _, buffer = cv2.imencode('.jpg', frame_resized)
            return buffer.tobytes()
        return None

    def show_register_frame(self):
        self.clear_ui_frames()
        self.message_label.configure(text="")
        self.verification_status = "idle"
        self.update_border_color()

        self.register_ui_frame = ctk.CTkFrame(self.controls_frame)
        self.register_ui_frame.pack(fill="x", padx=10, pady=10)

        # Grid para os campos de entrada
        self.register_ui_frame.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(self.register_ui_frame, text="Nome:", font=ctk.CTkFont(size=14)).grid(
            row=0, column=0, padx=10, pady=10, sticky="w")
        self.name_entry = ctk.CTkEntry(self.register_ui_frame, placeholder_text="Nome completo do usuário",
                                      font=ctk.CTkFont(size=14), height=35)
        self.name_entry.grid(row=0, column=1, padx=10, pady=10, sticky="ew")

        ctk.CTkLabel(self.register_ui_frame, text="ID de Pessoa:", font=ctk.CTkFont(size=14)).grid(
            row=1, column=0, padx=10, pady=10, sticky="w")
        self.id_entry = ctk.CTkEntry(self.register_ui_frame, placeholder_text="ID único (ex: 12345)",
                                    font=ctk.CTkFont(size=14), height=35)
        self.id_entry.grid(row=1, column=1, padx=10, pady=10, sticky="ew")

        ctk.CTkButton(self.register_ui_frame, text="📷 Registrar Rosto", 
                     font=ctk.CTkFont(size=14), height=40,
                     command=self.register_user).grid(row=2, column=0, columnspan=2, 
                                                     padx=10, pady=15, sticky="ew")

    def show_verify_frame(self):
        self.clear_ui_frames()
        self.message_label.configure(text="")
        self.verification_status = "idle"
        self.user_name_label.configure(text="Aguardando verificação...")
        self.update_border_color()

        self.verify_ui_frame = ctk.CTkFrame(self.controls_frame)
        self.verify_ui_frame.pack(fill="x", padx=10, pady=10)

        ctk.CTkButton(self.verify_ui_frame, text="🔍 Iniciar Verificação", 
                     font=ctk.CTkFont(size=14), height=45,
                     command=self.verify_face).pack(padx=10, pady=15, fill="x")

    def clear_ui_frames(self):
        if self.register_ui_frame:
            self.register_ui_frame.destroy()
        if self.verify_ui_frame:
            self.verify_ui_frame.destroy()

    def show_message(self, message, color="white"):
        self.message_label.configure(text=message, text_color=color)

    def update_status(self, status, message):
        self.verification_status = status
        self.status_label.configure(text=f"Status: {message}")
        self.update_border_color()

    def register_user(self):
        name = self.name_entry.get().strip()
        person_id = self.id_entry.get().strip()
        image_data = self.capture_frame_to_bytes()

        if not name or not person_id:
            self.show_message("Preencha todos os campos.", "orange")
            return

        if not image_data:
            self.show_message("Não foi possível capturar a imagem.", "orange")
            return

        files = {'file': ('image.jpg', image_data, 'image/jpeg')}
        data = {'name': name, 'person_id': person_id}

        try:
            self.update_status("processing", "Registrando...")
            self.show_message("Registrando usuário...", "yellow")
            
            response = requests.post(f"{Config.get_server_url()}/register", data=data, files=files)
            response.raise_for_status()
            result = response.json()
            
            self.update_status("idle", "Pronto")
            self.show_message(result.get("message", "Registro realizado com sucesso!"), "green")
            
        except requests.exceptions.RequestException as e:
            self.update_status("idle", "Erro")
            try:
                error_detail = json.loads(e.response.text).get("detail", str(e))
                self.show_message(f"Erro no registro: {error_detail}", "red")
            except (json.JSONDecodeError, AttributeError):
                self.show_message(f"Erro de conexão: {e}", "red")

    def verify_face(self):
        image_data = self.capture_frame_to_bytes()

        if not image_data:
            self.show_message("Não foi possível capturar a imagem.", "orange")
            return

        files = {'file': ('image.jpg', image_data, 'image/jpeg')}

        try:
            self.update_status("processing", "Verificando...")
            self.show_message("Verificando identidade...", "yellow")
            
            response = requests.post(f"{Config.get_server_url()}/verify", files=files)
            response.raise_for_status()
            result = response.json()

            if result.get("access"):
                user = result.get("user", {})
                distance = result.get("distance", "N/A")
                
                self.update_status("granted", "Acesso Liberado")
                self.user_name_label.configure(text=f"Bem-vindo(a), {user.get('name', 'Usuário')}!")
                message = f"✅ Acesso liberado (Distância: {distance:.2f})"
                self.show_message(message, "green")
                
                # Resetar para estado idle após 3 segundos
                self.after(3000, self.reset_verification_status)
                
            else:
                reason = result.get("reason", "Rosto não reconhecido")
                distance = result.get("distance", "N/A")
                
                self.update_status("denied", "Acesso Negado")
                self.user_name_label.configure(text="Acesso Negado")
                message = f"❌ {reason} (Distância: {distance:.2f})"
                self.show_message(message, "red")
                
                # Resetar para estado idle após 3 segundos
                self.after(3000, self.reset_verification_status)

        except requests.exceptions.RequestException as e:
            self.update_status("idle", "Erro")
            try:
                error_detail = json.loads(e.response.text).get("detail", str(e))
                self.show_message(f"Erro na verificação: {error_detail}", "red")
            except (json.JSONDecodeError, AttributeError):
                self.show_message(f"Erro de conexão: {e}", "red")

    def reset_verification_status(self):
        """Reseta o status de verificação para idle após o resultado"""
        self.verification_status = "idle"
        self.user_name_label.configure(text="Aguardando verificação...")
        self.update_border_color()
        self.status_label.configure(text="Status: Pronto")

    def on_closing(self):
        if self.cap:
            self.cap.release()
        self.destroy()