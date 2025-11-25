import customtkinter as ctk
import cv2
import numpy as np
from PIL import Image
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../..'))

from .widgets.oval_video_frame import OvalVideoFrame
from .detail_view import DetailViewFrame
from src.shared.config import Config
from src.server.utils import get_face_embedding, calculate_similarity

if Config.DB_TYPE == 'sqlserver':
    try:
        from .db_utils_sqlserver import PenasDBSQLServer as PenasDB
    except ImportError:
        print("⚠️  SQL Server driver not found. Install: pip install pyodbc OR pip install pymssql")
        print("   Falling back to SQLite...")
        from .db_utils import PenasDB
else:
    from .db_utils import PenasDB


class PenasFacialClient(ctk.CTk):
    
    def __init__(self, db_path=None, db_type=None):
        super().__init__()
        
        self.title("CPMA - Reconhecimento Facial")
        self.geometry("1200x800")
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)
        
        db_type = db_type or Config.DB_TYPE
        if db_type == 'sqlserver':
            self.db = PenasDB(
                server=Config.DB_SERVER,
                database=Config.DB_NAME,
                user=Config.DB_USER,
                password=Config.DB_PASSWORD,
                port=Config.DB_PORT
            )
        else:
            db_path = db_path or Config.SQLITE_DB_PATH
            self.db = PenasDB(db_path)
        
        self.verification_status = "idle"  # idle, processing, granted, denied
        self.current_user = None
        self.current_user_id = None
        
        # Load embeddings from database
        self.users_data = self.load_users_from_db()
        
        # Create main container
        self.main_container = ctk.CTkFrame(self)
        self.main_container.grid(row=0, column=0, sticky="nsew")
        self.main_container.grid_columnconfigure(0, weight=1)
        self.main_container.grid_rowconfigure(0, weight=1)
        
        # Start with recognition view
        self.show_recognition_view()
        
        # Initialize camera
        self.cap = cv2.VideoCapture(Config.CAMERA_INDEX)
        if not self.cap.isOpened():
            self.cap = cv2.VideoCapture(1)
        if not self.cap.isOpened():
            self.show_message("Erro: Não foi possível acessar a webcam.", "red")
            self.cap = None
        else:
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        
        self.update_frame()
    
    def load_users_from_db(self):
        """Load all users with facial embeddings from database"""
        import json
        
        users_data = []
        
        try:
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            # SQL query works for both SQLite and SQL Server
            if Config.DB_TYPE == 'sqlserver':
                query = """
                    SELECT TOP 1000 df.id_dados_faciais, u.id_usuario, u.codigo, u.nome, 
                           df.descritores_faciais, df.ativo
                    FROM DadosFaciais df
                    JOIN Usuario u ON df.fk_usuario_id_usuario = u.id_usuario
                    WHERE df.ativo = 1
                """
            else:
                query = """
                    SELECT df.id_dados_faciais, u.id_usuario, u.codigo, u.nome, 
                           df.descritores_faciais, df.ativo
                    FROM DadosFaciais df
                    JOIN Usuario u ON df.fk_usuario_id_usuario = u.id_usuario
                    WHERE df.ativo = 1
                """
            
            cursor.execute(query)
            
            for row in cursor.fetchall():
                df_id, user_id, codigo, nome, descritores, ativo = row
                try:
                    if descritores:
                        embedding = json.loads(descritores)
                        if isinstance(embedding, list) and len(embedding) > 0:
                            users_data.append({
                                'df_id': df_id,
                                'user_id': user_id,
                                'codigo': codigo,
                                'name': nome,
                                'embedding': embedding,
                                'dimension': len(embedding)
                            })
                except json.JSONDecodeError:
                    continue
            
            conn.close()
        except Exception as e:
            print(f"Error loading users from database: {e}")
            import traceback
            traceback.print_exc()
        
        return users_data
    
    def show_recognition_view(self):
        """Show facial recognition view"""
        # Clear container
        for widget in self.main_container.winfo_children():
            try:
                widget.destroy()
            except Exception:
                pass
        
        # Reset oval_video_frame reference
        if hasattr(self, 'oval_video_frame'):
            delattr(self, 'oval_video_frame')
        
        # Create recognition view
        self.recognition_frame = ctk.CTkFrame(self.main_container)
        self.recognition_frame.grid(row=0, column=0, sticky="nsew")
        self.recognition_frame.grid_columnconfigure(1, weight=1)
        self.recognition_frame.grid_rowconfigure(0, weight=1)
        
        # Sidebar
        self.create_sidebar()
        
        # Main content area
        self.create_main_content()
        
        self.verification_status = "idle"
        # Update border color after a short delay to ensure widget is ready
        self.after(100, self.update_border_color)
    
    def create_sidebar(self):
        """Create sidebar with controls"""
        sidebar_frame = ctk.CTkFrame(self.recognition_frame, width=220, corner_radius=0)
        sidebar_frame.grid(row=0, column=0, sticky="nsew")
        sidebar_frame.grid_rowconfigure(5, weight=1)
        
        # Title
        logo_label = ctk.CTkLabel(
            sidebar_frame,
            text="Controle de Acesso",
            font=ctk.CTkFont(size=22, weight="bold")
        )
        logo_label.grid(row=0, column=0, padx=20, pady=(30, 20))
        
        # Verify button
        button_font = ctk.CTkFont(size=14)
        self.verify_button = ctk.CTkButton(
            sidebar_frame,
            text="🔍 Verificar Acesso",
            font=button_font,
            height=40,
            command=self.verify_face
        )
        self.verify_button.grid(row=1, column=0, padx=20, pady=10)
        
        # Status frame
        status_frame = ctk.CTkFrame(sidebar_frame)
        status_frame.grid(row=4, column=0, padx=20, pady=20, sticky="ew")
        
        self.status_label = ctk.CTkLabel(
            status_frame,
            text="Status: Pronto",
            font=ctk.CTkFont(size=12)
        )
        self.status_label.pack(padx=10, pady=10)
    
    def create_main_content(self):
        """Create main content area with video"""
        main_frame = ctk.CTkFrame(self.recognition_frame)
        main_frame.grid(row=0, column=1, sticky="nsew", padx=20, pady=20)
        main_frame.grid_rowconfigure(0, weight=1)
        main_frame.grid_columnconfigure(0, weight=1)
        
        # Video container
        video_container = ctk.CTkFrame(main_frame)
        video_container.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
        video_container.grid_rowconfigure(0, weight=1)
        video_container.grid_columnconfigure(0, weight=1)
        
        # Oval video frame
        self.oval_video_frame = OvalVideoFrame(video_container, width=500, height=400)
        self.oval_video_frame.pack(expand=True)
        
        # User info frame
        self.user_info_frame = ctk.CTkFrame(main_frame, height=100)
        self.user_info_frame.grid(row=1, column=0, sticky="ew", padx=10, pady=(0, 10))
        self.user_info_frame.grid_columnconfigure(0, weight=1)
        
        self.user_name_label = ctk.CTkLabel(
            self.user_info_frame,
            text="Aguardando verificação...",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        self.user_name_label.pack(pady=15)
        
        # Message label
        self.message_label = ctk.CTkLabel(
            main_frame,
            text="",
            font=ctk.CTkFont(size=14)
        )
        self.message_label.grid(row=2, column=0, pady=(0, 10))
    
    def show_detail_view(self, user_id: int):
        """Show detail view for a user"""
        # Clear container
        for widget in self.main_container.winfo_children():
            try:
                widget.destroy()
            except Exception:
                pass
        
        # Reset oval_video_frame reference since we're leaving recognition view
        if hasattr(self, 'oval_video_frame'):
            delattr(self, 'oval_video_frame')
        
        # Get user summary from database
        user_summary = self.db.get_user_work_summary(user_id)
        
        if not user_summary:
            self.show_message("Erro: Não foi possível carregar dados do usuário.", "red")
            self.show_recognition_view()
            return
        
        # Create detail view
        self.detail_view = DetailViewFrame(self.main_container)
        self.detail_view.grid(row=0, column=0, sticky="nsew")
        
        # Load user data
        self.detail_view.load_user_data(user_summary)
        
        # Set return callback
        self.detail_view.set_voltar_callback(self.on_return_from_detail)
    
    def on_return_from_detail(self):
        """Handle return from detail view"""
        self.show_recognition_view()
        self.current_user_id = None
        self.current_user = None
    
    def update_frame(self):
        """Update video frame"""
        if self.cap:
            ret, frame = self.cap.read()
            if ret:
                # Mirror frame
                frame = cv2.flip(frame, 1)
                
                cv2image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                img = Image.fromarray(cv2image)
                
                # Update oval video frame (only if recognition view is active and widget exists)
                if hasattr(self, 'oval_video_frame'):
                    try:
                        # Check if widget still exists
                        if self.oval_video_frame.winfo_exists():
                            self.oval_video_frame.update_video(img)
                    except Exception:
                        # Widget was destroyed, skip update
                        pass
                self.current_frame = frame
                
                # Update border color (only if recognition view is active)
                if hasattr(self, 'oval_video_frame'):
                    try:
                        if self.oval_video_frame.winfo_exists():
                            self.update_border_color()
                    except Exception:
                        # Widget was destroyed, skip update
                        pass
        
        self.after(50, self.update_frame)  # Update every 50ms
    
    def update_border_color(self):
        """Update border color based on status"""
        if not hasattr(self, 'oval_video_frame'):
            return
        
        try:
            # Check if widget still exists
            if not self.oval_video_frame.winfo_exists():
                return
            
            if self.verification_status == "idle":
                self.oval_video_frame.update_border("gray", 4)
            elif self.verification_status == "processing":
                self.oval_video_frame.update_border("yellow", 6)
            elif self.verification_status == "granted":
                self.oval_video_frame.update_border("green", 8)
            elif self.verification_status == "denied":
                self.oval_video_frame.update_border("red", 8)
        except Exception:
            # Widget might be destroyed, ignore
            pass
    
    def capture_frame_to_bytes(self):
        """Capture current frame as bytes"""
        if self.cap and hasattr(self, 'current_frame'):
            frame_resized = cv2.resize(self.current_frame, (320, 240))
            _, buffer = cv2.imencode('.jpg', frame_resized)
            return buffer.tobytes()
        return None
    
    def show_message(self, message, color="white"):
        """Show message to user"""
        if hasattr(self, 'message_label'):
            self.message_label.configure(text=message, text_color=color)
    
    def update_status(self, status, message):
        """Update status"""
        self.verification_status = status
        if hasattr(self, 'status_label'):
            self.status_label.configure(text=f"Status: {message}")
        self.update_border_color()
    
    def verify_face(self):
        """Verify face against database"""
        if not hasattr(self, 'current_frame') or self.current_frame is None:
            self.show_message("Não foi possível capturar a imagem.", "orange")
            return
        
        try:
            self.update_status("processing", "Verificando...")
            self.show_message("Verificando identidade...", "yellow")
            
            # Resize frame for processing
            frame_resized = cv2.resize(self.current_frame, (320, 240))
            
            # Extract embedding (with error handling for face detection)
            try:
                embedding = get_face_embedding(frame_resized, target_dimension=None, enforce_detection=True)
                embedding_dimension = len(embedding)
            except Exception as e:
                # If face detection fails, try with enforce_detection=False
                try:
                    embedding = get_face_embedding(frame_resized, target_dimension=None, enforce_detection=False)
                    embedding_dimension = len(embedding)
                except Exception as e2:
                    self.update_status("denied", "Acesso Negado")
                    if hasattr(self, 'user_name_label'):
                        self.user_name_label.configure(text="Acesso Negado")
                    self.show_message("❌ Nenhum rosto detectado na imagem. Posicione-se melhor.", "red")
                    self.after(3000, self.reset_verification_status)
                    return
            
            # Filter users by dimension
            compatible_users = [
                u for u in self.users_data
                if u['dimension'] == embedding_dimension
            ]
            
            if not compatible_users:
                self.update_status("denied", "Acesso Negado")
                self.user_name_label.configure(text="Acesso Negado")
                self.show_message(
                    f"❌ Nenhum usuário compatível encontrado (dimensão: {embedding_dimension})",
                    "red"
                )
                self.after(3000, self.reset_verification_status)
                return
            
            # Compare with all compatible users
            best_match = None
            best_distance = float('inf')
            
            for user in compatible_users:
                try:
                    distance = calculate_similarity(embedding, user['embedding'])
                    
                    if distance < best_distance:
                        best_distance = distance
                        best_match = user
                except Exception as e:
                    print(f"Error comparing with {user['name']}: {e}")
                    continue
            
            # Check threshold
            threshold = Config.FACE_RECOGNITION_THRESHOLD
            
            if best_match and best_distance < threshold:
                # Access granted
                self.update_status("granted", "Acesso Liberado")
                self.user_name_label.configure(
                    text=f"Bem-vindo(a), {best_match['name']}!"
                )
                self.show_message(
                    f"✅ Acesso liberado (Distância: {best_distance:.2f})",
                    "green"
                )
                
                # Store current user
                self.current_user = best_match
                self.current_user_id = best_match['user_id']
                
                # Show detail view after 2 seconds
                self.after(2000, lambda: self.show_detail_view(best_match['user_id']))
            else:
                # Access denied
                reason = "Rosto não reconhecido" if best_distance >= threshold else "Usuário não encontrado"
                self.update_status("denied", "Acesso Negado")
                self.user_name_label.configure(text="Acesso Negado")
                self.show_message(
                    f"❌ {reason} (Distância: {best_distance:.2f})",
                    "red"
                )
                self.after(3000, self.reset_verification_status)
        
        except Exception as e:
            self.update_status("idle", "Erro")
            self.show_message(f"Erro na verificação: {str(e)}", "red")
            print(f"Error during verification: {e}")
            import traceback
            traceback.print_exc()
    
    def reset_verification_status(self):
        """Reset verification status to idle"""
        self.verification_status = "idle"
        if hasattr(self, 'user_name_label'):
            self.user_name_label.configure(text="Aguardando verificação...")
        self.update_border_color()
        if hasattr(self, 'status_label'):
            self.status_label.configure(text="Status: Pronto")
    
    def on_closing(self):
        """Handle window closing"""
        if self.cap:
            self.cap.release()
        self.destroy()


def main():
    """Main entry point"""
    import argparse
    
    parser = argparse.ArgumentParser(
        description='CPMA Facial Recognition Client with Detail View'
    )
    
    # Detect if running as PyInstaller executable
    if getattr(sys, 'frozen', False):
        # Running as compiled executable
        # sys.executable points to the executable itself
        # Get the directory where the executable is located (not the temp extraction dir)
        executable_path = os.path.abspath(sys.executable)
        executable_dir = os.path.dirname(executable_path)
    else:
        # Running as script
        script_dir = os.path.dirname(os.path.abspath(__file__))
        executable_dir = os.path.dirname(os.path.dirname(os.path.dirname(script_dir)))
    
    # Check multiple possible locations
    possible_paths = [
        os.path.join(executable_dir, 'penas_alternativas.db'),  # Same dir as executable
        'penas_alternativas.db',  # Current directory
        os.path.join(os.getcwd(), 'penas_alternativas.db'),  # Explicit current dir
    ]
    
    # If not frozen, also check project root
    if not getattr(sys, 'frozen', False):
        script_dir = os.path.dirname(os.path.abspath(__file__))
        project_root = os.path.dirname(os.path.dirname(os.path.dirname(script_dir)))
        possible_paths.insert(0, os.path.join(project_root, 'penas_alternativas.db'))
    
    default_db = None
    for path in possible_paths:
        if os.path.exists(path):
            default_db = path
            break
    
    # If still not found, use same directory as executable as default
    if default_db is None:
        default_db = os.path.join(executable_dir, 'penas_alternativas.db')
    
    parser.add_argument(
        '--db',
        default=default_db,
        help=f'Path to penas_alternativas.db database (default: auto-detect or penas_alternativas.db)'
    )
    
    args = parser.parse_args()
    
    # Resolve to absolute path
    # If relative path and running as executable, resolve relative to executable dir
    if not os.path.isabs(args.db):
        if getattr(sys, 'frozen', False):
            # If relative path in executable, resolve relative to executable directory
            db_path = os.path.join(executable_dir, args.db) if not os.path.isabs(args.db) else args.db
        else:
            db_path = os.path.abspath(args.db)
    else:
        db_path = args.db
    
    # Check if database exists
    if not os.path.exists(db_path):
        is_frozen = getattr(sys, 'frozen', False)
        print(f"❌ Database not found: {db_path}")
        print(f"   You provided: {args.db}")
        print(f"   Resolved to: {db_path}")
        print(f"   Current directory: {os.getcwd()}")
        
        if is_frozen:
            executable_dir = os.path.dirname(os.path.abspath(sys.executable))
            print(f"\n   📁 Executável localizado em: {executable_dir}")
            print(f"\n   💡 Solução:")
            print(f"   Copie o arquivo 'penas_alternativas.db' para o mesmo diretório do executável:")
            print(f"   {executable_dir}/penas_alternativas.db")
            print(f"\n   Ou especifique o caminho completo:")
            print(f"   ./CPMA_Facial_Recognition --db /caminho/completo/para/penas_alternativas.db")
        else:
            print("\n   💡 Try one of these:")
            print(f"   1. Run without --db flag (auto-detect):")
            print(f"      python3 run_penas_client.py")
            print(f"   2. Use relative path from current directory:")
            print(f"      python3 run_penas_client.py --db penas_alternativas.db")
            print(f"   3. Use absolute path:")
            print(f"      python3 run_penas_client.py --db {os.path.join(os.getcwd(), 'penas_alternativas.db')}")
        
        print("\n   Searched in these locations:")
        for path in possible_paths:
            abs_path = os.path.abspath(path)
            exists = "✅" if os.path.exists(path) else "❌"
            print(f"     {exists} {abs_path}")
        return
    
    print(f"✅ Using database: {db_path}")
    
    # Set appearance mode
    ctk.set_appearance_mode("light")
    ctk.set_default_color_theme("blue")
    
    # Determine database type
    db_type = Config.DB_TYPE
    
    # Create and run app
    if db_type == 'sqlserver':
        app = PenasFacialClient(db_type='sqlserver')
    else:
        app = PenasFacialClient(db_path=db_path, db_type='sqlite')
    
    app.protocol("WM_DELETE_WINDOW", app.on_closing)
    app.mainloop()


if __name__ == "__main__":
    main()

