
import customtkinter as ctk
from tkinter import ttk
from PIL import Image, ImageTk
import os
import numpy as np
import cv2


class DetailViewFrame(ctk.CTkScrollableFrame):
    
    def __init__(self, master, **kwargs):
        if 'fg_color' not in kwargs:
            kwargs['fg_color'] = ("#f0f0f0", "#1a1a1a")
        super().__init__(master, **kwargs)
        self.grid_columnconfigure(0, weight=1)
        self.user_data = None
        
        self.create_header()
        self.create_personal_info_section()
        self.create_address_section()
        self.create_work_records_section()
        self.create_action_buttons()
    
    def create_header(self):
        header_frame = ctk.CTkFrame(self, fg_color="transparent")
        header_frame.grid(row=0, column=0, sticky="ew", padx=20, pady=(20, 10))
        header_frame.grid_columnconfigure(0, weight=1)
        
        title_label = ctk.CTkLabel(
            header_frame,
            text="CPMA",
            font=ctk.CTkFont(size=32, weight="bold"),
            text_color="#2563eb"
        )
        title_label.grid(row=0, column=0, pady=(20, 5))
        
        subtitle_label = ctk.CTkLabel(
            header_frame,
            text="Central de Penas e Medidas Alternativas",
            font=ctk.CTkFont(size=14),
            text_color="#64748b"
        )
        subtitle_label.grid(row=1, column=0, pady=(0, 10))
        
        detail_title = ctk.CTkLabel(
            header_frame,
            text="Detalhes do Apenado",
            font=ctk.CTkFont(size=24, weight="bold"),
            text_color=("#1e293b", "#ffffff")
        )
        detail_title.grid(row=2, column=0, pady=(0, 20))
    
    def create_personal_info_section(self):
        section_frame = ctk.CTkFrame(self, fg_color=("#f8f9fa", "#2b2b2b"), corner_radius=10)
        section_frame.grid(row=1, column=0, sticky="ew", padx=20, pady=10)
        section_frame.grid_columnconfigure(1, weight=1)
        
        section_title = ctk.CTkLabel(
            section_frame,
            text="👤 Informações Pessoais",
            font=ctk.CTkFont(size=20, weight="bold"),
            text_color=("#1e293b", "#ffffff")
        )
        section_title.grid(row=0, column=0, columnspan=2, pady=(20, 20), sticky="w", padx=20)
        
        info_container = ctk.CTkFrame(section_frame, fg_color="transparent")
        info_container.grid(row=1, column=0, columnspan=2, sticky="ew", padx=20, pady=(0, 20))
        info_container.grid_columnconfigure(1, weight=1)
        
        photo_frame = ctk.CTkFrame(info_container, fg_color="transparent")
        photo_frame.grid(row=0, column=0, padx=(0, 40), pady=20, sticky="n")
        
        self.photo_label = ctk.CTkLabel(
            photo_frame,
            text="📷\nFoto do Apenado",
            width=140,
            height=140,
            font=ctk.CTkFont(size=12),
            fg_color=("#e5e7eb", "#3a3a3a"),
            corner_radius=10
        )
        self.photo_label.pack(padx=10, pady=10)
        
        fields_frame = ctk.CTkFrame(info_container, fg_color="transparent")
        fields_frame.grid(row=0, column=1, sticky="ew", padx=(0, 20))
        fields_frame.grid_columnconfigure(0, weight=1)
        
        self.create_field(fields_frame, 0, "📝 Nome Completo", "txtNome")
        
        row1 = ctk.CTkFrame(fields_frame, fg_color="transparent")
        row1.grid(row=1, column=0, sticky="ew", pady=(15, 0))
        row1.grid_columnconfigure(0, weight=1)
        row1.grid_columnconfigure(1, weight=1)
        row1.grid_columnconfigure(2, weight=1)
        
        self.create_field(row1, 0, "🆔 CPF", "txtCpf", width=200)
        self.create_field(row1, 1, "📅 Data de Nascimento", "txtDataNasc", width=200)
        self.create_field(row1, 2, "🔢 Código", "txtCodigo", width=200)
    
    def create_address_section(self):
        section_frame = ctk.CTkFrame(self, fg_color=("#f8f9fa", "#2b2b2b"), corner_radius=10)
        section_frame.grid(row=2, column=0, sticky="ew", padx=20, pady=10)
        section_frame.grid_columnconfigure(0, weight=1)
        
        section_title = ctk.CTkLabel(
            section_frame,
            text="🏠 Informações de Endereço",
            font=ctk.CTkFont(size=20, weight="bold"),
            text_color=("#1e293b", "#ffffff")
        )
        section_title.grid(row=0, column=0, pady=(20, 20), sticky="w", padx=20)
        
        fields_container = ctk.CTkFrame(section_frame, fg_color="transparent")
        fields_container.grid(row=1, column=0, sticky="ew", padx=20, pady=(0, 20))
        fields_container.grid_columnconfigure(0, weight=1)
        
        self.create_field(fields_container, 0, "📍 Endereço Completo", "txtEndereco")
        
        row1 = ctk.CTkFrame(fields_container, fg_color="transparent")
        row1.grid(row=1, column=0, sticky="ew", pady=(15, 0))
        row1.grid_columnconfigure(0, weight=1)
        row1.grid_columnconfigure(1, weight=1)
        row1.grid_columnconfigure(2, weight=1)
        row1.grid_columnconfigure(3, weight=1)
        
        self.create_field(row1, 0, "🏘️ Bairro", "txtBairro", width=150)
        self.create_field(row1, 1, "🏙️ Cidade", "txtCidade", width=150)
        self.create_field(row1, 2, "🗺️ UF", "txtUf", width=100)
        self.create_field(row1, 3, "🌍 Nacionalidade", "txtNac", width=150)
        
        row2 = ctk.CTkFrame(fields_container, fg_color="transparent")
        row2.grid(row=2, column=0, sticky="ew", pady=(15, 0))
        row2.grid_columnconfigure(0, weight=1)
        row2.grid_columnconfigure(1, weight=1)
        
        self.create_field(row2, 0, "📅 Data de Cadastro", "txtDataCad", width=250)
        self.create_field(row2, 1, "📞 Telefone", "txtFone", width=250)
    
    def create_work_records_section(self):
        section_frame = ctk.CTkFrame(self, fg_color=("#f8f9fa", "#2b2b2b"), corner_radius=10)
        section_frame.grid(row=3, column=0, sticky="ew", padx=20, pady=10)
        section_frame.grid_columnconfigure(0, weight=1)
        
        section_title = ctk.CTkLabel(
            section_frame,
            text="💼 Registros de Trabalho",
            font=ctk.CTkFont(size=20, weight="bold"),
            text_color=("#1e293b", "#ffffff")
        )
        section_title.grid(row=0, column=0, pady=(20, 20), sticky="w", padx=20)
        
        table_container = ctk.CTkFrame(section_frame, fg_color=("#ffffff", "#1a1a1a"), corner_radius=8)
        table_container.grid(row=1, column=0, sticky="ew", padx=20, pady=(0, 20))
        table_container.grid_columnconfigure(0, weight=1)
        table_container.grid_rowconfigure(0, weight=1)
        
        style = ttk.Style()
        style.theme_use("clam")
        
        style.configure("Treeview",
                        background="#ffffff",
                        foreground="#1e293b",
                        fieldbackground="#ffffff",
                        borderwidth=0,
                        font=("Segoe UI", 11))
        style.configure("Treeview.Heading",
                        background="#f1f5f9",
                        foreground="#1e293b",
                        font=("Segoe UI", 11, "bold"),
                        borderwidth=1,
                        relief="flat")
        style.map("Treeview",
                 background=[("selected", "#3b82f6")],
                 foreground=[("selected", "#ffffff")])
        
        self.work_table = ttk.Treeview(
            table_container,
            columns=("data", "cumprida", "falta", "inst"),
            show="headings",
            height=10,
            style="Treeview"
        )
        
        self.work_table.heading("data", text="📅 Data")
        self.work_table.heading("cumprida", text="✅ Horas Cumpridas")
        self.work_table.heading("falta", text="⏳ Horas a Cumprir")
        self.work_table.heading("inst", text="🏢 Instituição")
        
        self.work_table.column("data", width=120, anchor="center")
        self.work_table.column("cumprida", width=130, anchor="center")
        self.work_table.column("falta", width=130, anchor="center")
        self.work_table.column("inst", width=250, anchor="center")
        
        scrollbar = ttk.Scrollbar(table_container, orient="vertical", command=self.work_table.yview)
        self.work_table.configure(yscrollcommand=scrollbar.set)
        
        self.work_table.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)
        scrollbar.grid(row=0, column=1, sticky="ns", pady=5)
    
    def create_action_buttons(self):
        section_frame = ctk.CTkFrame(self, fg_color="transparent")
        section_frame.grid(row=4, column=0, sticky="ew", padx=20, pady=10)
        section_frame.grid_columnconfigure(0, weight=1)
        
        buttons_frame = ctk.CTkFrame(section_frame, fg_color="transparent")
        buttons_frame.grid(row=0, column=0, pady=20)
        
        
        self.btn_voltar = ctk.CTkButton(
            buttons_frame,
            text="🔙 Voltar",
            width=140,
            height=50,
            font=ctk.CTkFont(size=14),
            fg_color="#6b7280",
            hover_color="#4b5563",
            command=self.on_voltar
        )
        self.btn_voltar.grid(row=0, column=0, padx=10)
        
        self.voltar_callback = None
    
    def create_field(self, parent, row, label_text, field_id, width=None):
        field_frame = ctk.CTkFrame(parent, fg_color="transparent")
        field_frame.grid(row=row, column=0, sticky="ew", padx=5, pady=5)
        if width:
            field_frame.grid_columnconfigure(0, weight=0)
        else:
            field_frame.grid_columnconfigure(0, weight=1)
        
        label = ctk.CTkLabel(
            field_frame,
            text=label_text,
            font=ctk.CTkFont(size=12, weight="bold"),
            anchor="w",
            text_color=("#1e293b", "#e5e7eb")
        )
        label.grid(row=0, column=0, sticky="w", padx=10, pady=(10, 5))
        
        entry_kwargs = {
            'master': field_frame,
            'font': ctk.CTkFont(size=12),
            'state': "readonly",
            'fg_color': ("#ffffff", "#2b2b2b"),
            'border_color': ("#d1d5db", "#4b5563"),
            'border_width': 1,
            'corner_radius': 6
        }
        if width is not None:
            entry_kwargs['width'] = width
        
        entry = ctk.CTkEntry(**entry_kwargs)
        entry.grid(row=1, column=0, sticky="ew", padx=10, pady=(0, 10))
        
        setattr(self, field_id, entry)
    
    def format_date(self, date_str):
        if not date_str:
            return ""
        try:
            if isinstance(date_str, str):
                parts = date_str.split(' ')[0].split('-')
                if len(parts) == 3:
                    return f"{parts[2]}/{parts[1]}/{parts[0]}"
            return str(date_str)
        except:
            return str(date_str) if date_str else ""
    
    def load_user_data(self, user_summary: dict):
        self.user_data = user_summary
        
        if not user_summary or 'user' not in user_summary:
            return
        
        user = user_summary['user']
        
        self.txtNome.configure(state="normal")
        self.txtNome.delete(0, "end")
        self.txtNome.insert(0, user.get('nome', ''))
        self.txtNome.configure(state="readonly")
        
        self.txtCpf.configure(state="normal")
        self.txtCpf.delete(0, "end")
        self.txtCpf.insert(0, user.get('cpf', ''))
        self.txtCpf.configure(state="readonly")
        
        self.txtDataNasc.configure(state="normal")
        self.txtDataNasc.delete(0, "end")
        self.txtDataNasc.insert(0, self.format_date(user.get('data_nascimento')))
        self.txtDataNasc.configure(state="readonly")
        
        self.txtCodigo.configure(state="normal")
        self.txtCodigo.delete(0, "end")
        self.txtCodigo.insert(0, user_summary.get('codigo', ''))
        self.txtCodigo.configure(state="readonly")
        
        self.txtEndereco.configure(state="normal")
        self.txtEndereco.delete(0, "end")
        self.txtEndereco.insert(0, user.get('endereco', ''))
        self.txtEndereco.configure(state="readonly")
        
        self.txtBairro.configure(state="normal")
        self.txtBairro.delete(0, "end")
        self.txtBairro.insert(0, user.get('bairro', ''))
        self.txtBairro.configure(state="readonly")
        
        self.txtCidade.configure(state="normal")
        self.txtCidade.delete(0, "end")
        self.txtCidade.insert(0, user.get('cidade', ''))
        self.txtCidade.configure(state="readonly")
        
        self.txtUf.configure(state="normal")
        self.txtUf.delete(0, "end")
        self.txtUf.insert(0, user.get('uf', ''))
        self.txtUf.configure(state="readonly")
        
        self.txtNac.configure(state="normal")
        self.txtNac.delete(0, "end")
        self.txtNac.insert(0, user.get('nacionalidade', ''))
        self.txtNac.configure(state="readonly")
        
        self.txtDataCad.configure(state="normal")
        self.txtDataCad.delete(0, "end")
        self.txtDataCad.insert(0, self.format_date(user.get('criado_em')))
        self.txtDataCad.configure(state="readonly")
        
        self.txtFone.configure(state="normal")
        self.txtFone.delete(0, "end")
        self.txtFone.insert(0, user.get('telefone', ''))
        self.txtFone.configure(state="readonly")
        
        face_image_blob = user_summary.get('face_image_blob')
        if face_image_blob:
            self.load_photo(face_image_blob)
        elif user.get('foto'):
            self.load_photo(user.get('foto'))
        
        self.load_work_records(user_summary.get('work_records', []))
    
    def load_photo(self, photo_data):
        try:
            if isinstance(photo_data, bytes):
                nparr = np.frombuffer(photo_data, np.uint8)
                img_cv = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
                
                if img_cv is not None:
                    img_cv = cv2.cvtColor(img_cv, cv2.COLOR_BGR2RGB)
                    img = Image.fromarray(img_cv)
                else:
                    print("Error: Could not decode image from BLOB")
                    return
            elif isinstance(photo_data, str) and os.path.exists(photo_data):
                img = Image.open(photo_data)
            else:
                return
            
            img = img.resize((140, 140), Image.Resampling.LANCZOS)
            photo_img = ImageTk.PhotoImage(img)
            self.photo_label.configure(image=photo_img, text="")
            self.photo_label.image = photo_img 
        except Exception as e:
            print(f"Error loading photo: {e}")
            import traceback
            traceback.print_exc()
    
    def load_work_records(self, records):
        for item in self.work_table.get_children():
            self.work_table.delete(item)
        
        for record in records:
            self.work_table.insert(
                "",
                "end",
                values=(
                    self.format_date(record.get('data', '')),
                    record.get('horas_cumpridas', '0.00'),
                    record.get('horas_restantes', '0.00'),
                    record.get('instituicao', '')
                )
            )
    
    def set_voltar_callback(self, callback):
        self.voltar_callback = callback
    
    def on_voltar(self):
        if self.voltar_callback:
            self.voltar_callback()

