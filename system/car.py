import pygame
from system.settings import WORLD_W, WORLD_H

class Car:
    def __init__(self, x, y):
        self.image_original = pygame.Surface((60, 30), pygame.SRCALPHA)
        self.image_original.fill((50, 150, 255))
        pygame.draw.rect(self.image_original, (220, 220, 220), (45, 7, 10, 16))
        self.damage_layer = pygame.Surface(self.image_original.get_size(), pygame.SRCALPHA)
        self.rect = self.image_original.get_rect(center=(x, y))
        self.angle = 0
        self.speed = 0
        self.acceleration = 0.2
        self.friction = 0.96
        self.max_speed = 8
        self.rotation_speed = 3.0

    def update(self, keys, obstacles):
        direction = 1 if self.speed > 0 else -1

        if keys[pygame.K_w]:
            self.speed = min(self.max_speed, self.speed + self.acceleration)
        elif keys[pygame.K_s]:
            self.speed = max(-self.max_speed / 2, self.speed - self.acceleration)
        else:
            self.speed *= self.friction

        if keys[pygame.K_LSHIFT]:
            self.max_speed = 16
        elif keys[pygame.K_q]:
            self.max_speed = 3
        elif keys[pygame.K_e]:
            self.max_speed = 8

        rotate = 0
        if abs(self.speed) > 0.1:
            if keys[pygame.K_a]:
                rotate = self.rotation_speed * (abs(self.speed) / self.max_speed) * direction
            elif keys[pygame.K_d]:
                rotate = -self.rotation_speed * (abs(self.speed) / self.max_speed) * direction

        if rotate:
            test_angle = self.angle + rotate
            test_img = pygame.transform.rotate(self.image_original, test_angle)
            test_rect = test_img.get_rect(center=self.rect.center)
            test_mask = pygame.mask.from_surface(test_img)
            if not self.check_collision(test_rect, test_mask, obstacles):
                self.angle = test_angle

        move_v = pygame.Vector2(self.speed, 0).rotate(-self.angle)
        self.rect.x += move_v.x
        self.rect.y += move_v.y

        test_rotated = pygame.transform.rotate(self.image_original, self.angle)
        test_mask = pygame.mask.from_surface(test_rotated)
        test_rect = test_rotated.get_rect(center=self.rect.center)

        if self.check_collision(test_rect, test_mask, obstacles):
            self.rect.x -= move_v.x
            self.rect.y -= move_v.y
            self.speed *= -0.3

        self.rect.clamp_ip(pygame.Rect(0, 0, WORLD_W, WORLD_H))

    def check_collision(self, world_rect, mask, objs):
        for obs in objs:
            offset = (obs["rect"].x - world_rect.x, obs["rect"].y - world_rect.y)
            hit_point = mask.overlap(obs["mask"], offset)
            if hit_point:

                world_hit_x = world_rect.x + hit_point[0]
                world_hit_y = world_rect.y + hit_point[1]

                rel_x = world_hit_x - self.rect.centerx
                rel_y = world_hit_y - self.rect.centery

                rel_vec = pygame.Vector2(rel_x, rel_y).rotate(self.angle)

                local_x = self.image_original.get_width() // 2 + rel_vec.x
                local_y = self.image_original.get_height() // 2 + rel_vec.y

                if 0 <= local_x < self.damage_layer.get_width() and 0 <= local_y < self.damage_layer.get_height():
                    pygame.draw.circle(self.damage_layer, (0, 0, 0), (int(local_x), int(local_y)), 2)

                return True
        return False

    def draw(self, screen, cam_x, cam_y, zoom):
        combined = self.image_original.copy()
        combined.blit(self.damage_layer, (0, 0))

        scaled_car = pygame.transform.scale(combined,
                                            (int(combined.get_width() * zoom),
                                             int(combined.get_height() * zoom)))
        rotated = pygame.transform.rotate(scaled_car, self.angle)
        new_rect = rotated.get_rect(center=((self.rect.centerx - cam_x) * zoom,
                                            (self.rect.centery - cam_y) * zoom))
        screen.blit(rotated, new_rect.topleft)