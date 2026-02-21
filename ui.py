"""
UI модуль для гри Snake - меню та інтерфейс
"""
import pygame
from typing import Tuple, Optional, List, Dict, Any, Callable


class Button:
    """
    Клас кнопки для інтерфейсу
    """
    
    def __init__(self, x: int, y: int, width: int, height: int,
                 text: str,
                 color: Tuple[int, int, int] = (70, 70, 90),
                 hover_color: Tuple[int, int, int] = (100, 100, 120),
                 text_color: Tuple[int, int, int] = (255, 255, 255),
                 border_color: Tuple[int, int, int] = (50, 50, 70),
                 font: Optional[pygame.font.Font] = None):
        """
        Ініціалізує кнопку
        
        Args:
            x, y: Позиція кнопки
            width, height: Розміри кнопки
            text: Текст на кнопці
            color: Колір кнопки
            hover_color: Колір при наведенні
            text_color: Колір тексту
            border_color: Колір рамки
            font: Шрифт для тексту
        """
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.color = color
        self.hover_color = hover_color
        self.text_color = text_color
        self.border_color = border_color
        self.font = font or pygame.font.Font(None, 32)
        
        self.is_hovered = False
        self.is_clicked = False
        
        # Звук при натисканні
        self.click_sound = None
    
    def set_click_sound(self, sound: pygame.mixer.Sound) -> None:
        """Встановлює звук при натисканні"""
        self.click_sound = sound
    
    def update(self, mouse_pos: Tuple[int, int], mouse_pressed: bool = False) -> bool:
        """
        Оновлює стан кнопки
        
        Args:
            mouse_pos: Позиція миші
            mouse_pressed: Чи натиснута кнопка миші
            
        Returns:
            True якщо кнопка була натиснута
        """
        was_clicked = False
        
        # Перевіряємо наведення
        self.is_hovered = self.rect.collidepoint(mouse_pos)
        
        # Перевіряємо натискання
        if self.is_hovered and mouse_pressed and not self.is_clicked:
            self.is_clicked = True
            was_clicked = True
            if self.click_sound:
                self.click_sound.play()
        elif not mouse_pressed:
            self.is_clicked = False
        
        return was_clicked
    
    def draw(self, screen: pygame.Surface) -> None:
        """Малює кнопку"""
        # Вибираємо колір
        if self.is_hovered:
            color = self.hover_color
        else:
            color = self.color
        
        # Малюємо кнопку
        pygame.draw.rect(screen, color, self.rect, border_radius=8)
        pygame.draw.rect(screen, self.border_color, self.rect, 2, border_radius=8)
        
        # Малюємо текст
        text_surface = self.font.render(self.text, True, self.text_color)
        text_rect = text_surface.get_rect(center=self.rect.center)
        screen.blit(text_surface, text_rect)


class Text:
    """
    Клас для відображення тексту
    """
    
    def __init__(self, x: int, y: int, text: str,
                 font: Optional[pygame.font.Font] = None,
                 color: Tuple[int, int, int] = (255, 255, 255),
                 shadow_color: Tuple[int, int, int] = (0, 0, 0),
                 shadow_offset: int = 2,
                 centered: bool = True):
        """
        Ініціалізує текст
        
        Args:
            x, y: Позиція тексту
            text: Текст для відображення
            font: Шрифт
            color: Колір тексту
            shadow_color: Колір тіні
            shadow_offset: Зміщення тіні
            centered: Чи центрувати текст
        """
        self.x = x
        self.y = y
        self.text = text
        self.font = font or pygame.font.Font(None, 32)
        self.color = color
        self.shadow_color = shadow_color
        self.shadow_offset = shadow_offset
        self.centered = centered
    
    def set_text(self, text: str) -> None:
        """Встановлює новий текст"""
        self.text = text
    
    def draw(self, screen: pygame.Surface) -> None:
        """Малює текст"""
        # Малюємо тіню
        if self.shadow_color:
            shadow_surface = self.font.render(self.text, True, self.shadow_color)
            shadow_rect = shadow_surface.get_rect(
                topleft=(self.x + self.shadow_offset, self.y + self.shadow_offset)
            )
            if self.centered:
                shadow_rect = shadow_surface.get_rect(
                    center=(self.x + self.shadow_offset, self.y + self.shadow_offset)
                )
            screen.blit(shadow_surface, shadow_rect)
        
        # Малюємо основний текст
        text_surface = self.font.render(self.text, True, self.color)
        text_rect = text_surface.get_rect(topleft=(self.x, self.y))
        if self.centered:
            text_rect = text_surface.get_rect(center=(self.x, self.y))
        screen.blit(text_surface, text_rect)


class UI:
    """
    Головний клас UI для гри
    """
    
    def __init__(self, screen_width: int, screen_height: int,
                 colors: Dict[str, Tuple[int, int, int]]):
        """
        Ініціалізує UI
        
        Args:
            screen_width: Ширина екрану
            screen_height: Висота екрану
            colors: Словник кольорів
        """
        self.screen_width = screen_width
        self.screen_height = screen_height
        self.colors = colors
        
        # Шрифти
        self.title_font = pygame.font.Font(None, 72)
        self.large_font = pygame.font.Font(None, 48)
        self.medium_font = pygame.font.Font(None, 36)
        self.small_font = pygame.font.Font(None, 24)
        
        # Елементи UI
        self.buttons: List[Button] = []
        self.score_text: Optional[Text] = None
        self.highscore_text: Optional[Text] = None
        
        # Стан
        self.current_screen = 'menu'  # menu, game, game_over, pause, settings
    
    def create_menu(self) -> None:
        """Створює головне меню"""
        self.buttons = []
        
        center_x = self.screen_width // 2
        start_y = self.screen_height // 2 - 80
        
        # Кнопка гри
        play_btn = Button(
            center_x - 100, start_y, 200, 50,
            "Грати",
            color=self.colors.get('button', (70, 70, 90)),
            hover_color=self.colors.get('button_hover', (100, 100, 120)),
            text_color=self.colors.get('text', (255, 255, 255)),
            font=self.large_font
        )
        self.buttons.append(play_btn)
        
        # Кнопка налаштувань
        settings_btn = Button(
            center_x - 100, start_y + 70, 200, 50,
            "Налаштування",
            color=self.colors.get('button', (70, 70, 90)),
            hover_color=self.colors.get('button_hover', (100, 100, 120)),
            text_color=self.colors.get('text', (255, 255, 255)),
            font=self.medium_font
        )
        self.buttons.append(settings_btn)
        
        # Кнопка виходу
        exit_btn = Button(
            center_x - 100, start_y + 140, 200, 50,
            "Вихід",
            color=self.colors.get('button', (70, 70, 90)),
            hover_color=self.colors.get('button_hover', (100, 100, 120)),
            text_color=self.colors.get('text', (255, 255, 255)),
            font=self.large_font
        )
        self.buttons.append(exit_btn)
    
    def create_game_over_screen(self, score: int, highscore: int) -> None:
        """Створює екран Game Over"""
        self.buttons = []
        
        center_x = self.screen_width // 2
        start_y = self.screen_height // 2 - 100
        
        # Текст Game Over
        # Кнопка рестарту
        restart_btn = Button(
            center_x - 100, start_y + 60, 200, 50,
            "Рестарт",
            color=self.colors.get('button', (70, 70, 90)),
            hover_color=self.colors.get('button_hover', (100, 100, 120)),
            text_color=self.colors.get('text', (255, 255, 255)),
            font=self.large_font
        )
        self.buttons.append(restart_btn)
        
        # Кнопка меню
        menu_btn = Button(
            center_x - 100, start_y + 120, 200, 50,
            "Меню",
            color=self.colors.get('button', (70, 70, 90)),
            hover_color=self.colors.get('button_hover', (100, 100, 120)),
            text_color=self.colors.get('text', (255, 255, 255)),
            font=self.large_font
        )
        self.buttons.append(menu_btn)
    
    def create_pause_screen(self) -> None:
        """Створює екран паузи"""
        self.buttons = []
        
        center_x = self.screen_width // 2
        start_y = self.screen_height // 2 - 50
        
        # Кнопка продовження
        resume_btn = Button(
            center_x - 100, start_y, 200, 50,
            "Продовжити",
            color=self.colors.get('button', (70, 70, 90)),
            hover_color=self.colors.get('button_hover', (100, 100, 120)),
            text_color=self.colors.get('text', (255, 255, 255)),
            font=self.large_font
        )
        self.buttons.append(resume_btn)
        
        # Кнопка меню
        menu_btn = Button(
            center_x - 100, start_y + 70, 200, 50,
            "Меню",
            color=self.colors.get('button', (70, 70, 90)),
            hover_color=self.colors.get('button_hover', (100, 100, 120)),
            text_color=self.colors.get('text', (255, 255, 255)),
            font=self.large_font
        )
        self.buttons.append(menu_btn)
    
    def create_settings_screen(self, themes_list: List[str], 
                               current_theme: str,
                               current_speed: int,
                               game_modes: Dict[str, Any],
                               current_mode: str) -> None:
        """Створює екран налаштувань"""
        self.buttons = []
        
        center_x = self.screen_width // 2
        start_y = self.screen_height // 2 - 120
        
        # Заголовок налаштувань
        # Теми
        theme_label = Text(
            center_x, start_y, "Тема:",
            font=self.medium_font,
            color=self.colors.get('text', (255, 255, 255)),
            centered=True
        )
        
        # Кнопки тем
        theme_start_x = center_x - 150
        for i, theme in enumerate(themes_list[:4]):  # Максимум 4 теми
            theme_btn = Button(
                theme_start_x + i * 80, start_y + 40, 70, 35,
                theme[:6],
                color=(100, 100, 100) if theme != current_theme else (0, 150, 0),
                hover_color=(120, 120, 120) if theme != current_theme else (0, 180, 0),
                text_color=self.colors.get('text', (255, 255, 255)),
                font=self.small_font
            )
            self.buttons.append(theme_btn)
        
        # Швидкість
        speed_label = Text(
            center_x, start_y + 90, f"Швидкість: {current_speed}",
            font=self.medium_font,
            color=self.colors.get('text', (255, 255, 255)),
            centered=True
        )
        
        # Кнопки швидкості
        speed_down_btn = Button(
            center_x - 120, start_y + 130, 50, 40,
            "-",
            color=self.colors.get('button', (70, 70, 90)),
            hover_color=self.colors.get('button_hover', (100, 100, 120)),
            font=self.large_font
        )
        self.buttons.append(speed_down_btn)
        
        speed_up_btn = Button(
            center_x + 70, start_y + 130, 50, 40,
            "+",
            color=self.colors.get('button', (70, 70, 90)),
            hover_color=self.colors.get('button_hover', (100, 100, 120)),
            font=self.large_font
        )
        self.buttons.append(speed_up_btn)
        
        # Режим гри
        mode_label = Text(
            center_x, start_y + 185, "Режим:",
            font=self.medium_font,
            color=self.colors.get('text', (255, 255, 255)),
            centered=True
        )
        
        # Кнопки режимів
        classic_btn = Button(
            center_x - 120, start_y + 220, 100, 40,
            "Класика",
            color=(100, 100, 100) if current_mode != 'classic' else (0, 150, 0),
            hover_color=(120, 120, 120) if current_mode != 'classic' else (0, 180, 0),
            font=self.small_font
        )
        self.buttons.append(classic_btn)
        
        no_walls_btn = Button(
            center_x + 20, start_y + 220, 100, 40,
            "Без стін",
            color=(100, 100, 100) if current_mode != 'no_walls' else (0, 150, 0),
            hover_color=(120, 120, 120) if current_mode != 'no_walls' else (0, 180, 0),
            font=self.small_font
        )
        self.buttons.append(no_walls_btn)
        
        # Назад
        back_btn = Button(
            center_x - 80, start_y + 290, 160, 50,
            "Назад",
            color=self.colors.get('button', (70, 70, 90)),
            hover_color=self.colors.get('button_hover', (100, 100, 120)),
            font=self.large_font
        )
        self.buttons.append(back_btn)
    
    def update(self, mouse_pos: Tuple[int, int], 
               mouse_pressed: bool = False) -> Optional[str]:
        """
        Оновлює UI та повертає дію
        
        Returns:
            Назва дії (play, settings, exit, restart, menu, resume, back, theme_*, speed_*, mode_*)
        """
        for button in self.buttons:
            if button.update(mouse_pos, mouse_pressed):
                # Повертаємо ідентифікатор кнопки
                return button.text
        
        return None
    
    def draw(self, screen: pygame.Surface) -> None:
        """Малює UI"""
        for button in self.buttons:
            button.draw(screen)
    
    def draw_menu(self, screen: pygame.Surface, highscore: int = 0) -> None:
        """Малює головне меню"""
        # Заголовок
        title = Text(
            self.screen_width // 2, 
            self.screen_height // 2 - 180,
            "SNAKE",
            font=self.title_font,
            color=self.colors.get('text', (255, 255, 255)),
            centered=True
        )
        title.draw(screen)
        
        # Рекорд
        if highscore > 0:
            hs_text = Text(
                self.screen_width // 2,
                self.screen_height // 2 - 130,
                f"Рекорд: {highscore}",
                font=self.medium_font,
                color=self.colors.get('text', (255, 255, 255)),
                centered=True
            )
            hs_text.draw(screen)
        
        # Малюємо кнопки
        self.draw(screen)
    
    def draw_game_over(self, screen: pygame.Surface, score: int, 
                       highscore: int, is_new_highscore: bool = False) -> None:
        """Малює екран Game Over"""
        # Заголовок
        title = Text(
            self.screen_width // 2,
            self.screen_height // 2 - 180,
            "ГРУ ПРОГРАНО!",
            font=self.title_font,
            color=(255, 50, 50),
            centered=True
        )
        title.draw(screen)
        
        # Рахунок
        score_text = Text(
            self.screen_width // 2,
            self.screen_height // 2 - 100,
            f"Рахунок: {score}",
            font=self.large_font,
            color=self.colors.get('text', (255, 255, 255)),
            centered=True
        )
        score_text.draw(screen)
        
        # Рекорд
        if is_new_highscore:
            hs_text = Text(
                self.screen_width // 2,
                self.screen_height // 2 - 60,
                f"НОВИЙ РЕКОРД: {highscore}!",
                font=self.large_font,
                color=(255, 215, 0),
                centered=True
            )
        else:
            hs_text = Text(
                self.screen_width // 2,
                self.screen_height // 2 - 60,
                f"Рекорд: {highscore}",
                font=self.medium_font,
                color=self.colors.get('text', (255, 255, 255)),
                centered=True
            )
        hs_text.draw(screen)
        
        # Малюємо кнопки
        self.draw(screen)
    
    def draw_pause(self, screen: pygame.Surface) -> None:
        """Малює екран паузи"""
        # Напівпрозорий фон
        overlay = pygame.Surface((self.screen_width, self.screen_height))
        overlay.set_alpha(128)
        overlay.fill((0, 0, 0))
        screen.blit(overlay, (0, 0))
        
        # Заголовок
        title = Text(
            self.screen_width // 2,
            self.screen_height // 2 - 100,
            "ПАУЗА",
            font=self.title_font,
            color=self.colors.get('text', (255, 255, 255)),
            centered=True
        )
        title.draw(screen)
        
        # Малюємо кнопки
        self.draw(screen)
    
    def draw_settings(self, screen: pygame.Surface) -> None:
        """Малює екран налаштувань"""
        # Заголовок
        title = Text(
            self.screen_width // 2,
            self.screen_height // 2 - 200,
            "НАЛАШТУВАННЯ",
            font=self.title_font,
            color=self.colors.get('text', (255, 255, 255)),
            centered=True
        )
        title.draw(screen)
        
        # Малюємо кнопки
        self.draw(screen)
    
    def draw_score(self, screen: pygame.Surface, score: int, 
                   highscore: int, speed: int) -> None:
        """Малює рахунок під час гри"""
        # Рахунок (зліва зверху)
        score_text = Text(
            20, 20,
            f"Рахунок: {score}",
            font=self.medium_font,
            color=self.colors.get('text', (255, 255, 255)),
            shadow_color=self.colors.get('text_shadow', (0, 0, 0)),
            centered=False
        )
        score_text.draw(screen)
        
        # Рекорд (справа зверху)
        hs_text = Text(
            self.screen_width - 20, 20,
            f"Рекорд: {highscore}",
            font=self.medium_font,
            color=self.colors.get('text', (255, 255, 255)),
            shadow_color=self.colors.get('text_shadow', (0, 0, 0)),
            centered=False
        )
        # Коректуємо позицію для правого краю
        hs_text_draw = Text(
            self.screen_width - 20, 20,
            f"Рекорд: {highscore}",
            font=self.medium_font,
            color=self.colors.get('text', (255, 255, 255)),
            shadow_color=self.colors.get('text_shadow', (0, 0, 0)),
            centered=True
        )
        
        # Швидкість (в центрі зверху)
        speed_text = Text(
            self.screen_width // 2, 20,
            f"Швидкість: {speed}",
            font=self.medium_font,
            color=self.colors.get('text', (255, 255, 255)),
            shadow_color=self.colors.get('text_shadow', (0, 0, 0)),
            centered=True
        )
        speed_text.draw(screen)
        
        # Підказка паузи
        pause_text = Text(
            self.screen_width // 2,
            self.screen_height - 40,
            "Пауза: P",
            font=self.small_font,
            color=self.colors.get('text', (255, 255, 255)),
            centered=True
        )
        pause_text.draw(screen)
    
    def update_colors(self, colors: Dict[str, Tuple[int, int, int]]) -> None:
        """Оновлює кольори UI"""
        self.colors = colors
