"""
Utilidades comunes
"""

import os
from datetime import datetime


def formatear_tamano(tamano: float) -> str:
    """Formatea el tamaño de archivo de forma legible"""
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if tamano < 1024.0:
            return f"{tamano:.2f} {unit}"
        tamano /= 1024.0
    return f"{tamano:.2f} PB"


def obtener_metadatos_sistema(ruta_archivo: str) -> dict:
    """Obtiene metadatos básicos del sistema de archivos"""
    stat = os.stat(ruta_archivo)
    return {
        'Tamaño': f"{stat.st_size:,} bytes ({formatear_tamano(stat.st_size)})",
        'Últ. cambio estado': datetime.fromtimestamp(stat.st_ctime).strftime('%Y-%m-%d %H:%M:%S'),
        'Modificación': datetime.fromtimestamp(stat.st_mtime).strftime('%Y-%m-%d %H:%M:%S'),
        'Acceso': datetime.fromtimestamp(stat.st_atime).strftime('%Y-%m-%d %H:%M:%S'),
        'Permisos': oct(stat.st_mode)[-3:],
    }
