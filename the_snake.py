from random import choice

import pygame

# Константы для размеров поля и сетки:
SCREEN_WIDTH, SCREEN_HEIGHT = 640, 480
GRID_SIZE = 20
GRID_WIDTH = SCREEN_WIDTH // GRID_SIZE
GRID_HEIGHT = SCREEN_HEIGHT // GRID_SIZE

# Направления движения:
UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)

# Цвет фона - черный:
BOARD_BACKGROUND_COLOR = (0, 0, 0)

# Цвет границы ячейки
BORDER_COLOR = (93, 216, 228)

# Цвет яблока
APPLE_COLOR = (255, 0, 0)

# Цвет змейки
SNAKE_COLOR = (0, 255, 0)

# Скорость движения змейки:
SPEED = 20

# Настройка игрового окна:
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), 0, 32)

# Заголовок окна игрового поля:
pygame.display.set_caption('Змейка')

# Настройка времени:
clock = pygame.time.Clock()


class GameObject:
    """Объект, расположенный на игровом поле."""

    def __init__(self):
        self.position = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
        self.body_color = BOARD_BACKGROUND_COLOR

    def draw(self):
        """Отрисовать объект."""
        raise NotImplementedError

    def draw_cell(self, position):
        """Отрисовать одну ячейку цветом объекта."""
        rect = pygame.Rect(position, (GRID_SIZE, GRID_SIZE))
        pygame.draw.rect(screen, self.body_color, rect)
        pygame.draw.rect(screen, BORDER_COLOR, rect, 1)


class Apple(GameObject):
    """Яблоко увеличивает длину змейки."""

    def __init__(self):
        super().__init__()
        self.body_color = APPLE_COLOR
        self.randomize_position()

    def randomize_position(self, occupied=()):
        """Поместить яблоко в свободную ячейку."""
        occupied = set(occupied)
        free_cells = [
            (x, y)
            for y in range(0, SCREEN_HEIGHT, GRID_SIZE)
            for x in range(0, SCREEN_WIDTH, GRID_SIZE)
            if (x, y) not in occupied
        ]
        self.position = choice(free_cells) if free_cells else None

    def draw(self):
        """Отобразить яблоко, пока на поле есть свободные ячейки."""
        if self.position is not None:
            self.draw_cell(self.position)


class Snake(GameObject):
    """Змейка перемещается и растёт после каждого яблока."""

    def __init__(self):
        super().__init__()
        self.body_color = SNAKE_COLOR
        self.reset()

    def reset(self):
        """Вернуть змейку в центр поля и сбросить её длину."""
        self.length = 1
        self.positions = [self.position]
        self.direction = RIGHT
        self.next_direction = None
        self.last = None

    def get_head_position(self):
        """Вернуть координаты головы змейки."""
        return self.positions[0]

    def update_direction(self):
        """Применить выбранное игроком направление."""
        if self.next_direction is not None:
            self.direction = self.next_direction
            self.next_direction = None

    def move(self, apple_position=None):
        """Сдвинуть змейку на одну клетку и вернуть признак роста."""
        x, y = self.get_head_position()
        dx, dy = self.direction
        head = (
            (x + dx * GRID_SIZE) % SCREEN_WIDTH,
            (y + dy * GRID_SIZE) % SCREEN_HEIGHT,
        )
        eats_apple = head == apple_position
        self.positions.insert(0, head)
        self.last = None
        if eats_apple:
            self.length += 1
        elif len(self.positions) > self.length:
            self.last = self.positions.pop()
        return eats_apple

    def draw(self):
        """Отрисовать сегменты змейки."""
        for position in self.positions:
            self.draw_cell(position)


KEY_DIRECTIONS = {
    pygame.K_UP: UP,
    pygame.K_DOWN: DOWN,
    pygame.K_LEFT: LEFT,
    pygame.K_RIGHT: RIGHT,
}


def handle_keys(game_object):
    """Обработать закрытие окна и выбор направления движения."""
    dx, dy = game_object.direction
    reverse = (-dx, -dy)
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            raise SystemExit
        if event.type == pygame.KEYDOWN:
            direction = KEY_DIRECTIONS.get(event.key)
            if direction is not None and direction != reverse:
                game_object.next_direction = direction


def main():
    """Запустить игру."""
    pygame.init()
    snake = Snake()
    apple = Apple()
    if apple.position == snake.get_head_position():
        apple.randomize_position(snake.positions)

    while True:
        clock.tick(SPEED)
        handle_keys(snake)
        snake.update_direction()
        ate_apple = snake.move(apple.position)
        if snake.get_head_position() in snake.positions[1:]:
            snake.reset()
            apple.randomize_position(snake.positions)
        elif ate_apple:
            apple.randomize_position(snake.positions)
            if apple.position is None:
                snake.reset()
                apple.randomize_position(snake.positions)

        screen.fill(BOARD_BACKGROUND_COLOR)
        apple.draw()
        snake.draw()
        pygame.display.update()


if __name__ == '__main__':
    main()
