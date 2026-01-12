<p align="center">
  <img src="metacosas/img/logo.png" alt="MetaCosas Logo" width="150">
</p>

<h1 align="center">MetaCosas</h1>

<p align="center">
  <strong>Editor de Metadatos para múltiples tipos de archivos</strong>
</p>

<p align="center">
  <a href="#características">Características</a> •
  <a href="#instalación">Instalación</a> •
  <a href="#uso">Uso</a> •
  <a href="#tipos-de-archivo-soportados">Formatos soportados</a> •
  <a href="#dependencias">Dependencias</a> •
  <a href="#contribuir">Contribuir</a>
</p>

---

## Descripción

**MetaCosas** es una aplicación de escritorio desarrollada en Python con interfaz gráfica (Tkinter) que permite visualizar y editar los metadatos de diversos tipos de archivos. 

Con MetaCosas puedes:
- Ver información detallada del sistema de archivos
- Editar metadatos específicos según el tipo de archivo
- Exportar todos los metadatos a formato JSON

## Características

- 🖼️ **Imágenes**: Visualización y edición de datos EXIF (JPG, PNG, TIFF, WebP, etc.)
- 📄 **PDFs**: Edición de título, autor, asunto y más propiedades del documento
- 📝 **Documentos Office**: Soporte para Word (.docx), Excel (.xlsx) y PowerPoint (.pptx)
- 📑 **Documentos ODF**: Compatible con LibreOffice/OpenOffice (.odt, .ods, .odp)
- 🎵 **Audio**: Edición de tags ID3 en MP3, FLAC, M4A, WAV, OGG
- 🎬 **Video**: Metadatos de MP4, MKV, AVI, MOV
- 📋 **Exportación JSON**: Guarda todos los metadatos en formato estructurado
- 🖥️ **Interfaz intuitiva**: Diseño limpio y fácil de usar

## Instalación

### Requisitos previos

- Python 3.8 o superior
- pip (gestor de paquetes de Python)

## Uso

### Ejecutar la aplicación

```bash
python run_app.py
```

### Cómo usar MetaCosas

1. **Cargar un archivo**: Haz clic en "📂 Cargar Archivo" y selecciona el archivo que deseas analizar
2. **Ver metadatos**: El panel izquierdo muestra toda la información del archivo
3. **Editar metadatos**: El panel derecho permite modificar los campos editables (según el tipo de archivo)
4. **Guardar cambios**: Haz clic en "💾 Guardar Cambios" para aplicar las modificaciones
5. **Exportar**: Usa "📋 Exportar JSON" para guardar los metadatos en un archivo JSON

## Tipos de archivo soportados

| Tipo | Extensiones | Lectura | Escritura |
|------|-------------|---------|-----------|
| **Imágenes** | .jpg, .jpeg, .png, .gif, .bmp, .tiff, .webp | ✅ | ✅ |
| **PDFs** | .pdf | ✅ | ✅ |
| **Word** | .docx | ✅ | ✅ |
| **Excel** | .xlsx | ✅ | ✅ |
| **PowerPoint** | .pptx | ✅ | ✅ |
| **OpenDocument** | .odt, .ods, .odp | ✅ | ✅ |
| **Audio** | .mp3, .flac, .m4a, .wav, .ogg | ✅ | ✅ |
| **Video** | .mp4, .mkv, .avi, .mov | ✅ | ✅ |
| **Texto** | .txt, .md, .rtf | ✅ | ❌ |

## Dependencias

MetaCosas utiliza las siguientes librerías:

| Librería | Uso |
|----------|-----|
| [Pillow](https://pillow.readthedocs.io/) | Lectura de metadatos de imágenes |
| [piexif](https://piexif.readthedocs.io/) | Escritura de datos EXIF en imágenes |
| [pypdf](https://pypdf.readthedocs.io/) | Manipulación de metadatos PDF |
| [mutagen](https://mutagen.readthedocs.io/) | Metadatos de audio y video |
| [python-docx](https://python-docx.readthedocs.io/) | Documentos Word |
| [openpyxl](https://openpyxl.readthedocs.io/) | Hojas de cálculo Excel |

> **Nota**: Todas las dependencias son opcionales. La aplicación funcionará con capacidades reducidas si alguna librería no está instalada.

## 🗂️ Estructura del proyecto

```
metacosas/
├── main.py                 # Punto de entrada principal
├── run_app.py              # Script auxiliar de ejecución
├── requirements.txt        # Dependencias del proyecto
├── README.md               # Este archivo
└── metacosas/
    ├── __init__.py         # Información del paquete
    ├── config.py           # Configuración y detección de dependencias
    ├── utils.py            # Utilidades generales
    ├── handlers/           # Manejadores por tipo de archivo
    │   ├── base.py         # Clase base para handlers
    │   ├── image.py        # Imágenes
    │   ├── pdf.py          # PDFs
    │   ├── audio.py        # Audio
    │   ├── video.py        # Video
    │   ├── docx.py         # Word
    │   ├── xlsx.py         # Excel
    │   ├── pptx.py         # PowerPoint
    │   ├── odf.py          # OpenDocument
    │   └── text.py         # Archivos de texto
    ├── ui/
    │   └── app.py          # Interfaz gráfica
    └── img/
        └── logo.png        # Logo de la aplicación
```

## Licencia

Este proyecto es software libre. Puedes usarlo, modificarlo y distribuirlo libremente.

## 👤 Autor

Desarrollado con ❤️ por [entreunosyceros](https://github.com/sapoclay)

---

<p align="center">
  <a href="https://github.com/sapoclay/metacosas">
    <img src="https://img.shields.io/github/stars/sapoclay/metacosas?style=social" alt="GitHub stars">
  </a>
  <a href="https://github.com/sapoclay/metacosas/issues">
    <img src="https://img.shields.io/github/issues/sapoclay/metacosas" alt="GitHub issues">
  </a>
</p>
