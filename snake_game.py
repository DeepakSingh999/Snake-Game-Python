import pygame
import random
import sys

# Initialize pygame
pygame.init()

# Game constants
WINDOW_WIDTH = 600
WINDOW_HEIGHT = 400
CELL_SIZE = 20
FPS = 10

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GREEN = (0, 255, 0)
DARK_GREEN = (0, 200, 0)
RED = (255, 0, 0)
GRAY = (50, 50, 50)

# Directions
UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)

class Snake:
    def __init__(self):
        self.reset()
    
    def reset(self):
        start_x = WINDOW_WIDTH // 2
        start_y = WINDOW_HEIGHT // 2
        self.body = [
            (start_x, start_y),
            (start_x - CELL_SIZE, start_y),
            (start_x - 2 * CELL_SIZE, start_y)
        ]
        self.direction = RIGHT
        self.grow = False
    
    def move(self):
        head_x, head_y = self.body[0]
        dir_x, dir_y = self.direction
        new_head = (head_x + dir_x * CELL_SIZE, head_y + dir_y * CELL_SIZE)
        
        self.body.insert(0, new_head)
        
        if not self.grow:
            self.body.pop()
        else:
            self.grow = False
    
    def change_direction(self, new_direction):
        # Prevent 180-degree turns
        if (new_direction[0] * -1, new_direction[1] * -1) != self.direction:
            self.direction = new_direction
    
    def check_collision(self):
        head = self.body[0]
        
        # Wall collision
        if (head[0] < 0 or head[0] >= WINDOW_WIDTH or
            head[1] < 0 or head[1] >= WINDOW_HEIGHT):
            return True
        
        # Self collision
        if head in self.body[1:]:
            return True
        
        return False
    
    def draw(self, screen):
        for i, segment in enumerate(self.body):
            color = GREEN if i == 0 else DARK_GREEN
            rect = pygame.Rect(segment[0], segment[1], CELL_SIZE - 2, CELL_SIZE - 2)
            pygame.draw.rect(screen, color, rect, border_radius=5)

class Food:
    def __init__(self):
        self.position = (0, 0)
        self.spawn()
    
    def spawn(self, snake_body=None):
        while True:
            x = random.randint(0, (WINDOW_WIDTH - CELL_SIZE) // CELL_SIZE) * CELL_SIZE
            y = random.randint(0, (WINDOW_HEIGHT - CELL_SIZE) // CELL_SIZE) * CELL_SIZE
            self.position = (x, y)
            
            if snake_body is None or self.position not in snake_body:
                break
    
    def draw(self, screen):
        rect = pygame.Rect(self.position[0], self.position[1], CELL_SIZE - 2, CELL_SIZE - 2)
        pygame.draw.rect(screen, RED, rect, border_radius=5)

class Game:
    def __init__(self):
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption("🐍 Snake Game")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 36)
        self.small_font = pygame.font.Font(None, 24)
        
        self.snake = Snake()
        self.food = Food()
        self.food.spawn(self.snake.body)
        
        self.score = 0
        self.high_score = 0
        self.game_over = False
        self.paused = False
    
    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return False
                
                if self.game_over:
                    if event.key == pygame.K_SPACE:
                        self.restart()
                else:
                    if event.key == pygame.K_p:
                        self.paused = not self.paused
                    elif not self.paused:
                        if event.key in (pygame.K_UP, pygame.K_w):
                            self.snake.change_direction(UP)
                        elif event.key in (pygame.K_DOWN, pygame.K_s):
                            self.snake.change_direction(DOWN)
                        elif event.key in (pygame.K_LEFT, pygame.K_a):
                            self.snake.change_direction(LEFT)
                        elif event.key in (pygame.K_RIGHT, pygame.K_d):
                            self.snake.change_direction(RIGHT)
        
        return True
    
    def update(self):
        if self.game_over or self.paused:
            return
        
        self.snake.move()
        
        # Check collision with food
        if self.snake.body[0] == self.food.position:
            self.snake.grow = True
            self.score += 10
            self.food.spawn(self.snake.body)
        
        # Check game over
        if self.snake.check_collision():
            self.game_over = True
            if self.score > self.high_score:
                self.high_score = self.score
    
    def draw(self):
        self.screen.fill(BLACK)
        
        # Draw grid (optional visual effect)
        for x in range(0, WINDOW_WIDTH, CELL_SIZE):
            pygame.draw.line(self.screen, GRAY, (x, 0), (x, WINDOW_HEIGHT))
        for y in range(0, WINDOW_HEIGHT, CELL_SIZE):
            pygame.draw.line(self.screen, GRAY, (0, y), (WINDOW_WIDTH, y))
        
        self.snake.draw(self.screen)
        self.food.draw(self.screen)
        
        # Draw score
        score_text = self.font.render(f"Score: {self.score}", True, WHITE)
        self.screen.blit(score_text, (10, 10))
        
        high_score_text = self.small_font.render(f"High Score: {self.high_score}", True, WHITE)
        self.screen.blit(high_score_text, (WINDOW_WIDTH - 150, 10))
        
        if self.paused:
            self.draw_centered_text("PAUSED", WHITE)
            self.draw_centered_text("Press P to resume", WHITE, offset=40, font=self.small_font)
        
        if self.game_over:
            self.draw_centered_text("GAME OVER!", RED)
            self.draw_centered_text(f"Final Score: {self.score}", WHITE, offset=40)
            self.draw_centered_text("Press SPACE to restart", WHITE, offset=80, font=self.small_font)
        
        pygame.display.flip()
    
    def draw_centered_text(self, text, color, offset=0, font=None):
        if font is None:
            font = self.font
        text_surface = font.render(text, True, color)
        text_rect = text_surface.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 + offset))
        
        # Draw background rectangle
        bg_rect = text_rect.inflate(20, 10)
        pygame.draw.rect(self.screen, BLACK, bg_rect)
        pygame.draw.rect(self.screen, color, bg_rect, 2)
        
        self.screen.blit(text_surface, text_rect)
    
    def restart(self):
        self.snake.reset()
        self.food.spawn(self.snake.body)
        self.score = 0
        self.game_over = False
        self.paused = False
    
    def run(self):
        running = True
        while running:
            running = self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(FPS)
        
        pygame.quit()
        sys.exit()

def main():
    print("🐍 Snake Game")
    print("=" * 30)
    print("Controls:")
    print("  Arrow keys or WASD - Move")
    print("  P - Pause/Resume")
    print("  ESC - Quit")
    print("=" * 30)
    
    game = Game()
    game.run()

if __name__ == "__main__":
    main()
