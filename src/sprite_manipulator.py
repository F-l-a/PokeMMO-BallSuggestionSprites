import os
import configparser
from PIL import Image, ImageDraw, ImageFont

# Read configuration for colors
config = configparser.ConfigParser(interpolation=None)
config.read('config.ini')
TEXT_COLOR = config.get('SpriteManipulator', 'text_color', fallback='white')
OUTLINE_COLOR = config.get('SpriteManipulator', 'outline_color', fallback='red')

def draw_text_with_outline(draw, position, text, font, fill_color, outline_color):
    """Draws text with a 1px outline."""
    x, y = position
    draw.text((x-1, y), text, font=font, fill=outline_color)
    draw.text((x+1, y), text, font=font, fill=outline_color)
    draw.text((x, y-1), text, font=font, fill=outline_color)
    draw.text((x, y+1), text, font=font, fill=outline_color)
    draw.text(position, text, font=font, fill=fill_color)

def edit_sprite(base_image, balls_info, output_path, has_recoil=False):
    """Adds ball icons and catch chances to the sprite according to the new logic."""
    draw = ImageDraw.Draw(base_image)
    
    try:
        font = ImageFont.truetype("res/fonts/Silkscreen-Regular.ttf", 16)
    except IOError:
        font = ImageFont.load_default()

    ball_size = 20
    row_height = 22
    sprite_width, sprite_height = base_image.size

    # --- Helper to draw a ball with optional chance text ---
    def draw_ball(ball_info, position):
        if not ball_info:
            return 0

        ball_name = ball_info['ball']
        chance = ball_info.get('chance')
        status = ball_info.get('status')
        
        ball_image_name = ball_name.replace(' ', '')
        ball_image_path = os.path.join('res', 'sprites', 'balls', f'{ball_image_name.lower()}.png')

        if os.path.exists(ball_image_path):
            ball_img = Image.open(ball_image_path).convert("RGBA")
            ball_img = ball_img.resize((ball_size, ball_size))
            
            if chance and chance < 100:
                ball_draw = ImageDraw.Draw(ball_img)
                text_to_draw = f"{int(chance)}"
                bbox = ball_draw.textbbox((0, 0), text_to_draw, font=font)
                textwidth = bbox[2] - bbox[0]
                textheight = bbox[3] - bbox[1]
                
                text_x = (ball_size - textwidth) / 2
                text_y = ball_size - textheight - 2 # Align to bottom with a small padding
                draw_text_with_outline(ball_draw, (text_x, text_y), text_to_draw, font, TEXT_COLOR, OUTLINE_COLOR)

            base_image.paste(ball_img, position, ball_img)

            if status == 2:
                # Create text for "SLP"
                slp_text = "SLP"
                try:
                    slp_font = ImageFont.truetype("res/fonts/Silkscreen-Regular.ttf", 3)
                except IOError:
                    slp_font = ImageFont.load_default()
                
                slp_bbox = draw.textbbox((0, 0), slp_text, font=slp_font)
                slp_textwidth = slp_bbox[2] - slp_bbox[0]
                slp_textheight = slp_bbox[3] - slp_bbox[1]
                # Position the text
                # Align the left edge of the text to the horizontal center of the ball
                text_x = position[0] + (ball_size // 2)
                text_y = position[1] # Align to the top of the ball
                # Draw the "SLP" text with outline
                draw_text_with_outline(draw, (text_x, text_y), slp_text, slp_font, TEXT_COLOR, OUTLINE_COLOR)

            return ball_size + 2
        return 0

    # --- Top Row: Full HP ---
    offset_x = 0
    offset_y = 0
    draw_text_with_outline(draw, (offset_x, offset_y + 4), "Full", font, TEXT_COLOR, OUTLINE_COLOR)
    offset_x += 30

    quick_ball_info = balls_info['full_hp'].get('quick_ball')
    if quick_ball_info:
        offset_x += draw_ball(quick_ball_info, (offset_x, offset_y))

    best_ball_full_hp = balls_info['full_hp']['best_ball']
    if best_ball_full_hp and best_ball_full_hp['ball'] == 'Quick Ball':
        # If best ball is Quick Ball, draw the second best
        second_best = balls_info['full_hp'].get('second_best_ball')
        if second_best:
            offset_x += draw_ball(second_best, (offset_x, offset_y))
    elif best_ball_full_hp:
        # Otherwise, draw the best ball if it's not the quick ball
        offset_x += draw_ball(best_ball_full_hp, (offset_x, offset_y))

    # --- Second Row: 1HP ---
    offset_x = 0
    offset_y += row_height
    draw_text_with_outline(draw, (offset_x, offset_y + 4), "1HP", font, TEXT_COLOR, OUTLINE_COLOR)
    offset_x += 30

    if balls_info['one_hp']['no_status']:
        offset_x += draw_ball(balls_info['one_hp']['no_status'], (offset_x, offset_y))
    
    if balls_info['one_hp']['status']:
        offset_x += draw_ball(balls_info['one_hp']['status'], (offset_x, offset_y))


    # --- Recoil Image ---
    if has_recoil:
        offset_x = 0
        offset_y += row_height
        recoil_image_path = os.path.join('res', 'sprites', 'Recoil.png')
        if os.path.exists(recoil_image_path):
            recoil_img = Image.open(recoil_image_path).convert("RGBA")
            width, height = recoil_img.size
            recoil_img = recoil_img.resize((width // 2, height // 2))
            base_image.paste(recoil_img, (offset_x, offset_y), recoil_img)


    base_image.save(output_path, "PNG")


