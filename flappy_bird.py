import pygame
import random
import math
import sys
import array

pygame.init()
pygame.mixer.init(44100, -16, 1, 512)


def make_coin_sound():
    """Generate a cheerful coin collect sound."""
    sample_rate = 44100
    duration = 0.15
    n = int(sample_rate * duration)
    samples = array.array("h")
    for i in range(n):
        t = i / sample_rate
        # Two quick rising tones
        freq = 800 + 400 * (t / duration)
        val = int(12000 * math.sin(2 * math.pi * freq * t))
        # Add a higher harmonic
        val += int(6000 * math.sin(2 * math.pi * freq * 2 * t))
        # Fade out
        val = int(val * (1 - t / duration))
        samples.append(max(-32767, min(32767, val)))
    return pygame.mixer.Sound(buffer=samples)


def make_crash_sound():
    """Generate a sad 'womp womp' trombone sound."""
    sample_rate = 44100
    duration = 1.0
    n = int(sample_rate * duration)
    samples = array.array("h")
    for i in range(n):
        t = i / sample_rate
        # Two "womp" notes: first higher, then lower
        if t < 0.4:
            # First womp - starts at Bb3, bends down
            progress = t / 0.4
            freq = 233 - 20 * progress
            envelope = math.sin(math.pi * progress) ** 0.5
        elif t < 0.5:
            # Brief gap
            freq = 0
            envelope = 0
        else:
            # Second womp - lower, longer, sadder
            progress = (t - 0.5) / 0.5
            freq = 185 - 30 * progress
            envelope = math.sin(math.pi * progress) ** 0.4
        if freq > 0:
            # Trombone-like tone: fundamental + harmonics
            val = int(10000 * math.sin(2 * math.pi * freq * t))
            val += int(5000 * math.sin(2 * math.pi * freq * 2 * t))
            val += int(2000 * math.sin(2 * math.pi * freq * 3 * t))
            # Add slight vibrato
            val = int(val * (1 + 0.05 * math.sin(2 * math.pi * 5 * t)))
            val = int(val * envelope)
        else:
            val = 0
        samples.append(max(-32767, min(32767, val)))
    return pygame.mixer.Sound(buffer=samples)


def make_flap_sound():
    """Generate a soft, natural bird wing flap sound."""
    sample_rate = 44100
    duration = 0.12
    n = int(sample_rate * duration)
    samples = array.array("h")
    for i in range(n):
        t = i / sample_rate
        progress = t / duration
        # Natural flap: soft filtered noise with two "swoosh" peaks
        # mimicking downstroke and feather rustle
        noise = random.uniform(-1, 1)
        # Low-pass effect via averaging with previous
        swoosh1 = math.exp(-((progress - 0.2) ** 2) / 0.01)  # downstroke
        swoosh2 = math.exp(-((progress - 0.5) ** 2) / 0.02) * 0.4  # feather rustle
        envelope = swoosh1 + swoosh2
        # Soft airy tone underneath
        air = math.sin(2 * math.pi * 120 * t) * 0.3
        val = int(3500 * (noise * 0.7 + air) * envelope)
        samples.append(max(-32767, min(32767, val)))
    return pygame.mixer.Sound(buffer=samples)


def make_invincible_music():
    """Generate a happy jingle for invincibility."""
    sample_rate = 44100
    duration = 6.0
    n = int(sample_rate * duration)
    samples = array.array("h")
    # Happy melody pattern (frequencies in Hz) - loops
    notes = [523, 587, 659, 698, 784, 698, 659, 587,  # C5 D5 E5 F5 G5 F5 E5 D5
             784, 880, 784, 659, 523, 659, 784, 880]   # G5 A5 G5 E5 C5 E5 G5 A5
    note_dur = 0.18
    for i in range(n):
        t = i / sample_rate
        # Which note are we on
        note_idx = int(t / note_dur) % len(notes)
        freq = notes[note_idx]
        note_t = (t % note_dur) / note_dur
        # Bright, bouncy envelope per note
        env = math.sin(math.pi * note_t) ** 0.3
        # Cheerful tone with harmonics
        val = math.sin(2 * math.pi * freq * t)
        val += 0.5 * math.sin(2 * math.pi * freq * 2 * t)
        val += 0.25 * math.sin(2 * math.pi * freq * 3 * t)
        val = int(5000 * val * env)
        # Global fade out in last 0.5s
        if t > duration - 0.5:
            val = int(val * (duration - t) / 0.5)
        samples.append(max(-32767, min(32767, val)))
    return pygame.mixer.Sound(buffer=samples)


sfx_coin = make_coin_sound()
sfx_crash = make_crash_sound()
sfx_flap = make_flap_sound()
sfx_invincible = make_invincible_music()

# Screen
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Multiplayer Flappy Bird")
clock = pygame.time.Clock()
FPS = 60

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
SKY_BLUE = (135, 206, 235)
PIPE_GREEN = (34, 139, 34)
PIPE_DARK = (22, 100, 22)
COIN_YELLOW = (255, 215, 0)
GROUND_BROWN = (139, 119, 101)
GROUND_DARK = (120, 100, 80)

PLAYER_COLORS = {
    "Red": (220, 50, 50),
    "Blue": (50, 100, 220),
    "Green": (50, 200, 50),
    "Yellow": (230, 200, 30),
}

FLASHY_COLORS = [
    (255, 0, 255),
    (0, 255, 255),
    (255, 128, 0),
    (128, 0, 255),
    (255, 255, 255),
    (0, 255, 128),
]

# Game constants
GRAVITY = 0.4
FLAP_STRENGTH = -7
PIPE_WIDTH = 60
PIPE_GAP = 160
PIPE_SPEED = 3
PIPE_SPAWN_DIST = 250
BIRD_RADIUS = 15
COIN_RADIUS = 8
BOX_SIZE = 18
GROUND_HEIGHT = 50

# Fonts
font_large = pygame.font.SysFont("Arial", 48, bold=True)
font_medium = pygame.font.SysFont("Arial", 28, bold=True)
font_small = pygame.font.SysFont("Arial", 20)
font_tiny = pygame.font.SysFont("Arial", 16)


class Bird:
    def __init__(self, player_num, key, color_name):
        self.player_num = player_num
        self.key = key
        self.color_name = color_name
        self.base_color = PLAYER_COLORS[color_name]
        self.joined = False
        self.reset()

    def reset(self):
        self.x = 120
        self.y = HEIGHT // 2 - 60 + self.player_num * 40
        self.vel = 0
        self.alive = True
        self.score = 0
        self.pipes_passed = 0
        self.coins_collected = 0
        self.power_ups = []  # list of (type, expire_tick)
        self.color = self.base_color
        self.angle = 0

    def flap(self):
        if self.alive:
            self.vel = FLAP_STRENGTH
            sfx_flap.play()

    def update(self, tick):
        if not self.alive:
            return
        self.vel += GRAVITY
        self.y += self.vel
        # Angle based on velocity
        self.angle = max(-30, min(60, -self.vel * 3))
        # Expire power-ups
        had_invincible = self.has_power("invincible")
        self.power_ups = [(t, e) for t, e in self.power_ups if e > tick]
        if had_invincible and not self.has_power("invincible"):
            sfx_invincible.stop()
        # Update color for color_change
        if self.has_power("color_change"):
            idx = (tick // 5) % len(FLASHY_COLORS)
            self.color = FLASHY_COLORS[idx]
        else:
            self.color = self.base_color
        # Check boundaries
        if self.y - BIRD_RADIUS < 0:
            self.y = BIRD_RADIUS
            self.vel = 0
        if self.y + BIRD_RADIUS > HEIGHT - GROUND_HEIGHT:
            if self.has_power("invincible"):
                self.y = HEIGHT - GROUND_HEIGHT - BIRD_RADIUS
                self.vel = -3
            else:
                self.alive = False

    def has_power(self, power_type):
        return any(t == power_type for t, _ in self.power_ups)

    def get_score_multiplier(self):
        return 2 if self.has_power("super_speed") else 1

    def get_pipe_speed_modifier(self):
        """Extra pipe speed if slowed by opponent."""
        return 1.5 if self.has_power("slow") else 1.0

    def draw(self, surface, tick):
        if not self.alive:
            return
        x, y = int(self.x), int(self.y)
        color = self.color

        # Invincibility glow
        if self.has_power("invincible"):
            glow_r = BIRD_RADIUS + 6 + int(3 * math.sin(tick * 0.2))
            glow_surf = pygame.Surface((glow_r * 2, glow_r * 2), pygame.SRCALPHA)
            glow_alpha = int(100 + 50 * math.sin(tick * 0.15))
            pygame.draw.circle(glow_surf, (255, 255, 100, glow_alpha), (glow_r, glow_r), glow_r)
            surface.blit(glow_surf, (x - glow_r, y - glow_r))

        # Body
        pygame.draw.circle(surface, color, (x, y), BIRD_RADIUS)
        pygame.draw.circle(surface, BLACK, (x, y), BIRD_RADIUS, 2)

        # Eye
        ex, ey = x + 5, y - 4
        pygame.draw.circle(surface, WHITE, (ex, ey), 5)
        pygame.draw.circle(surface, BLACK, (ex + 2, ey), 2)

        # Beak
        beak = [(x + BIRD_RADIUS, y), (x + BIRD_RADIUS + 8, y + 2), (x + BIRD_RADIUS, y + 5)]
        pygame.draw.polygon(surface, (255, 165, 0), beak)

        # Wing (flapping animation)
        wing_offset = 4 * math.sin(tick * 0.3)
        wing = [
            (x - 5, y),
            (x - 12, y + wing_offset + 5),
            (x - 2, y + 4),
        ]
        darker = tuple(max(0, c - 40) for c in color)
        pygame.draw.polygon(surface, darker, wing)

        # Power-up indicators
        indicator_y = y - BIRD_RADIUS - 8
        for ptype, _ in self.power_ups:
            if ptype == "super_speed":
                pygame.draw.polygon(surface, COIN_YELLOW, [
                    (x - 4, indicator_y - 6), (x, indicator_y + 6),
                    (x + 1, indicator_y), (x + 5, indicator_y),
                    (x, indicator_y - 2),
                ])
            elif ptype == "slow":
                pygame.draw.circle(surface, (255, 0, 0), (x, indicator_y), 5)
                txt = font_tiny.render("!", True, WHITE)
                surface.blit(txt, (x - 3, indicator_y - 7))
            indicator_y -= 14


class Pipe:
    def __init__(self, x, gap_y):
        self.x = x
        self.gap_y = gap_y  # center of gap
        self.scored = set()  # player numbers that scored this pipe
        self.width = PIPE_WIDTH

    def update(self, speed):
        self.x -= speed

    def off_screen(self):
        return self.x + self.width < -10

    def get_rects(self):
        top = pygame.Rect(self.x, 0, self.width, self.gap_y - PIPE_GAP // 2)
        bottom = pygame.Rect(self.x, self.gap_y + PIPE_GAP // 2, self.width, HEIGHT)
        return top, bottom

    def draw(self, surface):
        top_rect, bottom_rect = self.get_rects()
        # Top pipe
        pygame.draw.rect(surface, PIPE_GREEN, top_rect)
        pygame.draw.rect(surface, PIPE_DARK, top_rect, 3)
        # Top pipe cap
        cap = pygame.Rect(self.x - 3, top_rect.bottom - 20, self.width + 6, 20)
        pygame.draw.rect(surface, PIPE_GREEN, cap)
        pygame.draw.rect(surface, PIPE_DARK, cap, 3)
        # Bottom pipe
        pygame.draw.rect(surface, PIPE_GREEN, bottom_rect)
        pygame.draw.rect(surface, PIPE_DARK, bottom_rect, 3)
        # Bottom pipe cap
        cap2 = pygame.Rect(self.x - 3, bottom_rect.top, self.width + 6, 20)
        pygame.draw.rect(surface, PIPE_GREEN, cap2)
        pygame.draw.rect(surface, PIPE_DARK, cap2, 3)

    def collides(self, bird):
        top, bottom = self.get_rects()
        bird_rect = pygame.Rect(bird.x - BIRD_RADIUS + 4, bird.y - BIRD_RADIUS + 4,
                                BIRD_RADIUS * 2 - 8, BIRD_RADIUS * 2 - 8)
        return bird_rect.colliderect(top) or bird_rect.colliderect(bottom)


class Coin:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.collected = False
        self.value = 5

    def update(self, speed):
        self.x -= speed

    def off_screen(self):
        return self.x < -20

    def draw(self, surface, tick):
        if self.collected:
            return
        # Spinning coin effect
        stretch = abs(math.sin(tick * 0.08))
        w = max(2, int(COIN_RADIUS * 2 * stretch))
        pygame.draw.ellipse(surface, COIN_YELLOW,
                            (int(self.x - w // 2), int(self.y - COIN_RADIUS), w, COIN_RADIUS * 2))
        pygame.draw.ellipse(surface, (200, 170, 0),
                            (int(self.x - w // 2), int(self.y - COIN_RADIUS), w, COIN_RADIUS * 2), 2)

    def collides(self, bird):
        if self.collected:
            return False
        dx = bird.x - self.x
        dy = bird.y - self.y
        return dx * dx + dy * dy < (BIRD_RADIUS + COIN_RADIUS) ** 2


class MysteryBox:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.collected = False

    def update(self, speed):
        self.x -= speed

    def off_screen(self):
        return self.x < -20

    def draw(self, surface, tick):
        if self.collected:
            return
        # Rainbow flashing
        hue = (tick * 5) % 360
        color = pygame.Color(0)
        color.hsla = (hue, 100, 50, 100)
        rect = pygame.Rect(int(self.x - BOX_SIZE // 2), int(self.y - BOX_SIZE // 2),
                           BOX_SIZE, BOX_SIZE)
        pygame.draw.rect(surface, color, rect)
        pygame.draw.rect(surface, WHITE, rect, 2)
        # Question mark
        txt = font_tiny.render("?", True, WHITE)
        surface.blit(txt, (int(self.x - 4), int(self.y - 8)))

    def collides(self, bird):
        if self.collected:
            return False
        dx = bird.x - self.x
        dy = bird.y - self.y
        return dx * dx + dy * dy < (BIRD_RADIUS + BOX_SIZE // 2) ** 2


class Game:
    def __init__(self):
        self.birds = [
            Bird(0, pygame.K_w, "Red"),
            Bird(1, pygame.K_x, "Blue"),
            Bird(2, pygame.K_o, "Green"),
            Bird(3, pygame.K_m, "Yellow"),
        ]
        self.state = "title"  # title, playing, gameover
        self.pipes = []
        self.coins = []
        self.boxes = []
        self.tick = 0
        self.scroll_x = 0
        self.next_pipe_x = 400
        self.notifications = []  # (text, color, expire_tick)
        self.bg_clouds = [(random.randint(0, WIDTH), random.randint(30, 200),
                           random.randint(40, 80)) for _ in range(6)]

    def reset(self):
        for bird in self.birds:
            if bird.joined:
                bird.reset()
        self.pipes.clear()
        self.coins.clear()
        self.boxes.clear()
        self.tick = 0
        self.scroll_x = 0
        self.next_pipe_x = 400
        self.pipe_count = 0
        self.notifications.clear()

    def add_notification(self, text, color, duration=120):
        self.notifications.append((text, color, self.tick + duration))

    def spawn_pipe(self):
        gap_y = random.randint(PIPE_GAP // 2 + 40, HEIGHT - GROUND_HEIGHT - PIPE_GAP // 2 - 40)
        pipe = Pipe(self.next_pipe_x, gap_y)
        self.pipes.append(pipe)
        self.pipe_count += 1

        # Spawn coin (30% chance)
        if random.random() < 0.3:
            cx = self.next_pipe_x + PIPE_WIDTH // 2
            cy = gap_y + random.randint(-PIPE_GAP // 3, PIPE_GAP // 3)
            self.coins.append(Coin(cx, cy))

        # Spawn mystery box (10% chance)
        if random.random() < 0.1:
            bx = self.next_pipe_x + PIPE_WIDTH + 30
            by = gap_y + random.randint(-PIPE_GAP // 4, PIPE_GAP // 4)
            self.boxes.append(MysteryBox(bx, by))

        self.next_pipe_x += PIPE_SPAWN_DIST

    def apply_power_up(self, bird, force_type=None):
        power = force_type or random.choice(["super_speed", "color_change", "slow_opponent"])
        duration = 5 * FPS  # 5 seconds

        if power == "super_speed":
            bird.power_ups.append(("super_speed", self.tick + duration))
            self.add_notification(f"P{bird.player_num + 1} got Super Speed! (2x score)", COIN_YELLOW)
        elif power == "color_change":
            inv_duration = 6 * FPS  # 6 seconds for invincibility
            bird.power_ups.append(("color_change", self.tick + inv_duration))
            bird.power_ups.append(("invincible", self.tick + inv_duration))
            sfx_invincible.play()
            self.add_notification(f"P{bird.player_num + 1} is INVINCIBLE! (6s)", (255, 0, 255))
        elif power == "slow_opponent":
            opponents = [b for b in self.birds if b.joined and b.alive and b != bird]
            if opponents:
                target = random.choice(opponents)
                target.power_ups.append(("slow", self.tick + duration))
                self.add_notification(
                    f"P{bird.player_num + 1} slowed P{target.player_num + 1}!",
                    (255, 80, 80),
                )
            else:
                # No opponents, give speed instead
                bird.power_ups.append(("super_speed", self.tick + duration))
                self.add_notification(f"P{bird.player_num + 1} got Super Speed!", COIN_YELLOW)

    def update(self):
        self.tick += 1
        active_birds = [b for b in self.birds if b.joined and b.alive]
        if not active_birds:
            self.state = "gameover"
            return

        # Determine effective pipe speed (use max modifier among alive birds for shared scroll)
        base_speed = PIPE_SPEED

        # Update birds
        for bird in self.birds:
            if bird.joined:
                bird.update(self.tick)

        # Scroll and spawn pipes
        self.scroll_x += base_speed
        while self.next_pipe_x - self.scroll_x < WIDTH + 50:
            self.spawn_pipe()

        # Update pipes
        for pipe in self.pipes:
            pipe.update(base_speed)

        # Update coins and boxes
        for coin in self.coins:
            coin.update(base_speed)
        for box in self.boxes:
            box.update(base_speed)

        # Collision checks
        for bird in self.birds:
            if not bird.joined or not bird.alive:
                continue
            # Pipe collisions
            for pipe in self.pipes:
                if pipe.collides(bird):
                    if bird.has_power("invincible"):
                        continue  # Phase through pipes while invincible
                    bird.alive = False
                    sfx_crash.play()
                    self.add_notification(f"P{bird.player_num + 1} crashed!", bird.base_color)
                    break
                # Scoring
                if bird.player_num not in pipe.scored and pipe.x + pipe.width < bird.x:
                    pipe.scored.add(bird.player_num)
                    bird.pipes_passed += 1
                    bird.score += 1 * bird.get_score_multiplier()

            if not bird.alive:
                continue

            # Coin collisions
            for coin in self.coins:
                if coin.collides(bird):
                    coin.collected = True
                    sfx_coin.play()
                    points = coin.value * bird.get_score_multiplier()
                    bird.score += points
                    bird.coins_collected += 1

            # Mystery box collisions
            for box in self.boxes:
                if box.collides(bird):
                    box.collected = True
                    self.apply_power_up(bird, getattr(box, "force_type", None))

        # Cleanup off-screen objects
        self.pipes = [p for p in self.pipes if not p.off_screen()]
        self.coins = [c for c in self.coins if not c.off_screen() and not c.collected]
        self.boxes = [b for b in self.boxes if not b.off_screen() and not b.collected]

        # Expire notifications
        self.notifications = [(t, c, e) for t, c, e in self.notifications if e > self.tick]

        # Update clouds
        for i, (cx, cy, cw) in enumerate(self.bg_clouds):
            cx -= 0.5
            if cx + cw < 0:
                cx = WIDTH + cw
                cy = random.randint(30, 200)
            self.bg_clouds[i] = (cx, cy, cw)

    def draw(self):
        # Sky gradient
        screen.fill(SKY_BLUE)

        # Clouds
        for cx, cy, cw in self.bg_clouds:
            ch = cw // 2
            cloud_color = (255, 255, 255, 180)
            s = pygame.Surface((cw, ch), pygame.SRCALPHA)
            pygame.draw.ellipse(s, cloud_color, (0, ch // 4, cw * 2 // 3, ch * 2 // 3))
            pygame.draw.ellipse(s, cloud_color, (cw // 4, 0, cw // 2, ch))
            pygame.draw.ellipse(s, cloud_color, (cw // 3, ch // 3, cw * 2 // 3, ch * 2 // 3))
            screen.blit(s, (int(cx), int(cy)))

        if self.state == "title":
            self.draw_title()
        elif self.state == "playing":
            self.draw_game()
        elif self.state == "gameover":
            self.draw_game()
            self.draw_gameover()

    def draw_title(self):
        # Title
        title = font_large.render("Flappy Bird Battle!", True, WHITE)
        shadow = font_large.render("Flappy Bird Battle!", True, BLACK)
        screen.blit(shadow, (WIDTH // 2 - title.get_width() // 2 + 2, 82))
        screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 80))

        # Subtitle
        sub = font_medium.render("Local Multiplayer (2-4 Players)", True, WHITE)
        screen.blit(sub, (WIDTH // 2 - sub.get_width() // 2, 140))

        # Controls
        controls = [
            ("Player 1 (Red)", "W", PLAYER_COLORS["Red"]),
            ("Player 2 (Blue)", "X", PLAYER_COLORS["Blue"]),
            ("Player 3 (Green)", "O", PLAYER_COLORS["Green"]),
            ("Player 4 (Yellow)", "M", PLAYER_COLORS["Yellow"]),
        ]
        y = 210
        for label, key, color in controls:
            bird = self.birds[controls.index((label, key, color))]
            status = " - JOINED!" if bird.joined else " - press key to join"

            txt = font_small.render(f"{label}: Press ", True, WHITE)
            key_txt = font_small.render(key, True, COIN_YELLOW)
            status_txt = font_small.render(status, True,
                                           (100, 255, 100) if bird.joined else (180, 180, 180))

            total_w = txt.get_width() + key_txt.get_width() + status_txt.get_width()
            sx = WIDTH // 2 - total_w // 2
            # Bird icon
            pygame.draw.circle(screen, color, (sx - 20, y + 10), 10)
            pygame.draw.circle(screen, BLACK, (sx - 20, y + 10), 10, 2)
            screen.blit(txt, (sx, y))
            screen.blit(key_txt, (sx + txt.get_width(), y))
            screen.blit(status_txt, (sx + txt.get_width() + key_txt.get_width(), y))
            y += 35

        # Instructions
        joined = sum(1 for b in self.birds if b.joined)
        if joined >= 1:
            start = font_medium.render("Press SPACE to Start!", True, COIN_YELLOW)
            # Pulse effect
            alpha = int(128 + 127 * math.sin(self.tick * 0.05))
            start.set_alpha(alpha)
            screen.blit(start, (WIDTH // 2 - start.get_width() // 2, 380))
        else:
            hint = font_small.render("Press your key to join (at least 1 player)", True, (200, 200, 200))
            screen.blit(hint, (WIDTH // 2 - hint.get_width() // 2, 390))

        # Power-up legend
        y = 440
        legend_title = font_small.render("Power-Ups from Mystery Boxes:", True, WHITE)
        screen.blit(legend_title, (WIDTH // 2 - legend_title.get_width() // 2, y))
        y += 28
        legends = [
            ("Super Speed - 2x score for 5s", COIN_YELLOW),
            ("Color Change - Flashy colors for 5s", (255, 0, 255)),
            ("Slow Opponent - Speed up pipes for a rival", (255, 80, 80)),
        ]
        for text, color in legends:
            txt = font_tiny.render(text, True, color)
            screen.blit(txt, (WIDTH // 2 - txt.get_width() // 2, y))
            y += 22

        # Ground
        pygame.draw.rect(screen, GROUND_BROWN, (0, HEIGHT - GROUND_HEIGHT, WIDTH, GROUND_HEIGHT))
        pygame.draw.rect(screen, GROUND_DARK, (0, HEIGHT - GROUND_HEIGHT, WIDTH, 4))

    def draw_game(self):
        # Pipes
        for pipe in self.pipes:
            pipe.draw(screen)

        # Coins
        for coin in self.coins:
            coin.draw(screen, self.tick)

        # Mystery boxes
        for box in self.boxes:
            box.draw(screen, self.tick)

        # Ground
        pygame.draw.rect(screen, GROUND_BROWN, (0, HEIGHT - GROUND_HEIGHT, WIDTH, GROUND_HEIGHT))
        pygame.draw.rect(screen, GROUND_DARK, (0, HEIGHT - GROUND_HEIGHT, WIDTH, 4))
        # Ground texture lines
        for gx in range(0, WIDTH, 30):
            offset = int(self.scroll_x * 1) % 30
            pygame.draw.line(screen, GROUND_DARK,
                             (gx - offset, HEIGHT - GROUND_HEIGHT + 15),
                             (gx - offset + 15, HEIGHT - GROUND_HEIGHT + 5), 2)

        # Birds
        for bird in self.birds:
            if bird.joined:
                bird.draw(screen, self.tick)

        # HUD - Scores
        y = 8
        for bird in self.birds:
            if not bird.joined:
                continue
            color = bird.base_color if bird.alive else (120, 120, 120)
            # Player indicator
            pygame.draw.circle(screen, color, (18, y + 10), 8)
            if not bird.alive:
                # X mark for dead birds
                pygame.draw.line(screen, WHITE, (13, y + 5), (23, y + 15), 2)
                pygame.draw.line(screen, WHITE, (23, y + 5), (13, y + 15), 2)

            status = "" if bird.alive else " [OUT]"
            multiplier = " (2x!)" if bird.has_power("super_speed") else ""
            slowed = " [SLOWED]" if bird.has_power("slow") else ""
            txt = font_small.render(
                f"P{bird.player_num + 1}: {bird.score}{multiplier}{slowed}{status}",
                True, color,
            )
            screen.blit(txt, (32, y))
            y += 26

        # Notifications
        ny = HEIGHT // 2 - 40
        for text, color, _ in self.notifications:
            txt = font_small.render(text, True, color)
            bg = pygame.Surface((txt.get_width() + 10, txt.get_height() + 4), pygame.SRCALPHA)
            bg.fill((0, 0, 0, 120))
            screen.blit(bg, (WIDTH // 2 - txt.get_width() // 2 - 5, ny - 2))
            screen.blit(txt, (WIDTH // 2 - txt.get_width() // 2, ny))
            ny += 28

    def draw_gameover(self):
        # Overlay
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        screen.blit(overlay, (0, 0))

        title = font_large.render("Game Over!", True, WHITE)
        screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 100))

        # Rankings
        joined_birds = [b for b in self.birds if b.joined]
        ranked = sorted(joined_birds, key=lambda b: b.score, reverse=True)

        y = 180
        medals = ["1st", "2nd", "3rd", "4th"]
        medal_colors = [(255, 215, 0), (192, 192, 192), (205, 127, 50), (150, 150, 150)]

        for i, bird in enumerate(ranked):
            medal_color = medal_colors[i] if i < len(medal_colors) else WHITE
            # Medal
            pygame.draw.circle(screen, medal_color, (WIDTH // 2 - 160, y + 15), 14)
            medal_txt = font_tiny.render(medals[i], True, BLACK)
            screen.blit(medal_txt, (WIDTH // 2 - 160 - medal_txt.get_width() // 2, y + 8))

            # Bird icon
            pygame.draw.circle(screen, bird.base_color, (WIDTH // 2 - 120, y + 15), 10)
            pygame.draw.circle(screen, BLACK, (WIDTH // 2 - 120, y + 15), 10, 2)

            # Stats
            txt = font_medium.render(
                f"P{bird.player_num + 1} ({bird.color_name}): {bird.score} pts",
                True, bird.base_color,
            )
            screen.blit(txt, (WIDTH // 2 - 100, y))

            detail = font_tiny.render(
                f"Pipes: {bird.pipes_passed}  Coins: {bird.coins_collected}",
                True, (200, 200, 200),
            )
            screen.blit(detail, (WIDTH // 2 - 100, y + 30))
            y += 55

        # Winner announcement
        if ranked:
            winner = ranked[0]
            wtxt = font_medium.render(
                f"P{winner.player_num + 1} ({winner.color_name}) Wins!",
                True, COIN_YELLOW,
            )
            screen.blit(wtxt, (WIDTH // 2 - wtxt.get_width() // 2, y + 20))

        restart = font_small.render("Press SPACE to play again  |  ESC to quit", True, WHITE)
        screen.blit(restart, (WIDTH // 2 - restart.get_width() // 2, HEIGHT - 80))

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if self.state == "title":
                # Join handling
                for bird in self.birds:
                    if event.key == bird.key:
                        bird.joined = not bird.joined  # Toggle join
                if event.key == pygame.K_SPACE:
                    joined = sum(1 for b in self.birds if b.joined)
                    if joined >= 1:
                        self.reset()
                        self.state = "playing"

            elif self.state == "playing":
                for bird in self.birds:
                    if bird.joined and event.key == bird.key:
                        bird.flap()

            elif self.state == "gameover":
                if event.key == pygame.K_SPACE:
                    for bird in self.birds:
                        bird.joined = False
                    self.state = "title"
                if event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()


def main():
    game = Game()

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                if game.state != "gameover":
                    pygame.quit()
                    sys.exit()
            game.handle_event(event)

        if game.state == "playing":
            game.update()

        game.draw()
        pygame.display.flip()
        clock.tick(FPS)


if __name__ == "__main__":
    main()
