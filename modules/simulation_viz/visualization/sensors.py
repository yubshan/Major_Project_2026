import pygame
import math
from constants import TILE_WALL, TILE_OBSTACLE


from constants import TILE_WALL, TILE_OBSTACLE


class SensorArray:

    def __init__(self, max_distance=4.0):

        # Maximum sensor detection range in tiles
        self.max_distance = max_distance

        # Store sensor readings
        self.readings = {}

    # Calculate the three sensor directions
    def get_sensor_directions(self, angle):

        directions = {
            0: (1, 0),
            90: (0, -1),
            180: (-1, 0),
            270: (0, 1)
        }

        front = directions[angle]

        left = directions[(angle - 90) % 360]
        right = directions[(angle + 90) % 360]

        # Normalize diagonal directions
        front_left = (
            (front[0] + left[0]) / math.sqrt(2),
            (front[1] + left[1]) / math.sqrt(2)
        )

        front_right = (
            (front[0] + right[0]) / math.sqrt(2),
            (front[1] + right[1]) / math.sqrt(2)
        )

        return {
            "front": front,
            "front_left": front_left,
            "front_right": front_right
        }

    # Simulate one ultrasonic sensor
    def cast_sensor(self, robot, map_data, direction):

        row_direction, col_direction = direction

        # Check the path in small increments
        for step in range(1, int(self.max_distance * 10) + 1):

            distance = step / 10

            row = robot.grid_row + row_direction * distance
            col = robot.grid_col + col_direction * distance

            # Find the nearest grid tile
            check_row = math.floor(row + 0.5)
            check_col = math.floor(col + 0.5)

            # Check map boundaries
            if not (
                0 <= check_row < map_data["rows"]
                and 0 <= check_col < map_data["cols"]
            ):

                return {
                    "status": "Outside map",
                    "distance": distance,
                    "row": check_row,
                    "col": check_col
                }

            # Get tile type
            tile_type = map_data["tiles"][check_row][check_col]

            if tile_type == TILE_WALL:

                return {
                    "status": "Wall detected",
                    "distance": distance,
                    "row": check_row,
                    "col": check_col
                }

            elif tile_type == TILE_OBSTACLE:

                return {
                    "status": "Obstacle detected",
                    "distance": distance,
                    "row": check_row,
                    "col": check_col
                }

        # Nothing detected within range
        return {
            "status": "Clear",
            "distance": self.max_distance,
            "row": None,
            "col": None
        }

    # Update all three sensors
    def update(self, robot, map_data):

        sensor_directions = self.get_sensor_directions(
            robot.angle
        )

        for sensor_name, direction in sensor_directions.items():

            self.readings[sensor_name] = self.cast_sensor(
                robot,
                map_data,
                direction
            )

        return self.readings
    def draw(self, screen, robot, camera, grid_to_screen):
     sensor_directions = self.get_sensor_directions(robot.angle)

     for sensor_name, direction in sensor_directions.items():

        reading = self.readings[sensor_name]

        # Calculate sensor endpoint
        end_row = robot.grid_row + direction[0] * reading["distance"]
        end_col = robot.grid_col + direction[1] * reading["distance"]

        # Convert grid coordinates to screen coordinates
        start_x, start_y = grid_to_screen(
            robot.grid_row,
            robot.grid_col
        )

        end_x, end_y = grid_to_screen(
            end_row,
            end_col
        )

        # Apply camera movement
        start_x, start_y = camera.apply(start_x, start_y)
        end_x, end_y = camera.apply(end_x, end_y)

        # Choose ray color
        if reading["status"] == "Clear":
            color = (0, 255, 0)
        elif reading["status"] == "Outside map":
            color = (150, 150, 150)
        else:
            color = (255, 0, 0)

        # Draw sensor ray
        pygame.draw.line(
            screen,
            color,
            (int(start_x), int(start_y)),
            (int(end_x), int(end_y)),
            2
        )