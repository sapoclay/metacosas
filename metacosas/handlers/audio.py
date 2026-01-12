"""
Manejador de metadatos para archivos de audio
"""

from typing import Dict, List, Tuple, Optional, TYPE_CHECKING
from .base import BaseHandler
from ..config import MUTAGEN_AVAILABLE

if TYPE_CHECKING:
    from mutagen._file import File as MutagenFile
    from mutagen.easyid3 import EasyID3
    from mutagen.id3._util import ID3NoHeaderError

if MUTAGEN_AVAILABLE:
    from mutagen import File as MutagenFile  # type: ignore[reportPrivateImportUsage]
    from mutagen.easyid3 import EasyID3
    from mutagen.id3._util import ID3NoHeaderError


class AudioHandler(BaseHandler):
    """Manejador de metadatos para archivos de audio"""
    
    @property
    def name(self) -> str:
        return "audio"
    
    @property
    def esta_disponible(self) -> bool:
        return MUTAGEN_AVAILABLE
    
    @property
    def mensaje_dependencia_faltante(self) -> Optional[str]:
        if not MUTAGEN_AVAILABLE:
            return "⚠️ Instala mutagen para editar metadatos de audio:\npip install mutagen"
        return None
    
    def cargar_metadatos(self, ruta_archivo: str) -> Dict:
        if not MUTAGEN_AVAILABLE:
            return {'error': "mutagen no está instalado"}
        
        try:
            audio = MutagenFile(ruta_archivo)
            
            if audio is None:
                return {'error': "Formato de audio no soportado"}
            
            metadata = {
                'audio': {
                    'Duración': f"{audio.info.length:.2f} segundos",
                }
            }
            
            if hasattr(audio, 'tags') and audio.tags:
                metadata['tags'] = {}
                for key, value in audio.tags.items():
                    if isinstance(value, list):
                        value = ', '.join(str(v) for v in value)
                    metadata['tags'][str(key)] = str(value)
            
            return metadata
            
        except Exception as e:
            return {'error': f"Error al leer audio: {str(e)}"}
    
    def obtener_campos_editables(self, metadatos: Dict) -> List[Tuple[str, str]]:
        if not MUTAGEN_AVAILABLE:
            return []
        
        tags = metadatos.get('tags', {})
        common_tags = ['title', 'artist', 'album', 'date', 'genre', 'comment']
        
        fields = []
        for tag in common_tags:
            value = ''
            for k, v in tags.items():
                if tag.lower() in k.lower():
                    value = v
                    break
            fields.append((tag.title(), value))
        
        return fields
    
    def guardar_metadatos(self, ruta_archivo: str, campos: Dict[str, str]) -> None:
        if not MUTAGEN_AVAILABLE:
            raise RuntimeError("mutagen no está instalado")
        
        # Para MP3, usar EasyID3 que simplifica el manejo de tags
        if ruta_archivo.lower().endswith('.mp3'):
            try:
                audio = EasyID3(ruta_archivo)
            except ID3NoHeaderError:
                # Crear tags ID3 si no existen
                from mutagen.id3 import ID3
                audio_file = MutagenFile(ruta_archivo)
                if audio_file is not None:
                    audio_file.add_tags()
                    audio_file.save()
                audio = EasyID3(ruta_archivo)
            
            # Mapeo de nombres de campo a nombres de EasyID3
            easy_mapping = {
                'Title': 'title',
                'Artist': 'artist',
                'Album': 'album',
                'Date': 'date',
                'Genre': 'genre',
                'Comment': 'comment',
            }
            
            for field_name, value in campos.items():
                easy_tag = easy_mapping.get(field_name, field_name.lower())
                if value:
                    audio[easy_tag] = value
                elif easy_tag in audio:
                    del audio[easy_tag]
            
            audio.save()
        else:
            # Para otros formatos (FLAC, OGG, etc.)
            audio = MutagenFile(ruta_archivo)
            
            if audio is None:
                raise RuntimeError("No se pudo abrir el archivo de audio")
            
            if audio.tags is None:
                audio.add_tags()
            
            for field_name, value in campos.items():
                tag_name = field_name.lower()
                if value:
                    audio.tags[tag_name] = value
                elif tag_name in audio.tags:
                    del audio.tags[tag_name]
            
            audio.save()
