# game_state.py
import pygame
import time
import sys
import os

# Game states
MENU = "menu"
PLAYING = "playing"
GAME_OVER = "game_over"

def get_vietnamese_font(size):
    """Get a font that supports Vietnamese characters"""
    # Try to find a system font that supports Vietnamese
    # Common Vietnamese-supporting fonts on Windows
    font_paths = [
        "C:/Windows/Fonts/arial.ttf",
        "C:/Windows/Fonts/tahoma.ttf",
        "C:/Windows/Fonts/verdana.ttf",
        "C:/Windows/Fonts/segoeui.ttf",
    ]
    
    # Try to load a system font
    for font_path in font_paths:
        if os.path.exists(font_path):
            try:
                return pygame.font.Font(font_path, size)
            except:
                continue
    
    # Fallback: try pygame's default font (may not support Vietnamese perfectly)
    try:
        return pygame.font.Font(None, size)
    except:
        return pygame.font.SysFont("arial", size)

class Timer:
    def __init__(self, duration_seconds=60):
        """Initialize timer with duration in seconds"""
        self.duration = duration_seconds
        self.start_time = None
        self.is_running = False
    
    def start(self):
        """Start the timer"""
        self.start_time = time.time()
        self.is_running = True
    
    def reset(self):
        """Reset the timer"""
        self.start_time = None
        self.is_running = False
    
    def get_remaining_time(self):
        """Get remaining time in seconds"""
        if not self.is_running or self.start_time is None:
            return self.duration
        
        elapsed = time.time() - self.start_time
        remaining = max(0, self.duration - elapsed)
        return remaining
    
    def is_finished(self):
        """Check if timer has finished"""
        return self.get_remaining_time() <= 0
    
    def format_time(self):
        """Format time as MM:SS"""
        remaining = int(self.get_remaining_time())
        minutes = remaining // 60
        seconds = remaining % 60
        return f"{minutes:02d}:{seconds:02d}"


class Button:
    def __init__(self, x, y, width, height, text, font_size=36):
        """Initialize a button"""
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.text = text
        self.font = get_vietnamese_font(font_size)
        self.rect = pygame.Rect(x, y, width, height)
        
        # 🌼 MÀU VÀNG HOA MAI
        self.normal_color = (255, 193, 7)      # vàng mai
        self.hover_color  = (255, 215, 80)     # vàng sáng khi hover
        self.border_color = (180, 140, 0)      # viền đậm hơn

        self.text_color = (60, 40, 0)           # nâu đậm → dễ đọc trên nền vàng
        
        self.is_hovered = False
    
    def check_hover(self, mouse_pos):
        """Check if mouse is hovering over button"""
        self.is_hovered = self.rect.collidepoint(mouse_pos)
        return self.is_hovered
    
    def check_click(self, mouse_pos):
        """Check if button is clicked"""
        return self.rect.collidepoint(mouse_pos)
    
    def draw(self, screen):
        """Draw the button"""
        # Draw button background
        color = self.hover_color if self.is_hovered else self.normal_color
        pygame.draw.rect(screen, color, self.rect, border_radius=10)
        pygame.draw.rect(screen, self.border_color, self.rect, width=2, border_radius=10)
        
        # Draw text
        text_surface = self.font.render(self.text, True, self.text_color)
        text_rect = text_surface.get_rect(center=self.rect.center)
        screen.blit(text_surface, text_rect)


class GameOverScreen:
    def __init__(self, screen_width, screen_height):
        """Initialize game over screen"""
        self.screen_width = screen_width
        self.screen_height = screen_height

        # Load background image
        try:
            self.background = pygame.image.load(
                "assets/backgrounds/background1.png"
            ).convert()
            self.background = pygame.transform.smoothscale(
                self.background, (screen_width, screen_height)
            )
        except:
            self.background = None
        
        # Fonts (using Vietnamese-supporting fonts)
        self.title_font = get_vietnamese_font(72)
        self.score_font = get_vietnamese_font(48)
        
        # Colors
        self.title_color = (255, 215, 0)  # Gold
        self.score_color = (0, 0, 0)  # Black
        
        # Buttons
        button_width = 200
        button_height = 60
        button_y = screen_height // 2 + 275
        
        self.restart_button = Button(
            screen_width // 2 - button_width - 20,
            button_y,
            button_width,
            button_height,
            "Chơi lại",
            font_size=36
        )
        
        self.quit_button = Button(
            screen_width // 2 + 20,
            button_y,
            button_width,
            button_height,
            "Thoát",
            font_size=36
        )
    
    def draw(self, screen, score):
        """Draw game over screen"""
        # Draw background
        if self.background:
            screen.blit(self.background, (0, 0))
        else:
            screen.fill((30, 30, 30))
        
        # Draw title
        title_text = self.title_font.render("HẾT THỜI GIAN!", True, self.title_color)
        title_rect = title_text.get_rect(center=(self.screen_width // 2, self.screen_height // 2 + 150))
        screen.blit(title_text, title_rect)
        
        # Draw score
        score_text = self.score_font.render(f"Điểm: {score}", True, self.score_color)
        score_rect = score_text.get_rect(center=(self.screen_width // 2, self.screen_height // 2 + 225))
        screen.blit(score_text, score_rect)
        
        # Draw buttons
        self.restart_button.draw(screen)
        self.quit_button.draw(screen)
    
    def handle_event(self, event, mouse_pos):
        """Handle events for game over screen"""
        if event.type == pygame.MOUSEMOTION:
            self.restart_button.check_hover(mouse_pos)
            self.quit_button.check_hover(mouse_pos)
        
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:  # Left click
                if self.restart_button.check_click(mouse_pos):
                    return "restart"
                elif self.quit_button.check_click(mouse_pos):
                    return "quit"
        
        return None


class StartScreen:
    def __init__(self, screen_width, screen_height):
        """Initialize start/menu screen"""
        self.screen_width = screen_width
        self.screen_height = screen_height
        
        # Load background image
        try:
            self.background = pygame.image.load("assets/backgrounds/background1.png").convert()
            # Scale background to fit screen
            self.background = pygame.transform.smoothscale(
                self.background, (screen_width, screen_height)
            )
        except:
            # Fallback if image not found
            self.background = None
        
        # Button for "Chơi ngay"
        button_width = 250
        button_height = 70
        # Vị trí nút: giữa màn hình, phía dưới (có thể điều chỉnh)
        button_x = screen_width // 2 - button_width // 2
        button_y = screen_height - 200  # 150 pixels từ dưới lên (có thể điều chỉnh)
        
        self.play_button = Button(
            button_x,
            button_y,
            button_width,
            button_height,
            "Chơi ngay",
            font_size=42
        )
    
    def draw(self, screen):
        """Draw start screen"""
        # Draw background
        if self.background:
            screen.blit(self.background, (0, 0))
        else:
            # Fallback: solid color background
            screen.fill((50, 50, 100))
        
        # Draw play button
        self.play_button.draw(screen)
    
    def handle_event(self, event, mouse_pos):
        """Handle events for start screen"""
        if event.type == pygame.MOUSEMOTION:
            self.play_button.check_hover(mouse_pos)
        
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:  # Left click
                if self.play_button.check_click(mouse_pos):
                    return "start_game"
        
        return None
    
    def set_button_position(self, x, y):
        """Điều chỉnh vị trí nút 'Chơi ngay'
        
        Args:
            x: Tọa độ x (hoặc None để giữ nguyên)
            y: Tọa độ y (hoặc None để giữ nguyên)
        
        Ví dụ:
            # Di chuyển nút xuống 50 pixels
            start_screen.set_button_position(None, start_screen.play_button.y + 50)
            
            # Đặt nút ở vị trí cụ thể
            start_screen.set_button_position(400, 500)
        """
        if x is not None:
            self.play_button.x = x
            self.play_button.rect.x = x
        if y is not None:
            self.play_button.y = y
            self.play_button.rect.y = y
