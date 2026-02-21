"""
Головний файл для запуску гри Snake
"""
import sys
import os

# Додаємо поточну директорію в шлях
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from game import Game


def main():
    """Головна функція"""
    game = Game()
    game.run()


if __name__ == '__main__':
    main()
