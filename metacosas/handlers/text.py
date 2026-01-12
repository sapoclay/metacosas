"""
Manejador de metadatos para archivos de texto
"""

from typing import Dict, List, Tuple, Optional
from .base import BaseHandler


class TextHandler(BaseHandler):
    """Manejador de metadatos para archivos de texto plano"""
    
    @property
    def name(self) -> str:
        return "text"
    
    @property
    def esta_disponible(self) -> bool:
        return True  # No requiere dependencias externas
    
    def cargar_metadatos(self, ruta_archivo: str) -> Dict:
        try:
            # Detectar codificación
            with open(ruta_archivo, 'rb') as f:
                raw = f.read(4096)
            
            encoding = 'utf-8'
            if raw.startswith(b'\xff\xfe'):
                encoding = 'utf-16-le'
            elif raw.startswith(b'\xfe\xff'):
                encoding = 'utf-16-be'
            elif raw.startswith(b'\xef\xbb\xbf'):
                encoding = 'utf-8-sig'
            
            # Contar estadísticas
            with open(ruta_archivo, 'r', encoding=encoding, errors='replace') as f:
                content = f.read()
                lines = content.count('\n') + 1
                words = len(content.split())
                chars = len(content)
            
            return {
                'text': {
                    'Codificación': encoding,
                    'Líneas': f"{lines:,}",
                    'Palabras': f"{words:,}",
                    'Caracteres': f"{chars:,}",
                }
            }
        except Exception as e:
            return {'error': f"Error al leer archivo de texto: {str(e)}"}
    
    def obtener_campos_editables(self, metadatos: Dict) -> List[Tuple[str, str]]:
        # Los archivos de texto no tienen metadatos editables
        return []
    
    def guardar_metadatos(self, ruta_archivo: str, campos: Dict[str, str]) -> None:
        # No hay metadatos que guardar en archivos de texto
        pass
    
    def puede_guardar(self) -> bool:
        return False
