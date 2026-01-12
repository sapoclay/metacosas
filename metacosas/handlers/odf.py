"""
Manejador de metadatos para archivos ODF (ODT, ODS, ODP)
"""

import zipfile
import xml.etree.ElementTree as ET
import shutil
import tempfile
import os
from typing import Dict, List, Tuple, Optional
from .base import BaseHandler


class OdfHandler(BaseHandler):
    """Manejador de metadatos para documentos OpenDocument (ODT, ODS, ODP)"""
    
    # Namespaces de ODF
    NS = {
        'office': 'urn:oasis:names:tc:opendocument:xmlns:office:1.0',
        'dc': 'http://purl.org/dc/elements/1.1/',
        'meta': 'urn:oasis:names:tc:opendocument:xmlns:meta:1.0',
    }
    
    @property
    def name(self) -> str:
        return "odf"
    
    @property
    def esta_disponible(self) -> bool:
        return True  # No requiere dependencias externas
    
    def cargar_metadatos(self, ruta_archivo: str) -> Dict:
        try:
            with zipfile.ZipFile(ruta_archivo, 'r') as zf:
                if 'meta.xml' not in zf.namelist():
                    return {'error': "No se encontró meta.xml en el archivo ODF"}
                
                meta_xml = zf.read('meta.xml')
                root = ET.fromstring(meta_xml)
                
                metadata = {'odf': {}}
                
                office_meta = root.find('.//office:meta', self.NS)
                if office_meta is not None:
                    # Título
                    title = office_meta.find('dc:title', self.NS)
                    metadata['odf']['Título'] = title.text if title is not None and title.text else ''
                    
                    # Descripción
                    description = office_meta.find('dc:description', self.NS)
                    metadata['odf']['Descripción'] = description.text if description is not None and description.text else ''
                    
                    # Asunto
                    subject = office_meta.find('dc:subject', self.NS)
                    metadata['odf']['Asunto'] = subject.text if subject is not None and subject.text else ''
                    
                    # Creador
                    creator = office_meta.find('dc:creator', self.NS)
                    metadata['odf']['Autor'] = creator.text if creator is not None and creator.text else ''
                    
                    # Fecha de creación
                    creation_date = office_meta.find('meta:creation-date', self.NS)
                    metadata['odf']['Fecha de creación'] = creation_date.text if creation_date is not None and creation_date.text else ''
                    
                    # Palabras clave
                    keywords = office_meta.findall('meta:keyword', self.NS)
                    if keywords:
                        metadata['odf']['Palabras clave'] = ', '.join(k.text for k in keywords if k.text)
                    
                    # Generador
                    generator = office_meta.find('meta:generator', self.NS)
                    metadata['odf']['Generador'] = generator.text if generator is not None and generator.text else ''
                
                return metadata
                
        except zipfile.BadZipFile:
            return {'error': "El archivo no es un archivo ODF válido"}
        except Exception as e:
            return {'error': f"Error al leer ODF: {str(e)}"}
    
    def obtener_campos_editables(self, metadatos: Dict) -> List[Tuple[str, str]]:
        odf_data = metadatos.get('odf', {})
        return [
            ('Título', odf_data.get('Título', '')),
            ('Autor', odf_data.get('Autor', '')),
            ('Asunto', odf_data.get('Asunto', '')),
            ('Descripción', odf_data.get('Descripción', '')),
            ('Palabras clave', odf_data.get('Palabras clave', '')),
        ]
    
    def guardar_metadatos(self, ruta_archivo: str, campos: Dict[str, str]) -> None:
        temp_dir = tempfile.mkdtemp()
        temp_file = os.path.join(temp_dir, 'temp_odf.zip')
        
        try:
            shutil.copy2(ruta_archivo, temp_file)
            
            with zipfile.ZipFile(temp_file, 'r') as zf:
                meta_xml = zf.read('meta.xml')
            
            root = ET.fromstring(meta_xml)
            
            # Registrar namespaces
            for prefix, uri in self.NS.items():
                ET.register_namespace(prefix, uri)
            
            office_meta = root.find('.//office:meta', self.NS)
            if office_meta is not None:
                field_mapping = {
                    'Título': ('dc:title', 'dc'),
                    'Autor': ('dc:creator', 'dc'),
                    'Asunto': ('dc:subject', 'dc'),
                    'Descripción': ('dc:description', 'dc'),
                }
                
                for field_name, (tag_name, prefix) in field_mapping.items():
                    if field_name in campos:
                        value = campos[field_name]
                        element = office_meta.find(tag_name, self.NS)
                        
                        if element is None and value:
                            element = ET.SubElement(office_meta, f'{{{self.NS[prefix]}}}{tag_name.split(":")[1]}')
                        
                        if element is not None:
                            element.text = value if value else None
                
                # Manejar palabras clave
                if 'Palabras clave' in campos:
                    keywords_value = campos['Palabras clave']
                    
                    for kw in office_meta.findall('meta:keyword', self.NS):
                        office_meta.remove(kw)
                    
                    if keywords_value:
                        for kw in keywords_value.split(','):
                            kw = kw.strip()
                            if kw:
                                elem = ET.SubElement(office_meta, f'{{{self.NS["meta"]}}}keyword')
                                elem.text = kw
            
            new_meta_xml = ET.tostring(root, encoding='unicode', xml_declaration=True)
            
            new_temp_file = os.path.join(temp_dir, 'new_odf.zip')
            
            with zipfile.ZipFile(temp_file, 'r') as zf_in:
                with zipfile.ZipFile(new_temp_file, 'w', zipfile.ZIP_DEFLATED) as zf_out:
                    for item in zf_in.infolist():
                        if item.filename == 'meta.xml':
                            zf_out.writestr(item, new_meta_xml.encode('utf-8'))
                        else:
                            zf_out.writestr(item, zf_in.read(item.filename))
            
            shutil.copy2(new_temp_file, ruta_archivo)
            
        finally:
            shutil.rmtree(temp_dir, ignore_errors=True)
