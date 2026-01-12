"""
Clase base para manejadores de metadatos
"""

from abc import ABC, abstractmethod
from typing import Dict, List, Tuple, Optional


class BaseHandler(ABC):
    """Clase base abstracta para todos los manejadores de metadatos"""
    
    @property
    @abstractmethod
    def name(self) -> str:
        """Nombre del tipo de archivo que maneja"""
        pass
    
    @property
    @abstractmethod
    def esta_disponible(self) -> bool:
        """Indica si las dependencias necesarias están disponibles"""
        pass
    
    @property
    def mensaje_dependencia_faltante(self) -> Optional[str]:
        """Mensaje a mostrar si faltan dependencias"""
        return None
    
    @abstractmethod
    def cargar_metadatos(self, ruta_archivo: str) -> Dict:
        """
        Carga y retorna los metadatos del archivo
        
        Args:
            file_path: Ruta al archivo
            
        Returns:
            Diccionario con los metadatos
        """
        pass
    
    @abstractmethod
    def obtener_campos_editables(self, metadatos: Dict) -> List[Tuple[str, str]]:
        """
        Retorna los campos editables y sus valores actuales
        
        Args:
            metadatos: Diccionario de metadatos cargados
            
        Returns:
            Lista de tuplas (nombre_campo, valor_actual)
        """
        pass
    
    @abstractmethod
    def guardar_metadatos(self, ruta_archivo: str, campos: Dict[str, str]) -> None:
        """
        Guarda los metadatos en el archivo
        
        Args:
            file_path: Ruta al archivo
            fields: Diccionario con los campos a guardar
        """
        pass
    
    def puede_guardar(self) -> bool:
        """Indica si este handler puede guardar metadatos"""
        return self.esta_disponible
