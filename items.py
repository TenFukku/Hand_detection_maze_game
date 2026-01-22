# items.py
import pygame
import random
from settings import COLS, ROWS

class Item:
    def __init__(self, x, y, sprite_path, cell_w, cell_h):
        """Initialize an item at a specific position"""
        self.x = x
        self.y = y
        
        # Load sprite
        raw_img = pygame.image.load(sprite_path).convert_alpha()
        
        # Scale sprite to fit cell (smaller than player)
        item_ratio = 1.4  # Items are 100% of cell size
        size = int(min(cell_w, cell_h) * item_ratio)
        self.image = pygame.transform.smoothscale(raw_img, (size, size))
        self.rect = self.image.get_rect(center=(self.x, self.y))
        
        # Item is collectible
        self.collected = False
    
    def draw(self, screen):
        """Draw the item if not collected"""
        if not self.collected:
            screen.blit(self.image, self.rect)
    
    def check_collision(self, player_x, player_y, player_radius):
        """Check if player collides with this item"""
        if self.collected:
            return False
        
        # Calculate distance between player and item
        dx = self.x - player_x
        dy = self.y - player_y
        distance = (dx * dx + dy * dy) ** 0.5
        
        # Check if distance is less than sum of radii
        item_radius = min(self.rect.width, self.rect.height) // 2
        return distance < (player_radius + item_radius)
    
    def collect(self):
        """Mark item as collected"""
        self.collected = True


class ItemManager:
    def __init__(self, game_map, exclude_positions=None):
        """Initialize item manager and spawn items on the map
        
        Args:
            game_map: The game map instance
            exclude_positions: List of (col, row) tuples to exclude from spawning
        """
        self.map = game_map
        self.items = []
        self.score = 0
        
        # List of hero sprites (hero_2 to hero_13)
        self.hero_sprites = [
            f"assets/heroes/hero_{i}.png" for i in range(2, 14)
        ]
        
        # Spawn items randomly across the map
        self.spawn_items(exclude_positions=exclude_positions)
    
    def spawn_items(self, exclude_positions=None):
        """Spawn items randomly on empty cells (non-wall cells)
        
        Args:
            exclude_positions: List of (col, row) tuples to exclude from spawning
        """
        if exclude_positions is None:
            exclude_positions = []
        
        # Get all empty cells (non-wall positions)
        empty_cells = []
        for row in range(ROWS):
            for col in range(COLS):
                if not self.map.is_wall(col, row):
                    # Skip excluded positions (e.g., player spawn)
                    if (col, row) not in exclude_positions:
                        # Calculate center position of cell
                        x = col * self.map.cell_w + self.map.cell_w // 2
                        y = row * self.map.cell_h + self.map.cell_h // 2
                        empty_cells.append((x, y, col, row))
        
        # Shuffle to randomize
        random.shuffle(empty_cells)
        
        # Spawn items (use all hero sprites, repeat if needed)
        num_items = min(len(self.hero_sprites), len(empty_cells))
        
        for i in range(num_items):
            x, y, col, row = empty_cells[i]
            sprite_path = self.hero_sprites[i % len(self.hero_sprites)]
            
            item = Item(x, y, sprite_path, self.map.cell_w, self.map.cell_h)
            self.items.append(item)
    
    def update(self, player_x, player_y, player_radius):
        """Update items and check collisions with player"""
        for item in self.items:
            if item.check_collision(player_x, player_y, player_radius):
                item.collect()
                self.score += 1
                print(f"Item collected! Score: {self.score}")  # Debug output
    
    def draw(self, screen):
        """Draw all items"""
        for item in self.items:
            item.draw(screen)
    
    def get_score(self):
        """Get current score"""
        return self.score
    
    def get_remaining_items(self):
        """Get count of remaining (uncollected) items"""
        return sum(1 for item in self.items if not item.collected)
