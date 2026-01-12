#!/usr/bin/env python3
"""
MetaCosas - Editor de Metadatos
===============================

Aplicación GUI para visualizar y modificar metadatos de archivos.
Soporta múltiples tipos: imágenes, PDFs, audio, video, documentos Office/ODF, etc.

Uso:
    python main.py
    
    O desde run_app.py para gestión automática del entorno virtual.
"""

from metacosas.ui import iniciar


def main():
    """Punto de entrada principal"""
    iniciar()


if __name__ == "__main__":
    main()
