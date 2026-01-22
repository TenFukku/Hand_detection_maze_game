# player.py
import pygame
from settings import PLAYER_SPEED, PLAYER_RADIUS_RATIO
from settings import COLS, ROWS

UP    = (0, -1)
DOWN  = (0, 1)
LEFT  = (-1, 0)
RIGHT = (1, 0)

class Player:
    def __init__(self, game_map):
        self.map = game_map

        # ===== GRID POSITION =====
        self.col = COLS // 2
        self.row = ROWS // 2

        # ===== WORLD POSITION (center of current cell) =====
        self.x = self.col * self.map.cell_w + self.map.cell_w // 2
        self.y = self.row * self.map.cell_h + self.map.cell_h // 2

        # ===== DIRECTION =====
        self.dir = LEFT
        self.next_dir = LEFT

        # ===== MOVEMENT STATE =====
        self.speed = PLAYER_SPEED  # pixels per second
        self.radius = int(min(self.map.cell_w, self.map.cell_h) * PLAYER_RADIUS_RATIO)
        
        # ===== LOAD SPRITE =====
        raw_img = pygame.image.load("assets/heroes/hero_1.png").convert_alpha()

        # Tăng kích thước nhân vật để vừa vặn hơn với đường đi
        corridor_ratio = 1.4  # Tăng từ 0.8 lên 0.95
        size = int(min(self.map.cell_w, self.map.cell_h) * corridor_ratio)
        self.image_base = pygame.transform.smoothscale(raw_img, (size, size))
        self.image = self.image_base
        self.rect = self.image.get_rect(center=(self.x, self.y))

    def update_sprite_direction(self):
        if self.dir == LEFT:
            self.image = self.image_base
        elif self.dir == RIGHT:
            self.image = pygame.transform.flip(self.image_base, True, False)

    # ================= INPUT =================

    def set_direction(self, direction):
        if direction is not None:
            self.next_dir = direction

    # ================= UPDATE =================

    def update(self, dt):
        """Update player with delta time in seconds"""
        self.try_change_direction()
        self.move(dt)
        self.wrap_x()
        self.update_sprite_direction()

    # ================= MOVEMENT =================

    def is_at_center(self, threshold=2):
        """Check if player is close enough to cell center to change direction"""
        center_x = self.col * self.map.cell_w + self.map.cell_w // 2
        center_y = self.row * self.map.cell_h + self.map.cell_h // 2
        dist_x = abs(self.x - center_x)
        dist_y = abs(self.y - center_y)
        return dist_x < threshold and dist_y < threshold

    def snap_to_center(self):
        """Snap player to exact center of current cell"""
        self.x = self.col * self.map.cell_w + self.map.cell_w // 2
        self.y = self.row * self.map.cell_h + self.map.cell_h // 2

    def move(self, dt):
        """Move player using delta time for smooth, frame-independent movement"""
        dx, dy = self.dir
        
        # Calculate movement distance based on delta time
        move_distance = self.speed * dt
        
        # Check if we're at center and facing a wall - if so, don't move at all
        if self.is_at_center(threshold=1):
            # Check the next cell in our direction
            next_col = (self.col + dx) % COLS
            next_row = self.row + dy
            if self.map.is_wall(next_col, next_row):
                # Already at center and facing wall - stay put
                return
        
        # Calculate next position
        next_x = self.x + dx * move_distance
        next_y = self.y + dy * move_distance
        
        # Handle horizontal wrapping (left/right edges) - wrap smoothly
        if dx != 0:  # Moving horizontally
            if next_x < -self.map.cell_w // 2:
                # Wrap from left to right
                next_x = self.map.width + next_x
                # Update grid position
                next_col = int(next_x // self.map.cell_w)
                self.col = next_col % COLS
            elif next_x >= self.map.width + self.map.cell_w // 2:
                # Wrap from right to left
                next_x = next_x - self.map.width
                # Update grid position
                next_col = int(next_x // self.map.cell_w)
                self.col = next_col % COLS
        
        # Calculate which cell we're moving into
        next_col = int(next_x // self.map.cell_w)
        next_row = int(next_y // self.map.cell_h)
        wrapped_col = next_col % COLS
        
        # Check if we can move to the next position
        if not self.map.is_wall(wrapped_col, next_row):
            # Can move - update position
            self.x = next_x
            self.y = next_y
            
            # Update grid position if we've crossed into a new cell
            if next_col != self.col or next_row != self.row:
                self.col = wrapped_col
                self.row = next_row
                # Snap to center when entering new cell (for precise grid alignment)
                if self.is_at_center(threshold=move_distance * 2):
                    self.snap_to_center()
        else:
            # Hit a wall - immediately snap to center and stop movement
            # This prevents the jittery behavior of moving slightly then snapping back
            self.snap_to_center()

    def try_change_direction(self):
        """Try to change direction when at cell center"""
        if not self.is_at_center(threshold=3):
            return  # Can only change direction when at center
        
        dx, dy = self.next_dir
        
        # If already moving in this direction, no need to change
        if self.dir == self.next_dir:
            return
        
        target_col = self.col + dx
        target_row = self.row + dy
        
        # Handle wrapping
        wrapped_col = target_col % COLS
        
        if not self.map.is_wall(wrapped_col, target_row):
            self.dir = self.next_dir

    # ================= WRAP =================

    def wrap_x(self):
        """Handle wrapping when player goes off screen edges (backup check)"""
        # This is a backup - main wrapping is handled in move()
        # Just ensure grid position is correct
        if self.col < 0:
            self.col = COLS - 1
            self.snap_to_center()
        elif self.col >= COLS:
            self.col = 0
            self.snap_to_center()

    # ================= DRAW =================

    def draw(self, screen):
        self.rect.center = (int(self.x), int(self.y))
        screen.blit(self.image, self.rect)
