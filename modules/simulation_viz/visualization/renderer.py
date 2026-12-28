
import pygame
from pathlib import Path

from constants import TILE_WIDTH, TILE_HEIGHT
from visualization.isometric import grid_to_screen


class Renderer:

    def __init__(self, screen):
        self.screen = screen

        # Load fire sprite
        base_dir = Path(__file__).resolve().parent.parent
        fire_path = base_dir / "assets" / "fire" / "fire.png"
        self.fire_image = pygame.image.load(
            str(fire_path)
        ).convert_alpha()

        # Resize fire sprite
        self.fire_image = pygame.transform.smoothscale(
            self.fire_image,
            (48, 64)
        )
        # Load victim sprite
        victim_path = base_dir / "assets" / "victims" / "victim.png"

        self.victim_image = pygame.image.load(
            str(victim_path)
        ).convert_alpha()

        # Resize victim sprite
        self.victim_image = pygame.transform.smoothscale(
            self.victim_image,
            (48, 56)
        )

    def draw_tile(self, row, col, camera):

        # Convert grid coordinates to world coordinates
        x, y = grid_to_screen(row, col)

        # Apply camera position
        x, y = camera.apply(x, y)

        # Define diamond corners
        points = [
            (x, y),
            (x + TILE_WIDTH // 2, y + TILE_HEIGHT // 2),
            (x, y + TILE_HEIGHT),
            (x - TILE_WIDTH // 2, y + TILE_HEIGHT // 2)
        ]

        # Draw tile
        pygame.draw.polygon(
            self.screen,
            (120, 170, 120),
            points
        )

        # Draw outline
        pygame.draw.polygon(
            self.screen,
            (40, 40, 40),
            points,
            2
        )

    def draw_visited_tile(self, row, col, camera):

        # Convert grid coordinates to screen coordinates
        x, y = grid_to_screen(row, col)

        # Apply camera position
        x, y = camera.apply(x, y)

        # Define diamond corners
        points = [
            (x, y),
            (x + TILE_WIDTH // 2, y + TILE_HEIGHT // 2),
            (x, y + TILE_HEIGHT),
            (x - TILE_WIDTH // 2, y + TILE_HEIGHT // 2)
        ]

        # Draw visited tile in blue
        pygame.draw.polygon(
            self.screen,
            (70, 150, 220),
            points
        )

        # Draw outline
        pygame.draw.polygon(
            self.screen,
            (40, 40, 40),
            points,
            2
        )    

    def draw_wall(self, row, col, camera):

        # Get isometric screen coordinates
        x, y = grid_to_screen(row, col)
        x, y = camera.apply(x, y)

        # Wall dimensions
        wall_height = 32

        half_width = TILE_WIDTH // 2
        half_height = TILE_HEIGHT // 2

        # Bottom diamond corners
        right = (x + half_width, y + half_height)
        bottom = (x, y + TILE_HEIGHT)
        left = (x - half_width, y + half_height)

        # Top diamond corners
        top_up = (x, y - wall_height)
        right_up = (x + half_width, y + half_height - wall_height)
        bottom_up = (x, y + TILE_HEIGHT - wall_height)
        left_up = (x - half_width, y + half_height - wall_height)

        # Left visible face
        pygame.draw.polygon(
            self.screen,
            (105, 110, 120),
            [left, bottom, bottom_up, left_up]
        )

        # Right visible face
        pygame.draw.polygon(
            self.screen,
            (75, 80, 90),
            [bottom, right, right_up, bottom_up]
        )

        # Top face
        pygame.draw.polygon(
            self.screen,
            (155, 160, 170),
            [top_up, right_up, bottom_up, left_up]
        )

        # Draw outlines
        pygame.draw.polygon(
            self.screen,
            (35, 35, 40),
            [left, bottom, right, right_up, top_up, left_up],
            2
        )

    def draw_obstacle(self, row, col, camera):

        # Get isometric screen coordinates
        x, y = grid_to_screen(row, col)
        x, y = camera.apply(x, y)

        obstacle_height = 16

        half_width = TILE_WIDTH // 2
        half_height =TILE_HEIGHT // 2

        # Bottom diamond corners
        left = (x - half_width, y + half_height)
        bottom = (x, y + TILE_HEIGHT)
        right = (x + half_width, y + half_height)

        # Raised corners
        left_up = (left[0], left[1] - obstacle_height)
        bottom_up = (bottom[0], bottom[1] - obstacle_height)
        right_up = (right[0], right[1] - obstacle_height)
        top_up = (x, y - obstacle_height)

        # Left face
        pygame.draw.polygon(
            self.screen,
            (180, 100, 50),
            [left, bottom, bottom_up, left_up]
        )

        # Right face
        pygame.draw.polygon(
            self.screen,
            (140, 70, 35),
            [bottom, right, right_up, bottom_up]
        )

        # Top face
        pygame.draw.polygon(
            self.screen,
            (230, 150, 80),
            [top_up, right_up, bottom_up, left_up]
        )
    def draw_fire(self, row, col, camera):

        # Convert grid position to isometric coordinates
        x, y = grid_to_screen(row, col)

        # Apply camera position
        x, y = camera.apply(x, y)

        # Position fire on the center of the tile
        fire_rect = self.fire_image.get_rect()

        fire_rect.midbottom = (
            x,
            y + TILE_HEIGHT
        )

        # Draw fire
        self.screen.blit(self.fire_image, fire_rect)

    def draw_victim(self, row, col, camera):

        # Convert grid position to isometric coordinates
        x, y = grid_to_screen(row, col)

        # Apply camera position
        x, y = camera.apply(x, y)

        # Position victim on the tile
        victim_rect = self.victim_image.get_rect()

        victim_rect.midbottom = (
            x,
            y + TILE_HEIGHT
        )

        # Draw victim
        self.screen.blit(self.victim_image, victim_rect)
