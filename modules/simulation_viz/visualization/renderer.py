
from pathlib import Path
import pygame

from constants import TILE_WIDTH, TILE_HEIGHT, TILE_WALL
from visualization.isometric import grid_to_screen


class Renderer:

    def __init__(self, screen):

        self.screen = screen

        # Asset directories
        base_dir = Path(__file__).resolve().parents[1]
        wall_dir = base_dir / "assets" / "walls"
        rubble_dir = base_dir / "assets" / "rubble"

        # ------------------------------------------
        # LOAD WALL ASSETS
        # ------------------------------------------

        self.wall_image = pygame.image.load(
            str(wall_dir / "cracked_wall.png")
        ).convert_alpha()

        self.wall_image_flipped = pygame.transform.flip(
            self.wall_image,
            True,
            False
        )

        # ------------------------------------------
        # LOAD RUBBLE ASSETS
        # ------------------------------------------

        rubble_files = [
            "rubble_bricks.png",
            "rubble_concrete_slab.png",
            "rubble_large_rebar.png",
            "rubble_medium.png",
            "rubble_small.png"
        ]

        self.rubble_images = {
            name: pygame.image.load(
                str(rubble_dir / name)
            ).convert_alpha()
            for name in rubble_files
        }

        # Cache scaled images
        self.scaled_cache = {}

        print("Cracked wall asset loaded!")
        print("Rubble assets loaded:", len(self.rubble_images))

    # ----------------------------------------------
    # GET SCALED IMAGE FROM CACHE
    # ----------------------------------------------

    def get_scaled_image(
        self,
        image,
        name,
        camera,
        width,
        height
    ):

        zoom_key = round(camera.zoom, 3)

        cache_key = (
            name,
            zoom_key,
            width,
            height
        )

        if cache_key not in self.scaled_cache:

            scaled_width = max(1, camera.scale(width))
            scaled_height = max(1, camera.scale(height))

            self.scaled_cache[cache_key] = (
                pygame.transform.smoothscale(
                    image,
                    (scaled_width, scaled_height)
                )
            )

        return self.scaled_cache[cache_key]

    # ----------------------------------------------
    # DRAW FLOOR TILE
    # ----------------------------------------------

    def draw_tile(self, row, col, camera):

        x, y = grid_to_screen(row, col)
        x, y = camera.apply(x, y)

        half_width = camera.scale(TILE_WIDTH // 2)
        half_height = camera.scale(TILE_HEIGHT // 2)

        points = [
            (x, y),
            (x + half_width, y + half_height),
            (x, y + half_height * 2),
            (x - half_width, y + half_height)
        ]

        pygame.draw.polygon(
            self.screen,
            (135, 135, 130),
            points
        )

        pygame.draw.polygon(
            self.screen,
            (75, 75, 72),
            points,
            max(1, camera.scale(1))
        )

    # ----------------------------------------------
    # DRAW VISITED TILE
    # ----------------------------------------------

    def draw_visited_tile(self, row, col, camera):

        x, y = grid_to_screen(row, col)
        x, y = camera.apply(x, y)

        half_width = camera.scale(TILE_WIDTH // 2)
        half_height = camera.scale(TILE_HEIGHT // 2)

        points = [
            (x, y),
            (x + half_width, y + half_height),
            (x, y + half_height * 2),
            (x - half_width, y + half_height)
        ]

        pygame.draw.polygon(
            self.screen,
            (70, 135, 175),
            points
        )

        pygame.draw.polygon(
            self.screen,
            (75, 75, 72),
            points,
            max(1, camera.scale(1))
        )

    # ----------------------------------------------
    # CHECK WALL NEIGHBOURS
    # ----------------------------------------------

    def get_wall_neighbours(self, row, col, tiles):

        rows = len(tiles)
        cols = len(tiles[0])

        return {
            "left": (
                col > 0
                and tiles[row][col - 1] == TILE_WALL
            ),
            "right": (
                col < cols - 1
                and tiles[row][col + 1] == TILE_WALL
            ),
            "up": (
                row > 0
                and tiles[row - 1][col] == TILE_WALL
            ),
            "down": (
                row < rows - 1
                and tiles[row + 1][col] == TILE_WALL
            )
        }

    # ----------------------------------------------
    # DRAW WALL
    # ----------------------------------------------

   
    def draw_wall(self, row, col, camera, tiles=None):

        x, y = grid_to_screen(row, col)

        anchor_x, anchor_y = camera.apply(
            x,
            y + TILE_HEIGHT
        )

        half_w = camera.scale(TILE_WIDTH // 2)
        half_h = camera.scale(TILE_HEIGHT // 2)

        wall_height = camera.scale(42)

        # Dark grey damaged-concrete colours
        top_color = (115, 115, 110)
        left_color = (75, 75, 72)
        right_color = (90, 90, 85)
        outline_color = (45, 45, 43)

        # Top face
        top = [
            (anchor_x, anchor_y - wall_height),
            (anchor_x + half_w, anchor_y - wall_height + half_h),
            (anchor_x, anchor_y - wall_height + half_h * 2),
            (anchor_x - half_w, anchor_y - wall_height + half_h)
        ]

        # Left side
        left = [
            top[3],
            top[2],
            (anchor_x, anchor_y + half_h),
            (anchor_x - half_w, anchor_y)
        ]

        # Right side
        right = [
            top[2],
            top[1],
            (anchor_x + half_w, anchor_y),
            (anchor_x, anchor_y + half_h)
        ]

        pygame.draw.polygon(
            self.screen, left_color, left
        )

        pygame.draw.polygon(
            self.screen, right_color, right
        )

        pygame.draw.polygon(
            self.screen, top_color, top
        )

        pygame.draw.polygon(
            self.screen, outline_color, top, 1
        )

    # ----------------------------------------------
    # DRAW EARTHQUAKE RUBBLE
    # ----------------------------------------------

    def draw_rubble(self, row, col, camera):

        rubble_names = list(self.rubble_images.keys())

        index = (
            row * 5 + col * 11
        ) % len(rubble_names)

        name = rubble_names[index]
        image = self.rubble_images[name]

        sprite = self.get_scaled_image(
            image,
            name,
            camera,
            76,
            64
        )

        x, y = grid_to_screen(row, col)

        anchor_x, anchor_y = camera.apply(
            x,
            y + TILE_HEIGHT
        )

        rect = sprite.get_rect(
            midbottom=(
                anchor_x,
                anchor_y - camera.scale(3)
            )
        )

        self.screen.blit(sprite, rect)
