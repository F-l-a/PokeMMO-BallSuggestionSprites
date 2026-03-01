import os
import json
import shutil
import logging
from PIL import Image
from file_extractor import extract_sprites
from sprite_manipulator import edit_sprite
from catch_calculator import get_best_balls
from mod_packager import package_mod
from logger_config import setup_logging

def main():
    setup_logging()
    logging.info("Starting the sprite generation process.")

    input_zip_path = 'input/battle-sprites.zip'
    output_zip_path = os.path.join('output', os.path.basename(input_zip_path))
    temp_sprite_dir = 'temp_sprites'
    temp_unzip_dir = 'temp_unzip'

    # 1. Extract files
    extract_sprites(input_zip_path, temp_unzip_dir)
    
    # Prepare temp directory for modified sprites
    if os.path.exists(temp_sprite_dir):
        shutil.rmtree(temp_sprite_dir)
    os.makedirs(os.path.join(temp_sprite_dir, 'sprites', 'battlesprites'))

    # 2. Load data
    with open('res/monsters_cleaned.json', 'r') as f:
        monsters_data = {str(p['id']): p for p in json.load(f) if 'id' in p}
    
    with open('res/balls.json', 'r') as f:
        balls_data = json.load(f)['balls']

    # 3. Manipulate Sprites
    sprites_path = os.path.join(temp_unzip_dir, 'sprites', 'battlesprites')
    for root, dirs, files in os.walk(sprites_path):
        for original_filename in files:
            parts = original_filename.split('-')
            pokemon_id = parts[0]
            
            destination_folder = os.path.join(temp_sprite_dir, 'sprites', 'battlesprites')
            output_sprite_path = os.path.join(destination_folder, original_filename)
            original_sprite_path = os.path.join(root, original_filename)

            if 'front' in original_filename and pokemon_id in monsters_data:
                pokemon_data = monsters_data[pokemon_id]
                best_balls = get_best_balls(pokemon_data, balls_data)
                
                if best_balls or pokemon_data.get('has_recoil_at_level_30'):
                    base_image = Image.open(original_sprite_path).convert("RGBA")
                    edit_sprite(base_image, best_balls, output_sprite_path, pokemon_data.get('has_recoil_at_level_30', False))
                    logging.info(f"Processed {original_filename}")
                else:
                    # If no balls meet the threshold, copy the original file
                    shutil.copy(original_sprite_path, output_sprite_path)
            else:
                # If it's not a front sprite or no rate is found, copy the original file
                if not os.path.exists(output_sprite_path):
                    shutil.copy(original_sprite_path, output_sprite_path)

    # 4. Package Mod
    package_mod(temp_sprite_dir, output_zip_path, 'res/Template.zip')

    # 5. Clean up
    if os.path.exists(temp_sprite_dir):
        shutil.rmtree(temp_sprite_dir)
    if os.path.exists(temp_unzip_dir):
        shutil.rmtree(temp_unzip_dir)
    
    logging.info("Sprite generation process finished successfully.")

if __name__ == "__main__":
    main()