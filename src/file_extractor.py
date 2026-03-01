import os
import zipfile
import shutil

def extract_sprites(input_zip_path, temp_unzip_dir):
    """Extracts sprites from the input zip file to a temporary directory."""
    if os.path.exists(temp_unzip_dir):
        shutil.rmtree(temp_unzip_dir)
    with zipfile.ZipFile(input_zip_path, 'r') as zip_ref:
        zip_ref.extractall(temp_unzip_dir)
    print(f"Extracted sprites to {temp_unzip_dir}")
