import multiprocessing

from system.car import Car
from system.camera import Camera
from system.object_loader import load_objects, draw_objects
from system.minimap import minimap_window
from system.settings import *

def show_loading(screen, frames, clock):
    index = 0
    timer = 0
    frame_time = 100  # миллисекунд между кадрами
    text = font.render("Загрузка...", True, (255, 255, 255))

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                exit()

        screen.fill((0, 0, 0))
        screen.blit(frames[index], ((WIDTH - frames[index].get_width()) // 2,
                                    (HEIGHT - frames[index].get_height()) // 2))
        screen.blit(text, (WIDTH // 2 - text.get_width() // 2, HEIGHT - 100))
        pygame.display.flip()

        dt = clock.tick(60)
        timer += dt
        if timer >= frame_time:
            timer = 0
            index = (index + 1) % len(frames)

        yield


def zab():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.NOFRAME)
    pygame.display.set_caption("Car Car Car")
    clock = pygame.time.Clock()

    loading_frames = []
    for i in range(1, 6):
        img = pygame.image.load(f"assets/loading/frame{i}.png").convert_alpha()
        loading_frames.append(img)

    loading_anim = show_loading(screen, loading_frames, clock)

    def animate_during(load_func):
        while True:
            try:
                next(loading_anim)
            except StopIteration:
                break
            try:
                return load_func()
            except:
                continue

    object_positions = {"gMap3.png": (0, 0)}
    bg_positions = {"gMap3dec.png": (0, 0)}

    def load_obstacles():
        return load_objects("assets/objects", object_positions)

    def load_background():
        return load_objects("assets/bg", bg_positions, collidable=False)

    # Анимируем пока грузим
    for _ in range(30): next(loading_anim)  # предварительная анимация

    obstacles = animate_during(load_obstacles)
    for _ in range(15): next(loading_anim)

    background = animate_during(load_background)
    for _ in range(10): next(loading_anim)

    object_positions = {"gMap3.png": (0, 0)}
    bg_positions = {"gMap3dec.png": (0, 0)}
    obstacles = load_objects("assets/objects", object_positions)
    background = load_objects("assets/bg", bg_positions, collidable=False)

    car = Car(800, 600)
    camera = Camera()

    parent_conn, child_conn = multiprocessing.Pipe()
    minimap_proc = multiprocessing.Process(target=minimap_window, args=(child_conn,))
    minimap_proc.start()

    run = True
    last_minimap_update = 0

    while run:
        dt = clock.tick_busy_loop(60) / 16
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                run = False

        keys = pygame.key.get_pressed()
        if keys[pygame.K_ESCAPE]:
            run = False
        if keys[pygame.K_SPACE]:
            camera.toggle_follow()
            pygame.time.wait(200)
        if keys[pygame.K_m]:
            run = False
            parent_conn.send("QUIT")
            minimap_proc.join()
            menu()
        if keys[pygame.K_v]:
            timer = True

        car.update(keys, obstacles)
        camera.update(keys, car.rect, dt)

        screen.fill((60, 60, 60))
        view_rect = pygame.Rect(camera.x, camera.y, WIDTH / camera.zoom, HEIGHT / camera.zoom)
        draw_objects(screen, background, camera.x, camera.y, camera.zoom, view_rect)
        draw_objects(screen, obstacles, camera.x, camera.y, camera.zoom, view_rect)
        car.draw(screen, camera.x, camera.y, camera.zoom)

        now = pygame.time.get_ticks()
        if now - last_minimap_update > MINIMAP_INTERVAL:
            obs_data = [(o["rect"].x, o["rect"].y, o["rect"].width, o["rect"].height) for o in obstacles]
            view_rect_scaled = pygame.Rect(camera.x * MINIMAP_SCALE, camera.y * MINIMAP_SCALE,
                                           WIDTH / camera.zoom * MINIMAP_SCALE, HEIGHT / camera.zoom * MINIMAP_SCALE)
            parent_conn.send((obs_data, car.rect.center, view_rect_scaled))
            last_minimap_update = now

        pygame.display.flip()

    parent_conn.send("QUIT")
    minimap_proc.join()
    pygame.quit()

def menu():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.NOFRAME)
    pygame.display.set_caption("Menu")
    clock = pygame.time.Clock()

    font = pygame.font.Font(None, 45)
    start_btn = pygame.Rect(((WIDTH // 2) - 50), ((HEIGHT // 2) - 20), 100, 40)
    runM = True

    while runM:
        dt = clock.tick_busy_loop(60) / 16
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                runM = False
            if event.type == pygame.MOUSEBUTTONDOWN:
                mx, my = pygame.mouse.get_pos()
                if start_btn.collidepoint(mx, my):
                    runM = False
                    zab()
        keys = pygame.key.get_pressed()
        if keys[pygame.K_ESCAPE]:
            runM = False
        if keys[pygame.K_RETURN]:
            runM = False
            zab()

        screen.fill((60, 60, 60))
        pygame.draw.rect(screen, (60, 255, 60), (((WIDTH // 2) - 50), ((HEIGHT // 2) - 20), 100, 40))
        txt = font.render("START", True, (200, 0, 255))
        screen.blit(txt, (((WIDTH // 2) - 50), ((HEIGHT // 2) - 20) + 5))
        pygame.display.flip()
    pygame.quit()

if __name__ == '__main__':
    menu()