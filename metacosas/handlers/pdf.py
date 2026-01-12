"""
Manejador de metadatos para archivos PDF
"""

import os
from typing import Dict, List, Tuple, Optional, TYPE_CHECKING
from .base import BaseHandler
from ..config import PYPDF_AVAILABLE

if TYPE_CHECKING:
    from pypdf import PdfReader, PdfWriter

if PYPDF_AVAILABLE:
    from pypdf import PdfReader, PdfWriter


class PdfHandler(BaseHandler):
    """Manejador de metadatos para documentos PDF"""
    
    @property
    def name(self) -> str:
        return "pdf"
    
    @property
    def esta_disponible(self) -> bool:
        return PYPDF_AVAILABLE
    
    @property
    def mensaje_dependencia_faltante(self) -> Optional[str]:
        if not PYPDF_AVAILABLE:
            return "⚠️ Instala pypdf para editar metadatos de PDFs:\npip install pypdf"
        return None
    
    def cargar_metadatos(self, ruta_archivo: str) -> Dict:
        if not PYPDF_AVAILABLE:
            return {'error': "pypdf no está instalado"}
        
        try:
            reader = PdfReader(ruta_archivo)
            meta = reader.metadata
            
            return {
                'pdf': {
                    'Páginas': len(reader.pages),
                    'Título': meta.get('/Title', 'N/A') if meta else 'N/A',
                    'Autor': meta.get('/Author', 'N/A') if meta else 'N/A',
                    'Asunto': meta.get('/Subject', 'N/A') if meta else 'N/A',
                    'Creador': meta.get('/Creator', 'N/A') if meta else 'N/A',
                    'Productor': meta.get('/Producer', 'N/A') if meta else 'N/A',
                    'Fecha de creación': meta.get('/CreationDate', 'N/A') if meta else 'N/A',
                }
            }
        except Exception as e:
            return {'error': f"Error al leer PDF: {str(e)}"}
    
    def obtener_campos_editables(self, metadatos: Dict) -> List[Tuple[str, str]]:
        if not PYPDF_AVAILABLE:
            return []
        
        pdf_data = metadatos.get('pdf', {})
        return [
            ('Título', pdf_data.get('Título', '')),
            ('Autor', pdf_data.get('Autor', '')),
            ('Asunto', pdf_data.get('Asunto', '')),
        ]
    
    def guardar_metadatos(self, ruta_archivo: str, campos: Dict[str, str]) -> None:
        if not PYPDF_AVAILABLE:
            raise RuntimeError("pypdf no está instalado")
        
        reader = PdfReader(ruta_archivo)
        writer = PdfWriter()
        
        # Copiar todas las páginas
        for page in reader.pages:
            writer.add_page(page)
        
        # Actualizar metadatos
        metadata = {}
        if 'Título' in campos:
            metadata['/Title'] = campos['Título']
        if 'Autor' in campos:
            metadata['/Author'] = campos['Autor']
        if 'Asunto' in campos:
            metadata['/Subject'] = campos['Asunto']
        
        writer.add_metadata(metadata)
        
        # Guardar en archivo temporal y luego reemplazar
        temp_file = ruta_archivo + ".tmp"
        with open(temp_file, 'wb') as f:
            writer.write(f)
        
        os.replace(temp_file, ruta_archivo)
