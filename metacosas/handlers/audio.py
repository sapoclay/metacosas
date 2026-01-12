"""
Manejador de metadatos para archivos de audio
"""

from typing import Dict, List, Tuple, Optional, TYPE_CHECKING
from .base import BaseHandler
from ..config import MUTAGEN_AVAILABLE

if TYPE_CHECKING:
    from mutagen._file import File as MutagenFile

if MUTAGEN_AVAILABLE:
    from mutagen import File as MutagenFile  # type: ignore[reportPrivateImportUsage]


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
        
        audio = MutagenFile(ruta_archivo)
        
        if audio is None:
            raise RuntimeError("No se pudo abrir el archivo de audio")
        
        # Mapeo de nombres comunes a tags
        tag_mapping = {
            'Title': 'TIT2',
            'Artist': 'TPE1',
            'Album': 'TALB',
            'Date': 'TDRC',
            'Genre': 'TCON',
            'Comment': 'COMM::eng',
        }
        
        for field_name, value in campos.items():
            if value and hasattr(audio, 'tags'):
                if audio.tags is None:
                    audio.add_tags()
                
                if ruta_archivo.endswith('.mp3'):
                    tag_name = tag_mapping.get(field_name, field_name.upper())
                    audio.tags[tag_name] = value
                else:
                    audio.tags[field_name.lower()] = value
        
        audio.save()
