
import pygame
import math

from constants import TILE_WALL, TILE_RUBBLE


class Robot:

    DIRECTIONS = {
        0: (0, 1),       # Forward: +X
        90: (-1, 0),     # Left: +Y
        180: (0, -1),    # Back: -X
        270: (1, 0)      # Right: -Y
    }

    def __init__(self, image_path, grid_row=2, grid_col=2):

        robot_folder = image_path.parent

        self.direction_images = {
            0: pygame.image.load(
                str(robot_folder / "front.png")
            ).convert_alpha(),

            90: pygame.image.load(
                str(robot_folder / "right.png")
            ).convert_alpha(),

            180: pygame.image.load(
                str(robot_folder / "back.png")
            ).convert_alpha(),

            270: pygame.image.load(
                str(robot_folder / "left.png")
            ).convert_alpha()
        }

        for direction in self.direction_images:
            self.direction_images[direction] = pygame.transform.smoothscale(
                self.direction_images[direction],
                (44, 44)
            )

        self.angle = 0
        self.image = self.direction_images[self.angle]

        self.grid_row = grid_row
        self.grid_col = grid_col

        self.x = float(grid_col)
        self.y = float(grid_row)

        self.target_x = self.x
        self.target_y = self.y

        self.move_speed = 3.0
        self.is_moving = False
        self.forward_held = False

    def rotate(self, angle):

        self.angle = angle % 360
        self.image = self.direction_images[self.angle]

    def move(self, row_change, col_change, map_data):

        if self.is_moving:
            return

        new_row = self.grid_row + row_change
        new_col = self.grid_col + col_change

        if not (
            0 <= new_row < map_data["rows"]
            and 0 <= new_col < map_data["cols"]
        ):
            return

        tile_type = map_data["tiles"][new_row][new_col]

        if tile_type in (TILE_WALL, TILE_RUBBLE):
            return

        self.grid_row = new_row
        self.grid_col = new_col

        self.target_x = float(new_col)
        self.target_y = float(new_row)

        self.is_moving = True

        # Set heading according to movement direction.
        for heading, direction in self.DIRECTIONS.items():
            if direction == (row_change, col_change):
                self.rotate(heading)
                break

    def turn_left(self):

        if self.is_moving:
            return

        self.rotate(self.angle + 90)

    def turn_right(self):

        if self.is_moving:
            return

        self.rotate(self.angle - 90)

    def move_forward(self, map_data):

        row_change, col_change = self.DIRECTIONS[self.angle]

        self.move(row_change, col_change, map_data)

    def update(self, dt):

        if not self.is_moving:
            return

        dx = self.target_x - self.x
        dy = self.target_y - self.y

        distance = math.hypot(dx, dy)
        step = self.move_speed * dt

        if distance <= step:

            self.x = self.target_x
            self.y = self.target_y

            self.is_moving = False

        else:

            self.x += (dx / distance) * step
            self.y += (dy / distance) * step

    def draw(self, screen, camera, grid_to_screen):

        x, y = grid_to_screen(self.y, self.x)

        x, y = camera.apply(x, y)

        robot_size = max(1, camera.scale(44))

        scaled_image = pygame.transform.smoothscale(
            self.image,
            (robot_size, robot_size)
        )

        robot_rect = scaled_image.get_rect(
            center=(x, y + camera.scale(16))
        )

        screen.blit(scaled_image, robot_rect)
