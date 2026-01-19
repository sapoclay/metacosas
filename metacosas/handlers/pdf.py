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
                    'Palabras clave': meta.get('/Keywords', 'N/A') if meta else 'N/A',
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
            ('Palabras clave', pdf_data.get('Palabras clave', '')),
            ('Creador', pdf_data.get('Creador', '')),
            ('Productor', pdf_data.get('Productor', '')),
            ('Fecha de creación', pdf_data.get('Fecha de creación', '')),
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
        if 'Palabras clave' in campos:
            metadata['/Keywords'] = campos['Palabras clave']
        if 'Creador' in campos:
            metadata['/Creator'] = campos['Creador']
        if 'Productor' in campos:
            metadata['/Producer'] = campos['Productor']
        if 'Fecha de creación' in campos:
            # Validar y formatear la fecha si es necesario
            fecha = campos['Fecha de creación']
            if fecha and fecha != 'N/A':
                # Si la fecha no tiene el prefijo D:, añadirlo
                if not fecha.startswith('D:'):
                    # Intentar parsear formato común y convertir a formato PDF
                    fecha = self._formatear_fecha_pdf(fecha)
                metadata['/CreationDate'] = fecha
        
        writer.add_metadata(metadata)
        
        # Guardar en archivo temporal y luego reemplazar
        temp_file = ruta_archivo + ".tmp"
        with open(temp_file, 'wb') as f:
            writer.write(f)
        
        os.replace(temp_file, ruta_archivo)
    
    def _formatear_fecha_pdf(self, fecha: str) -> str:
        """
        Convierte una fecha a formato PDF (D:YYYYMMDDHHmmSS+HH'mm')
        Si ya está en formato PDF o no se puede parsear, devuelve la fecha original.
        """
        import re
        from datetime import datetime
        
        # Si ya está en formato PDF, devolverla
        if fecha.startswith('D:'):
            return fecha
        
        # Intentar parsear diferentes formatos comunes
        formatos = [
            '%Y-%m-%d %H:%M:%S',
            '%Y-%m-%d',
            '%d/%m/%Y %H:%M:%S',
            '%d/%m/%Y',
            '%Y%m%d%H%M%S',
        ]
        
        for fmt in formatos:
            try:
                dt = datetime.strptime(fecha.strip(), fmt)
                # Convertir a formato PDF sin zona horaria
                return f"D:{dt.strftime('%Y%m%d%H%M%S')}"
            except ValueError:
                continue
        
        # Si no se pudo parsear, devolver la fecha original con prefijo D:
        # Limpiar caracteres no válidos
        cleaned = re.sub(r'[^\d]', '', fecha)
        if cleaned:
            return f"D:{cleaned}"
        return fecha
