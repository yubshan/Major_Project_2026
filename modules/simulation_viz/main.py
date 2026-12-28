
from pathlib import Path
import sys
import pygame
from simulation.visited_map import VisitedMap
from simulation.navigation_interface import NavigationInterface

from visualization.sensors import SensorArray
from simulation.map_loader import MapLoader
from config import *
from constants import *
from visualization.renderer import Renderer
from visualization.camera import Camera
from visualization.robot import Robot
from visualization.isometric import grid_to_screen
from simulation.obstacle_avoidance import ObstacleAvoidance


# Load map data
BASE_DIR = Path(__file__).resolve().parent
map_path = BASE_DIR / "assets" / "maps" / "level1.json"

map_loader = MapLoader(map_path)
map_data = map_loader.load_map()

print("Map loaded successfully!")
print("Map name:", map_data["name"])
print("Rows:", map_data["rows"])
print("Columns:", map_data["cols"])


# Initialize Pygame
pygame.init()

screen = pygame.display.set_mode(
    (SCREEN_WIDTH, SCREEN_HEIGHT)
)

pygame.display.set_caption(WINDOW_TITLE)

clock = pygame.time.Clock()

renderer = Renderer(screen)

camera = Camera(
    offset_x=600,
    offset_y=100,
    speed=400
)


# Initialize rescue robot
robot_image_path = BASE_DIR / "assets" / "robot" / "robot.png"

robot = Robot(
    robot_image_path,
    grid_row=1,
    grid_col=1
)
# Initialize visited tile tracking
visited_map = VisitedMap(
    map_data["rows"],
    map_data["cols"]
)

# Mark robot's starting position as visited
visited_map.mark_visited(
    robot.grid_row,
    robot.grid_col
)


# Initialize three ultrasonic sensors
sensor_array = SensorArray(max_distance=4.0)


# Initialize obstacle avoidance system
obstacle_avoidance = ObstacleAvoidance(safe_distance=1.0)
# Initialize navigation command interface
navigation_interface = NavigationInterface()

print("Starting position:", robot.grid_row, robot.grid_col)

robot.rotate(0)


running = True

# Main game loop
while running:

    dt = clock.tick(FPS) / 1000

    # Handle events
    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        elif event.type == pygame.KEYDOWN:

            if event.key == pygame.K_i:
                navigation_interface.submit_command("move_forward")

            elif event.key == pygame.K_j:
                navigation_interface.submit_command("turn_left")

            elif event.key == pygame.K_l:
                navigation_interface.submit_command("turn_right")

            elif event.key == pygame.K_k:
                navigation_interface.submit_command("stop")

            elif event.key == pygame.K_p:
              print("\n--- ROBOT STATE ---")
              print("Position:", navigation_interface.get_robot_position())
              print("Direction:", navigation_interface.get_robot_direction())
              print("Sensor Readings:", navigation_interface.get_sensor_readings())
             

    # Get keyboard input
    keys = pygame.key.get_pressed()

    # Camera movement using WASD
    camera.update(keys, dt)

    # Update robot smooth movement
    robot.update(dt)

    # Receive stop command immediately, even while moving
    command = None

    if not robot.is_moving:
        command = navigation_interface.get_next_command()

        if command == "stop":
            robot.forward_held = False

        elif command and not robot.is_moving:

            if command == "move_forward":
                robot.forward_held = True

            elif command == "turn_left":
                robot.turn_left()

            elif command == "turn_right":
                robot.turn_right()

        # Record visited position
        if not robot.is_moving:
            visited_map.mark_visited(
                robot.grid_row,
                robot.grid_col
            )

        # Update ultrasonic sensors
        sensor_readings = sensor_array.update(
            robot,
            map_data
        )

        # Share robot position and sensor readings
        navigation_interface.update_robot_state(
            robot,
            sensor_readings
        )

        # Automatic obstacle avoidance
        if robot.forward_held and not robot.is_moving:

            if obstacle_avoidance.should_stop(sensor_readings):

                print("Obstacle detected!")

                robot.forward_hHeld = False

                turn_direction = obstacle_avoidance.choose_turn(
                    sensor_readings
                )

                if turn_direction == "left":
                    print("Turning left!")
                    robot.turn_right()

                elif turn_direction == "right":
                    print("Turning right!")
                    robot.turn_left()

                elif turn_direction == "back":

                    if obstacle_avoidance.is_rear_clear(
                        robot,
                        map_data
                    ):
                        print("Turning around!")
                        robot.rotate(robot.angle + 180)

                    else:
                        print("All directions blocked!")

            else:
                robot.move_forward(map_data)

    # Clear previous frame to prevent map ghosting
    screen.fill((0, 0, 0))

    # Draw floor tiles and visited tiles
    for row in range(map_data["rows"]):
        for col in range(map_data["cols"]):

            if visited_map.is_visited(row, col):
                renderer.draw_visited_tile(row, col, camera)
            else:
                renderer.draw_tile(row, col, camera)

    # Prepare objects for depth sorting
    render_items = []

    for row in range(map_data["rows"]):
        for col in range(map_data["cols"]):

            tile_type = map_data["tiles"][row][col]

            if tile_type == TILE_WALL:
                render_items.append(
                    (row + col, "wall", row, col)
                )

            elif tile_type == TILE_OBSTACLE:
                render_items.append(
                    (row + col, "obstacle", row, col)
                )

    # Add fires to depth sorting
    for fire in map_data.get("fires", []):

     if fire.get("active", True):
        render_items.append(
            (fire["row"] + fire["col"], "fire",
             fire["row"], fire["col"])
        )  
    # Add victims to depth sorting
    for victim in map_data.get("victims", []):

     if not victim.get("rescued", False):
        render_items.append(
            (victim["row"] + victim["col"], "victim",
             victim["row"], victim["col"])
        )              

    # Add robot to depth sorting
    render_items.append(
        (robot.x + robot.y, "robot", None, None)
    )

    # Sort objects from back to front
    render_items.sort(key=lambda item: item[0])

    # Draw objects in sorted order
    for depth, item_type, row, col in render_items:

        if item_type == "wall":
            renderer.draw_wall(row, col, camera)

        elif item_type == "obstacle":
            renderer.draw_obstacle(row, col, camera)

        elif item_type == "robot":
            robot.draw(screen, camera, grid_to_screen)
        elif item_type == "fire":
         renderer.draw_fire(row, col, camera)  
        elif item_type == "victim":
         renderer.draw_victim(row, col, camera)  

    # Draw ultrasonic sensor rays
    sensor_array.draw(
        screen,
        robot,
        camera,
        grid_to_screen
    )

    # Robot direction and obstacle detection panel
    font = pygame.font.SysFont(None, 26)

    # Get robot facing direction
    directions = {
        0: ("Front", (1, 0)),
        90: ("Left", (0, -1)),
        180: ("Back", (-1, 0)),
        270: ("Right", (0, 1))
    }

    direction_name, (row_change, col_change) = directions[robot.angle]

    # Calculate tile in front of robot
    front_row = robot.grid_row + row_change
    front_col = robot.grid_col + col_change

    # Detect what is in front
    if not (
        0 <= front_row < map_data["rows"]
        and 0 <= front_col < map_data["cols"]
    ):

        obstacle_status = "Outside map"

    else:

        front_tile = map_data["tiles"][front_row][front_col]

        if front_tile == TILE_WALL:
            obstacle_status = "Wall detected"

        elif front_tile == TILE_OBSTACLE:
            obstacle_status = "Obstacle detected"

        else:
            obstacle_status = "Path clear"

    # Draw status panel
    panel = pygame.Rect(
        SCREEN_WIDTH - 270,
        60,
        250,
        215
    )

    pygame.draw.rect(
        screen,
        (35, 40, 50),
        panel,
        border_radius=10
    )

    pygame.draw.rect(
        screen,
        (180, 180, 180),
        panel,
        2,
        border_radius=10
    )

    # Panel title
    title = font.render(
        "ROBOT STATUS",
        True,
        (255, 255, 255)
    )

    screen.blit(
        title,
        (panel.x + 15, panel.y + 10)
    )

    # Ultrasonic sensor readings
    sensor_names = {
        "front": "Front",
        "front_left": "Front-Left",
        "front_right": "Front-Right"
    }

    sensor_y = panel.y + 130

    for sensor_name, display_name in sensor_names.items():

        reading = sensor_readings[sensor_name]

        if reading["status"] == "Clear":
            color = (50, 220, 100)

        elif reading["status"] == "Outside map":
            color = (150, 150, 150)

        else:
            color = (255, 70, 70)

        sensor_text = font.render(
            f"{display_name}: {reading['distance']:.1f} tiles",
            True,
            color
        )

        screen.blit(
            sensor_text,
            (panel.x + 15, sensor_y)
        )

        sensor_y += 25

    # Direction
    direction_text = font.render(
        f"Facing: {direction_name}",
        True,
        (100, 220, 255)
    )

    screen.blit(
        direction_text,
        (panel.x + 15, panel.y + 40)
    )

    # Visual direction arrow
    arrow_positions = {
        0: "DOWN",
        90: "LEFT",
        180: "UP",
        270: "RIGHT"
    }

    arrow_symbols = {
        "DOWN": "v",
        "LEFT": "<",
        "UP": "^",
        "RIGHT": ">"
    }

    arrow_font = pygame.font.SysFont(None, 42)

    arrow_text = arrow_font.render(
        arrow_symbols[arrow_positions[robot.angle]],
        True,
        (100, 220, 255)
    )

    screen.blit(
        arrow_text,
        (panel.right - 45, panel.y + 32)
    )

    # Obstacle detection indicator
    if obstacle_status == "Path clear":
        indicator_color = (50, 220, 100)

    elif obstacle_status == "Outside map":
        indicator_color = (150, 150, 150)

    else:
        indicator_color = (255, 70, 70)

    # Draw detection light
    pygame.draw.circle(
        screen,
        indicator_color,
        (panel.right - 30, panel.y + 85),
        9
    )

    # Draw obstacle information
    obstacle_text = font.render(
        obstacle_status,
        True,
        indicator_color
    )

    screen.blit(
        obstacle_text,
        (panel.x + 15, panel.y + 75)
    )

    # Robot grid position
    position_text = font.render(
        f"Position: ({robot.grid_row}, {robot.grid_col})",
        True,
        (255, 255, 255)
    )

    screen.blit(
        position_text,
        (panel.x + 15, panel.y + 100)
    )

    # print(
    #     "Visited tiles:",
    #     visited_map.get_visited_count(),
    #     "| Unvisited tiles:",
    #     visited_map.get_unvisited_count()
    # )

    # Update display
    pygame.display.flip()


pygame.quit()
sys.exit()
