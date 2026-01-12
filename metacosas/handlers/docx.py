"""
Manejador de metadatos para archivos DOCX (Word)
"""

from typing import Dict, List, Tuple, Optional, TYPE_CHECKING
from .base import BaseHandler
from ..config import DOCX_AVAILABLE

if TYPE_CHECKING:
    from docx import Document as DocxDocument

if DOCX_AVAILABLE:
    from docx import Document as DocxDocument


class DocxHandler(BaseHandler):
    """Manejador de metadatos para documentos Word (.docx)"""
    
    @property
    def name(self) -> str:
        return "docx"
    
    @property
    def esta_disponible(self) -> bool:
        return DOCX_AVAILABLE
    
    @property
    def mensaje_dependencia_faltante(self) -> Optional[str]:
        if not DOCX_AVAILABLE:
            return "⚠️ Instala python-docx para editar metadatos de Word:\npip install python-docx"
        return None
    
    def cargar_metadatos(self, ruta_archivo: str) -> Dict:
        if not DOCX_AVAILABLE:
            return {'error': "python-docx no está instalado"}
        
        try:
            doc = DocxDocument(ruta_archivo)
            core_props = doc.core_properties
            
            return {
                'docx': {
                    'Título': core_props.title or '',
                    'Autor': core_props.author or '',
                    'Asunto': core_props.subject or '',
                    'Palabras clave': core_props.keywords or '',
                    'Comentarios': core_props.comments or '',
                    'Categoría': core_props.category or '',
                    'Última modificación por': core_props.last_modified_by or '',
                    'Creado': str(core_props.created) if core_props.created else '',
                    'Modificado': str(core_props.modified) if core_props.modified else '',
                    'Revisión': str(core_props.revision) if core_props.revision else '',
                }
            }
        except Exception as e:
            return {'error': f"Error al leer DOCX: {str(e)}"}
    
    def obtener_campos_editables(self, metadatos: Dict) -> List[Tuple[str, str]]:
        if not DOCX_AVAILABLE:
            return []
        
        docx_data = metadatos.get('docx', {})
        return [
            ('Título', docx_data.get('Título', '')),
            ('Autor', docx_data.get('Autor', '')),
            ('Asunto', docx_data.get('Asunto', '')),
            ('Palabras clave', docx_data.get('Palabras clave', '')),
            ('Comentarios', docx_data.get('Comentarios', '')),
            ('Categoría', docx_data.get('Categoría', '')),
        ]
    
    def guardar_metadatos(self, ruta_archivo: str, campos: Dict[str, str]) -> None:
        if not DOCX_AVAILABLE:
            raise RuntimeError("python-docx no está instalado")
        
        doc = DocxDocument(ruta_archivo)
        core_props = doc.core_properties
        
        if 'Título' in campos:
            core_props.title = campos['Título'] or ''
        if 'Autor' in campos:
            core_props.author = campos['Autor'] or ''
        if 'Asunto' in campos:
            core_props.subject = campos['Asunto'] or ''
        if 'Palabras clave' in campos:
            core_props.keywords = campos['Palabras clave'] or ''
        if 'Comentarios' in campos:
            core_props.comments = campos['Comentarios'] or ''
        if 'Categoría' in campos:
            core_props.category = campos['Categoría'] or ''
        
        doc.save(ruta_archivo)
