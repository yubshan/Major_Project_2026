
import pygame
import math

from constants import TILE_WALL, TILE_RUBBLE


class SensorArray:

    def __init__(self, max_distance=4.0):
        self.max_distance = max_distance
        self.readings = {}

    # Heading follows the shared coordinate system:
    # 0 = +X (forward)
    # 90 = +Y (left)
    # 180 = -X (back)
    # 270 = -Y (right)
    def get_sensor_directions(self, angle):

        directions = {
            0: (0, 1),
            90: (-1, 0),
            180: (0, -1),
            270: (1, 0)
        }

        angle = angle % 360
        front = directions[angle]

        left = directions[(angle + 90) % 360]
        right = directions[(angle - 90) % 360]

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

    def cast_sensor(self, robot, map_data, direction):

        row_direction, col_direction = direction

        for step in range(1, int(self.max_distance * 10) + 1):

            distance = step / 10

            row = robot.grid_row + row_direction * distance
            col = robot.grid_col + col_direction * distance

            check_row = math.floor(row + 0.5)
            check_col = math.floor(col + 0.5)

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

            tile_type = map_data["tiles"][check_row][check_col]

            if tile_type == TILE_WALL:
                return {
                    "status": "Wall detected",
                    "distance": distance,
                    "row": check_row,
                    "col": check_col
                }

            elif tile_type == TILE_RUBBLE:
                return {
                    "status": "Rubble detected",
                    "distance": distance,
                    "row": check_row,
                    "col": check_col
                }

        return {
            "status": "Clear",
            "distance": self.max_distance,
            "row": None,
            "col": None
        }

    def update(self, robot, map_data):

        sensor_directions = self.get_sensor_directions(robot.angle)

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

            reading = self.readings.get(sensor_name)

            if reading is None:
                continue

            end_row = robot.y + direction[0] * reading["distance"]
            end_col = robot.x + direction[1] * reading["distance"]

            start_x, start_y = grid_to_screen(robot.y, robot.x)
            end_x, end_y = grid_to_screen(end_row, end_col)

            start_x, start_y = camera.apply(start_x, start_y)
            end_x, end_y = camera.apply(end_x, end_y)

            if reading["status"] == "Clear":
                color = (0, 220, 100)       # Green: clear path

            elif reading["status"] == "Wall detected":
                color = (255, 50, 50)      # Red: wall

            elif reading["status"] == "Rubble detected":
                color = (255, 165, 0)      # Orange: earthquake rubble

            elif reading["status"] == "Outside map":
                color = (150, 150, 150)    # Grey: outside map

            else:
                color = (255, 255, 255)

            pygame.draw.line(
                screen,
                color,
                (start_x, start_y),
                (end_x, end_y),
                max(1, camera.scale(2))
            )
