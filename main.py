"""
Stick Man Fighting Game
A 2D fighting game featuring stick man characters
"""

import pygame
import random
import math
from enum import Enum

# Initialize Pygame
pygame.init()

# Constants
SCREEN_WIDTH = 1200
SCREEN_HEIGHT = 600
FPS = 60
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
RED = (255, 0, 0)
BLUE = (0, 0, 255)
GREEN = (0, 255, 0)
YELLOW = (255, 255, 0)
GRAY = (128, 128, 128)

class PlayerState(Enum):
    IDLE = 1
    RUNNING = 2
    JUMPING = 3
    PUNCHING = 4
    KICKING = 5
    HURT = 6
    DEAD = 7

class StickMan:
    def __init__(self, x, y, is_player1=True):
        self.x = x
        self.y = y
        self.width = 30
        self.height = 60
        self.velocity_x = 0
        self.velocity_y = 0
        self.is_player1 = is_player1
        
        # Game state
        self.health = 100
        self.max_health = 100
        self.state = PlayerState.IDLE
        self.facing_right = is_player1
        self.on_ground = False
        self.gravity = 0.6
        
        # Combat
        self.punch_cooldown = 0
        self.kick_cooldown = 0
        self.punch_range = 40
        self.kick_range = 60
        self.punch_damage = 10
        self.kick_damage = 15
        self.invulnerable_time = 0
        
    def handle_input(self, keys, is_player1):
        """Handle keyboard input for player movement"""
        if not is_player1:
            return
            
        self.velocity_x = 0
        
        if keys[pygame.K_a]:
            self.velocity_x = -5
            self.facing_right = False
            if self.on_ground:
                self.state = PlayerState.RUNNING
        if keys[pygame.K_d]:
            self.velocity_x = 5
            self.facing_right = True
            if self.on_ground:
                self.state = PlayerState.RUNNING
        
        if keys[pygame.K_w] and self.on_ground:
            self.velocity_y = -12
            self.state = PlayerState.JUMPING
            self.on_ground = False
        
        if keys[pygame.K_SPACE]:
            if self.punch_cooldown <= 0:
                self.state = PlayerState.PUNCHING
                self.punch_cooldown = 20
        
        if keys[pygame.K_LSHIFT]:
            if self.kick_cooldown <= 0:
                self.state = PlayerState.KICKING
                self.kick_cooldown = 30
    
    def ai_control(self, opponent):
        """Simple AI for player 2"""
        if self.invulnerable_time > 0:
            return
        
        distance = abs(self.x - opponent.x)
        
        # Decision making
        if distance < 150:
            # Close range - attack or dodge
            if random.random() < 0.3:
                if self.punch_cooldown <= 0:
                    self.state = PlayerState.PUNCHING
                    self.punch_cooldown = 20
            elif random.random() < 0.2:
                if self.kick_cooldown <= 0:
                    self.state = PlayerState.KICKING
                    self.kick_cooldown = 30
            else:
                # Strafe
                if random.random() < 0.5:
                    self.velocity_x = -3
                    self.facing_right = False
                else:
                    self.velocity_x = 3
                    self.facing_right = True
        else:
            # Far range - approach opponent
            if opponent.x > self.x:
                self.velocity_x = 3
                self.facing_right = True
            else:
                self.velocity_x = -3
                self.facing_right = False
        
        # Jump randomly to avoid attacks
        if random.random() < 0.05 and self.on_ground:
            self.velocity_y = -12
            self.on_ground = False
    
    def update(self, opponent):
        """Update stick man physics and state"""
        # Apply gravity
        self.velocity_y += self.gravity
        
        # Update position
        self.x += self.velocity_x
        self.y += self.velocity_y
        
        # Ground collision
        if self.y + self.height >= SCREEN_HEIGHT - 50:
            self.y = SCREEN_HEIGHT - 50 - self.height
            self.velocity_y = 0
            self.on_ground = True
        else:
            self.on_ground = False
        
        # Screen boundaries
        if self.x < 0:
            self.x = 0
        if self.x + self.width > SCREEN_WIDTH:
            self.x = SCREEN_WIDTH - self.width
        
        # Update state
        if self.invulnerable_time > 0:
            self.invulnerable_time -= 1
            self.state = PlayerState.HURT
        elif self.on_ground and self.velocity_x == 0 and self.state not in [PlayerState.PUNCHING, PlayerState.KICKING]:
            self.state = PlayerState.IDLE
        
        # Update cooldowns
        if self.punch_cooldown > 0:
            self.punch_cooldown -= 1
        if self.kick_cooldown > 0:
            self.kick_cooldown -= 1
        
        # Check for attacks hitting opponent
        self.check_attacks(opponent)
    
    def check_attacks(self, opponent):
        """Check if attacks connect with opponent"""
        if self.state == PlayerState.PUNCHING:
            # Calculate punch position
            punch_x = self.x + (self.punch_range if self.facing_right else -self.punch_range)
            punch_y = self.y + self.height / 2
            
            # Check collision with opponent
            if self.distance_to_point(punch_x, punch_y, opponent) < 20:
                if opponent.invulnerable_time <= 0:
                    opponent.take_damage(self.punch_damage)
        
        elif self.state == PlayerState.KICKING:
            # Calculate kick position
            kick_x = self.x + (self.kick_range if self.facing_right else -self.kick_range)
            kick_y = self.y + self.height / 2
            
            # Check collision with opponent
            if self.distance_to_point(kick_x, kick_y, opponent) < 25:
                if opponent.invulnerable_time <= 0:
                    opponent.take_damage(self.kick_damage)
    
    def distance_to_point(self, px, py, opponent):
        """Calculate distance from attack point to opponent center"""
        ox = opponent.x + opponent.width / 2
        oy = opponent.y + opponent.height / 2
        return math.sqrt((px - ox) ** 2 + (py - oy) ** 2)
    
    def take_damage(self, damage):
        """Take damage from opponent"""
        self.health -= damage
        self.invulnerable_time = 30
        self.state = PlayerState.HURT
        
        if self.health <= 0:
            self.health = 0
            self.state = PlayerState.DEAD
    
    def draw(self, screen):
        """Draw the stick man"""
        # Flashing effect when invulnerable
        if self.invulnerable_time > 0 and self.invulnerable_time % 6 < 3:
            return
        
        color = RED if not self.is_player1 else BLUE
        
        # Body
        pygame.draw.line(screen, color, (self.x + self.width // 2, self.y + 15),
                        (self.x + self.width // 2, self.y + 40), 2)
        
        # Head
        pygame.draw.circle(screen, color, (int(self.x + self.width // 2), int(self.y + 8)), 5)
        
        # Draw limbs based on state
        if self.state == PlayerState.PUNCHING:
            # Extended arm for punch
            arm_x = self.x + self.width // 2 + (15 if self.facing_right else -15)
            pygame.draw.line(screen, color, (self.x + self.width // 2, self.y + 20),
                           (arm_x + (15 if self.facing_right else -15), self.y + 20), 2)
        else:
            # Normal arms
            pygame.draw.line(screen, color, (self.x + self.width // 2, self.y + 20),
                           (self.x + self.width // 2 + (10 if self.facing_right else -10), self.y + 15), 2)
        
        pygame.draw.line(screen, color, (self.x + self.width // 2, self.y + 20),
                       (self.x + self.width // 2 + (10 if not self.facing_right else -10), self.y + 15), 2)
        
        # Legs based on state
        if self.state == PlayerState.KICKING:
            # Extended leg for kick
            leg_y = self.y + 40 + (10 if self.facing_right else -5)
            pygame.draw.line(screen, color, (self.x + self.width // 2, self.y + 40),
                           (self.x + self.width // 2 + (20 if self.facing_right else -20), leg_y), 3)
        else:
            # Normal legs
            pygame.draw.line(screen, color, (self.x + self.width // 2, self.y + 40),
                           (self.x + self.width // 2 + (8 if self.facing_right else -8), self.y + 55), 2)
        
        pygame.draw.line(screen, color, (self.x + self.width // 2, self.y + 40),
                       (self.x + self.width // 2 + (8 if not self.facing_right else -8), self.y + 55), 2)
        
        # Draw health bar
        self.draw_health_bar(screen)
    
    def draw_health_bar(self, screen):
        """Draw health bar above player"""
        bar_width = 40
        bar_height = 5
        bar_x = self.x + self.width // 2 - bar_width // 2
        bar_y = self.y - 15
        
        # Background
        pygame.draw.rect(screen, RED, (bar_x, bar_y, bar_width, bar_height))
        
        # Health
        health_width = (self.health / self.max_health) * bar_width
        pygame.draw.rect(screen, GREEN, (bar_x, bar_y, health_width, bar_height))


class Game:
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Stick Man Fighting Game")
        self.clock = pygame.time.Clock()
        self.running = True
        self.game_over = False
        self.winner = None
        
        # Create players
        self.player1 = StickMan(200, SCREEN_HEIGHT - 150, is_player1=True)
        self.player2 = StickMan(SCREEN_WIDTH - 250, SCREEN_HEIGHT - 150, is_player1=False)
    
    def handle_events(self):
        """Handle game events"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r and self.game_over:
                    self.reset_game()
                if event.key == pygame.K_ESCAPE:
                    self.running = False
    
    def reset_game(self):
        """Reset the game"""
        self.player1 = StickMan(200, SCREEN_HEIGHT - 150, is_player1=True)
        self.player2 = StickMan(SCREEN_WIDTH - 250, SCREEN_HEIGHT - 150, is_player1=False)
        self.game_over = False
        self.winner = None
    
    def update(self):
        """Update game state"""
        if self.game_over:
            return
        
        # Get input
        keys = pygame.key.get_pressed()
        self.player1.handle_input(keys, True)
        self.player2.ai_control(self.player1)
        
        # Update players
        self.player1.update(self.player2)
        self.player2.update(self.player1)
        
        # Check for game over
        if self.player1.health <= 0:
            self.game_over = True
            self.winner = self.player2
        elif self.player2.health <= 0:
            self.game_over = True
            self.winner = self.player1
    
    def draw(self):
        """Draw game"""
        # Background
        self.screen.fill(WHITE)
        
        # Ground
        pygame.draw.line(self.screen, BLACK, (0, SCREEN_HEIGHT - 50), (SCREEN_WIDTH, SCREEN_HEIGHT - 50), 3)
        
        # Draw players
        self.player1.draw(self.screen)
        self.player2.draw(self.screen)
        
        # Draw UI
        self.draw_ui()
        
        # Draw game over screen
        if self.game_over:
            self.draw_game_over()
        
        pygame.display.flip()
    
    def draw_ui(self):
        """Draw UI elements"""
        font = pygame.font.Font(None, 24)
        
        # Instructions
        instructions = [
            "Player 1 (Blue): A/D Move | W Jump | Space Punch | Shift Kick",
            "Player 2 (Red): AI Controlled"
        ]
        
        for i, text in enumerate(instructions):
            surface = font.render(text, True, BLACK)
            self.screen.blit(surface, (10, 10 + i * 25))
    
    def draw_game_over(self):
        """Draw game over screen"""
        font_large = pygame.font.Font(None, 72)
        font_small = pygame.font.Font(None, 36)
        
        # Semi-transparent overlay
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(128)
        overlay.fill(BLACK)
        self.screen.blit(overlay, (0, 0))
        
        # Game Over text
        winner_text = "Player 1 Wins!" if self.winner == self.player1 else "Player 2 Wins!"
        text_surface = font_large.render(winner_text, True, YELLOW)
        text_rect = text_surface.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 50))
        self.screen.blit(text_surface, text_rect)
        
        # Restart text
        restart_text = font_small.render("Press R to Restart or ESC to Quit", True, WHITE)
        restart_rect = restart_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 50))
        self.screen.blit(restart_text, restart_rect)
    
    def run(self):
        """Main game loop"""
        while self.running:
            self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(FPS)
        
        pygame.quit()


if __name__ == "__main__":
    game = Game()
    game.run()
