import pygame

pygame.init()
info = pygame.display.Info()

#Размеры мира и экрана
WORLD_W, WORLD_H = 10000, 5000
WIDTH, HEIGHT = info.current_w, info.current_h

#Миникарта
MINIMAP_SCALE = 0.15
MINIMAP_WIDTH = int(WORLD_W * MINIMAP_SCALE)
MINIMAP_HEIGHT = int(WORLD_H * MINIMAP_SCALE)
MINIMAP_INTERVAL = 100  # мс

#Камера
ZOOM_SPEED = 0.15
MIN_ZOOM = 0.3
MAX_ZOOM = 3.0

# прочее
font = pygame.font.Font(None, 50)