"""
Конфігурація гри Snake
"""

# Розміри вікна
WINDOW_WIDTH = 800
WINDOW_HEIGHT = 600

# Розміри клітинки
CELL_SIZE = 20

# Швидкість гри (кількість кадрів на секунду)
FPS = 10

# Кольори за замовчуванням (fallback, якщо немає текстур)
COLORS = {
    'background': (20, 20, 30),
    'snake_head': (0, 255, 0),
    'snake_body': (0, 200, 0),
    'food': (255, 0, 0),
    'food_bonus': (255, 255, 0),
    'food_poison': (128, 0, 128),
    'text': (255, 255, 255),
    'text_shadow': (0, 0, 0),
    'button': (70, 70, 90),
    'button_hover': (100, 100, 120),
    'border': (50, 50, 70),
}

# Налаштування гри
GAME_SETTINGS = {
    'default_speed': 10,
    'min_speed': 5,
    'max_speed': 20,
    'speed_increment': 2,
    'score_per_food': 10,
    'score_per_bonus': 25,
    'poison_penalty': -5,
    'bonus_duration': 5000,  # мс
    'poison_duration': 3000,  # мс
    'poison_spawn_chance': 0.2,
    'bonus_spawn_chance': 0.15,
}

# Режими гри
GAME_MODES = {
    'classic': {'walls': True, 'description': 'Класичний режим зі стінами'},
    'no_walls': {'walls': False, 'description': 'Гра без стін'},
}

# Файли налаштувань
HIGHSCORE_FILE = 'highscore.txt'
SETTINGS_FILE = 'settings.json'
DEFAULT_THEME = 'default'

# Шляхи до assets
ASSETS_PATHS = {
    'images': 'assets/images',
    'sounds': 'assets/sounds',
    'fonts': 'assets/fonts',
}

# Типи їжі
FOOD_TYPES = {
    'normal': {'color': 'food', 'score': 10, 'duration': 0},
    'bonus': {'color': 'food_bonus', 'score': 25, 'duration': 5000},
    'poison': {'color': 'food_poison', 'score': -5, 'duration': 3000},
}
