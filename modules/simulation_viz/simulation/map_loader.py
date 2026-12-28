
import json

from constants import TILE_FLOOR, TILE_WALL, TILE_OBSTACLE


class MapLoader:

    def __init__(self, file_path):
        self.file_path = file_path
        self.map_data = None

    def load_map(self):

        # Read JSON file
        with open(self.file_path, "r") as file:
            data = json.load(file)

        # Check required properties
        required_keys = ["name", "rows", "cols", "tiles"]

        for key in required_keys:
            if key not in data:
                raise ValueError(
                    f"Missing required map property: {key}"
                )

        # Validate map name
        if not isinstance(data["name"], str) or not data["name"].strip():
            raise ValueError("Map name must be a non-empty string")

        rows = data["rows"]
        cols = data["cols"]
        tiles = data["tiles"]

        # Validate dimensions
        if not isinstance(rows, int) or isinstance(rows, bool) or rows <= 0:
            raise ValueError("Rows must be a positive integer")

        if not isinstance(cols, int) or isinstance(cols, bool) or cols <= 0:
            raise ValueError("Columns must be a positive integer")

        # Validate tile array
        if not isinstance(tiles, list):
            raise ValueError("Tiles must be a list")

        if len(tiles) != rows:
            raise ValueError(
                f"Expected {rows} rows, but found {len(tiles)}"
            )

        valid_tile_types = (
            TILE_FLOOR,
            TILE_WALL,
            TILE_OBSTACLE
        )

        for row_index, row in enumerate(tiles):

            if not isinstance(row, list):
                raise ValueError(
                    f"Row {row_index} must be a list"
                )

            if len(row) != cols:
                raise ValueError(
                    f"Row {row_index} must contain {cols} tiles"
                )

            for col_index, tile in enumerate(row):

                if not isinstance(tile, int) or isinstance(tile, bool):
                    raise ValueError(
                        f"Invalid tile at row {row_index}, "
                        f"column {col_index}"
                    )

                if tile not in valid_tile_types:
                    raise ValueError(
                        f"Unknown tile type {tile} at row {row_index}, "
                        f"column {col_index}"
                    )

        # Validate victims and fires
        victims = data.get("victims", [])
        fires = data.get("fires", [])

        if not isinstance(victims, list):
            raise ValueError("Victims must be a list")

        if not isinstance(fires, list):
            raise ValueError("Fires must be a list")

        occupied_positions = set()
        used_ids = set()

        def validate_entities(entities, entity_type):

            for entity in entities:

                if not isinstance(entity, dict):
                    raise ValueError(
                        f"Each {entity_type} must be an object"
                    )

                if not isinstance(entity.get("id"), str) or not entity["id"].strip():
                    raise ValueError(
                        f"Each {entity_type} must have a valid ID"
                    )

                if entity["id"] in used_ids:
                    raise ValueError(
                        f"Duplicate entity ID: {entity['id']}"
                    )

                used_ids.add(entity["id"])

                row = entity.get("row")
                col = entity.get("col")

                if (
                    not isinstance(row, int) or isinstance(row, bool)
                    or not isinstance(col, int) or isinstance(col, bool)
                ):
                    raise ValueError(
                        f"Invalid position for {entity_type}: {entity['id']}"
                    )

                if not (0 <= row < rows and 0 <= col < cols):
                    raise ValueError(
                        f"{entity_type} position outside map: {entity['id']}"
                    )

                if tiles[row][col] != TILE_FLOOR:
                    raise ValueError(
                        f"{entity_type} must be placed on a floor tile: "
                        f"{entity['id']}"
                    )

                position = (row, col)

                if position in occupied_positions:
                    raise ValueError(
                        f"Multiple entities occupy position {position}"
                    )

                occupied_positions.add(position)

        validate_entities(victims, "victim")
        validate_entities(fires, "fire")

        # Save validated map
        self.map_data = data

        print("Map validation successful!")
        print("Victims loaded:", len(victims))
        print("Fires loaded:", len(fires))

        return self.map_data
