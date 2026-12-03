import pygame
import math

# Инициализация Pygame
pygame.init()

# Настройки окна
WIDTH, HEIGHT = 1000, 600
GROUND_Y = HEIGHT - 60
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Physics Simulator: Projectile Motion")
clock = pygame.time.Clock()
font = pygame.font.SysFont("consolas", 18)

# Цвета
BG_COLOR = (20, 24, 34)
GROUND_COLOR = (60, 180, 110)
BALL_COLOR = (255, 100, 90)
TRAIL_COLOR = (100, 180, 255)
TEXT_COLOR = (230, 235, 245)
AIM_COLOR = (255, 210, 80)

# Планеты и ускорение свободного падения g (м/с²)
PLANETS = {
    "1": ("Земля", 9.81),
    "2": ("Луна", 1.62),
    "3": ("Марс", 3.71),
}
current_planet = "1"
planet_name, G = PLANETS[current_planet]

# Физические параметры (масштаб: 1 метр = 5 пикселей)
SCALE = 5.0

angle_deg = 45.0     # Угол броска (градусы)
v0 = 55.0            # Начальная скорость (м/с)
start_x = 80         # Начальная позиция X (пиксели)
start_y = GROUND_Y   # Начальная позиция Y (пиксели)

# Состояние полёта
launched = False
t = 0.0
ball_x, ball_y = start_x, start_y
trail = []
max_height_m = 0.0
distance_m = 0.0


def reset_simulation():
    global launched, t, ball_x, ball_y, trail, max_height_m, distance_m
    launched = False
    t = 0.0
    ball_x, ball_y = start_x, start_y
    trail = []
    max_height_m = 0.0
    distance_m = 0.0


running = True
while running:
    dt = clock.tick(60) / 1000.0  # Шаг времени в секундах

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE and not launched:
                launched = True
                t = 0.0
                trail = [(start_x, start_y)]
            elif event.key == pygame.K_r:
                reset_simulation()
            elif event.unicode in PLANETS:
                current_planet = event.unicode
                planet_name, G = PLANETS[current_planet]
                reset_simulation()

    # Управление параметрами до запуска
    keys = pygame.key.get_pressed()
    if not launched:
        if keys[pygame.K_UP] and angle_deg < 85:
            angle_deg += 40 * dt
        if keys[pygame.K_DOWN] and angle_deg > 5:
            angle_deg -= 40 * dt
        if keys[pygame.K_RIGHT] and v0 < 120:
            v0 += 35 * dt
        if keys[pygame.K_LEFT] and v0 > 10:
            v0 -= 35 * dt

    # Расчёт координат во время полёта
    if launched:
        t += dt
        angle_rad = math.radians(angle_deg)
        vx = v0 * math.cos(angle_rad)
        vy = v0 * math.sin(angle_rad)

        # Координаты в метрах
        x_m = vx * t
        y_m = vy * t - 0.5 * G * (t ** 2)

        if y_m >= 0:
            distance_m = x_m
            if y_m > max_height_m:
                max_height_m = y_m

            ball_x = start_x + x_m * SCALE
            ball_y = start_y - y_m * SCALE
            trail.append((int(ball_x), int(ball_y)))
        else:
            # Снаряд коснулся земли
            launched = False
            ball_y = GROUND_Y

    # Отрисовка
    screen.fill(BG_COLOR)

    # Земля
    pygame.draw.rect(screen, GROUND_COLOR, (0, GROUND_Y, WIDTH, HEIGHT - GROUND_Y))

    # Линия прицеливания (до запуска)
    if not launched and t == 0:
        angle_rad = math.radians(angle_deg)
        aim_len = v0 * 1.8
        end_x = start_x + aim_len * math.cos(angle_rad)
        end_y = start_y - aim_len * math.sin(angle_rad)
        pygame.draw.line(screen, AIM_COLOR, (start_x, start_y), (end_x, end_y), 3)

    # Траектория
    if len(trail) > 1:
        pygame.draw.lines(screen, TRAIL_COLOR, False, trail, 2)

    # Снаряд
    pygame.draw.circle(screen, BALL_COLOR, (int(ball_x), int(ball_y)), 10)

    # Панель телеметрии
    info_lines = [
        f"Планета [1-3]: {planet_name} (g = {G} м/с²)",
        f"Угол (UP/DOWN): {angle_deg:.1f}° | Скорость v0 (LEFT/RIGHT): {v0:.1f} м/с",
        f"Время: {t:.2f} с | Дальность: {distance_m:.1f} м | Макс. высота: {max_height_m:.1f} м",
        "SPACE — запуск | R — сброс | 1/2/3 — планета",
    ]
    for i, line in enumerate(info_lines):
        surf = font.render(line, True, TEXT_COLOR)
        screen.blit(surf, (20, 20 + i * 26))

    pygame.display.flip()

pygame.quit()
