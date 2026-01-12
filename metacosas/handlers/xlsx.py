"""
Manejador de metadatos para archivos XLSX (Excel)
"""

from typing import Dict, List, Tuple, Optional, TYPE_CHECKING
from .base import BaseHandler
from ..config import OPENPYXL_AVAILABLE

if TYPE_CHECKING:
    from openpyxl import load_workbook

if OPENPYXL_AVAILABLE:
    from openpyxl import load_workbook


class XlsxHandler(BaseHandler):
    """Manejador de metadatos para hojas de cálculo Excel (.xlsx)"""
    
    @property
    def name(self) -> str:
        return "xlsx"
    
    @property
    def esta_disponible(self) -> bool:
        return OPENPYXL_AVAILABLE
    
    @property
    def mensaje_dependencia_faltante(self) -> Optional[str]:
        if not OPENPYXL_AVAILABLE:
            return "⚠️ Instala openpyxl para editar metadatos de Excel:\npip install openpyxl"
        return None
    
    def cargar_metadatos(self, ruta_archivo: str) -> Dict:
        if not OPENPYXL_AVAILABLE:
            return {'error': "openpyxl no está instalado"}
        
        try:
            wb = load_workbook(ruta_archivo, read_only=True)
            props = wb.properties
            
            metadata = {
                'xlsx': {
                    'Título': props.title or '',
                    'Autor': props.creator or '',
                    'Asunto': props.subject or '',
                    'Palabras clave': props.keywords or '',
                    'Descripción': props.description or '',
                    'Categoría': props.category or '',
                    'Última modificación por': props.lastModifiedBy or '',
                    'Creado': str(props.created) if props.created else '',
                    'Modificado': str(props.modified) if props.modified else '',
                    'Hojas': ', '.join(wb.sheetnames),
                }
            }
            wb.close()
            return metadata
            
        except Exception as e:
            return {'error': f"Error al leer XLSX: {str(e)}"}
    
    def obtener_campos_editables(self, metadatos: Dict) -> List[Tuple[str, str]]:
        if not OPENPYXL_AVAILABLE:
            return []
        
        xlsx_data = metadatos.get('xlsx', {})
        return [
            ('Título', xlsx_data.get('Título', '')),
            ('Autor', xlsx_data.get('Autor', '')),
            ('Asunto', xlsx_data.get('Asunto', '')),
            ('Palabras clave', xlsx_data.get('Palabras clave', '')),
            ('Descripción', xlsx_data.get('Descripción', '')),
            ('Categoría', xlsx_data.get('Categoría', '')),
        ]
    
    def guardar_metadatos(self, ruta_archivo: str, campos: Dict[str, str]) -> None:
        if not OPENPYXL_AVAILABLE:
            raise RuntimeError("openpyxl no está instalado")
        
        wb = load_workbook(ruta_archivo)
        props = wb.properties
        
        if 'Título' in campos:
            props.title = campos['Título'] or None
        if 'Autor' in campos:
            props.creator = campos['Autor'] or None
        if 'Asunto' in campos:
            props.subject = campos['Asunto'] or None
        if 'Palabras clave' in campos:
            props.keywords = campos['Palabras clave'] or None
        if 'Descripción' in campos:
            props.description = campos['Descripción'] or None
        if 'Categoría' in campos:
            props.category = campos['Categoría'] or None
        
        wb.save(ruta_archivo)
        wb.close()
