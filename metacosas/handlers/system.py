"""
Manejador de metadatos del sistema de archivos
"""

import os
from datetime import datetime
from typing import Dict, List, Tuple, Optional
from .base import BaseHandler


class SystemHandler(BaseHandler):
    """Manejador de metadatos del sistema de archivos (fechas y permisos)"""
    
    @property
    def name(self) -> str:
        return "system"
    
    @property
    def esta_disponible(self) -> bool:
        return True  # Siempre disponible, usa funciones nativas de Python
    
    @property
    def mensaje_dependencia_faltante(self) -> Optional[str]:
        return None
    
    def cargar_metadatos(self, ruta_archivo: str) -> Dict:
        try:
            stat = os.stat(ruta_archivo)
            return {
                'system': {
                    'Tamaño': stat.st_size,
                    'Tamaño_formateado': f"{stat.st_size:,} bytes ({self._formatear_tamano(stat.st_size)})",
                    'Últ. cambio estado': datetime.fromtimestamp(stat.st_ctime).strftime('%Y-%m-%d %H:%M:%S'),
                    'Modificación': datetime.fromtimestamp(stat.st_mtime).strftime('%Y-%m-%d %H:%M:%S'),
                    'Acceso': datetime.fromtimestamp(stat.st_atime).strftime('%Y-%m-%d %H:%M:%S'),
                    'Permisos': oct(stat.st_mode)[-3:],
                }
            }
        except Exception as e:
            return {'error': f"Error al leer metadatos del sistema: {str(e)}"}
    
    def _formatear_tamano(self, tamano: float) -> str:
        """Formatea el tamaño de archivo de forma legible"""
        for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
            if tamano < 1024.0:
                return f"{tamano:.2f} {unit}"
            tamano /= 1024.0
        return f"{tamano:.2f} PB"
    
    def obtener_campos_editables(self, metadatos: Dict) -> List[Tuple[str, str]]:
        system_data = metadatos.get('system', {})
        return [
            ('Modificación', system_data.get('Modificación', '')),
            ('Acceso', system_data.get('Acceso', '')),
            ('Permisos', system_data.get('Permisos', '')),
        ]
    
    def guardar_metadatos(self, ruta_archivo: str, campos: Dict[str, str]) -> None:
        # Modificar fechas de acceso y modificación
        stat = os.stat(ruta_archivo)
        
        # Obtener timestamps actuales
        atime = stat.st_atime
        mtime = stat.st_mtime
        
        # Actualizar fecha de acceso si se proporciona
        if 'Acceso' in campos and campos['Acceso']:
            try:
                dt = self._parsear_fecha(campos['Acceso'])
                if dt:
                    atime = dt.timestamp()
            except Exception:
                pass
        
        # Actualizar fecha de modificación si se proporciona
        if 'Modificación' in campos and campos['Modificación']:
            try:
                dt = self._parsear_fecha(campos['Modificación'])
                if dt:
                    mtime = dt.timestamp()
            except Exception:
                pass
        
        # Aplicar cambios de fecha
        os.utime(ruta_archivo, (atime, mtime))
        
        # Actualizar permisos si se proporcionan
        if 'Permisos' in campos and campos['Permisos']:
            try:
                permisos_str = campos['Permisos'].strip()
                # Validar que sea un número octal válido (3 dígitos, cada uno 0-7)
                if len(permisos_str) == 3 and all(c in '01234567' for c in permisos_str):
                    permisos = int(permisos_str, 8)
                    os.chmod(ruta_archivo, permisos)
            except (ValueError, PermissionError) as e:
                raise RuntimeError(f"Error al cambiar permisos: {str(e)}")
    
    def _parsear_fecha(self, fecha_str: str) -> Optional[datetime]:
        """Intenta parsear una fecha en diferentes formatos"""
        formatos = [
            '%Y-%m-%d %H:%M:%S',
            '%Y-%m-%d %H:%M',
            '%Y-%m-%d',
            '%d/%m/%Y %H:%M:%S',
            '%d/%m/%Y %H:%M',
            '%d/%m/%Y',
            '%Y%m%d%H%M%S',
        ]
        
        for fmt in formatos:
            try:
                return datetime.strptime(fecha_str.strip(), fmt)
            except ValueError:
                continue
        
        return None
