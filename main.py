# main.py
import pygame
import sys

from map import GameMap
from player import Player
from hand_gesture import HandGestureController
from items import ItemManager
from dragons import DragonManager
from game_state import MENU, PLAYING, GAME_OVER, Timer, GameOverScreen, StartScreen
from settings import GAME_DURATION

pygame.init()

DIRECTION_MAP = {
    "UP":    (0, -1),
    "DOWN":  (0, 1),
    "LEFT":  (-1, 0),
    "RIGHT": (1, 0)
}

def init_game():
    """Initialize game objects"""
    game_map = GameMap()
    player = Player(game_map)
    item_manager = ItemManager(game_map, exclude_positions=[(player.col, player.row)])
    dragon_manager = DragonManager(game_map)
    timer = Timer(GAME_DURATION)
    timer.start()
    return game_map, player, item_manager, dragon_manager, timer

# Initialize display with a temporary size first (required before loading images)
screen = pygame.display.set_mode((800, 600))
pygame.display.set_caption("Hand_Maze_Game")

# Now initialize game objects (which will load images)
game_map, player, item_manager, dragon_manager, timer = init_game()

# Resize display to match game map size (only if different)
if screen.get_size() != (game_map.width, game_map.height):
    screen = pygame.display.set_mode((game_map.width, game_map.height))

clock = pygame.time.Clock()
FPS = 60
hand = HandGestureController(cooldown=0.3)

# Game state - bắt đầu với menu
game_state = MENU
start_screen = StartScreen(game_map.width, game_map.height)
game_over_screen = GameOverScreen(game_map.width, game_map.height)

# Font for timer display (using Vietnamese-supporting font)
from game_state import get_vietnamese_font
timer_font = get_vietnamese_font(48)

# Track last direction to avoid redundant updates
last_direction = None

try:
    while True:
        # Calculate delta time in seconds
        dt = clock.tick(FPS) / 1000.0  # Convert milliseconds to seconds
        
        # Cap delta time to prevent large jumps
        dt = min(dt, 0.1)  # Max 100ms per frame

        mouse_pos = pygame.mouse.get_pos()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            
            # Handle menu/start screen events
            if game_state == MENU:
                action = start_screen.handle_event(event, mouse_pos)
                if action == "start_game":
                    # Start the game
                    game_map, player, item_manager, dragon_manager, timer = init_game()
                    game_state = PLAYING
                    last_direction = None
            
            # Handle game over screen events
            elif game_state == GAME_OVER:
                action = game_over_screen.handle_event(event, mouse_pos)
                if action == "restart":
                    # Reset game
                    game_map, player, item_manager, dragon_manager, timer = init_game()
                    game_state = PLAYING
                    last_direction = None
                elif action == "quit":
                    pygame.quit()
                    sys.exit()

        if game_state == MENU:
            # Draw start screen
            start_screen.draw(screen)
            
        elif game_state == PLAYING:
            # Check if timer finished
            if timer.is_finished():
                game_state = GAME_OVER
            
            # Get direction from hand gesture (non-blocking)
            direction = hand.get_direction()

            # Only update direction if it changed
            if direction in DIRECTION_MAP and direction != last_direction:
                player.set_direction(DIRECTION_MAP[direction])
                last_direction = direction
            elif direction is None:
                last_direction = None

            # Update player with delta time
            player.update(dt)

            # Update items and check collisions
            item_manager.update(player.x, player.y, player.radius)

            # Update dragons and check collisions (player hit => game over)
            player_hit_by_dragon = dragon_manager.update(dt, player, item_manager)
            if player_hit_by_dragon:
                game_state = GAME_OVER

            # Draw everything
            game_map.draw(screen)
            item_manager.draw(screen)  # Draw items before player so player appears on top
            dragon_manager.draw(screen)
            player.draw(screen)
            
            # Draw timer
            timer_text = timer_font.render(timer.format_time(), True, (255, 255, 255))
            timer_bg = pygame.Surface((120, 50))
            timer_bg.set_alpha(180)
            timer_bg.fill((0, 0, 0))
            screen.blit(timer_bg, (10, 10))
            screen.blit(timer_text, (20, 15))
            
        elif game_state == GAME_OVER:
            # Draw game in background (frozen)
            game_map.draw(screen)
            item_manager.draw(screen)
            dragon_manager.draw(screen)
            player.draw(screen)
            
            # Draw game over screen
            final_score = item_manager.get_score()
            game_over_screen.draw(screen, final_score)

        pygame.display.flip()

except KeyboardInterrupt:
    pass
finally:
    hand.release()
    pygame.quit()
    sys.exit()
