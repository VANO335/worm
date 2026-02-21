"""
Головний модуль логіки гри Snake
"""
import pygame
import random
from typing import Optional, Dict, Any, Tuple
from snake import Snake
from food import Food, FoodManager
from board import Board
from ui import UI
from config import (
    WINDOW_WIDTH, WINDOW_HEIGHT, CELL_SIZE, FPS,
    COLORS, GAME_SETTINGS, GAME_MODES
)
from utils import (
    load_theme, get_default_theme, hex_to_rgb,
    load_highscore, save_highscore, load_settings, save_settings,
    get_themes_list, load_image_safe, get_asset_path
)


class Game:
    """
    Головний клас гри Snake
    """
    
    STATE_MENU = 'menu'
    STATE_PLAYING = 'playing'
    STATE_PAUSED = 'paused'
    STATE_GAME_OVER = 'game_over'
    STATE_SETTINGS = 'settings'
    
    def __init__(self):
        """Ініціалізує гру"""
        pygame.init()
        pygame.mixer.init()
        
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption("Snake")
        
        self.clock = pygame.time.Clock()
        
        self.settings = load_settings()
        self.highscore = load_highscore()
        
        self.current_theme = load_theme(self.settings.get('theme', 'default'))
        self.colors = self._theme_to_colors(self.current_theme)
        
        self.snake: Optional[Snake] = None
        self.food_manager: Optional[FoodManager] = None
        self.board: Optional[Board] = None
        self.ui: Optional[UI] = None
        
        self.state = self.STATE_MENU
        self.score = 0
        self.game_speed = self.settings.get('speed', 10)
        self.game_mode = self.settings.get('game_mode', 'classic')
        
        self.snake_head_sprite = None
        self.snake_body_sprite = None
        self.food_sprites = {}
        
        self._load_sprites()
        self._init_ui()
        
        self.last_move_time = 0
        self.move_interval = 1000 // self.game_speed
    
    def _theme_to_colors(self, theme: Dict[str, Any]) -> Dict[str, Tuple[int, int, int]]:
        """Конвертує тему в словник кольорів"""
        colors = {}
        
        color_mapping = {
            'background': 'background',
            'snake_head': 'snake_head',
            'snake_body': 'snake_body',
            'food': 'food',
            'food_bonus': 'food_bonus',
            'food_poison': 'food_poison',
            'text': 'text',
            'text_shadow': 'text_shadow',
            'button': 'button',
            'button_hover': 'button_hover',
            'border': 'border',
        }
        
        for theme_key, config_key in color_mapping.items():
            if theme_key in theme:
                colors[config_key] = hex_to_rgb(theme[theme_key])
            elif config_key in COLORS:
                colors[config_key] = COLORS[config_key]
        
        return colors
    
    def _load_background_image(self, theme: Dict[str, Any]) -> Optional[pygame.Surface]:
        """Завантажує фонове зображення з теми"""
        if 'background_image' in theme:
            image_path = get_asset_path(theme['background_image'])
            return load_image_safe(image_path)
        return None
    
    def _load_sprites(self) -> None:
        """Завантажує спрайти з файлів"""
        pass
    
    def _init_ui(self) -> None:
        """Ініціалізує UI"""
        self.ui = UI(WINDOW_WIDTH, WINDOW_HEIGHT, self.colors)
        self.ui.create_menu()
    
    def _init_game_objects(self) -> None:
        """Ініціалізує ігрові об'єкти"""
        board_width = (WINDOW_WIDTH - 100) // CELL_SIZE
        board_height = (WINDOW_HEIGHT - 100) // CELL_SIZE
        
        self.board = Board(
            board_width, board_height, CELL_SIZE,
            self.colors.get('background', COLORS['background']),
            self.colors.get('border', COLORS['border'])
        )
        self.board.center_on_screen(self.screen)
        
        # Завантаження фонового зображення та кольорів теми
        if self.current_theme:
            bg_image = self._load_background_image(self.current_theme)
            if bg_image:
                self.board.set_background_image(bg_image)
            self.board.update_theme_colors(self.current_theme)
        
        start_x = board_width // 2
        start_y = board_height // 2
        self.snake = Snake(
            start_x, start_y,
            self.colors.get('snake_head', COLORS['snake_head']),
            self.colors.get('snake_body', COLORS['snake_body'])
        )
        
        self.food_manager = FoodManager(
            board_width, board_height,
            self.colors.get('food', COLORS['food']),
            self.colors.get('food_bonus', COLORS['food_bonus']),
            self.colors.get('food_poison', COLORS['food_poison']),
            GAME_SETTINGS['bonus_spawn_chance'],
            GAME_SETTINGS['poison_spawn_chance']
        )
        
        self.food_manager.spawn_main_food(self.snake.positions)
        
        self.score = 0
        self.move_interval = 1000 // self.game_speed
    
    def _handle_events(self) -> None:
        """Обробляє події"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self._save_and_quit()
                return
            
            if event.type == pygame.KEYDOWN:
                self._handle_keydown(event.key)
            
            if event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:
                    self._handle_mouse_click(event.pos)
    
    def _handle_keydown(self, key: int) -> None:
        """Обробляє натискання клавіш"""
        if self.state == self.STATE_PLAYING:
            if key == pygame.K_UP or key == pygame.K_w:
                self.snake.set_direction(Snake.UP)
            elif key == pygame.K_DOWN or key == pygame.K_s:
                self.snake.set_direction(Snake.DOWN)
            elif key == pygame.K_LEFT or key == pygame.K_a:
                self.snake.set_direction(Snake.LEFT)
            elif key == pygame.K_RIGHT or key == pygame.K_d:
                self.snake.set_direction(Snake.RIGHT)
            elif key == pygame.K_p:
                self.state = self.STATE_PAUSED
                self.ui.create_pause_screen()
        
        elif self.state == self.STATE_PAUSED:
            if key == pygame.K_p:
                self.state = self.STATE_PLAYING
        
        elif self.state == self.STATE_MENU:
            if key == pygame.K_ESCAPE:
                self._save_and_quit()
    
    def _handle_mouse_click(self, pos: Tuple[int, int]) -> None:
        """Обробляє кліки миші"""
        if self.ui is None:
            return
            
        action = self.ui.update(pos, True)
        
        if action is None:
            return
        
        if self.state == self.STATE_MENU:
            self._handle_menu_action(action)
        elif self.state == self.STATE_GAME_OVER:
            self._handle_game_over_action(action)
        elif self.state == self.STATE_PAUSED:
            self._handle_pause_action(action)
        elif self.state == self.STATE_SETTINGS:
            self._handle_settings_action(action)
    
    def _handle_menu_action(self, action: str) -> None:
        """Обробляє дії в меню"""
        if action == "Грати":
            self._start_game()
        elif action == "Налаштування":
            self.state = self.STATE_SETTINGS
            themes = get_themes_list()
            self.ui.create_settings_screen(
                themes,
                self.settings.get('theme', 'default'),
                self.game_speed,
                GAME_MODES,
                self.game_mode
            )
        elif action == "Вихід":
            self._save_and_quit()
    
    def _handle_game_over_action(self, action: str) -> None:
        """Обробляє дії на екрані Game Over"""
        if action == "Рестарт":
            self._start_game()
        elif action == "Меню":
            self.state = self.STATE_MENU
            self.ui.create_menu()
    
    def _handle_pause_action(self, action: str) -> None:
        """Обробляє дії в паузі"""
        if action == "Продовжити":
            self.state = self.STATE_PLAYING
        elif action == "Меню":
            self.state = self.STATE_MENU
            self.ui.create_menu()
    
    def _handle_settings_action(self, action: str) -> None:
        """Обробляє дії в налаштуваннях"""
        if action == "Назад":
            self.state = self.STATE_MENU
            self.ui.create_menu()
            save_settings(self.settings)
        elif action == "-":
            self._change_speed(-GAME_SETTINGS['speed_increment'])
        elif action == "+":
            self._change_speed(GAME_SETTINGS['speed_increment'])
        elif action == "Класика":
            self.game_mode = 'classic'
            self.settings['game_mode'] = 'classic'
            self.ui.create_settings_screen(
                get_themes_list(),
                self.settings.get('theme', 'default'),
                self.game_speed,
                GAME_MODES,
                self.game_mode
            )
        elif action == "Без стін":
            self.game_mode = 'no_walls'
            self.settings['game_mode'] = 'no_walls'
            self.ui.create_settings_screen(
                get_themes_list(),
                self.settings.get('theme', 'default'),
                self.game_speed,
                GAME_MODES,
                self.game_mode
            )
        else:
            themes = get_themes_list()
            if action in themes:
                self._change_theme(action)
    
    def _change_theme(self, theme_name: str) -> None:
        """Змінює тему"""
        self.settings['theme'] = theme_name
        self.current_theme = load_theme(theme_name)
        self.colors = self._theme_to_colors(self.current_theme)
        
        if self.ui:
            self.ui.update_colors(self.colors)
        
        self.ui.create_settings_screen(
            get_themes_list(),
            theme_name,
            self.game_speed,
            GAME_MODES,
            self.game_mode
        )
        
        if self.snake:
            self.snake.color_head = self.colors.get('snake_head', COLORS['snake_head'])
            self.snake.color_body = self.colors.get('snake_body', COLORS['snake_body'])
        
        if self.board:
            self.board.background_color = self.colors.get('background', COLORS['background'])
            self.board.border_color = self.colors.get('border', COLORS['border'])
            if self.current_theme:
                bg_image = self._load_background_image(self.current_theme)
                if bg_image:
                    self.board.set_background_image(bg_image)
                self.board.update_theme_colors(self.current_theme)
    
    def _change_speed(self, delta: int) -> None:
        """Змінює швидкість гри"""
        new_speed = self.game_speed + delta
        if GAME_SETTINGS['min_speed'] <= new_speed <= GAME_SETTINGS['max_speed']:
            self.game_speed = new_speed
            self.settings['speed'] = new_speed
            self.move_interval = 1000 // self.game_speed
        
        themes = get_themes_list()
        self.ui.create_settings_screen(
            themes,
            self.settings.get('theme', 'default'),
            self.game_speed,
            GAME_MODES,
            self.game_mode
        )
    
    def _start_game(self) -> None:
        """Починає нову гру"""
        self._init_game_objects()
        self.state = self.STATE_PLAYING
        self.last_move_time = pygame.time.get_ticks()
    
    def _update(self) -> None:
        """Оновлює стан гри"""
        if self.state != self.STATE_PLAYING:
            return
        
        current_time = pygame.time.get_ticks()
        if current_time - self.last_move_time < self.move_interval:
            return
        
        self.last_move_time = current_time
        
        self.snake.move()
        
        walls = self.game_mode == 'classic'
        if self.snake.check_collision(self.board.width, self.board.height, walls):
            self._game_over()
            return
        
        if self.snake.check_self_collision():
            self._game_over()
            return
        
        head = self.snake.get_head()
        food = self.food_manager.get_food_at(head[0], head[1])
        
        if food:
            self.score += food.get_score()
            self.snake.grow()
            self.food_manager.remove_food(food)
            self.food_manager.spawn_main_food(self.snake.positions)
    
    def _game_over(self) -> None:
        """Завершує гру"""
        self.state = self.STATE_GAME_OVER
        
        is_new_highscore = False
        if self.score > self.highscore:
            self.highscore = self.score
            save_highscore(self.highscore)
            is_new_highscore = True
        
        self.ui.create_game_over_screen(self.score, self.highscore)
    
    def _draw(self) -> None:
        """Малює гру"""
        self.screen.fill(self.colors.get('background', COLORS['background']))
        
        if self.state == self.STATE_MENU:
            self.ui.draw_menu(self.screen, self.highscore)
        
        elif self.state == self.STATE_PLAYING or self.state == self.STATE_PAUSED:
            self._draw_game()
            
            if self.state == self.STATE_PAUSED:
                self.ui.draw_pause(self.screen)
        
        elif self.state == self.STATE_GAME_OVER:
            self._draw_game()
            is_new = self.score >= self.highscore and self.score > 0
            self.ui.draw_game_over(self.screen, self.score, self.highscore, is_new)
        
        elif self.state == self.STATE_SETTINGS:
            self._draw_settings()
        
        pygame.display.flip()
    
    def _draw_game(self) -> None:
        """Малює ігровий процес"""
        if self.board:
            self.board.draw(self.screen)
        
        if self.food_manager:
            self.food_manager.draw_all(self.screen, CELL_SIZE)
        
        if self.snake:
            self.snake.draw(self.screen, CELL_SIZE)
        
        if self.ui:
            self.ui.draw_score(self.screen, self.score, self.highscore, self.game_speed)
    
    def _draw_settings(self) -> None:
        """Малює екран налаштувань"""
        self.screen.fill(self.colors.get('background', COLORS['background']))
        
        if self.ui:
            self.ui.draw_settings(self.screen)
    
    def _save_and_quit(self) -> None:
        """Зберігає налаштування та виходить"""
        save_settings(self.settings)
        pygame.quit()
        quit()
    
    def run(self) -> None:
        """Запускає головний цикл гри"""
        running = True
        
        while running:
            self._handle_events()
            self._update()
            self._draw()
            self.clock.tick(FPS)
        
        self._save_and_quit()
