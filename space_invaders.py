import pygame
import random
import sys

# Initialize Pygame
pygame.init()

# Screen dimensions
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GREEN = (0, 255, 0)
RED = (255, 0, 0)
YELLOW = (255, 255, 0)

# Game settings
FPS = 60
PLAYER_SPEED = 5
BULLET_SPEED = 7
ENEMY_SPEED = 1
ENEMY_DROP = 30
ENEMY_BULLET_SPEED = 4

class Player(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.image = pygame.Surface((50, 30))
        self.image.fill(GREEN)
        self.rect = self.image.get_rect()
        self.rect.centerx = SCREEN_WIDTH // 2
        self.rect.bottom = SCREEN_HEIGHT - 10
        self.speed = PLAYER_SPEED

    def update(self):
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT] and self.rect.left > 0:
            self.rect.x -= self.speed
        if keys[pygame.K_RIGHT] and self.rect.right < SCREEN_WIDTH:
            self.rect.x += self.speed

    def shoot(self):
        return Bullet(self.rect.centerx, self.rect.top, -BULLET_SPEED, GREEN)

class Enemy(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.image = pygame.Surface((40, 30))
        self.image.fill(RED)
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y

    def shoot(self):
        return Bullet(self.rect.centerx, self.rect.bottom, ENEMY_BULLET_SPEED, YELLOW)

class Bullet(pygame.sprite.Sprite):
    def __init__(self, x, y, speed, color):
        super().__init__()
        self.image = pygame.Surface((5, 15))
        self.image.fill(color)
        self.rect = self.image.get_rect()
        self.rect.centerx = x
        self.rect.centery = y
        self.speed = speed

    def update(self):
        self.rect.y += self.speed
        if self.rect.bottom < 0 or self.rect.top > SCREEN_HEIGHT:
            self.kill()

class Game:
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Space Invaders")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 36)
        self.small_font = pygame.font.Font(None, 24)
        self.reset_game()

    def reset_game(self):
        self.all_sprites = pygame.sprite.Group()
        self.enemies = pygame.sprite.Group()
        self.player_bullets = pygame.sprite.Group()
        self.enemy_bullets = pygame.sprite.Group()

        self.player = Player()
        self.all_sprites.add(self.player)

        self.create_enemies()

        self.score = 0
        self.lives = 3
        self.enemy_direction = 1
        self.game_over = False
        self.won = False
        self.shoot_delay = 0
        self.enemy_shoot_timer = 0

    def create_enemies(self):
        rows = 5
        cols = 10
        padding = 60
        offset_x = 80
        offset_y = 50

        for row in range(rows):
            for col in range(cols):
                enemy = Enemy(
                    offset_x + col * padding,
                    offset_y + row * 50
                )
                self.enemies.add(enemy)
                self.all_sprites.add(enemy)

    def move_enemies(self):
        move_down = False

        for enemy in self.enemies:
            enemy.rect.x += self.enemy_direction * ENEMY_SPEED

        for enemy in self.enemies:
            if enemy.rect.right >= SCREEN_WIDTH or enemy.rect.left <= 0:
                move_down = True
                break

        if move_down:
            self.enemy_direction *= -1
            for enemy in self.enemies:
                enemy.rect.y += ENEMY_DROP

    def enemy_shoot(self):
        if len(self.enemies) > 0 and random.random() < 0.01:
            shooter = random.choice(list(self.enemies))
            bullet = shooter.shoot()
            self.enemy_bullets.add(bullet)
            self.all_sprites.add(bullet)

    def check_collisions(self):
        # Player bullets hitting enemies
        for bullet in self.player_bullets:
            hit_enemies = pygame.sprite.spritecollide(bullet, self.enemies, True)
            if hit_enemies:
                bullet.kill()
                self.score += 10 * len(hit_enemies)

        # Enemy bullets hitting player
        if pygame.sprite.spritecollide(self.player, self.enemy_bullets, True):
            self.lives -= 1
            if self.lives <= 0:
                self.game_over = True

        # Enemies reaching player
        for enemy in self.enemies:
            if enemy.rect.bottom >= self.player.rect.top:
                self.game_over = True
                break

        # Check win condition
        if len(self.enemies) == 0:
            self.won = True

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE and not self.game_over and not self.won:
                    if self.shoot_delay == 0:
                        bullet = self.player.shoot()
                        self.player_bullets.add(bullet)
                        self.all_sprites.add(bullet)
                        self.shoot_delay = 30
                elif event.key == pygame.K_r and (self.game_over or self.won):
                    self.reset_game()
                elif event.key == pygame.K_ESCAPE:
                    return False
        return True

    def update(self):
        if not self.game_over and not self.won:
            self.all_sprites.update()
            self.move_enemies()
            self.enemy_shoot()
            self.check_collisions()

            if self.shoot_delay > 0:
                self.shoot_delay -= 1

    def draw(self):
        self.screen.fill(BLACK)
        self.all_sprites.draw(self.screen)

        # Draw score
        score_text = self.font.render(f"Score: {self.score}", True, WHITE)
        self.screen.blit(score_text, (10, 10))

        # Draw lives
        lives_text = self.font.render(f"Lives: {self.lives}", True, WHITE)
        self.screen.blit(lives_text, (SCREEN_WIDTH - 150, 10))

        # Draw game over or win message
        if self.game_over:
            game_over_text = self.font.render("GAME OVER!", True, RED)
            restart_text = self.small_font.render("Press R to Restart or ESC to Quit", True, WHITE)
            self.screen.blit(game_over_text,
                           (SCREEN_WIDTH // 2 - game_over_text.get_width() // 2,
                            SCREEN_HEIGHT // 2 - 50))
            self.screen.blit(restart_text,
                           (SCREEN_WIDTH // 2 - restart_text.get_width() // 2,
                            SCREEN_HEIGHT // 2 + 10))
        elif self.won:
            win_text = self.font.render("YOU WIN!", True, GREEN)
            restart_text = self.small_font.render("Press R to Restart or ESC to Quit", True, WHITE)
            self.screen.blit(win_text,
                           (SCREEN_WIDTH // 2 - win_text.get_width() // 2,
                            SCREEN_HEIGHT // 2 - 50))
            self.screen.blit(restart_text,
                           (SCREEN_WIDTH // 2 - restart_text.get_width() // 2,
                            SCREEN_HEIGHT // 2 + 10))

        # Draw instructions
        if not self.game_over and not self.won:
            instructions = self.small_font.render("Arrow Keys: Move | Space: Shoot | ESC: Quit", True, WHITE)
            self.screen.blit(instructions, (SCREEN_WIDTH // 2 - instructions.get_width() // 2, SCREEN_HEIGHT - 30))

        pygame.display.flip()

    def run(self):
        running = True
        while running:
            running = self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(FPS)

        pygame.quit()
        sys.exit()

if __name__ == "__main__":
    game = Game()
    game.run()
