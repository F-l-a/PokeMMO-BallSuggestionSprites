import os
import shutil
import zipfile
import configparser
import logging

# Read configuration
config = configparser.ConfigParser(interpolation=None)
config.read('config.ini')

# Constants for the mod info
MOD_AUTHOR = config.get('ModPackager', 'author')
MOD_DESCRIPTION = config.get('ModPackager', 'description')
MOD_NAME = config.get('ModPackager', 'name')
MOD_VERSION = config.get('ModPackager', 'version')

def _create_info_xml(output_dir):
    """Creates the info.xml file."""
    xml_content = f"""<?xml version="1.0" encoding="UTF-8"?>\n<resource author="{MOD_AUTHOR}" description="{MOD_DESCRIPTION}" name="{MOD_NAME}" version="{MOD_VERSION}"></resource>"""
    with open(os.path.join(output_dir, 'info.xml'), 'w') as f:
        f.write(xml_content)

def package_mod(source_dir, output_zip_path, template_path):
    """Packages the mod into a final zip file based on a template."""
    # Create metadata and icon inside the source temp directory before packaging
    _create_info_xml(source_dir)
    
    icon_path = 'input/icon.png'
    fallback_icon_path = 'res/fallback_icon.png'
    if os.path.exists(icon_path):
        shutil.copy(icon_path, os.path.join(source_dir, 'icon.png'))
    elif os.path.exists(fallback_icon_path):
        shutil.copy(fallback_icon_path, os.path.join(source_dir, 'icon.png'))

    if not os.path.exists(template_path):
        raise FileNotFoundError(f"Template.zip not found at {template_path}")

    shutil.copy(template_path, output_zip_path)

    with zipfile.ZipFile(output_zip_path, 'a', zipfile.ZIP_DEFLATED) as zipf:
        def add_file_with_dirs(zf, file_path, arcname):
            parent = os.path.dirname(arcname)
            if parent:
                parts = []
                while parent:
                    parts.append(parent)
                    parent = os.path.dirname(parent)
                
                for p in reversed(parts):
                    p_as_dir = p.replace(os.path.sep, '/') + '/'
                    if p_as_dir not in zf.namelist():
                        zinfo = zipfile.ZipInfo(p_as_dir)
                        zf.writestr(zinfo, "")
            
            zf.write(file_path, arcname)

        for root, dirs, files in os.walk(source_dir):
            for file in files:
                file_path = os.path.join(root, file)
                archive_path = os.path.relpath(file_path, source_dir)
                add_file_with_dirs(zipf, file_path, archive_path)
    
    logging.info(f"Successfully created {output_zip_path}")
