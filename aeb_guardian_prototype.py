
import pygame
import random
from datetime import datetime

# Simple AEB-Guardian Prototype - Demonstrates HAZOP safety requirements
pygame.init()

SCREEN_WIDTH = 900
SCREEN_HEIGHT = 600
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("AEB-Guardian Prototype")
clock = pygame.time.Clock()

# Colors
BLACK, WHITE, GREEN, RED, YELLOW, ORANGE, GRAY = (0,0,0), (255,255,255), (0,255,0), (255,0,0), (255,255,0), (255,165,0), (128,128,128)

font = pygame.font.Font(None, 24)
big_font = pygame.font.Font(None, 36)

# System state
camera_ok = radar_ok = lidar_ok = True
system_state = "OPERATIONAL"
brake_on = False
obstacles = []
log_messages = []

# Car and zones
car_x, car_y = 350, 500
WARNING_DIST, BRAKE_DIST = 150, 80

def log(message):
    """SR-06: Event logging"""
    time_stamp = datetime.now().strftime("%H:%M:%S")
    entry = f"[{time_stamp}] {message}"
    log_messages.append(entry)
    if len(log_messages) > 6:
        log_messages.pop(0)

    with open("aeb_log.txt", "a") as f:
        f.write(entry + "\n")
    print(entry)

def sensor_count():
    """Count working sensors"""
    return sum([camera_ok, radar_ok, lidar_ok])

def detect_and_decide():
    """Main AEB logic - SR-01: Sensor fusion, SR-03: Fail-safe"""
    global system_state, brake_on

    # SR-03: Fail-safe if less than 2 sensors
    if sensor_count() < 2:
        if system_state != "FAIL_SAFE":
            system_state = "FAIL_SAFE"
            brake_on = False
            log("FAIL-SAFE MODE - Insufficient sensors")
        return

    # Check for obstacles
    closest_dist = 999
    obstacle_confirmed = False

    for obs in obstacles:
        distance = car_y - obs[1] - 30
        if distance > 0:
            # SR-01: Sensor fusion - simulate multiple sensors detecting
            detections = 0
            if camera_ok and random.random() > 0.1:
                detections += 1
            if radar_ok and random.random() > 0.05:
                detections += 1  
            if lidar_ok and random.random() > 0.02:
                detections += 1

            # Need 2+ sensors to confirm obstacle
            if detections >= 2:
                obstacle_confirmed = True
                closest_dist = min(closest_dist, distance)
                if not brake_on and distance < BRAKE_DIST:  # Only log once
                    log(f"OBSTACLE DETECTED - Distance: {distance}px - Confirmed by {detections} sensors")

    # Decision logic
    if obstacle_confirmed:
        if closest_dist < BRAKE_DIST:
            if not brake_on:
                brake_on = True
                log(f"EMERGENCY BRAKE ON - Distance: {closest_dist}px")
            system_state = "EMERGENCY_BRAKE"
        elif closest_dist < WARNING_DIST:
            if brake_on:
                brake_on = False
                log("BRAKE OFF - Moved to warning zone")
            system_state = "WARNING"
    else:
        if brake_on:
            brake_on = False
            log("BRAKE OFF - No confirmed obstacles")
        system_state = "OPERATIONAL"

def draw_everything():
    screen.fill(BLACK)

    # Road
    pygame.draw.rect(screen, GRAY, (250, 0, 300, SCREEN_HEIGHT))

    # Detection zones
    pygame.draw.line(screen, ORANGE, (250, car_y - WARNING_DIST), (550, car_y - WARNING_DIST), 2)
    pygame.draw.line(screen, RED, (250, car_y - BRAKE_DIST), (550, car_y - BRAKE_DIST), 3)

    # Car (color shows state)
    colors = {"OPERATIONAL": GREEN, "WARNING": ORANGE, "EMERGENCY_BRAKE": RED, "FAIL_SAFE": YELLOW}
    pygame.draw.rect(screen, colors[system_state], (car_x, car_y, 60, 40))

    # Brake lights
    if brake_on:
        pygame.draw.rect(screen, RED, (car_x + 5, car_y + 35, 10, 5))
        pygame.draw.rect(screen, RED, (car_x + 45, car_y + 35, 10, 5))

    # Obstacles
    for obs in obstacles:
        pygame.draw.rect(screen, RED, (obs[0], obs[1], 50, 30))

    # Debug: Show obstacle count
    screen.blit(font.render(f"Obstacles: {len(obstacles)}", True, WHITE), (10, 350))

    # UI
    y = 10
    screen.blit(big_font.render("AEB-Guardian Demo", True, WHITE), (10, y))
    y += 40

    # Sensors
    sensors = [("Camera", camera_ok), ("Radar", radar_ok), ("LiDAR", lidar_ok)]
    for name, ok in sensors:
        color = GREEN if ok else RED
        screen.blit(font.render(f"{name}: {'OK' if ok else 'FAIL'}", True, color), (10, y))
        y += 20

    # Key requirement display
    count = sensor_count()
    color = GREEN if count >= 2 else RED
    screen.blit(font.render(f"Sensors: {count}/3 (Need 2+)", True, color), (10, y + 10))

    # Controls
    controls = ["SPACE-Spawn obstacle", "C-Camera", "R-Radar", "L-LiDAR", "X-Fix all"]
    y = 200
    for ctrl in controls:
        screen.blit(font.render(ctrl, True, WHITE), (10, y))
        y += 18

    # Event log
    screen.blit(font.render("Event Log:", True, WHITE), (600, 10))
    for i, msg in enumerate(log_messages):
        screen.blit(font.render(msg[:40], True, WHITE), (600, 35 + i * 18))

    # Big status
    status_msgs = {
        "FAIL_SAFE": "SYSTEM DISABLED - FAIL-SAFE MODE",
        "EMERGENCY_BRAKE": "EMERGENCY BRAKING!",
        "WARNING": "WARNING: Obstacle Detected", 
        "OPERATIONAL": "System Operational"
    }
    bg_colors = {"FAIL_SAFE": (100,100,0), "EMERGENCY_BRAKE": (100,0,0), "WARNING": (100,50,0), "OPERATIONAL": (0,100,0)}

    pygame.draw.rect(screen, bg_colors[system_state], (0, SCREEN_HEIGHT-40, SCREEN_WIDTH, 40))
    text = big_font.render(status_msgs[system_state], True, WHITE)
    rect = text.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT-20))
    screen.blit(text, rect)

def main():
    global camera_ok, radar_ok, lidar_ok

    # Initialize log
    with open("aeb_log.txt", "w") as f:
        f.write("AEB-Guardian System Log\n=======================\n")
    log("System started")

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT or (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    new_x = 300 + random.randint(0, 200)  # Keep on road
                    obstacles.append([new_x, 10])
                elif event.key == pygame.K_c:
                    camera_ok = not camera_ok
                    log(f"Camera {'restored' if camera_ok else 'failed'}")
                elif event.key == pygame.K_r:
                    radar_ok = not radar_ok
                    log(f"Radar {'restored' if radar_ok else 'failed'}")
                elif event.key == pygame.K_l:
                    lidar_ok = not lidar_ok
                    log(f"LiDAR {'restored' if lidar_ok else 'failed'}")
                elif event.key == pygame.K_x:
                    camera_ok = radar_ok = lidar_ok = True
                    log("All sensors restored")

        # Update obstacles
        for obs in obstacles[:]:
            obs[1] += 2
            if obs[1] > SCREEN_HEIGHT:
                obstacles.remove(obs)

        detect_and_decide()
        draw_everything()
        pygame.display.flip()
        clock.tick(60)

    pygame.quit()

if __name__ == "__main__":
    print("AEB-Guardian: Demonstrating Safety-Critical Requirements")
    print("Press SPACE to spawn obstacles, C/R/L to fail sensors")
    main()