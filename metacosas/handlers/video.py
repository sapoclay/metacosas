"""
Manejador de metadatos para archivos de video
"""

from typing import Dict, List, Tuple, Optional, TYPE_CHECKING
from .base import BaseHandler
from .audio import AudioHandler
from ..config import MUTAGEN_AVAILABLE

if TYPE_CHECKING:
    from mutagen._file import File as MutagenFile

if MUTAGEN_AVAILABLE:
    from mutagen import File as MutagenFile  # type: ignore[reportPrivateImportUsage]


class VideoHandler(BaseHandler):
    """Manejador de metadatos para archivos de video (usa mutagen)"""
    
    def __init__(self):
        # Reutilizamos la lógica del handler de audio
        self._audio_handler = AudioHandler()
    
    @property
    def name(self) -> str:
        return "video"
    
    @property
    def esta_disponible(self) -> bool:
        return MUTAGEN_AVAILABLE
    
    @property
    def mensaje_dependencia_faltante(self) -> Optional[str]:
        if not MUTAGEN_AVAILABLE:
            return "⚠️ Instala mutagen para editar metadatos de video:\npip install mutagen"
        return None
    
    def cargar_metadatos(self, ruta_archivo: str) -> Dict:
        if not MUTAGEN_AVAILABLE:
            return {'error': "mutagen no está instalado"}
        
        try:
            video = MutagenFile(ruta_archivo)
            
            if video is None:
                return {'error': "Formato de video no soportado"}
            
            metadata = {
                'video': {
                    'Duración': f"{video.info.length:.2f} segundos",
                }
            }
            
            if hasattr(video, 'tags') and video.tags:
                metadata['tags'] = {}
                for key, value in video.tags.items():
                    if isinstance(value, list):
                        value = ', '.join(str(v) for v in value)
                    metadata['tags'][str(key)] = str(value)
            
            return metadata
            
        except Exception as e:
            return {'error': f"Error al leer video: {str(e)}"}
    
    def obtener_campos_editables(self, metadatos: Dict) -> List[Tuple[str, str]]:
        return self._audio_handler.obtener_campos_editables(metadatos)
    
    def guardar_metadatos(self, ruta_archivo: str, campos: Dict[str, str]) -> None:
        return self._audio_handler.guardar_metadatos(ruta_archivo, campos)
