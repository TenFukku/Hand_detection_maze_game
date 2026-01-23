import pygame
import random
from settings import COLS, ROWS


DIRS = [
    (1, 0),   # RIGHT
    (-1, 0),  # LEFT
    (0, 1),   # DOWN
    (0, -1),  # UP
]


class Dragon:
    def __init__(self, game_map, col, row, sprite_path):
        """Enemy dragon that moves randomly on the grid."""
        self.map = game_map
        self.col = col
        self.row = row

        # World position (center of cell)
        self.x = self.col * self.map.cell_w + self.map.cell_w // 2
        self.y = self.row * self.map.cell_h + self.map.cell_h // 2

        # Movement
        self.speed = 140  # pixels per second
        self.dir = random.choice(DIRS)

        # Load sprite
        raw_img = pygame.image.load(sprite_path).convert_alpha()
        ratio = 1.3
        size = int(min(self.map.cell_w, self.map.cell_h) * ratio)
        self.image = pygame.transform.smoothscale(raw_img, (size, size))
        self.rect = self.image.get_rect(center=(self.x, self.y))

        # Collision radius (approximate)
        self.radius = min(self.rect.width, self.rect.height) // 2

    def _can_move_dir(self, dx, dy):
        """Check if dragon can move to next cell in direction (dx, dy)."""
        target_col = (self.col + dx) % COLS
        target_row = self.row + dy
        return not self.map.is_wall(target_col, target_row)

    def _pick_new_direction(self):
        """Pick a random available direction (not blocked by wall)."""
        random.shuffle(DIRS)
        for dx, dy in DIRS:
            if self._can_move_dir(dx, dy):
                self.dir = (dx, dy)
                return
        # If all blocked (very unlikely), keep current direction

    def update(self, dt):
        """Random movement using grid-aware logic."""
        dx, dy = self.dir
        move_distance = self.speed * dt

        # Try change direction at cell centers sometimes
        center_x = self.col * self.map.cell_w + self.map.cell_w // 2
        center_y = self.row * self.map.cell_h + self.map.cell_h // 2
        if abs(self.x - center_x) < 2 and abs(self.y - center_y) < 2:
            # Occasionally pick new direction at intersections
            if random.random() < 0.2:
                self._pick_new_direction()
                dx, dy = self.dir

        # Compute next position
        next_x = self.x + dx * move_distance
        next_y = self.y + dy * move_distance

        # Compute next grid cell
        next_col = int(next_x // self.map.cell_w)
        next_row = int(next_y // self.map.cell_h)
        wrapped_col = next_col % COLS

        if not self.map.is_wall(wrapped_col, next_row):
            self.x = next_x
            self.y = next_y

            # Update grid indices when crossing cell boundary
            if next_col != self.col or next_row != self.row:
                self.col = wrapped_col
                self.row = next_row
        else:
            # Hit wall -> choose new direction
            self._pick_new_direction()

        self.rect.center = (int(self.x), int(self.y))

    def collides_with_player(self, player_x, player_y, player_radius):
        dx = self.x - player_x
        dy = self.y - player_y
        distance = (dx * dx + dy * dy) ** 0.5
        return distance < (self.radius + player_radius)

    def collides_with_item(self, item):
        if getattr(item, "collected", False):
            return False
        dx = self.x - item.x
        dy = self.y - item.y
        distance = (dx * dx + dy * dy) ** 0.5
        item_radius = min(item.rect.width, item.rect.height) // 2
        return distance < (self.radius + item_radius)

    def draw(self, screen):
        screen.blit(self.image, self.rect)


class DragonManager:
    def __init__(self, game_map, num_dragons=3):
        """Manager for all dragons (enemies)."""
        self.map = game_map
        self.dragons = []

        self.dragon_sprites = [
            "assets/dragons/dragon_1.png",
            "assets/dragons/dragon_2.png",
            "assets/dragons/dragon_3.png",
        ]

        self._spawn_dragons(num_dragons)

    def _get_corner_cells(self, margin=3):
        """Return empty cells near four corners."""
        corners = []
        # Top-left
        corners.extend(self._collect_empty_in_region(0, margin, 0, margin))
        # Top-right
        corners.extend(self._collect_empty_in_region(COLS - margin, COLS, 0, margin))
        # Bottom-left
        corners.extend(self._collect_empty_in_region(0, margin, ROWS - margin, ROWS))
        # Bottom-right
        corners.extend(
            self._collect_empty_in_region(
                COLS - margin, COLS, ROWS - margin, ROWS
            )
        )
        return corners

    def _collect_empty_in_region(self, col_start, col_end, row_start, row_end):
        cells = []
        for row in range(row_start, row_end):
            for col in range(col_start, col_end):
                if not self.map.is_wall(col, row):
                    cells.append((col, row))
        return cells

    def _spawn_dragons(self, num_dragons):
        corner_cells = self._get_corner_cells()
        random.shuffle(corner_cells)

        if not corner_cells:
            return

        for i in range(min(num_dragons, len(corner_cells))):
            col, row = corner_cells[i]
            sprite = self.dragon_sprites[i % len(self.dragon_sprites)]
            dragon = Dragon(self.map, col, row, sprite)
            self.dragons.append(dragon)

    def update(self, dt, player, item_manager=None):
        """Update all dragons.

        Returns:
            True nếu dragon chạm player (game over), ngược lại False.
        """
        player_hit = False
        for dragon in self.dragons:
            dragon.update(dt)

            # Check collision with player
            if dragon.collides_with_player(player.x, player.y, player.radius):
                player_hit = True

            # Check collision with items (nhân vật phụ)
            if item_manager is not None:
                for item in item_manager.items:
                    if dragon.collides_with_item(item):
                        item.collect()

        return player_hit

    def draw(self, screen):
        for dragon in self.dragons:
            dragon.draw(screen)

