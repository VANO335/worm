"""
Клас ігрового поля для гри Snake
"""
import pygame
from typing import Tuple, Optional, Dict, Any


class Board:
    """
    Клас, що представляє ігрове поле
    """
    
    def __init__(self, width: int, height: int, cell_size: int,
                 background_color: Tuple[int, int, int],
                 border_color: Tuple[int, int, int] = (50, 50, 70)):
        """
        Ініціалізує ігрове поле
        
        Args:
            width: Ширина поля в клітинках
            height: Висота поля в клітинках
            cell_size: Розмір клітинки в пікселях
            background_color: Колір фону
            border_color: Колір рамки
        """
        self.width = width
        self.height = height
        self.cell_size = cell_size
        self.background_color = background_color
        self.border_color = border_color
        
        # Розширені кольори для стін
        self.wall_color = border_color
        self.wall_highlight = border_color
        self.glow_color: Optional[Tuple[int, int, int]] = None
        
        # Обчислюємо розміри поля в пікселях
        self.pixel_width = width * cell_size
        self.pixel_height = height * cell_size
        
        # Позиція поля на екрані (центруємо)
        self.offset_x = 0
        self.offset_y = 0
        
        # Фонове зображення
        self.background_image: Optional[pygame.Surface] = None
        
        # Для анімації світіння
        self.glow_intensity = 0
        self.glow_direction = 1
        self.glow_speed = 0.05
    
    def set_offset(self, x: int, y: int) -> None:
        """Встановлює зміщення поля на екрані"""
        self.offset_x = x
        self.offset_y = y
    
    def set_background_image(self, image: pygame.Surface) -> None:
        """Встановлює фонове зображення"""
        self.background_image = image
    
    def clear_background_image(self) -> None:
        """Видаляє фонове зображення"""
        self.background_image = None
    
    def draw(self, screen: pygame.Surface) -> None:
        """
        Малює ігрове поле
        
        Args:
            screen: Поверхня для малювання
        """
        # Малюємо фон
        if self.background_image:
            # Масштабуємо фонове зображення
            scaled = pygame.transform.scale(
                self.background_image, 
                (self.pixel_width, self.pixel_height)
            )
            screen.blit(scaled, (self.offset_x, self.offset_y))
        else:
            # Просто заливаємо кольором
            rect = pygame.Rect(
                self.offset_x, 
                self.offset_y, 
                self.pixel_width, 
                self.pixel_height
            )
            pygame.draw.rect(screen, self.background_color, rect)
        
        # Малюємо сітку (опціонально, для краси)
        self._draw_grid(screen)
        
        # Малюємо рамку
        self._draw_border(screen)
    
    def _draw_grid(self, screen: pygame.Surface) -> None:
        """Малює сітку на полі"""
        # Вертикальні лінії
        for x in range(self.width + 1):
            start_pos = (
                self.offset_x + x * self.cell_size,
                self.offset_y
            )
            end_pos = (
                self.offset_x + x * self.cell_size,
                self.offset_y + self.pixel_height
            )
            pygame.draw.line(
                screen, 
                (*self.border_color, 50),  # Напівпрозора лінія
                start_pos, 
                end_pos, 
                1
            )
        
        # Горизонтальні лінії
        for y in range(self.height + 1):
            start_pos = (
                self.offset_x,
                self.offset_y + y * self.cell_size
            )
            end_pos = (
                self.offset_x + self.pixel_width,
                self.offset_y + y * self.cell_size
            )
            pygame.draw.line(
                screen,
                (*self.border_color, 50),
                start_pos,
                end_pos,
                1
            )
    
    def _draw_border(self, screen: pygame.Surface) -> None:
        """Малює рамку навколо поля з ефектом світіння"""
        # Оновлюємо анімацію світіння
        self.update_glow()
        
        # Малюємо зовнішнє світіння
        if self.glow_color and self.glow_intensity > 0:
            # Розрахунок кольору світіння
            glow_r = int(self.glow_color[0] * self.glow_intensity)
            glow_g = int(self.glow_color[1] * self.glow_intensity)
            glow_b = int(self.glow_color[2] * self.glow_intensity)
            
            # Малюємо світіння (напівпрозорі шари)
            for i in range(4, 0, -1):
                glow_rect = pygame.Rect(
                    self.offset_x - 3 * i,
                    self.offset_y - 3 * i,
                    self.pixel_width + 6 * i,
                    self.pixel_height + 6 * i
                )
                alpha = int(25 * self.glow_intensity * (5 - i) / 5)
                glow_surface = pygame.Surface((glow_rect.width, glow_rect.height), pygame.SRCALPHA)
                glow_surface.fill((glow_r, glow_g, glow_b, alpha))
                screen.blit(glow_surface, glow_rect.topleft)
        
        # Основна рамка (товста)
        rect = pygame.Rect(
            self.offset_x - 2,
            self.offset_y - 2,
            self.pixel_width + 4,
            self.pixel_height + 4
        )
        pygame.draw.rect(screen, self.border_color, rect, 3)
        
        # Внутрішня рамка (тонка, світліша)
        inner_rect = pygame.Rect(
            self.offset_x,
            self.offset_y,
            self.pixel_width,
            self.pixel_height
        )
        pygame.draw.rect(screen, self.wall_highlight, inner_rect, 1)
    
    def is_valid_position(self, x: int, y: int) -> bool:
        """
        Перевіряє, чи є позиція в межах поля
        
        Args:
            x: Координата X (в клітинках)
            y: Координата Y (в клітинках)
            
        Returns:
            True якщо позиція в межах поля
        """
        return 0 <= x < self.width and 0 <= y < self.height
    
    def get_pixel_position(self, x: int, y: int) -> Tuple[int, int]:
        """
        Конвертує координати клітинки в пікселі
        
        Args:
            x: Координата X (в клітинках)
            y: Координата Y (в клітинках)
            
        Returns:
            Координати в пікселях
        """
        return (
            self.offset_x + x * self.cell_size,
            self.offset_y + y * self.cell_size
        )
    
    def get_cell_position(self, pixel_x: int, pixel_y: int) -> Tuple[int, int]:
        """
        Конвертує піксельні координати в координати клітинки
        
        Args:
            pixel_x: Координата X в пікселях
            pixel_y: Координата Y в пікселях
            
        Returns:
            Координати клітинки
        """
        x = (pixel_x - self.offset_x) // self.cell_size
        y = (pixel_y - self.offset_y) // self.cell_size
        return (x, y)
    
    def get_rect(self) -> pygame.Rect:
        """Повертає прямокутник поля"""
        return pygame.Rect(
            self.offset_x,
            self.offset_y,
            self.pixel_width,
            self.pixel_height
        )
    
    def center_on_screen(self, screen: pygame.Surface) -> None:
        """Центрує поле на екрані"""
        screen_width = screen.get_width()
        screen_height = screen.get_height()
        
        self.offset_x = (screen_width - self.pixel_width) // 2
        self.offset_y = (screen_height - self.pixel_height) // 2
    
    def update_theme_colors(self, theme: Dict[str, Any]) -> None:
        """Оновлює кольори з теми"""
        if 'border' in theme:
            self.border_color = theme['border']
        if 'wall_color' in theme:
            self.wall_color = theme['wall_color']
        if 'wall_highlight' in theme:
            self.wall_highlight = theme['wall_highlight']
        if 'glow_color' in theme:
            glow_hex = theme['glow_color']
            if glow_hex.startswith('#'):
                glow_hex = glow_hex.lstrip('#')
                self.glow_color = tuple(int(glow_hex[i:i+2], 16) for i in (0, 2, 4))
        if 'background' in theme:
            bg_hex = theme['background']
            if bg_hex.startswith('#'):
                bg_hex = bg_hex.lstrip('#')
                self.background_color = tuple(int(bg_hex[i:i+2], 16) for i in (0, 2, 4))
    
    def update_glow(self) -> None:
        """Оновлює анімацію світіння"""
        if self.glow_color:
            self.glow_intensity += self.glow_direction * self.glow_speed
            if self.glow_intensity >= 1.0:
                self.glow_intensity = 1.0
                self.glow_direction = -1
            elif self.glow_intensity <= 0.3:
                self.glow_intensity = 0.3
                self.glow_direction = 1
    
    def _draw_walls_with_glow(self, screen: pygame.Surface) -> None:
        """Малює стіни з ефектом світіння"""
        # Зовнішня стіна (основна)
        outer_rect = pygame.Rect(
            self.offset_x - 6,
            self.offset_y - 6,
            self.pixel_width + 12,
            self.pixel_height + 12
        )
        
        # Малюємо зовнішню стіну з градієнтом світіння
        if self.glow_color and self.glow_intensity > 0:
            # Розрахунок кольору світіння
            glow_r = int(self.glow_color[0] * self.glow_intensity)
            glow_g = int(self.glow_color[1] * self.glow_intensity)
            glow_b = int(self.glow_color[2] * self.glow_intensity)
            
            # Малюємо світіння (напівпрозорі шари)
            for i in range(3, 0, -1):
                glow_rect = pygame.Rect(
                    self.offset_x - 4 * i,
                    self.offset_y - 4 * i,
                    self.pixel_width + 8 * i,
                    self.pixel_height + 8 * i
                )
                alpha = int(30 * self.glow_intensity * (4 - i) / 4)
                glow_surface = pygame.Surface((glow_rect.width, glow_rect.height), pygame.SRCALPHA)
                glow_surface.fill((glow_r, glow_g, glow_b, alpha))
                screen.blit(glow_surface, glow_rect.topleft)
        
        # Основна стіна
        pygame.draw.rect(screen, self.wall_color, outer_rect, 4)
        
        # Внутрішня стіна (highlight)
        inner_rect = pygame.Rect(
            self.offset_x - 2,
            self.offset_y - 2,
            self.pixel_width + 4,
            self.pixel_height + 4
        )
        pygame.draw.rect(screen, self.wall_highlight, inner_rect, 2)
