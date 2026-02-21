"""
Клас змійки для гри Snake
"""
import pygame
from typing import List, Tuple, Optional


class Snake:
    """
    Клас, що представляє змійку в грі
    """
    
    # Напрямки руху
    UP = (0, -1)
    DOWN = (0, 1)
    LEFT = (-1, 0)
    RIGHT = (1, 0)
    
    def __init__(self, x: int, y: int, color_head: Tuple[int, int, int], 
                 color_body: Tuple[int, int, int]):
        """
        Ініціалізує змійку
        
        Args:
            x: Початкова координата X (в)
            y: клітинках Початкова координата Y (в клітинках)
            color_headови змій: Колір голки
            color_body: Колір тіла змійки
        """
        self.color_head = color_head
        self.color_body = color_body
        
        # Початкова позиція - голова
        self.positions: List[Tuple[int, int]] = [(x, y)]
        
        # Початковий напрямок - вправо
        self.direction = self.RIGHT
        self.next_direction = self.RIGHT
        
        # Змійка рухається
        self.alive = True
        
        # Для анімації
        self.animating = False
        self.animation_frame = 0
    
    def get_head(self) -> Tuple[int, int]:
        """Повертає позицію голови"""
        return self.positions[0]
    
    def get_body(self) -> List[Tuple[int, int]]:
        """Повертає позиції тіла (без голови)"""
        return self.positions[1:]
    
    def set_direction(self, direction: Tuple[int, int]) -> None:
        """
        Встановлює новий напрямок руху
        Перевіряє, щоб змійка не могла повернутися на 180 градусів
        """
        # Забороняємо поворот на 180 градусів
        if (direction[0] + self.direction[0] == 0 and 
            direction[1] + self.direction[1] == 0):
            return
        
        self.next_direction = direction
    
    def move(self) -> None:
        """Переміщує змійку на одну клітинку"""
        if not self.alive:
            return
        
        # Оновлюємо напрямок
        self.direction = self.next_direction
        
        # Обчислюємо нову позицію голови
        head_x, head_y = self.positions[0]
        new_head = (
            head_x + self.direction[0],
            head_y + self.direction[1]
        )
        
        # Додаємо нову голову
        self.positions.insert(0, new_head)
        
        # Видаляємо хвіст (змійка переміщується, а не росте)
        self.positions.pop()
    
    def grow(self) -> None:
        """Збільшує змійку на одну клітинку (додаємо хвіст назад)"""
        if self.positions:
            # Дублюємо останній сегмент
            self.positions.append(self.positions[-1])
    
    def check_collision(self, width: int, height: int, 
                        walls: bool = True) -> bool:
        """
        Перевіряє зіткнення з стінами або межами поля
        
        Args:
            width: Ширина поля в клітинках
            height: Висота поля в клітинках
            walls: Якщо True - є стіни, якщо False - телепортація
            
        Returns:
            True якщо є зіткнення
        """
        head = self.get_head()
        
        if walls:
            # Перевірка на стіни
            if (head[0] < 0 or head[0] >= width or
                head[1] < 0 or head[1] >= height):
                return True
        else:
            # Телепортація через межі
            x, y = head
            if x < 0:
                x = width - 1
            elif x >= width:
                x = 0
            if y < 0:
                y = height - 1
            elif y >= height:
                y = 0
            self.positions[0] = (x, y)
        
        return False
    
    def check_self_collision(self) -> bool:
        """Перевіряє зіткнення з власним тілом"""
        head = self.get_head()
        body = self.get_body()
        return head in body
    
    def reset(self, x: int, y: int) -> None:
        """
        Скидає змійку в початковий стан
        
        Args:
            x: Нова координата X
            y: Нова координата Y
        """
        self.positions = [(x, y)]
        self.direction = self.RIGHT
        self.next_direction = self.RIGHT
        self.alive = True
    
    def draw(self, screen: pygame.Surface, cell_size: int, 
             head_sprite: Optional[pygame.Surface] = None,
             body_sprite: Optional[pygame.Surface] = None) -> None:
        """
        Малює змійку на екрані
        
        Args:
            screen: Поверхня для малювання
            cell_size: Розмір клітинки
            head_sprite: Спрайт голови (опціонально)
            body_sprite: Спрайт тіла (опціонально)
        """
        # Малюємо тіло
        for i, pos in enumerate(self.positions[1:]):
            x = pos[0] * cell_size
            y = pos[1] * cell_size
            
            if body_sprite:
                # Масштабуємо спрайт
                scaled = pygame.transform.scale(body_sprite, (cell_size, cell_size))
                screen.blit(scaled, (x, y))
            else:
                # Малюємо прямокутник з кольором
                rect = pygame.Rect(x, y, cell_size, cell_size)
                pygame.draw.rect(screen, self.color_body, rect)
                
                # Додаємо обводку для краси
                pygame.draw.rect(screen, self.color_head, rect, 1)
        
        # Малюємо голову
        head = self.get_head()
        x = head[0] * cell_size
        y = head[1] * cell_size
        
        if head_sprite:
            scaled = pygame.transform.scale(head_sprite, (cell_size, cell_size))
            screen.blit(scaled, (x, y))
        else:
            rect = pygame.Rect(x, y, cell_size, cell_size)
            pygame.draw.rect(screen, self.color_head, rect)
            pygame.draw.rect(screen, (255, 255, 255), rect, 1)
    
    def get_length(self) -> int:
        """Повертає довжину змійки"""
        return len(self.positions)
    
    def contains(self, x: int, y: int) -> bool:
        """Перевіряє, чи містить змійка позицію (x, y)"""
        return (x, y) in self.positions
    
    @property
    def direction_name(self) -> str:
        """Повертає назву поточного напрямку"""
        if self.direction == self.UP:
            return 'up'
        elif self.direction == self.DOWN:
            return 'down'
        elif self.direction == self.LEFT:
            return 'left'
        elif self.direction == self.RIGHT:
            return 'right'
        return 'unknown'
