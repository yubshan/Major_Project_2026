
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
        # LOAD ONE CRACKED WALL IMAGE
        # ------------------------------------------

        self.wall_image = pygame.image.load(
            str(wall_dir / "cracked_wall.png")
        ).convert_alpha()

        # Create opposite-facing version
        self.wall_image_flipped = pygame.transform.flip(
            self.wall_image,
            True,
            False
        )

        # ------------------------------------------
        # LOAD RUBBLE IMAGES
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

        # Cache scaled images for performance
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

            scaled_width = max(
                1,
                camera.scale(width)
            )

            scaled_height = max(
                1,
                camera.scale(height)
            )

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

        # Concrete-grey floor
        pygame.draw.polygon(
            self.screen,
            (135, 135, 130),
            points
        )

        # Tile border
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

        # Blue visited area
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
    # DRAW CRACKED WALL
    # ----------------------------------------------

    def draw_wall(self, row, col, camera, tiles=None):

        use_flipped = False

        if tiles is not None:

            rows = len(tiles)
            cols = len(tiles[0])

            # Check walls in the column direction
            horizontal_wall = (
                col > 0 and tiles[row][col - 1] == TILE_WALL
            ) or (
                col < cols - 1
                and tiles[row][col + 1] == TILE_WALL
            )

            # Check walls in the row direction
            vertical_wall = (
                row > 0 and tiles[row - 1][col] == TILE_WALL
            ) or (
                row < rows - 1
                and tiles[row + 1][col] == TILE_WALL
            )

            # Use opposite-facing sprite when the
            # wall continues along the row direction.
            if vertical_wall and not horizontal_wall:
                use_flipped = True

        if use_flipped:

            image = self.wall_image_flipped
            image_name = "cracked_wall_flipped"

        else:

            image = self.wall_image
            image_name = "cracked_wall"

        sprite = self.get_scaled_image(
            image,
            image_name,
            camera,
            64,
            88
        )

        x, y = grid_to_screen(row, col)

        # Anchor sprite at the floor tile
        anchor_x, anchor_y = camera.apply(
            x,
            y + TILE_HEIGHT
        )

        rect = sprite.get_rect(
            midbottom=(anchor_x, anchor_y)
        )

        self.screen.blit(sprite, rect)

    # ----------------------------------------------
    # DRAW EARTHQUAKE RUBBLE
    # ----------------------------------------------

    def draw_rubble(self, row, col, camera):

        rubble_names = list(self.rubble_images.keys())

        # Deterministic variation for each rubble tile
        index = (row * 5 + col * 11) % len(rubble_names)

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
            midbottom=(anchor_x, anchor_y)
        )

        self.screen.blit(sprite, rect)
