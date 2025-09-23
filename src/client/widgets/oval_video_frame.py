import customtkinter as ctk
from PIL import Image, ImageDraw, ImageTk

class OvalVideoFrame(ctk.CTkFrame):
    def __init__(self, master, width=400, height=400, **kwargs):
        super().__init__(master, **kwargs)
        self.width = width
        self.height = height
        self.border_color = "gray"
        self.border_width = 4
        
        # Canvas para exibir o vídeo com máscara oval
        self.canvas = ctk.CTkCanvas(self, width=width, height=height, bg="#2b2b2b", highlightthickness=0)
        self.canvas.pack(padx=10, pady=10)
        
        # Criar máscara oval
        self.create_oval_mask()
        
    def create_oval_mask(self):
        # Criar uma imagem com transparência para a máscara oval
        self.mask_image = Image.new("L", (self.width, self.height), 0)
        draw = ImageDraw.Draw(self.mask_image)
        
        # Desenhar um oval branco (área visível) no fundo preto (área mascarada)
        oval_margin = 40
        draw.ellipse([oval_margin, oval_margin, 
                     self.width - oval_margin, self.height - oval_margin], 
                    fill=255)
        
        # Converter para PhotoImage para usar no canvas
        self.mask_photo = ImageTk.PhotoImage(self.mask_image)
        
    def update_border(self, color, width=None):
        """Atualiza a cor da borda ao redor do oval"""
        self.border_color = color
        if width:
            self.border_width = width
        self.draw_border()
    
    def draw_border(self):
        """Desenha a borda ao redor da área oval"""
        self.canvas.delete("border")
        
        # Desenhar um oval como borda
        oval_margin = 40
        self.canvas.create_oval(oval_margin, oval_margin, 
                               self.width - oval_margin, self.height - oval_margin,
                               outline=self.border_color, width=self.border_width,
                               tags="border")
    
    def update_video(self, pil_image):
        """Atualiza o vídeo com a imagem fornecida, aplicando a máscara oval"""
        try:
            # Redimensionar a imagem para caber no canvas
            img_resized = pil_image.resize((self.width, self.height), Image.Resampling.LANCZOS)
            
            # Aplicar a máscara oval
            masked_img = Image.new("RGBA", (self.width, self.height), (0, 0, 0, 0))
            masked_img.paste(img_resized, (0, 0), mask=self.mask_image)
            
            # Converter para PhotoImage
            self.video_photo = ImageTk.PhotoImage(masked_img)
            
            # Atualizar o canvas
            self.canvas.delete("video")
            self.canvas.create_image(self.width//2, self.height//2, 
                                   image=self.video_photo, tags="video")
            
            # Desenhar a borda por cima
            self.draw_border()
            
        except Exception as e:
            print(f"Erro ao atualizar vídeo: {e}")