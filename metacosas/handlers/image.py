"""
Manejador de metadatos para imágenes
"""

from pathlib import Path
from typing import Dict, List, Tuple, Optional, TYPE_CHECKING
from .base import BaseHandler
from ..config import PILLOW_AVAILABLE, PIEXIF_AVAILABLE

if TYPE_CHECKING:
    from PIL import Image, ExifTags
    from PIL import PngImagePlugin
    import piexif

if PILLOW_AVAILABLE:
    from PIL import Image, ExifTags
    from PIL import PngImagePlugin

if PIEXIF_AVAILABLE:
    import piexif


class ImageHandler(BaseHandler):
    """Manejador de metadatos para imágenes (JPEG, PNG, TIFF, etc.)"""
    
    @property
    def name(self) -> str:
        return "image"
    
    @property
    def esta_disponible(self) -> bool:
        return PILLOW_AVAILABLE
    
    @property
    def puede_escribir(self) -> bool:
        return PIEXIF_AVAILABLE
    
    @property
    def mensaje_dependencia_faltante(self) -> Optional[str]:
        if not PILLOW_AVAILABLE:
            return "⚠️ Instala Pillow para ver metadatos de imágenes:\npip install pillow"
        if not PIEXIF_AVAILABLE:
            return "⚠️ Instala piexif para editar metadatos de imágenes:\npip install piexif"
        return None
    
    def cargar_metadatos(self, ruta_archivo: str) -> Dict:
        if not PILLOW_AVAILABLE:
            return {'error': "Pillow no está instalado"}
        
        try:
            img = Image.open(ruta_archivo)
            metadata = {
                'image': {
                    'Formato': img.format,
                    'Modo': img.mode,
                    'Tamaño': f"{img.width} x {img.height} px",
                }
            }
            
            # EXIF data (para JPEG, TIFF, WebP)
            exif_data = img.getexif()
            if exif_data:
                metadata['exif'] = {}
                for tag_id, value in exif_data.items():
                    tag = ExifTags.TAGS.get(tag_id, tag_id)
                    if isinstance(value, bytes):
                        try:
                            value = value.decode('utf-8')
                        except:
                            value = str(value)
                    metadata['exif'][str(tag)] = str(value)
            
            # Metadatos PNG (chunks de texto)
            if img.format == 'PNG' and hasattr(img, 'info'):
                png_text = {}
                for key, value in img.info.items():
                    if isinstance(value, str):
                        png_text[key] = value
                    elif isinstance(value, bytes):
                        try:
                            png_text[key] = value.decode('utf-8')
                        except:
                            pass
                if png_text:
                    metadata['exif'] = metadata.get('exif', {})
                    metadata['exif'].update(png_text)
            
            img.close()
            return metadata
            
        except Exception as e:
            return {'error': f"Error al leer imagen: {str(e)}"}
    
    def obtener_campos_editables(self, metadatos: Dict) -> List[Tuple[str, str]]:
        if not PILLOW_AVAILABLE:
            return []
        
        exif = metadatos.get('exif', {})
        common_exif = ['ImageDescription', 'Artist', 'Copyright', 'UserComment']
        
        fields = []
        for tag in common_exif:
            value = exif.get(tag, '')
            fields.append((tag, value))
        
        return fields
    
    def guardar_metadatos(self, ruta_archivo: str, campos: Dict[str, str]) -> None:
        if not PIEXIF_AVAILABLE:
            raise RuntimeError("piexif no está instalado")
        
        ext = Path(ruta_archivo).suffix.lower()
        img = Image.open(ruta_archivo)
        
        # Obtener EXIF existente o crear nuevo
        try:
            exif_dict = piexif.load(img.info.get('exif', b''))
        except:
            exif_dict = {"0th": {}, "Exif": {}, "GPS": {}, "1st": {}, "thumbnail": None}
        
        # Mapeo de campos a tags EXIF
        field_mapping = {
            'ImageDescription': (piexif.ImageIFD.ImageDescription, "0th"),
            'Artist': (piexif.ImageIFD.Artist, "0th"),
            'Copyright': (piexif.ImageIFD.Copyright, "0th"),
            'UserComment': (piexif.ExifIFD.UserComment, "Exif"),
        }
        
        for field_name, (tag_id, ifd) in field_mapping.items():
            if field_name in campos:
                value = campos[field_name]
                if value:
                    if field_name == 'UserComment':
                        value = b'ASCII\x00\x00\x00' + value.encode('ascii', errors='replace')
                    else:
                        value = value.encode('utf-8')
                    exif_dict[ifd][tag_id] = value
                elif tag_id in exif_dict[ifd]:
                    del exif_dict[ifd][tag_id]
        
        # Generar bytes EXIF
        exif_bytes = piexif.dump(exif_dict)
        
        # Guardar imagen con nuevos metadatos
        if ext in ['.jpg', '.jpeg']:
            img.save(ruta_archivo, "JPEG", exif=exif_bytes, quality=95)
        elif ext == '.png':
            pnginfo = PngImagePlugin.PngInfo()
            for field_name, value in campos.items():
                if value:
                    pnginfo.add_text(field_name, value)
            img.save(ruta_archivo, "PNG", pnginfo=pnginfo)
        elif ext in ['.tiff', '.tif']:
            img.save(ruta_archivo, "TIFF", exif=exif_bytes)
        elif ext == '.webp':
            img.save(ruta_archivo, "WEBP", exif=exif_bytes, quality=95)
        else:
            try:
                img.save(ruta_archivo, exif=exif_bytes)
            except TypeError:
                img.save(ruta_archivo)
        
        img.close()
    
    def puede_guardar(self) -> bool:
        return PIEXIF_AVAILABLE
