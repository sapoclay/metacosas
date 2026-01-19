"""
Manejadores de metadatos para diferentes tipos de archivo
"""

from .base import BaseHandler
from .image import ImageHandler
from .pdf import PdfHandler
from .audio import AudioHandler
from .video import VideoHandler
from .odf import OdfHandler
from .docx import DocxHandler
from .xlsx import XlsxHandler
from .pptx import PptxHandler
from .text import TextHandler
from .system import SystemHandler

# Registro de handlers por tipo de archivo
HANDLERS = {
    'image': ImageHandler,
    'pdf': PdfHandler,
    'audio': AudioHandler,
    'video': VideoHandler,
    'odf': OdfHandler,
    'docx': DocxHandler,
    'xlsx': XlsxHandler,
    'pptx': PptxHandler,
    'text': TextHandler,
}


def obtener_manejador(tipo_archivo: str):
    """Obtiene el handler apropiado para un tipo de archivo"""
    handler_class = HANDLERS.get(tipo_archivo)
    if handler_class:
        return handler_class()
    return None


def obtener_manejador_sistema():
    """Obtiene el handler de metadatos del sistema"""
    return SystemHandler()
