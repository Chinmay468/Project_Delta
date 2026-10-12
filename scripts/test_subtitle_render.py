import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

img_path = 'C:/Users/VICTUS/.gemini/antigravity/brain/bf5840ea-6324-46df-aad6-d6e9b73c7abb/frame_04_punchline.png'
base_img = Image.open(img_path).convert('RGBA')

overlay = Image.new('RGBA', base_img.size, (0, 0, 0, 0))
draw = ImageDraw.Draw(overlay)

sentence = "You were being rude to a national treasure!"

try:
    font = ImageFont.truetype('arialbd.ttf', 28)
except:
    font = ImageFont.load_default()

bbox = font.getbbox(sentence)
text_w = bbox[2] - bbox[0]
text_h = bbox[3] - bbox[1]

# Ensure box is wide enough and covers y: 735 to 855
box_w = max(text_w + 50, 480)
box_x1 = (720 - box_w) // 2
box_x2 = (720 + box_w) // 2
box_y1 = 740
box_y2 = 850

# Semi-transparent dark pill covering old flashing text completely
draw.rounded_rectangle([box_x1, box_y1, box_x2, box_y2], radius=16, fill=(15, 15, 20, 235), outline=(255, 255, 255, 70), width=2)

text_x = (720 - text_w) // 2
text_y = (box_y1 + box_y2 - text_h) // 2 - 3

draw.text((text_x + 2, text_y + 2), sentence, font=font, fill=(0, 0, 0, 220))
draw.text((text_x, text_y), sentence, font=font, fill=(255, 255, 255, 255))

final_img = Image.alpha_composite(base_img, overlay).convert('RGB')
final_path = 'C:/Users/VICTUS/.gemini/antigravity/brain/bf5840ea-6324-46df-aad6-d6e9b73c7abb/preview_sentence_subtitle.png'
final_img.save(final_path)
print('Saved test subtitle frame successfully:', final_path)
