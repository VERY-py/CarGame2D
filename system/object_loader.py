import pygame
import os

def load_objects(folder, positions, collidable=True):
    objs = []
    for fname in os.listdir(folder):
        if fname.endswith(".png") and fname in positions:
            image = pygame.image.load(os.path.join(folder, fname)).convert_alpha()
            rect = image.get_rect(topleft=positions[fname])
            obj = {
                "surf": image,
                "rect": rect,
                "scaled": {},
            }
            if collidable:
                obj["mask"] = pygame.mask.from_surface(image)
            objs.append(obj)
    return objs

def draw_objects(screen, objects, cam_x, cam_y, zoom, screen_rect):
    for obj in objects:
        if obj["rect"].colliderect(screen_rect):
            zoom_key = round(zoom, 2)
            if zoom_key not in obj["scaled"]:
                obj["scaled"][zoom_key] = pygame.transform.scale(
                    obj["surf"],
                    (int(obj["rect"].width * zoom), int(obj["rect"].height * zoom))
                )
            scaled = obj["scaled"][zoom_key]
            screen.blit(
                scaled,
                ((obj["rect"].x - cam_x) * zoom, (obj["rect"].y - cam_y) * zoom)
            )
