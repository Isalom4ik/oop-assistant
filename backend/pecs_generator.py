"""Генератор PECS-карточек с рамками по системе Фицджеральда и кириллицей."""
import os
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

# Цвета рамок по системе Фицджеральда
FRAME_COLORS = {
    "person": (255, 230, 0),     # Желтый (местоимения / кто)
    "action": (0, 180, 0),       # Зеленый (глаголы / действия)
    "object": (0, 120, 255),     # Синий (существительные / предметы)
    "modifier": (255, 140, 0)    # Оранжевый / розовый (прилагательные)
}

def generate_pecs_card(title: str, category: str = "object", output_path: str = "card.png") -> str:
    """Создает карточку PECS с рамкой и текстом на русском языке."""
    width, height = 400, 450
    img = Image.new("RGB", (width, height), color="white")
    draw = ImageDraw.Draw(img)
    
    # Рисуем рамку по системе Фицджеральда
    border_color = FRAME_COLORS.get(category, (100, 100, 100))
    draw.rectangle([10, 10, width - 10, height - 10], outline=border_color, width=12)
    
    # Здесь можно вставить иконку или сгенерированную картинку в центр (в область 50x50 до 350x320)
    draw.rectangle([40, 40, width - 40, height - 100], fill=(240, 245, 250))
    
    # Добавляем текст на кириллице
    try:
        # Пытаемся загрузить стандартный системный шрифт
        font = ImageFont.truetype("arial.ttf", 32)
    except IOError:
        font = ImageFont.load_default()
        
    # Центрируем текст подписи
    bbox = draw.textbbox((0, 0), title, font=font)
    text_width = bbox[2] - bbox[0]
    text_x = (width - text_width) // 2
    text_y = height - 75
    
    draw.text((text_x, text_y), title, fill=(31, 48, 68), font=font)
    
    os.makedirs(os.path.dirname(output_path) if os.path.dirname(output_path) else ".", exist_ok=True)
    img.save(output_path)
    return output_path