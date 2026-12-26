import pygame
import os
from tile import Tile
from settings import tile_size, WIDTH, HEIGHT, world_map

pygame.init()

WHITE = (255, 255, 255)

def get_player_start_pos(world_map, tile_size):
        for row_index, row in enumerate(world_map):
            for col_index, cell in enumerate(row):
                if cell == "P":
                    return (col_index * tile_size, row_index * tile_size)
        return (0, 0)

class World:
    """
    QUI : Amr Jaddad
    Date : 20.05.2025
    Classe représentant le monde du jeu.
    Elle gère l'affichage des tuiles et le défilement du monde lorsque le joueur se déplace.
    Attributs :
    - world_data : données du monde (carte)
    - screen : écran de jeu
    - background_path : chemin de l'image de fond
    ...
    Méthodes :
    - __init__ : initialise le monde avec les données fournies
    - _setup_world : configure le monde en fonction des données
    - draw : dessine le monde sur l'écran
    ...
    """

    def __init__(self, world_data, screen, size, background_path="assets/img/background.jpg"):
        self.screen = screen
        self.world_data = world_data
        self._setup_world(world_data)
        self.world_shift = 0
        self.map = world_map
        self.current_x = 0
        map_width = len(self.map[0]) * tile_size
        map_height = len(self.map) * tile_size
        self.rect = pygame.Rect(0, 0, map_width, map_height)
        self.size = size
        self.camera_position = [0, 0]
        self.keyboard_move = [0, 0]
        self.gravity = 0.7

        try:
            self._background = pygame.image.load(background_path)
            self._background = pygame.transform.scale(self._background, (WIDTH, HEIGHT))
        except:
            self._background = pygame.Surface((WIDTH, HEIGHT))

    def _setup_world(self, layout):
        self.tiles = pygame.sprite.Group()
        for row_index, row in enumerate(layout):
            for col_index, cell in enumerate(row):
                x, y = col_index * tile_size, row_index * tile_size
                if cell == "X":
                    tile = Tile((x, y), tile_size)
                    self.tiles.add(tile)


    def draw(self):
        self.screen.blit(self._background, (0, 0))
        camera_x, camera_y = self.camera_position
        for tile in self.tiles:
            adjusted_position = (tile.rect.x - camera_x, tile.rect.y - camera_y)
            self.screen.blit(tile.image, adjusted_position)
        
    def get_camera_position(self):
        return self.camera_position
        

    def move_camera(self):
            move_x = self.keyboard_move[0]
            move_y = self.keyboard_move[1]
            mouse_x, mouse_y = pygame.mouse.get_pos()
            if mouse_x < 250 and mouse_y < 250:
                move_x += -3
                move_y += -3
            elif mouse_x < 250 and mouse_y > self.size[1] - 250:
                move_x += -3
                move_y += 3
            elif mouse_x > self.size[0] - 250 and mouse_y < 250:
                move_x += 3
                move_y += -3
            elif mouse_x > self.size[0] - 250 and mouse_y > self.size[1] - 250:
                move_x += 3
                move_y += 3
            max_camera_x = max(0, self.rect.width - self.size[0])
            max_camera_y = max(0, self.rect.height - self.size[1])
            self.camera_position[0] = self.clamp(self.camera_position[0] + move_x, 0, max_camera_x)
            self.camera_position[1] = self.clamp(self.camera_position[1] + move_y, 0, max_camera_y)
        
    def clamp(self, n, minn, maxn):
        return max(min(maxn, n), minn)
