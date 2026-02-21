"""
Допоміжні функції для гри Snake
"""
import os
import json
import random
from typing import Tuple, Optional, Dict, Any


def get_project_root() -> str:
    """Повертає кореневу директорію проекту"""
    return os.path.dirname(os.path.abspath(__file__))


def get_asset_path(*parts: str) -> str:
    """Повертає повний шлях до asset файлу"""
    root = get_project_root()
    return os.path.join(root, *parts)


def load_json(filepath: str) -> Dict[str, Any]:
    """Завантажує JSON файл"""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        return {}
    except json.JSONDecodeError:
        return {}


def save_json(filepath: str, data: Dict[str, Any]) -> bool:
    """Зберігає дані у JSON файл"""
    try:
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=4, ensure_ascii=False)
        return True
    except Exception:
        return False


def load_highscore() -> int:
    """Завантажує рекорд з файлу"""
    filepath = get_asset_path('highscore.txt')
    try:
        with open(filepath, 'r') as f:
            return int(f.read().strip())
    except (FileNotFoundError, ValueError):
        return 0


def save_highscore(score: int) -> bool:
    """Зберігає рекорд у файл"""
    filepath = get_asset_path('highscore.txt')
    try:
        with open(filepath, 'w') as f:
            f.write(str(score))
        return True
    except Exception:
        return False


def load_settings() -> Dict[str, Any]:
    """Завантажує налаштування гри"""
    filepath = get_asset_path('settings.json')
    defaults = {
        'theme': 'default',
        'speed': 10,
        'game_mode': 'classic',
        'sound_enabled': True,
        'music_enabled': True,
    }
    loaded = load_json(filepath)
    return {**defaults, **loaded}


def save_settings(settings: Dict[str, Any]) -> bool:
    """Зберігає налаштування гри"""
    filepath = get_asset_path('settings.json')
    return save_json(filepath, settings)


def get_themes_list() -> list:
    """Повертає список доступних тем"""
    themes_dir = get_asset_path('themes')
    if not os.path.exists(themes_dir):
        return ['default']
    
    themes = []
    for file in os.listdir(themes_dir):
        if file.endswith('.json'):
            themes.append(file[:-5])
    return themes if themes else ['default']


def load_theme(theme_name: str) -> Dict[str, Any]:
    """Завантажує тему з JSON файлу"""
    filepath = get_asset_path('themes', f'{theme_name}.json')
    theme = load_json(filepath)
    
    # Повертаємо дефолтну тему якщо завантажена не існує
    if not theme:
        return get_default_theme()
    
    return theme


def get_default_theme() -> Dict[str, Any]:
    """Повертає дефолтну тему"""
    return {
        'name': 'default',
        'background': '#14141E',
        'snake_head': '#00FF00',
        'snake_body': '#00C800',
        'food': '#FF0000',
        'food_bonus': '#FFFF00',
        'food_poison': '#800080',
        'text': '#FFFFFF',
        'text_shadow': '#000000',
        'button': '#46465A',
        'button_hover': '#646478',
        'border': '#323246',
    }


def hex_to_rgb(hex_color: str) -> Tuple[int, int, int]:
    """Конвертує hex колір в RGB tuple"""
    hex_color = hex_color.lstrip('#')
    return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))


def random_position(width: int, height: int, exclude: list = None) -> Tuple[int, int]:
    """Генерує випадкову позицію на полі"""
    exclude = exclude or []
    while True:
        x = random.randint(0, width - 1)
        y = random.randint(0, height - 1)
        if (x, y) not in exclude:
            return x, y


def load_image_safe(filepath: str, size: Tuple[int, int] = None):
    """
    Безпечне завантаження зображення з fallback
    Повертає Surface або None
    """
    try:
        import pygame
        if os.path.exists(filepath):
            img = pygame.image.load(filepath)
            if size:
                img = pygame.transform.scale(img, size)
            return img
    except Exception:
        pass
    return None


def create_colored_surface(color: Tuple[int, int, int], size: Tuple[int, int]):
    """Створює поверхню з заданим кольором"""
    import pygame
    surface = pygame.Surface(size)
    surface.fill(color)
    return surface
