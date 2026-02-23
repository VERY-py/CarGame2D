import pygame
from system.settings import MINIMAP_WIDTH, MINIMAP_HEIGHT, MINIMAP_SCALE

def minimap_window(pipe):
    pygame.init()
    screen = pygame.display.set_mode((MINIMAP_WIDTH, MINIMAP_HEIGHT))
    pygame.display.set_caption("Minimap")
    clock = pygame.time.Clock()

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        if pipe.poll():
            data = pipe.recv()
            if data == "QUIT":
                running = False
                continue
            obs_data, car_pos, view_rect = data

            screen.fill((30, 30, 30))
            for ox, oy, ow, oh in obs_data:
                pygame.draw.rect(screen, (200, 50, 50),
                                 (ox * MINIMAP_SCALE, oy * MINIMAP_SCALE,
                                  ow * MINIMAP_SCALE, oh * MINIMAP_SCALE))

            pygame.draw.circle(screen, (0, 200, 255),
                               (int(car_pos[0] * MINIMAP_SCALE), int(car_pos[1] * MINIMAP_SCALE)), 5)
            pygame.draw.rect(screen, (255, 255, 0), view_rect, 2)
            pygame.display.flip()

        clock.tick(60)

    pygame.quit()
