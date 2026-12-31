
import pygame
import math
import time
import numpy as np

from constants import TILE_FLOOR, TILE_WALL, TILE_RUBBLE
from shared.coordinate_system import world_to_grid, grid_to_world
from shared.sensor_format import validate_sensor_packet


# Sensor configuration
TOF_GRID_SIZE = 8
TOF_FOV_DEGREES = 60
TOF_MAX_RANGE_CM = 400

# Preserve the existing ultrasonic range:
# 4 grid cells = 40 cm
ULTRASONIC_MAX_DISTANCE_TILES = 4.0

SENSOR_STEP_TILES = 0.1
CELL_SIZE_CM = 10


def get_map_tiles(ground_truth_map):
    """Accept either a map dictionary or a 2D NumPy array."""

    if isinstance(ground_truth_map, dict):
        return ground_truth_map["tiles"]

    return ground_truth_map


def cast_distance(
    robot_row,
    robot_col,
    heading,
    angle_offset,
    ground_truth_map,
    max_distance_tiles
):
    """
    Cast one ray into the ground-truth map.

    Heading:
        0   = forward (+X)
        90  = left (+Y)
        180 = backward (-X)
        270 = right (-Y)

    Returns distance in grid cells and detection status.
    """

    tiles = get_map_tiles(ground_truth_map)

    rows = len(tiles)
    cols = len(tiles[0])

    angle = math.radians((heading + angle_offset) % 360)

    row_direction = -math.sin(angle)
    col_direction = math.cos(angle)

    for step in range(
        1,
        int(max_distance_tiles / SENSOR_STEP_TILES) + 1
    ):

        distance = step * SENSOR_STEP_TILES

        row = robot_row + row_direction * distance
        col = robot_col + col_direction * distance

        check_row = math.floor(row + 0.5)
        check_col = math.floor(col + 0.5)

        if not (
            0 <= check_row < rows
            and 0 <= check_col < cols
        ):
            return distance, "Outside map"

        tile_type = tiles[check_row][check_col]

        if tile_type == TILE_WALL:
            return distance, "Wall detected"

        if tile_type == TILE_RUBBLE:
            return distance, "Rubble detected"

        if tile_type != TILE_FLOOR:
            return distance, "Obstacle detected"

    return max_distance_tiles, "Clear"


def simulate_ultrasonic(
    robot_x,
    robot_y,
    robot_heading,
    sensor_angle_offset,
    ground_truth_map
):
    """
    Simulate one ultrasonic sensor.

    Input position: centimetres.
    Output distance: integer centimetres.
    """

    robot_row, robot_col = world_to_grid(
        robot_x,
        robot_y
    )

    distance_tiles, status = cast_distance(
        robot_row,
        robot_col,
        robot_heading,
        sensor_angle_offset,
        ground_truth_map,
        ULTRASONIC_MAX_DISTANCE_TILES
    )

    distance_cm = round(distance_tiles * CELL_SIZE_CM)

    return max(1, int(distance_cm))


def simulate_tof_8x8(
    robot_x,
    robot_y,
    robot_heading,
    ground_truth_map
):
    """
    Simulate an 8x8 ToF sensor.

    Input:
        robot_x, robot_y: physical coordinates in cm
        robot_heading: degrees
        ground_truth_map: 2D ground-truth map

    Output:
        NumPy array with shape (8, 8).
        Distances are in millimetres.

    Horizontal FOV: 60 degrees.
    Maximum range: 400 cm.

    The current environment is 2D, so each row
    contains the same horizontal depth measurements.
    """

    robot_row, robot_col = world_to_grid(
        robot_x,
        robot_y
    )

    tof_grid = np.zeros(
        (TOF_GRID_SIZE, TOF_GRID_SIZE),
        dtype=np.int32
    )

    half_fov = TOF_FOV_DEGREES / 2

    max_distance_tiles = (
        TOF_MAX_RANGE_CM / CELL_SIZE_CM
    )

    # Eight horizontal measurement directions
    angles = np.linspace(
        -half_fov,
        half_fov,
        TOF_GRID_SIZE
    )

    horizontal_distances = []

    for angle_offset in angles:

        distance_tiles, status = cast_distance(
            robot_row,
            robot_col,
            robot_heading,
            float(angle_offset),
            ground_truth_map,
            max_distance_tiles
        )

        # Convert grid cells to millimetres.
        distance_mm = round(
            distance_tiles * CELL_SIZE_CM * 10
        )

        horizontal_distances.append(
            int(distance_mm)
        )

    # Populate all eight rows.
    # This is a 2D-world approximation, not a
    # simulation of vertical obstacle geometry.
    for row in range(TOF_GRID_SIZE):
        tof_grid[row] = horizontal_distances

    return tof_grid


def build_sensor_json(
    robot_x,
    robot_y,
    robot_heading,
    ground_truth_map
):
    """
    Build a complete sensor packet matching
    shared/sensor_format.py.
    """

    packet = {
        "us_front": simulate_ultrasonic(
            robot_x,
            robot_y,
            robot_heading,
            0,
            ground_truth_map
        ),

        "us_left45": simulate_ultrasonic(
            robot_x,
            robot_y,
            robot_heading,
            45,
            ground_truth_map
        ),

        "us_left90": simulate_ultrasonic(
            robot_x,
            robot_y,
            robot_heading,
            90,
            ground_truth_map
        ),

        "us_right45": simulate_ultrasonic(
            robot_x,
            robot_y,
            robot_heading,
            -45,
            ground_truth_map
        ),

        "us_right90": simulate_ultrasonic(
            robot_x,
            robot_y,
            robot_heading,
            -90,
            ground_truth_map
        ),

        "tof_grid": simulate_tof_8x8(
            robot_x,
            robot_y,
            robot_heading,
            ground_truth_map
        ).tolist(),

        "timestamp": int(time.time() * 1000)
    }

    if not validate_sensor_packet(packet):
        raise ValueError("Generated sensor packet is invalid")

    return packet


class SensorArray:

    def __init__(self, max_distance=4.0):

        self.max_distance = max_distance
        self.readings = {}
        self.tof_grid = np.zeros(
            (TOF_GRID_SIZE, TOF_GRID_SIZE),
            dtype=np.int32
        )

    def get_sensor_directions(self, angle):

        directions = {}

        sensor_angles = {
            "front": 0,
            "front_left": 45,
            "left": 90,
            "front_right": -45,
            "right": -90
        }

        for name, offset in sensor_angles.items():

            radians = math.radians(
                (angle + offset) % 360
            )

            directions[name] = (
                -math.sin(radians),
                math.cos(radians)
            )

        return directions

    def cast_sensor(self, robot, map_data, direction):

        row_direction, col_direction = direction

        distance, status = cast_distance(
            robot.grid_row,
            robot.grid_col,
            robot.angle,
            math.degrees(
                math.atan2(
                    -row_direction,
                    col_direction
                )
            ) - robot.angle,
            map_data,
            self.max_distance
        )

        row = robot.grid_row + row_direction * distance
        col = robot.grid_col + col_direction * distance

        return {
            "status": status,
            "distance": distance,
            "row": math.floor(row + 0.5),
            "col": math.floor(col + 0.5)
        }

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

        robot_x, robot_y = grid_to_world(
            robot.grid_row,
            robot.grid_col
        )

        self.tof_grid = simulate_tof_8x8(
            robot_x,
            robot_y,
            robot.angle,
            map_data
        )

        return self.readings

    def draw(self, screen, robot, camera, grid_to_screen):

        sensor_directions = self.get_sensor_directions(
            robot.angle
        )

        for sensor_name, direction in sensor_directions.items():

            reading = self.readings.get(sensor_name)

            if reading is None:
                continue

            end_row = (
                robot.y
                + direction[0] * reading["distance"]
            )

            end_col = (
                robot.x
                + direction[1] * reading["distance"]
            )

            start_x, start_y = grid_to_screen(
                robot.y,
                robot.x
            )

            end_x, end_y = grid_to_screen(
                end_row,
                end_col
            )

            start_x, start_y = camera.apply(
                start_x,
                start_y
            )

            end_x, end_y = camera.apply(
                end_x,
                end_y
            )

            if reading["status"] == "Clear":
                color = (0, 220, 100)

            elif reading["status"] == "Wall detected":
                color = (255, 50, 50)

            elif reading["status"] == "Rubble detected":
                color = (255, 165, 0)

            elif reading["status"] == "Outside map":
                color = (150, 150, 150)

            else:
                color = (255, 255, 255)

            pygame.draw.line(
                screen,
                color,
                (start_x, start_y),
                (end_x, end_y),
                max(1, camera.scale(2))
            )
