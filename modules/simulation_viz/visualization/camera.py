
import pygame


class Camera:

    def __init__(
        self,
        screen_width=1200,
        screen_height=800,
        map_rows=50,
        map_cols=50,
        speed=600
    ):

        self.screen_width = screen_width
        self.screen_height = screen_height

        self.speed = speed

        # Center of the isometric map in world coordinates
        self.world_center_x = (
            (map_cols - map_rows) * 64 / 4
        )

        self.world_center_y = (
            (map_cols + map_rows - 2) * 32 / 4
        )

        # Initial zoom: fit the complete map
        self.zoom = 0.34

        # Camera panning
        self.pan_x = 0
        self.pan_y = 0

        self.min_zoom = 0.15
        self.max_zoom = 1.5

    # Convert world coordinates into screen coordinates
    def apply(self, x, y):

        screen_x = (
            (x - self.world_center_x) * self.zoom
            + self.screen_width / 2
            + self.pan_x
        )

        screen_y = (
            (y - self.world_center_y) * self.zoom
            + self.screen_height / 2
            + self.pan_y
        )

        return int(screen_x), int(screen_y)

    # Scale object dimensions consistently
    def scale(self, value):

        return max(1, int(value * self.zoom))

    # Zoom while keeping the mouse position fixed
    def zoom_at(self, mouse_position, factor):

        mouse_x, mouse_y = mouse_position

        old_zoom = self.zoom

        new_zoom = max(
            self.min_zoom,
            min(self.max_zoom, old_zoom * factor)
        )

        if new_zoom == old_zoom:
            return

        world_x = (
            (mouse_x - self.screen_width / 2 - self.pan_x)
            / old_zoom
            + self.world_center_x
        )

        world_y = (
            (mouse_y - self.screen_height / 2 - self.pan_y)
            / old_zoom
            + self.world_center_y
        )

        self.zoom = new_zoom

        self.pan_x = (
            mouse_x
            - self.screen_width / 2
            - (world_x - self.world_center_x) * self.zoom
        )

        self.pan_y = (
            mouse_y
            - self.screen_height / 2
            - (world_y - self.world_center_y) * self.zoom
        )

    # Move camera using WASD
    def update(self, keys, dt):

        movement = self.speed * dt

        if keys[pygame.K_a]:
            self.pan_x += movement

        if keys[pygame.K_d]:
            self.pan_x -= movement

        if keys[pygame.K_w]:
            self.pan_y += movement

        if keys[pygame.K_s]:
            self.pan_y -= movement
