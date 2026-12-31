
from pathlib import Path
import sys
import pygame

# --------------------------------------------------
# PROJECT PATH
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))


# --------------------------------------------------
# SHARED MODULES
# --------------------------------------------------

from shared.blackboard import Blackboard

from shared.coordinate_system import (
    world_to_grid,
    grid_to_world,
    INITIAL_HEADING,
    GRID_CENTER_X,
    GRID_CENTER_Y
)

from shared.sensor_queue import push_sensor_packet


# --------------------------------------------------
# SIMULATION MODULES
# --------------------------------------------------

from simulation.visited_map import VisitedMap
from simulation.navigation_interface import NavigationInterface
from simulation.map_loader import MapLoader
from simulation.obstacle_avoidance import ObstacleAvoidance


# --------------------------------------------------
# VISUALIZATION MODULES
# --------------------------------------------------

from visualization.sensors import (
    SensorArray,
    build_sensor_json
)

from visualization.renderer import Renderer
from visualization.camera import Camera
from visualization.robot import Robot
from visualization.isometric import grid_to_screen


# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

from config import *
from constants import *


# --------------------------------------------------
# LOAD MAP
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent

map_path = BASE_DIR / "assets" / "maps" / "level1.json"

print("LOADING MAP FROM:", map_path)

map_loader = MapLoader(map_path)
map_data = map_loader.load_map()

print("Map loaded successfully!")
print("Map name:", map_data["name"])
print("Rows:", map_data["rows"])
print("Columns:", map_data["cols"])


# --------------------------------------------------
# INITIALIZE PYGAME
# --------------------------------------------------

pygame.init()

screen = pygame.display.set_mode(
    (SCREEN_WIDTH, SCREEN_HEIGHT)
)

pygame.display.set_caption(WINDOW_TITLE)

clock = pygame.time.Clock()

renderer = Renderer(screen)


# --------------------------------------------------
# INITIALIZE CAMERA
# --------------------------------------------------

camera = Camera(
    screen_width=SCREEN_WIDTH,
    screen_height=SCREEN_HEIGHT,
    map_rows=map_data["rows"],
    map_cols=map_data["cols"],
    speed=600
)


# --------------------------------------------------
# INITIALIZE RESCUE ROBOT
# --------------------------------------------------

robot_image_path = BASE_DIR / "assets" / "robot" / "robot.png"

robot = Robot(
    robot_image_path,
    grid_row=GRID_CENTER_Y,
    grid_col=GRID_CENTER_X
)

robot.rotate(int(INITIAL_HEADING))


# --------------------------------------------------
# INITIALIZE VISITED MAP
# --------------------------------------------------

visited_map = VisitedMap(
    map_data["rows"],
    map_data["cols"]
)

visited_map.mark_visited(
    robot.grid_row,
    robot.grid_col
)


# --------------------------------------------------
# INITIALIZE SENSORS
# --------------------------------------------------

sensor_array = SensorArray(max_distance=4.0)

sensor_readings = sensor_array.update(
    robot,
    map_data
)


# --------------------------------------------------
# SENSOR QUEUE SETTINGS
# --------------------------------------------------

# Generate one complete sensor packet every 100 ms.
# This produces 10 packets per second.

SENSOR_PACKET_INTERVAL_MS = 100

last_sensor_packet_time = 0


# --------------------------------------------------
# INITIALIZE OBSTACLE AVOIDANCE
# --------------------------------------------------

obstacle_avoidance = ObstacleAvoidance(
    safe_distance=1.0
)


# --------------------------------------------------
# INITIALIZE NAVIGATION INTERFACE
# --------------------------------------------------

navigation_interface = NavigationInterface()

print(
    "Starting position:",
    robot.grid_row,
    robot.grid_col
)

navigation_interface.update_robot_state(
    robot,
    sensor_readings
)


# --------------------------------------------------
# STATUS PANEL SETTINGS
# --------------------------------------------------

status_panel_visible = True

panel_width = min(540, SCREEN_WIDTH - 20)
panel_height = 480

right_margin = 5
bottom_margin = 45

panel = pygame.Rect(
    SCREEN_WIDTH - panel_width - right_margin,
    SCREEN_HEIGHT - panel_height - bottom_margin,
    panel_width,
    panel_height
)

# Hide / Show button
toggle_button = pygame.Rect(
    panel.right - 80,
    panel.top - 32,
    75,
    27
)


# --------------------------------------------------
# MAIN GAME LOOP
# --------------------------------------------------

running = True

while running:

    dt = clock.tick(FPS) / 1000

    # ----------------------------------------------
    # HANDLE EVENTS
    # ----------------------------------------------

    for event in pygame.event.get():

        if event.type == pygame.QUIT:

            running = False

        # Hide / Show status panel
        elif event.type == pygame.MOUSEBUTTONDOWN:

            if event.button == 1:

                if toggle_button.collidepoint(event.pos):

                    status_panel_visible = not status_panel_visible

        # Mouse wheel camera zoom
        elif event.type == pygame.MOUSEWHEEL:

            if event.y > 0:

                camera.zoom_at(
                    pygame.mouse.get_pos(),
                    1.1
                )

            elif event.y < 0:

                camera.zoom_at(
                    pygame.mouse.get_pos(),
                    1 / 1.1
                )

        # Keyboard controls
        elif event.type == pygame.KEYDOWN:

            if event.key == pygame.K_i:

                navigation_interface.submit_command(
                    "move_forward"
                )

            elif event.key == pygame.K_j:

                navigation_interface.submit_command(
                    "turn_left"
                )

            elif event.key == pygame.K_l:

                navigation_interface.submit_command(
                    "turn_right"
                )

            elif event.key == pygame.K_k:

                navigation_interface.submit_command(
                    "stop"
                )

            elif event.key == pygame.K_r:

                navigation_interface.submit_command(
                    "rescue"
                )

            elif event.key == pygame.K_p:

                print("\n--- ROBOT STATE ---")

                print(
                    "Position:",
                    navigation_interface.get_robot_position()
                )

                print(
                    "Direction:",
                    navigation_interface.get_robot_direction()
                )

                print(
                    "Sensor Readings:",
                    navigation_interface.get_sensor_readings()
                )

    # ----------------------------------------------
    # CAMERA MOVEMENT
    # ----------------------------------------------

    keys = pygame.key.get_pressed()

    camera.update(keys, dt)

    # ----------------------------------------------
    # UPDATE ROBOT MOVEMENT
    # ----------------------------------------------

    robot.update(dt)

    # ----------------------------------------------
    # PROCESS NAVIGATION COMMANDS
    # ----------------------------------------------

    if not robot.is_moving:

        command = navigation_interface.get_next_command()

        if command == "stop":

            robot.forward_held = False

        elif command == "move_forward":

            robot.forward_held = True

        elif command == "turn_left":

            robot.turn_left()

        elif command == "turn_right":

            robot.turn_right()

        elif command == "rescue":

            print(
                "Rescue command received. "
                "Waiting for dynamic Wi-Fi CSI detection integration."
            )

    # ----------------------------------------------
    # UPDATE VISITED POSITION
    # ----------------------------------------------

    visited_map.mark_visited(
        robot.grid_row,
        robot.grid_col
    )

    # ----------------------------------------------
    # UPDATE ULTRASONIC SENSORS
    # ----------------------------------------------

    sensor_readings = sensor_array.update(
        robot,
        map_data
    )

    # ----------------------------------------------
    # GENERATE AND SHARE SENSOR PACKET
    # ----------------------------------------------

    current_time = pygame.time.get_ticks()

    if (
        current_time - last_sensor_packet_time
        >= SENSOR_PACKET_INTERVAL_MS
    ):

        # Convert current robot grid position
        # into physical world coordinates (cm).

        robot_world_x, robot_world_y = grid_to_world(
            robot.y,
            robot.x
        )

        # Generate five ultrasonic readings
        # and the 8x8 ToF distance grid.

        sensor_packet = build_sensor_json(
            robot_world_x,
            robot_world_y,
            robot.angle,
            map_data
        )

        # Push validated packet into shared FIFO queue.

        push_sensor_packet(sensor_packet)

        last_sensor_packet_time = current_time

    # ----------------------------------------------
    # SHARE ROBOT STATE
    # ----------------------------------------------

    navigation_interface.update_robot_state(
        robot,
        sensor_readings
    )

    # ----------------------------------------------
    # AUTOMATIC OBSTACLE AVOIDANCE
    # ----------------------------------------------

    if robot.forward_held and not robot.is_moving:

        if obstacle_avoidance.should_stop(sensor_readings):

            print(
                "Obstacle detected:",
                sensor_readings["front"]["status"]
            )

            robot.forward_held = False

            turn_direction = obstacle_avoidance.choose_turn(
                sensor_readings
            )

            if turn_direction == "left":

                print("Turning left!")

                robot.turn_left()

            elif turn_direction == "right":

                print("Turning right!")

                robot.turn_right()

            elif turn_direction == "back":

                if obstacle_avoidance.is_rear_clear(
                    robot,
                    map_data
                ):

                    print("Turning around!")

                    robot.rotate(
                        robot.angle + 180
                    )

                else:

                    print("All directions blocked!")

        else:

            robot.move_forward(map_data)

    # ----------------------------------------------
    # CLEAR SCREEN
    # ----------------------------------------------

    screen.fill(BACKGROUND_COLOR)

    # ----------------------------------------------
    # DRAW FLOOR AND VISITED TILES
    # ----------------------------------------------

    for row in range(map_data["rows"]):

        for col in range(map_data["cols"]):

            if visited_map.is_visited(row, col):

                renderer.draw_visited_tile(
                    row,
                    col,
                    camera
                )

            else:

                renderer.draw_tile(
                    row,
                    col,
                    camera
                )

    # ----------------------------------------------
    # PREPARE OBJECTS FOR DEPTH SORTING
    # ----------------------------------------------

    render_items = []

    # Add walls and earthquake rubble
    for row in range(map_data["rows"]):

        for col in range(map_data["cols"]):

            tile_type = map_data["tiles"][row][col]

            if tile_type == TILE_WALL:

                render_items.append(
                    (row + col, "wall", row, col)
                )

            elif tile_type == TILE_RUBBLE:

                render_items.append(
                    (row + col, "rubble", row, col)
                )

    # Add robot
    render_items.append(
        (
            robot.x + robot.y,
            "robot",
            None,
            None
        )
    )

    # ----------------------------------------------
    # SORT OBJECTS BACK TO FRONT
    # ----------------------------------------------

    render_items.sort(
        key=lambda item: item[0]
    )

    # ----------------------------------------------
    # DRAW WORLD OBJECTS
    # ----------------------------------------------

    for depth, item_type, row, col in render_items:

        if item_type == "wall":

            renderer.draw_wall(
                row,
                col,
                camera,
                map_data["tiles"]
            )

        elif item_type == "rubble":

            renderer.draw_rubble(
                row,
                col,
                camera
            )

        elif item_type == "robot":

            robot.draw(
                screen,
                camera,
                grid_to_screen
            )

    # ----------------------------------------------
    # DRAW ULTRASONIC SENSOR RAYS
    # ----------------------------------------------

    sensor_array.draw(
        screen,
        robot,
        camera,
        grid_to_screen
    )

    # ----------------------------------------------
    # ROBOT STATUS PANEL
    # ----------------------------------------------

    if status_panel_visible:

        font = pygame.font.SysFont(None, 21)

        title_font = pygame.font.SysFont(None, 29)

        # Actual front sensor reading
        front_reading = sensor_readings["front"]

        obstacle_status = front_reading["status"]

        # Robot heading
        directions = {
            0: "Front (+X)",
            90: "Left (+Y)",
            180: "Back (-X)",
            270: "Right (-Y)"
        }

        direction_name = directions[robot.angle]

        # Physical position relative to starting point
        robot_x_cm = (
            robot.x - GRID_CENTER_X
        ) * CELL_SIZE_CM

        robot_y_cm = (
            GRID_CENTER_Y - robot.y
        ) * CELL_SIZE_CM

        # Movement status
        if robot.is_moving:

            movement_status = "Moving"

        elif robot.forward_held:

            movement_status = "Forward active"

        else:

            movement_status = "Idle"

        # Semi-transparent panel background
        panel_surface = pygame.Surface(
            (panel.width, panel.height),
            pygame.SRCALPHA
        )

        pygame.draw.rect(
            panel_surface,
            (25, 30, 40, 145),
            panel_surface.get_rect(),
            border_radius=10
        )

        pygame.draw.rect(
            panel_surface,
            (120, 160, 190, 200),
            panel_surface.get_rect(),
            2,
            border_radius=10
        )

        screen.blit(
            panel_surface,
            panel.topleft
        )

        # PANEL TITLE
        title = title_font.render(
            "ROBOT STATUS",
            True,
            (255, 255, 255)
        )

        screen.blit(
            title,
            (panel.x + 15, panel.y + 12)
        )

        # ROBOT INFORMATION
        status_lines = [
            f"Heading: {robot.angle} degrees",
            f"Facing: {direction_name}",
            f"Grid: ({robot.grid_row}, {robot.grid_col})",
            f"World X: {robot_x_cm:.1f} cm",
            f"World Y: {robot_y_cm:.1f} cm",
            f"Movement: {movement_status}"
        ]

        y = panel.y + 48

        for line in status_lines:

            text = font.render(
                line,
                True,
                (215, 225, 235)
            )

            screen.blit(
                text,
                (panel.x + 15, y)
            )

            y += 23

        # FRONT OBSTACLE STATUS
        if obstacle_status == "Clear":

            obstacle_color = (0, 220, 100)

        elif obstacle_status == "Wall detected":

            obstacle_color = (255, 70, 70)

        elif obstacle_status == "Rubble detected":

            obstacle_color = (255, 165, 0)

        else:

            obstacle_color = (160, 160, 160)

        obstacle_text = font.render(
            f"Front: {obstacle_status}",
            True,
            obstacle_color
        )

        screen.blit(
            obstacle_text,
            (panel.x + 15, y + 3)
        )

        y += 32

        # SENSOR SECTION TITLE
        sensor_title = font.render(
            "ULTRASONIC SENSOR READINGS",
            True,
            (100, 220, 255)
        )

        screen.blit(
            sensor_title,
            (panel.x + 15, y)
        )

        y += 27

        sensor_names = {
            "front": "Front (0°)",
            "front_left": "Front-Left (45°)",
            "front_right": "Front-Right (-45°)",
            "left": "Left (90°)",
            "right": "Right (-90°)"
        }

        for sensor_name, display_name in sensor_names.items():

            reading = sensor_readings[sensor_name]

            sensor_status = reading["status"]

            if sensor_status == "Clear":

                color = (0, 220, 100)

            elif sensor_status == "Wall detected":

                color = (255, 70, 70)

            elif sensor_status == "Rubble detected":

                color = (255, 165, 0)

            else:

                color = (160, 160, 160)

            # Detection type
            sensor_text = font.render(
                f"{display_name}: {sensor_status}",
                True,
                color
            )

            screen.blit(
                sensor_text,
                (panel.x + 15, y)
            )

            y += 18

            # Detection distance
            distance_text = font.render(
                f"Distance: {reading['distance']:.1f} tiles",
                True,
                (195, 205, 215)
            )

            screen.blit(
                distance_text,
                (panel.x + 30, y)
            )

            y += 25

        # ------------------------------------------
        # 8x8 TOF SENSOR HEATMAP
        # ------------------------------------------

        heatmap_title_font = pygame.font.SysFont(None, 25)
        legend_font = pygame.font.SysFont(None, 17)

        heatmap_x = panel.x + 335
        heatmap_y = panel.y + 110

        cell_size = min(
            18,
            max(8, (panel.width - 350 - 16) // 8)
        )

        cell_gap = 2

        heatmap_title = heatmap_title_font.render(
            "TOF 8x8 HEATMAP",
            True,
            (100, 220, 255)
        )

        screen.blit(
            heatmap_title,
            (heatmap_x, panel.y + 75)
        )

        tof_grid = sensor_array.tof_grid

        max_range_mm = 4000

        for row in range(8):
            for col in range(8):

                distance = int(tof_grid[row][col])

                if distance <= 0:

                    # Invalid or unavailable reading
                    cell_color = (100, 100, 100)

                else:

                    # Clamp distance to sensor range
                    distance = min(
                        distance,
                        max_range_mm
                    )

                    ratio = distance / max_range_mm

                    # Close = Red, Far = Blue
                    red = int(255 * (1 - ratio))
                    green = 35
                    blue = int(255 * ratio)

                    cell_color = (
                        red,
                        green,
                        blue
                    )

                cell_rect = pygame.Rect(
                    heatmap_x + col * (cell_size + cell_gap),
                    heatmap_y + row * (cell_size + cell_gap),
                    cell_size,
                    cell_size
                )

                pygame.draw.rect(
                    screen,
                    cell_color,
                    cell_rect,
                    border_radius=2
                )

                pygame.draw.rect(
                    screen,
                    (210, 220, 230),
                    cell_rect,
                    1,
                    border_radius=2
                )

        # Heatmap legend
        legend_y = heatmap_y + 8 * (cell_size + cell_gap) + 8

        legend_text = legend_font.render(
            "Near: Red   Far: Blue",
            True,
            (230, 230, 230)
        )

        screen.blit(
            legend_text,
            (heatmap_x, legend_y)
        )

        invalid_text = legend_font.render(
            "Grey: Invalid",
            True,
            (180, 180, 180)
        )

        screen.blit(
            invalid_text,
            (heatmap_x, legend_y + 20)
        )


    # ----------------------------------------------
    # HIDE / SHOW BUTTON
    # ----------------------------------------------

    button_color = (45, 65, 85)

    button_border = (120, 180, 210)

    pygame.draw.rect(
        screen,
        button_color,
        toggle_button,
        border_radius=6
    )

    pygame.draw.rect(
        screen,
        button_border,
        toggle_button,
        1,
        border_radius=6
    )

    button_font = pygame.font.SysFont(None, 21)

    button_text = (
        "Hide" if status_panel_visible else "Show"
    )

    button_surface = button_font.render(
        button_text,
        True,
        (255, 255, 255)
    )

    button_rect = button_surface.get_rect(
        center=toggle_button.center
    )

    screen.blit(
        button_surface,
        button_rect
    )

    # ----------------------------------------------
    # UPDATE DISPLAY
    # ----------------------------------------------

    pygame.display.flip()


# --------------------------------------------------
# EXIT
# --------------------------------------------------

pygame.quit()
sys.exit()
