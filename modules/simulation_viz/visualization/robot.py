
import pygame
import math
from constants import TILE_WALL, TILE_OBSTACLE


class Robot:

    def __init__(self, image_path, grid_row=2, grid_col=2):

        # Get robot asset folder
        robot_folder = image_path.parent

        # Load four directional robot images
        self.direction_images = {
            0: pygame.image.load(
                str(robot_folder / "front.png")
            ).convert_alpha(),

            90: pygame.image.load(
                str(robot_folder / "left.png")
            ).convert_alpha(),

            180: pygame.image.load(
                str(robot_folder / "back.png")
            ).convert_alpha(),

            270: pygame.image.load(
                str(robot_folder / "right.png")
            ).convert_alpha()
        }

        # Resize all robot images
        for direction in self.direction_images:

            self.direction_images[direction] = pygame.transform.smoothscale(
                self.direction_images[direction],
                (44, 44)
            )

        # Initial direction
        self.angle = 0

        # Display front-facing image
        self.image = self.direction_images[self.angle]

        # Logical grid position
        self.grid_row = grid_row
        self.grid_col = grid_col

        # Visual position
        self.x = float(grid_col)
        self.y = float(grid_row)

        # Target position
        self.target_x = self.x
        self.target_y = self.y

        # Movement settings
        self.move_speed = 3.0
        self.is_moving = False
        self.forward_held = False

    # Change robot direction and image
    def rotate(self, angle):

        self.angle = angle % 360
        self.image = self.direction_images[self.angle]

    # Move robot on the grid
    def move(self, row_change, col_change, map_data):

        if self.is_moving:
            return

        new_row = self.grid_row + row_change
        new_col = self.grid_col + col_change

        # Check map boundaries
        if not (0 <= new_row < map_data["rows"]):
            return

        if not (0 <= new_col < map_data["cols"]):
            return

        # Check destination tile
        tile_type = map_data["tiles"][new_row][new_col]

        if tile_type == TILE_WALL or tile_type == TILE_OBSTACLE:
            return

        # Update logical position
        self.grid_row = new_row
        self.grid_col = new_col

        # Set visual destination
        self.target_x = float(new_col)
        self.target_y = float(new_row)

        # Start smooth movement
        self.is_moving = True

        # Select image based on movement direction
        if row_change == -1:
            self.rotate(180)

        elif row_change == 1:
            self.rotate(0)

        elif col_change == -1:
            self.rotate(90)

        elif col_change == 1:
            self.rotate(270)

    # Turn robot left
    def turn_left(self):

        if self.is_moving:
            return

        self.rotate(self.angle + 90)

    # Turn robot right
    def turn_right(self):

        if self.is_moving:
            return

        self.rotate(self.angle - 90)

    # Move robot forward in the direction it faces
    def move_forward(self, map_data):

        if self.angle == 0:
            self.move(1, 0, map_data)

        elif self.angle == 90:
            self.move(0, -1, map_data)

        elif self.angle == 180:
            self.move(-1, 0, map_data)

        elif self.angle == 270:
            self.move(0, 1, map_data)

    # Update smooth robot movement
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

    # Draw robot
    def draw(self, screen, camera, grid_to_screen):

        x, y = grid_to_screen(
            self.y,
            self.x
        )

        x, y = camera.apply(x, y)

        robot_rect = self.image.get_rect(
            center=(x, y + 16)
        )

        screen.blit(self.image, robot_rect)
