"""
Manejador de metadatos para archivos PPTX (PowerPoint)
"""

import zipfile
import xml.etree.ElementTree as ET
import shutil
import tempfile
import os
from typing import Dict, List, Tuple, Optional
from .base import BaseHandler


class PptxHandler(BaseHandler):
    """Manejador de metadatos para presentaciones PowerPoint (.pptx)"""
    
    NS = {
        'cp': 'http://schemas.openxmlformats.org/package/2006/metadata/core-properties',
        'dc': 'http://purl.org/dc/elements/1.1/',
        'dcterms': 'http://purl.org/dc/terms/',
    }
    
    @property
    def name(self) -> str:
        return "pptx"
    
    @property
    def esta_disponible(self) -> bool:
        return True  # No requiere dependencias externas
    
    def cargar_metadatos(self, ruta_archivo: str) -> Dict:
        try:
            with zipfile.ZipFile(ruta_archivo, 'r') as zf:
                if 'docProps/core.xml' not in zf.namelist():
                    return {'error': "No se encontraron metadatos en el archivo PPTX"}
                
                core_xml = zf.read('docProps/core.xml')
                root = ET.fromstring(core_xml)
                
                metadata = {'pptx': {}}
                
                title = root.find('dc:title', self.NS)
                metadata['pptx']['Título'] = title.text if title is not None and title.text else ''
                
                creator = root.find('dc:creator', self.NS)
                metadata['pptx']['Autor'] = creator.text if creator is not None and creator.text else ''
                
                subject = root.find('dc:subject', self.NS)
                metadata['pptx']['Asunto'] = subject.text if subject is not None and subject.text else ''
                
                description = root.find('dc:description', self.NS)
                metadata['pptx']['Descripción'] = description.text if description is not None and description.text else ''
                
                keywords = root.find('cp:keywords', self.NS)
                metadata['pptx']['Palabras clave'] = keywords.text if keywords is not None and keywords.text else ''
                
                category = root.find('cp:category', self.NS)
                metadata['pptx']['Categoría'] = category.text if category is not None and category.text else ''
                
                return metadata
                
        except zipfile.BadZipFile:
            return {'error': "El archivo no es un PPTX válido"}
        except Exception as e:
            return {'error': f"Error al leer PPTX: {str(e)}"}
    
    def obtener_campos_editables(self, metadatos: Dict) -> List[Tuple[str, str]]:
        pptx_data = metadatos.get('pptx', {})
        return [
            ('Título', pptx_data.get('Título', '')),
            ('Autor', pptx_data.get('Autor', '')),
            ('Asunto', pptx_data.get('Asunto', '')),
            ('Descripción', pptx_data.get('Descripción', '')),
            ('Palabras clave', pptx_data.get('Palabras clave', '')),
            ('Categoría', pptx_data.get('Categoría', '')),
        ]
    
    def guardar_metadatos(self, ruta_archivo: str, campos: Dict[str, str]) -> None:
        temp_dir = tempfile.mkdtemp()
        temp_file = os.path.join(temp_dir, 'temp_pptx.zip')
        
        try:
            shutil.copy2(ruta_archivo, temp_file)
            
            with zipfile.ZipFile(temp_file, 'r') as zf:
                core_xml = zf.read('docProps/core.xml')
            
            root = ET.fromstring(core_xml)
            
            for prefix, uri in self.NS.items():
                ET.register_namespace(prefix, uri)
            
            field_mapping = {
                'Título': ('dc:title', 'dc'),
                'Autor': ('dc:creator', 'dc'),
                'Asunto': ('dc:subject', 'dc'),
                'Descripción': ('dc:description', 'dc'),
                'Palabras clave': ('cp:keywords', 'cp'),
                'Categoría': ('cp:category', 'cp'),
            }
            
            for field_name, (tag_name, prefix) in field_mapping.items():
                if field_name in campos:
                    value = campos[field_name]
                    element = root.find(tag_name, self.NS)
                    
                    if element is None and value:
                        tag_local = tag_name.split(':')[1]
                        element = ET.SubElement(root, f'{{{self.NS[prefix]}}}{tag_local}')
                    
                    if element is not None:
                        element.text = value if value else None
            
            new_core_xml = ET.tostring(root, encoding='unicode', xml_declaration=True)
            
            new_temp_file = os.path.join(temp_dir, 'new_pptx.zip')
            
            with zipfile.ZipFile(temp_file, 'r') as zf_in:
                with zipfile.ZipFile(new_temp_file, 'w', zipfile.ZIP_DEFLATED) as zf_out:
                    for item in zf_in.infolist():
                        if item.filename == 'docProps/core.xml':
                            zf_out.writestr(item, new_core_xml.encode('utf-8'))
                        else:
                            zf_out.writestr(item, zf_in.read(item.filename))
            
            shutil.copy2(new_temp_file, ruta_archivo)
            
        finally:
            shutil.rmtree(temp_dir, ignore_errors=True)
