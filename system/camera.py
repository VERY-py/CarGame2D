import pygame
from system.settings import WIDTH, HEIGHT, WORLD_W, WORLD_H

class Camera:
    def __init__(self):
        self.x, self.y = 0, 0
        self.vel_x, self.vel_y = 0, 0
        self.accel = 2.5
        self.friction = 0.85
        self.zoom = 1.0
        self.target_zoom = 1.0
        self.follow = True

    def update(self, keys, car_rect, dt):
        if self.follow:
            target_x = car_rect.centerx - WIDTH / (2 * self.zoom)
            target_y = car_rect.centery - HEIGHT / (2 * self.zoom)
            self.x += (target_x - self.x) * 0.1
            self.y += (target_y - self.y) * 0.1
        else:
            if keys[pygame.K_LEFT]:
                self.vel_x -= self.accel * dt / self.zoom
            if keys[pygame.K_RIGHT]:
                self.vel_x += self.accel * dt / self.zoom
            if keys[pygame.K_UP]:
                self.vel_y -= self.accel * dt / self.zoom
            if keys[pygame.K_DOWN]:
                self.vel_y += self.accel * dt / self.zoom

            self.x += self.vel_x
            self.y += self.vel_y
            self.vel_x *= self.friction
            self.vel_y *= self.friction

        self.x = max(0, min(WORLD_W - WIDTH / self.zoom, self.x))
        self.y = max(0, min(WORLD_H - HEIGHT / self.zoom, self.y))

        self.zoom += (self.target_zoom - self.zoom) * 0.15

    def toggle_follow(self):
        self.follow = not self.follow
