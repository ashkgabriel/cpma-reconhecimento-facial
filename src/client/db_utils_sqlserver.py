
import os
from typing import Optional, List, Dict

try:
    import pyodbc
    HAS_PYODBC = True
except ImportError:
    try:
        import pymssql
        HAS_PYMSSQL = True
        HAS_PYODBC = False
    except ImportError:
        HAS_PYODBC = False
        HAS_PYMSSQL = False


class PenasDBSQLServer:
    
    def __init__(self, server=None, database=None, user=None, password=None, port=1433):
     
        self.server = server or os.getenv("DB_SERVER", "localhost")
        self.port = port or int(os.getenv("DB_PORT", "1433"))
        self.database = database or os.getenv("DB_NAME", "PENAS_ALTERNATIVAS")
        self.user = user or os.getenv("DB_USER", "SA")
        self.password = password or os.getenv("DB_PASSWORD", "")
        
        if not HAS_PYODBC and not HAS_PYMSSQL:
            raise ImportError(
                "Neither pyodbc nor pymssql is installed. "
                "Install one: pip install pyodbc OR pip install pymssql"
            )
    
    def get_connection(self):

        if HAS_PYODBC:

            conn_str = (
                f"DRIVER={{ODBC Driver 18 for SQL Server}};"
                f"SERVER={self.server},{self.port};"
                f"DATABASE={self.database};"
                f"UID={self.user};"
                f"PWD={self.password};"
                f"TrustServerCertificate=yes;"
            )
            return pyodbc.connect(conn_str)
        else:
            return pymssql.connect(
                server=self.server,
                port=self.port,
                user=self.user,
                password=self.password,
                database=self.database
            )
    
    def get_user_by_id(self, user_id: int) -> Optional[Dict]:
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                SELECT id_usuario, codigo, nome, cpf, data_nascimento,
                       endereco, bairro, cidade, uf, nacionalidade,
                       criado_em, telefone, foto
                FROM Usuario
                WHERE id_usuario = ?
            """, (user_id,))
            
            row = cursor.fetchone()
            if not row:
                return None
            
            return {
                'id_usuario': row[0],
                'codigo': row[1] if row[1] else '',
                'nome': row[2] if row[2] else '',
                'cpf': row[3] if row[3] else '',
                'data_nascimento': row[4] if row[4] else None,
                'endereco': row[5] if row[5] else '',
                'bairro': row[6] if row[6] else '',
                'cidade': row[7] if row[7] else '',
                'uf': row[8] if row[8] else '',
                'nacionalidade': row[9] if row[9] else '',
                'criado_em': row[10] if row[10] else None,
                'telefone': row[11] if row[11] else '',
                'foto': row[12] if row[12] else None
            }
        finally:
            conn.close()
    
    def get_active_pena_by_user(self, user_id: int) -> Optional[Dict]:
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                SELECT TOP 1 id_pena, tipo_pena, data_inicio, data_termino,
                       horas_totais, fk_instituicao_id_instituicao
                FROM Pena
                WHERE fk_usuario_id_usuario = ?
                ORDER BY
                    CASE 
                        WHEN data_termino IS NULL THEN 0
                        WHEN data_termino >= GETDATE() THEN 0
                        ELSE 1
                    END,
                    data_inicio DESC
            """, (user_id,))
            
            row = cursor.fetchone()
            if not row:
                return None
            
            return {
                'id_pena': row[0],
                'tipo_pena': row[1] if row[1] else '',
                'data_inicio': row[2] if row[2] else None,
                'data_termino': row[3] if row[3] else None,
                'horas_totais': float(row[4]) if row[4] else 0.0,
                'fk_instituicao_id_instituicao': row[5]
            }
        except Exception as e:
            print(f"Error getting active pena: {e}")
            return None
        finally:
            conn.close()
    
    def get_work_records_by_pena(self, pena_id: int) -> List[Dict]:
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                SELECT id_registro, data_trabalho, horas_cumpridas
                FROM RegistroDeTrabalho
                WHERE fk_pena_id_pena = ?
                ORDER BY data_trabalho
            """, (pena_id,))
            
            records = []
            for row in cursor.fetchall():
                records.append({
                    'id_registro': row[0],
                    'data_trabalho': row[1] if row[1] else None,
                    'horas_cumpridas': float(row[2]) if row[2] else 0.0
                })
            
            return records
        except Exception as e:
            print(f"Error getting work records: {e}")
            return []
        finally:
            conn.close()
    
    def get_institution_name(self, instituicao_id: int) -> Optional[str]:
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                SELECT nome
                FROM Instituicao
                WHERE id_instituicao = ?
            """, (instituicao_id,))
            
            row = cursor.fetchone()
            return row[0] if row else None
        finally:
            conn.close()
    
    def count_penas_by_user(self, user_id: int) -> int:
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                SELECT COUNT(*) as total
                FROM Pena
                WHERE fk_usuario_id_usuario = ?
            """, (user_id,))
            
            row = cursor.fetchone()
            return row[0] if row else 0
        finally:
            conn.close()
    
    def get_user_face_image(self, user_id: int) -> Optional[bytes]:
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                SELECT TOP 1 imagem_rosto
                FROM DadosFaciais
                WHERE fk_usuario_id_usuario = ? AND ativo = 1
            """, (user_id,))
            
            row = cursor.fetchone()
            if row and row[0]:
                return row[0]
            return None
        except Exception as e:
            print(f"Error getting face image: {e}")
            return None
        finally:
            conn.close()
    
    def get_user_work_summary(self, user_id: int) -> Dict:
        user = self.get_user_by_id(user_id)
        if not user:
            return None
        
        pena = self.get_active_pena_by_user(user_id)
        
        work_records = []
        total_hours = 0.0
        remaining_hours = 0.0
        institution_name = None
        
        if pena:
            work_records_raw = self.get_work_records_by_pena(pena['id_pena'])
            total_hours = pena['horas_totais']
            
            accumulated = 0.0
            for record in work_records_raw:
                accumulated += record['horas_cumpridas']
                remaining = max(total_hours - accumulated, 0.0)
                
                if not institution_name:
                    institution_name = self.get_institution_name(pena['fk_instituicao_id_instituicao']) or ''
                
                work_records.append({
                    'data': record['data_trabalho'] or '',
                    'horas_cumpridas': f"{record['horas_cumpridas']:.2f}",
                    'horas_restantes': f"{remaining:.2f}",
                    'instituicao': institution_name
                })
            
            remaining_hours = max(total_hours - accumulated, 0.0)
        
        num_penas = self.count_penas_by_user(user_id)
        if num_penas == 0:
            codigo = user['codigo'] if user['codigo'] else "Nenhuma pena cadastrada"
        else:
            codigo = user['codigo'] if user['codigo'] else f"PENA-{num_penas}"
        
        face_image_blob = self.get_user_face_image(user_id)
        
        return {
            'user': user,
            'codigo': codigo,
            'pena': pena,
            'work_records': work_records,
            'total_hours': total_hours,
            'remaining_hours': remaining_hours,
            'institution_name': institution_name or '',
            'face_image_blob': face_image_blob  # BLOB da imagem do rosto
        }

