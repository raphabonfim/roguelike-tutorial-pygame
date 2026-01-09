import pygame
import random

pygame.init()

screen_width, screen_height = 600, 400
screen = pygame.display.set_mode((screen_width, screen_height))
tilemap = pygame.image.load("assets/dejavu10x10_gs_tc.png")

TILESIZE = 10
ROOM_SIZE_MIN, ROOM_SIZE_MAX = 4, 10

spr_dict = {
    "player": pygame.Rect(1, 10, 10, 10),
    "wall": pygame.Rect(30, 0, 10, 10),
    "floor": pygame.Rect(140, 0, 10, 10),
}


# Classes =============================================
class Entity:
    def __init__(self, x, y, sprite):
        self.x = x
        self.y = y
        self.sprite = sprite

    def move(self, dx, dy):
        self.x += dx
        self.y += dy


class GameMap:
    def __init__(self, grid_width: int, grid_height: int, tile_size: int):
        self.width = grid_width
        self.height = grid_height
        self.tile_size = tile_size

        self.map_data = []
        self.generate_map()
        self.generate_rooms(ROOM_SIZE_MIN, ROOM_SIZE_MAX)

    def generate_map(self):
        wall_type = TileFactory.get_tile_type("#", spr_dict["wall"], False, False)
        self.map_data = [
            [wall_type for _ in range(self.height)] for _ in range(self.width)
        ]
        return self.map_data

    def display_map(self):
        # for row in range(self.height):
        #     for col in range(self.width):
        #         if self.map_data[col][row] == "#":
        #             screen.blit(
        #                 tilemap, (col * TILESIZE, row * TILESIZE), spr_dict["wall"]
        #             )
        #         elif self.map_data[col][row] == ".":
        #             screen.blit(
        #                 tilemap, (col * TILESIZE, row * TILESIZE), spr_dict["floor"]
        #             )
        for row in range(self.height):
            for col in range(self.width):
                tile = self.map_data[col][row]
                tile.draw(screen, col * TILESIZE, row * TILESIZE)

    def carve_room(self, room_rect):
        floor_type = TileFactory.get_tile_type(".", spr_dict["floor"], True, True)
        for row in range(room_rect.y + 1, room_rect.bottom):
            for col in range(room_rect.x + 1, room_rect.right):
                if (
                    0 <= col < self.width and 0 <= row < self.height
                ):  # rule to not go out of bounds
                    # self.map_data[col][row] = "."
                    self.map_data[col][row] = floor_type

    def carve_h_corridor(self, x1, x2, y):
        floor_type = TileFactory.get_tile_type(".", spr_dict["floor"], True, True)
        for x in range(
            min(x1, x2), max(x1, x2) + 1
        ):  # range is from the lower x to the higher x
            # self.map_data[x][y] = "."
            self.map_data[x][y] = floor_type

    def carve_y_corridor(self, y1, y2, x):
        floor_type = TileFactory.get_tile_type(".", spr_dict["floor"], True, True)
        for y in range(
            min(y1, y2), max(y1, y2) + 1
        ):  # range is from the lower y to the higher y
            # self.map_data[x][y] = "."
            self.map_data[x][y] = floor_type

    def generate_rooms(self, min_size, max_size):
        self.min_size = min_size
        self.max_size = max_size

        rooms = []
        max_rooms = 40

        for room in range(max_rooms):
            room_width = random.randint(min_size, max_size)
            room_height = random.randint(min_size, max_size)

            room_x = random.randint(1, self.width - room_width - 1)
            room_y = random.randint(1, self.height - room_height - 1)

            current_room = pygame.Rect(room_x, room_y, room_width, room_height)

            overlap = False
            for new_room in rooms:
                if current_room.colliderect(new_room):
                    overlap = True
                    break

            if not overlap:
                self.carve_room(current_room)

                (current_room_x, current_room_y) = (
                    current_room.center
                )  # store first room data to connect later

                if len(rooms) == 0:  # place player at the center of first room carved
                    x, y = current_room.center
                    self.start_x = x * TILESIZE
                    self.start_y = y * TILESIZE
                else:  # not first room
                    previous_room_x, previous_room_y = rooms[
                        -1
                    ].center  # store second room data to connect later
                    if (
                        random.randint(0, 1) == 1
                    ):  # flip to connect h then y or otherwise
                        self.carve_h_corridor(
                            previous_room_x, current_room_x, previous_room_y
                        )
                        self.carve_y_corridor(
                            previous_room_y, current_room_y, current_room_x
                        )
                    else:
                        self.carve_y_corridor(
                            previous_room_y, current_room_y, previous_room_x
                        )
                        self.carve_h_corridor(
                            previous_room_x, current_room_x, current_room_y
                        )

                rooms.append(current_room)

                # todo: place the player in the first room


class TileType:
    def __init__(self, glyph, sprite, walkable: bool, transparent: bool):
        self.glyph = glyph
        self.sprite = sprite
        self.walkable = walkable
        self.transparent = transparent

    def draw(self, surface, x, y):
        surface.blit(tilemap, (x, y), self.sprite)


class Tile:
    def __init__(self, x, y, tile_type: TileType):
        self.x = x
        self.y = y
        self.tile_type = tile_type


class TileFactory:
    _tile_types = {}

    @classmethod
    def get_tile_type(cls, glyph, sprite, walkable: bool, transparent: bool):
        sprite_tuple = (
            sprite.x,
            sprite.y,
            sprite.width,
            sprite.height,
        )  # in python a dictionary key must be immutable but pygame.Rect is mutable so we convert it to a tuple
        key = (glyph, sprite_tuple, walkable, transparent)
        if key not in cls._tile_types:
            cls._tile_types[key] = TileType(glyph, sprite, walkable, transparent)
        return cls._tile_types[key]


# example usage:
factory = TileFactory()
floor_tile_type = factory.get_tile_type(".", spr_dict["floor"], True, True)
wall_tile_type = factory.get_tile_type("#", spr_dict["wall"], False, False)

factory = TileFactory()

map = GameMap(int(screen_width / TILESIZE), int(screen_height / TILESIZE), 10)
print(map.start_x, map.start_y)

player = Entity(map.start_x, map.start_y, spr_dict["player"])

running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_LEFT:
                player.move(-TILESIZE, 0)  # Move left on screen
            elif event.key == pygame.K_RIGHT:
                player.move(TILESIZE, 0)  # Move right on screen
            elif event.key == pygame.K_UP:
                player.move(0, -TILESIZE)  # Move up on screen
            elif event.key == pygame.K_DOWN:
                player.move(0, TILESIZE)  # Move down on screen

    # screen.fill((20, 20, 150))
    map.display_map()

    screen.blit(tilemap, (player.x, player.y), player.sprite)

    pygame.display.flip()

pygame.quit()
