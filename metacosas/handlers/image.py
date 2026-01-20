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
        
        # Leer la imagen y obtener datos EXIF existentes
        img = Image.open(ruta_archivo)
        
        # Obtener EXIF existente del archivo directamente con piexif
        try:
            exif_dict = piexif.load(ruta_archivo)
        except Exception:
            # Si falla, intentar desde la info de la imagen
            try:
                exif_dict = piexif.load(img.info.get('exif', b''))
            except Exception:
                exif_dict = {"0th": {}, "Exif": {}, "GPS": {}, "1st": {}, "thumbnail": None}
        
        # Asegurar que todos los IFD necesarios existen
        for ifd_name in ["0th", "Exif", "GPS", "1st"]:
            if ifd_name not in exif_dict or exif_dict[ifd_name] is None:
                exif_dict[ifd_name] = {}
        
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
                        # Formato correcto para UserComment con prefijo ASCII
                        value = b'ASCII\x00\x00\x00' + value.encode('utf-8', errors='replace')
                    else:
                        value = value.encode('utf-8')
                    exif_dict[ifd][tag_id] = value
                elif tag_id in exif_dict.get(ifd, {}):
                    del exif_dict[ifd][tag_id]
        
        # Guardar imagen con nuevos metadatos según el formato
        if ext in ['.jpg', '.jpeg']:
            # Para JPEG, usar piexif.insert para modificar in-place
            try:
                exif_bytes = piexif.dump(exif_dict)
                img.close()  # Cerrar antes de modificar
                piexif.insert(exif_bytes, ruta_archivo)
            except Exception as e:
                # Si falla piexif.insert, usar método alternativo
                img = Image.open(ruta_archivo)
                exif_bytes = piexif.dump(exif_dict)
                # Guardar en archivo temporal y reemplazar
                temp_path = ruta_archivo + ".tmp"
                img.save(temp_path, "JPEG", exif=exif_bytes, quality=95)
                img.close()
                import os
                os.replace(temp_path, ruta_archivo)
        elif ext == '.png':
            pnginfo = PngImagePlugin.PngInfo()
            # Copiar metadatos existentes del PNG
            if hasattr(img, 'info'):
                for key, value in img.info.items():
                    if isinstance(key, str) and isinstance(value, str):
                        pnginfo.add_text(key, value)
            # Añadir/sobrescribir con los nuevos valores
            for field_name, value in campos.items():
                if value:
                    pnginfo.add_text(field_name, value)
            temp_path = ruta_archivo + ".tmp"
            img.save(temp_path, "PNG", pnginfo=pnginfo)
            img.close()
            import os
            os.replace(temp_path, ruta_archivo)
        elif ext in ['.tiff', '.tif']:
            exif_bytes = piexif.dump(exif_dict)
            temp_path = ruta_archivo + ".tmp"
            img.save(temp_path, "TIFF", exif=exif_bytes)
            img.close()
            import os
            os.replace(temp_path, ruta_archivo)
        elif ext == '.webp':
            exif_bytes = piexif.dump(exif_dict)
            temp_path = ruta_archivo + ".tmp"
            img.save(temp_path, "WEBP", exif=exif_bytes, quality=95)
            img.close()
            import os
            os.replace(temp_path, ruta_archivo)
        else:
            try:
                exif_bytes = piexif.dump(exif_dict)
                temp_path = ruta_archivo + ".tmp"
                img.save(temp_path, exif=exif_bytes)
                img.close()
                import os
                os.replace(temp_path, ruta_archivo)
            except TypeError:
                temp_path = ruta_archivo + ".tmp"
                img.save(temp_path)
                img.close()
                import os
                os.replace(temp_path, ruta_archivo)
    
    def puede_guardar(self) -> bool:
        return PIEXIF_AVAILABLE
