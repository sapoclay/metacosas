"""
Configuración global y detección de dependencias
"""

# Intentar importar librerías de metadatos
try:
    from PIL import Image, ExifTags
    PILLOW_AVAILABLE = True
except ImportError:
    PILLOW_AVAILABLE = False

try:
    from pypdf import PdfReader, PdfWriter
    PYPDF_AVAILABLE = True
except ImportError:
    PYPDF_AVAILABLE = False

try:
    import mutagen
    MutagenFile = mutagen.File  # type: ignore[reportPrivateImportUsage]
    from mutagen.easyid3 import EasyID3  
    from mutagen.mp3 import MP3  
    from mutagen.mp4 import MP4  
    MUTAGEN_AVAILABLE = True
except ImportError:
    MUTAGEN_AVAILABLE = False

try:
    from docx import Document as DocxDocument
    DOCX_AVAILABLE = True
except ImportError:
    DOCX_AVAILABLE = False

try:
    from openpyxl import load_workbook
    OPENPYXL_AVAILABLE = True
except ImportError:
    OPENPYXL_AVAILABLE = False

try:
    import piexif  
    PIEXIF_AVAILABLE = True
except ImportError:
    PIEXIF_AVAILABLE = False


# Extensiones soportadas por tipo
FILE_TYPES = {
    'image': ['.jpg', '.jpeg', '.png', '.gif', '.bmp', '.tiff', '.tif', '.webp'],
    'pdf': ['.pdf'],
    'odf': ['.odt', '.ods', '.odp'],
    'docx': ['.docx'],
    'xlsx': ['.xlsx'],
    'pptx': ['.pptx'],
    'text': ['.txt', '.md', '.rtf', '.log', '.csv'],
    'audio': ['.mp3', '.flac', '.m4a', '.wav', '.ogg'],
    'video': ['.mp4', '.avi', '.mkv', '.mov'],
}


def obtener_tipo_archivo(extension: str) -> str:
    """Determina el tipo de archivo según su extensión"""
    ext = extension.lower()
    for file_type, extensions in FILE_TYPES.items():
        if ext in extensions:
            return file_type
    return 'generic'


def obtener_dependencias_faltantes() -> list:
    """Retorna lista de dependencias faltantes"""
    missing = []
    if not PILLOW_AVAILABLE:
        missing.append("Pillow (imágenes)")
    if not PYPDF_AVAILABLE:
        missing.append("pypdf (PDF)")
    if not MUTAGEN_AVAILABLE:
        missing.append("mutagen (audio)")
    if not DOCX_AVAILABLE:
        missing.append("python-docx (Word)")
    if not OPENPYXL_AVAILABLE:
        missing.append("openpyxl (Excel)")
    if not PIEXIF_AVAILABLE:
        missing.append("piexif (escribir EXIF)")
    return missing
