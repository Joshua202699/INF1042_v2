import math
import random
import sys

import pygame

pygame.init()

# =====================================================================
# SETTINGS  (tweak these to change how the game feels)
# =====================================================================
WIDTH, HEIGHT = 960, 540
FPS = 60
GROUND_Y = 480

# --- movement feel (player is MUCH faster than any enemy) ---
GRAVITY = 0.8
MAX_FALL = 16
ACCEL = 1.5
AIR_ACCEL = 1.0
FRICTION = 0.8
AIR_FRICTION = 0.95
MAX_SPEED = 8.5
JUMP_SPEED = -15.5
DOUBLE_JUMP_SPEED = -14
AIR_JUMPS = 1          # extra jumps in the air (double jump)
JUMP_CUT = 0.45
COYOTE_FRAMES = 6
BUFFER_FRAMES = 6

# --- dash / dodge (invincible while dashing, like a Brawlhalla dodge) ---
DASH_SPEED = 17
DASH_FRAMES = 9
DASH_COOLDOWN = 40

# --- combat ---
PLAYER_MAX_HP = 5
ATTACK_BUFFER = 6      # attack pressed slightly early still counts
COMBO_WINDOW = 22      # frames after a light attack to chain the next one

# --- waves ---
WAVE_SECONDS = 15
HEAL_PER_WAVE = 1
MAX_ENEMIES = 35

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Hollow Survival")
clock = pygame.time.Clock()
font = pygame.font.SysFont(None, 30)
small_font = pygame.font.SysFont(None, 23)
dmg_font = pygame.font.SysFont(None, 28, bold=True)
big_font = pygame.font.SysFont(None, 96)
world = pygame.Surface((WIDTH, HEIGHT))

bg = pygame.Surface((WIDTH, HEIGHT))
for yy in range(HEIGHT):
    t = yy / HEIGHT
    pygame.draw.line(bg, (int(24 + 30 * t), int(28 + 34 * t), int(48 + 44 * t)), (0, yy), (WIDTH, yy))

# =====================================================================
# MAP: ground (index 0) + 3 platforms you can jump up through / drop through
# =====================================================================
platforms = [
    pygame.Rect(-300, GROUND_Y, WIDTH + 600, 60),   # extends past the screen so enemies walk in
    pygame.Rect(150, 370, 200, 15),
    pygame.Rect(610, 370, 200, 15),
    pygame.Rect(380, 260, 200, 15),
]

particles = []
popups = []          # floating damage numbers


def spawn_sparks(x, y, n=8):
    for _ in range(n):
        a = random.uniform(0, math.tau)
        s = random.uniform(2, 6)
        particles.append([x, y, math.cos(a) * s, math.sin(a) * s, random.randint(10, 20)])


# =====================================================================
# BODY: shared position/gravity code (floats = smooth movement)
# =====================================================================
class Body:
    def __init__(self, x, y, w, h):
        self.x, self.y = float(x), float(y)
        self.w, self.h = w, h
        self.vx, self.vy = 0.0, 0.0
        self.on_ground = False
        self.drop = 0                  # >0 = fall through platforms (not the ground)

    @property
    def rect(self):
        return pygame.Rect(round(self.x), round(self.y), self.w, self.h)

    @property
    def center(self):
        return (self.x + self.w / 2, self.y + self.h / 2)

    def fall(self):
        prev_bottom = self.y + self.h
        self.vy = min(self.vy + GRAVITY, MAX_FALL)
        self.y += self.vy
        self.on_ground = False
        if self.vy >= 0:
            for p in platforms:
                if self.drop > 0 and p is not platforms[0]:
                    continue
                over_x = self.x + self.w > p.left and self.x < p.right
                if over_x and prev_bottom <= p.top + 1 and self.y + self.h >= p.top:
                    self.y = p.top - self.h
                    self.vy = 0
                    self.on_ground = True


# =====================================================================
# SLASH DRAWING
# =====================================================================
def crescent_points(cx, cy, radius, thickness, a0, a1, steps=18):
    outer, inner = [], []
    for i in range(steps + 1):
        t = i / steps
        a = a0 + (a1 - a0) * t
        outer.append((cx + math.cos(a) * radius, cy + math.sin(a) * radius))
        r2 = radius - thickness * math.sin(math.pi * t)
        inner.append((cx + math.cos(a) * r2, cy + math.sin(a) * r2))
    return outer + inner[::-1]


def draw_slash(surf, p):
    if not p.attack_rect or not p.atk:
        return
    atk = p.atk
    prog = (atk["frames"] - p.attack_timer) / atk["frames"]
    f = p.attack_facing
    spread = math.radians(atk["spread"])
    bigger = 1.0 + (atk["radius"] - 62) / 200

    if p.attack_dir == "side":
        base = 0 if f == 1 else math.pi
        a0, a1 = (base - spread, base + spread) if f == 1 else (base + spread, base - spread)
        ox, oy = f * 10 * bigger, -4
    elif p.attack_dir == "up":
        base = -math.pi / 2
        a0, a1 = base - spread * f, base + spread * f
        ox, oy = 0, -14
    else:
        base = math.pi / 2
        a0, a1 = base + spread * f, base - spread * f
        ox, oy = 0, 8
    if atk["flip"]:
        a0, a1 = a1, a0                      # combo hit 2 swings the other way

    sweep = min(1.0, prog * 3.0)
    end = a0 + (a1 - a0) * sweep
    alpha = int(255 * (1 - prog) ** 0.6)
    col = atk["color"]

    layer = pygame.Surface((280, 280), pygame.SRCALPHA)
    pts = crescent_points(140, 140, atk["radius"], atk["thick"], a0, end)
    pygame.draw.polygon(layer, (*col, alpha), pts)
    pygame.draw.lines(layer, (255, 250, 235, alpha), False, pts[:19], 3)
    cx = p.x + p.w / 2 + ox
    cy = p.y + p.h / 2 + oy
    surf.blit(layer, (cx - 140, cy - 140))


# =====================================================================
# PLAYER
# =====================================================================
class Player(Body):
    def __init__(self):
        super().__init__(WIDTH // 2 - 15, GROUND_Y - 50, 30, 50)
        self.facing = 1
        self.health = PLAYER_MAX_HP
        self.invincible = 0      # can't be damaged (hurt or dashing)
        self.hurt = 0            # blink timer after being hit
        self.kx = 0.0
        self.coyote = 0
        self.jump_buffer = 0
        self.air_jumps = AIR_JUMPS
        # dash
        self.dash_timer = 0
        self.dash_cd = 0
        self.dash_dir = 1
        self.air_dash = True
        # attacks
        self.atk = None
        self.attack_timer = 0
        self.cooldown = 0
        self.attack_dir = "side"
        self.attack_facing = 1
        self.attack_rect = None
        self.hit_enemies = []
        self.attack_buffer = 0
        self.buffered_heavy = False
        self.down_buffer = 0
        self.plunge = False
        self.recovery = True     # heavy up-attack boost, once per air time
        self.combo_step = 0
        self.combo_timer = 0

    # ----- input handlers -----
    def press_jump(self):
        self.jump_buffer = BUFFER_FRAMES

    def release_jump(self):
        if self.vy < -4:
            self.vy *= JUMP_CUT

    def press_attack(self, heavy):
        self.attack_buffer = ATTACK_BUFFER
        self.buffered_heavy = heavy

    def press_down(self):
        """Tap S: on a platform = drop through it, in the air = DOWN STRIKE."""
        if self.on_ground:
            if self.y + self.h < GROUND_Y - 1:
                self.drop = 15
                self.vy = 3
                self.on_ground = False
        else:
            self.down_buffer = 8

    def press_dash(self, keys):
        if self.dash_cd > 0 or self.dash_timer > 0:
            return
        if not self.on_ground and not self.air_dash:
            return
        move = int(bool(keys[pygame.K_d] or keys[pygame.K_RIGHT])) - int(bool(keys[pygame.K_a] or keys[pygame.K_LEFT]))
        self.dash_dir = move if move else self.facing
        self.dash_timer = DASH_FRAMES
        self.dash_cd = DASH_COOLDOWN
        self.invincible = max(self.invincible, DASH_FRAMES + 3)
        if not self.on_ground:
            self.air_dash = False

    # ----- starting an attack -----
    def start_attack(self, heavy, keys, force_dir=None):
        aim_up = keys[pygame.K_UP] or keys[pygame.K_w]
        aim_down = (keys[pygame.K_DOWN] or keys[pygame.K_s]) and not self.on_ground
        if force_dir:
            d = force_dir
        elif aim_up:
            d = "up"
        elif aim_down:
            d = "down"
        else:
            d = "side"

        if heavy:
            atk = dict(damage=5, frames=14, cooldown=34, radius=85, thick=58, spread=85,
                       knock=2.2, color=(255, 215, 160))
        elif d == "down":
            atk = dict(damage=3, frames=14, cooldown=14, radius=64, thick=28, spread=65,
                       knock=1.2, color=(255, 255, 255))
        else:
            step = (self.combo_step + 1) % 3 if self.combo_timer > 0 else 0
            self.combo_step = step
            if step == 2:       # 3rd hit of the combo = finisher
                atk = dict(damage=4, frames=13, cooldown=26, radius=80, thick=50, spread=80,
                           knock=2.0, color=(170, 215, 255))
            else:
                atk = dict(damage=2, frames=10, cooldown=12, radius=62, thick=26, spread=62,
                           knock=1.0, color=(255, 255, 255))
            atk["flip"] = (step == 1)
            self.combo_timer = atk["frames"] + COMBO_WINDOW
        atk["heavy"] = heavy
        atk.setdefault("flip", False)

        self.atk = atk
        self.attack_dir = d
        self.attack_facing = self.facing
        self.attack_timer = atk["frames"]
        self.cooldown = atk["cooldown"]
        self.hit_enemies = []
        self.plunge = False
        f = self.facing

        if d == "down":
            self.plunge = True
            self.vy = max(self.vy, 11)
        elif d == "up" and heavy and self.recovery:
            self.vy = -12                # heavy up = recovery boost
            self.on_ground = False
            self.recovery = False
        elif d == "side":
            if heavy:
                self.vx = f * 11         # heavy attack lunges forward
            else:
                self.vx += f * 2.5       # light attack steps forward a little

    # ----- per-frame update -----
    def update(self, keys):
        for name in ("invincible", "hurt", "cooldown", "dash_cd", "combo_timer",
                     "drop", "attack_buffer", "down_buffer"):
            if getattr(self, name) > 0:
                setattr(self, name, getattr(self, name) - 1)

        if self.on_ground:
            self.coyote = COYOTE_FRAMES
            self.air_jumps = AIR_JUMPS
            self.air_dash = True
            self.recovery = True
        elif self.coyote > 0:
            self.coyote -= 1

        move = int(bool(keys[pygame.K_d] or keys[pygame.K_RIGHT])) - int(bool(keys[pygame.K_a] or keys[pygame.K_LEFT]))

        if self.dash_timer > 0:
            # ---- dashing: fast, ignores gravity, can't be hit ----
            self.dash_timer -= 1
            self.x += self.dash_dir * DASH_SPEED
            self.vx = self.dash_dir * MAX_SPEED
            self.vy = 0
            self.facing = self.dash_dir
            spawn_sparks(self.x + self.w / 2 - self.dash_dir * 10, self.y + self.h / 2, n=1)
        else:
            # ---- horizontal movement ----
            if move:
                accel = ACCEL if self.on_ground else AIR_ACCEL
                if move * self.vx < 0:
                    accel *= 2
                self.vx += move * accel
                self.vx = max(-MAX_SPEED, min(MAX_SPEED, self.vx))
                self.facing = move
            else:
                self.vx *= FRICTION if self.on_ground else AIR_FRICTION
                if abs(self.vx) < 0.15:
                    self.vx = 0
            self.x += self.vx + self.kx
            self.kx *= 0.82
            if abs(self.kx) < 0.2:
                self.kx = 0

            # ---- jump / double jump ----
            if self.jump_buffer > 0:
                self.jump_buffer -= 1
                if self.coyote > 0:
                    self.vy = JUMP_SPEED
                    self.coyote = 0
                    self.jump_buffer = 0
                    self.on_ground = False
                elif self.air_jumps > 0:
                    self.vy = DOUBLE_JUMP_SPEED
                    self.air_jumps -= 1
                    self.jump_buffer = 0
                    spawn_sparks(self.x + self.w / 2, self.y + self.h, n=6)

            # ---- down strike dives downward ----
            if self.plunge and self.attack_timer > 0 and not self.on_ground:
                self.vy = max(self.vy, 9)

            self.fall()

        self.x = max(0, min(WIDTH - self.w, self.x))

        # ---- buffered attacks ----
        if self.down_buffer > 0 and not self.on_ground and \
                (self.cooldown == 0 or (self.atk and not self.atk["heavy"])):
            self.start_attack(False, keys, force_dir="down")
            self.down_buffer = 0
            self.attack_buffer = 0
        elif self.attack_buffer > 0 and self.cooldown == 0:
            self.start_attack(self.buffered_heavy, keys)
            self.attack_buffer = 0
            if self.attack_dir == "down":
                self.down_buffer = 0

        # ---- slash hitbox follows the player while active ----
        if self.attack_timer > 0:
            self.attack_timer -= 1
            r = self.rect
            f = self.attack_facing
            R = self.atk["radius"]
            if self.attack_dir == "side":
                w, h = R + 28, int(R * 1.2)
                x = r.right - 5 if f == 1 else r.left - w + 5
                self.attack_rect = pygame.Rect(x, r.centery - h // 2, w, h)
            elif self.attack_dir == "up":
                w = int(R * 1.5)
                self.attack_rect = pygame.Rect(r.centerx - w // 2, r.top - R - 8, w, R + 28)
            else:   # down: extra wide and tall so it's easy to land
                w = int(R * 1.4) + 20
                self.attack_rect = pygame.Rect(r.centerx - w // 2, r.bottom - 10, w, R + 40)
        else:
            self.attack_rect = None
            self.plunge = False

    def take_hit(self, enemy):
        self.health -= 1
        self.invincible = 70
        self.hurt = 70
        self.vy = -7
        self.on_ground = False
        self.kx = 9 if self.center[0] > enemy.center[0] else -9

    def draw(self, surf):
        if self.hurt > 0 and (self.hurt // 4) % 2 == 0:
            return
        cx = self.x + self.w / 2
        fy = self.y + self.h
        f = self.facing
        t = pygame.time.get_ticks() / 1000
        trail = -self.vx * 1.2 + math.sin(t * 3) * 1.5

        if self.dash_timer > 0:      # speed lines
            for i in range(4):
                yy = fy - 12 - i * 11
                pygame.draw.line(surf, (200, 225, 255),
                                 (cx - self.dash_dir * 22, yy),
                                 (cx - self.dash_dir * (55 + i * 10), yy), 2)

        cloak = [
            (cx - 9, fy - 36), (cx + 9, fy - 36),
            (cx + 14 + trail * 0.3, fy - 16), (cx + 17 + trail, fy),
            (cx + 8 + trail * 0.8, fy - 5), (cx + trail * 0.6, fy),
            (cx - 8 + trail * 0.8, fy - 5), (cx - 17 + trail, fy),
            (cx - 14 + trail * 0.3, fy - 16),
        ]
        pygame.draw.polygon(surf, (10, 10, 16), cloak)
        pygame.draw.polygon(surf, (150, 160, 190), cloak, 2)

        mask = (235, 235, 240)
        pygame.draw.polygon(surf, mask, [(cx - 8, fy - 47), (cx - 15, fy - 64), (cx - 3, fy - 50)])
        pygame.draw.polygon(surf, mask, [(cx + 8, fy - 47), (cx + 15, fy - 64), (cx + 3, fy - 50)])
        pygame.draw.ellipse(surf, mask, (cx - 11, fy - 50, 22, 20))
        pygame.draw.ellipse(surf, (10, 10, 16), (cx + f * 2 - 7, fy - 45, 5, 8))
        pygame.draw.ellipse(surf, (10, 10, 16), (cx + f * 2 + 2, fy - 45, 5, 8))


# =====================================================================
# ENEMIES (slower than the player, always chase the player's position)
# =====================================================================
class GroundEnemy(Body):
    def __init__(self, wave):
        side = random.choice([-1, 1])
        super().__init__(-40 if side == -1 else WIDTH + 10, GROUND_Y - 36, 34, 36)
        self.speed = min(1.3 + wave * 0.15, 3.4) * random.uniform(0.9, 1.15)
        self.health = 3 + wave // 2
        self.kx = 0.0
        self.jump_cd = 0
        self.flash = 0
        self.facing = 1

    def knock(self, ax, direction, power):
        self.kx = ax * 10 * power
        if direction == "up":
            self.vy = -9 * min(power, 1.8)
            self.on_ground = False

    def update(self, player):
        pcx, pcy = player.center
        ecx, ecy = self.center
        self.facing = 1 if pcx > ecx else -1
        target = self.facing * self.speed if abs(pcx - ecx) > 4 else 0
        self.vx += (target - self.vx) * 0.15
        self.x += self.vx + self.kx
        self.kx *= 0.82
        if abs(self.kx) < 0.2:
            self.kx = 0
        if self.jump_cd > 0:
            self.jump_cd -= 1
        if self.on_ground and self.jump_cd == 0 and pcy < ecy - 40 and abs(pcx - ecx) < 160:
            self.vy = -16.5
            self.jump_cd = 45
        if self.flash > 0:
            self.flash -= 1
        self.fall()

    def draw(self, surf):
        r = self.rect
        color = (255, 255, 255) if self.flash > 0 else (150, 55, 60)
        step = math.sin(self.x / 6) * 3
        pygame.draw.rect(surf, (90, 30, 35), (r.x + 5, r.bottom - 6 + step, 8, 6))
        pygame.draw.rect(surf, (90, 30, 35), (r.x + r.w - 13, r.bottom - 6 - step, 8, 6))
        pygame.draw.rect(surf, color, (r.x, r.y, r.w, r.h - 4), border_radius=12)
        ex = r.centerx + self.facing * 6
        pygame.draw.circle(surf, (255, 220, 120), (ex - 4, r.y + 12), 3)
        pygame.draw.circle(surf, (255, 220, 120), (ex + 4, r.y + 12), 3)


class FlyingEnemy(Body):
    def __init__(self, wave):
        if random.random() < 0.5:
            x, y = random.randint(0, WIDTH), -40
        else:
            x, y = random.choice([-40, WIDTH + 40]), random.randint(20, 250)
        super().__init__(x, y, 30, 24)
        self.speed = min(1.5 + wave * 0.12, 3.2) * random.uniform(0.9, 1.15)
        self.health = 2 + wave // 3
        self.kx, self.ky = 0.0, 0.0
        self.age = random.randint(0, 100)
        self.flash = 0

    def knock(self, ax, direction, power):
        self.kx = ax * 9 * power
        self.ky = {"up": -9, "down": 9, "side": -1}[direction] * power

    def update(self, player):
        pcx, pcy = player.center
        cx, cy = self.center
        dx, dy = pcx - cx, pcy - cy
        dist = math.hypot(dx, dy) or 1
        self.vx += (dx / dist * self.speed - self.vx) * 0.06
        self.vy += (dy / dist * self.speed - self.vy) * 0.06
        self.age += 1
        self.x += self.vx + self.kx
        self.y += self.vy + self.ky + math.sin(self.age * 0.2) * 0.8
        self.kx *= 0.82
        self.ky *= 0.82
        if abs(self.kx) < 0.2:
            self.kx = 0
        if abs(self.ky) < 0.2:
            self.ky = 0
        if self.y + self.h > GROUND_Y:
            self.y = GROUND_Y - self.h
        if self.flash > 0:
            self.flash -= 1

    def draw(self, surf):
        r = self.rect
        cx, cy = r.center
        flap = math.sin(self.age * 0.5) * 9
        wing = (255, 255, 255) if self.flash > 0 else (140, 120, 200)
        body = (255, 255, 255) if self.flash > 0 else (80, 60, 130)
        pygame.draw.polygon(surf, wing, [(cx - 5, cy - 2), (cx - 28, cy - 8 + flap), (cx - 10, cy + 5)])
        pygame.draw.polygon(surf, wing, [(cx + 5, cy - 2), (cx + 28, cy - 8 + flap), (cx + 10, cy + 5)])
        pygame.draw.ellipse(surf, body, r)
        pygame.draw.circle(surf, (255, 230, 120), (cx - 5, cy - 2), 3)
        pygame.draw.circle(surf, (255, 230, 120), (cx + 5, cy - 2), 3)


# =====================================================================
# WAVES
# =====================================================================
def spawn_enemy(wave):
    fly_chance = min(0.2 + wave * 0.07, 0.6)
    if random.random() < fly_chance:
        return FlyingEnemy(wave)
    return GroundEnemy(wave)


def spawn_interval(wave):
    return max(25, 100 - wave * 8)


# =====================================================================
# GAME STATE
# =====================================================================
player = None
enemies = []
kills = frames = spawn_timer = queue = banner = hitstop = shake = 0
streak = streak_timer = 0
wave = 1
game_over = False


def reset():
    global player, enemies, kills, frames, spawn_timer, queue, banner
    global hitstop, shake, wave, game_over, streak, streak_timer
    player = Player()
    enemies = []
    particles.clear()
    popups.clear()
    kills = frames = spawn_timer = queue = hitstop = shake = 0
    streak = streak_timer = 0
    wave = 1
    banner = 120
    game_over = False


reset()

# =====================================================================
# MAIN LOOP
# =====================================================================
while True:
    clock.tick(FPS)
    keys = pygame.key.get_pressed()

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
        if event.type == pygame.KEYDOWN:
            if game_over:
                if event.key == pygame.K_r:
                    reset()
            else:
                if event.key == pygame.K_SPACE:
                    player.press_jump()
                elif event.key in (pygame.K_j, pygame.K_x):
                    player.press_attack(False)
                elif event.key == pygame.K_k:
                    player.press_attack(True)
                elif event.key in (pygame.K_l, pygame.K_LSHIFT, pygame.K_RSHIFT):
                    player.press_dash(keys)
                elif event.key in (pygame.K_s, pygame.K_DOWN):
                    player.press_down()
        if event.type == pygame.KEYUP and event.key == pygame.K_SPACE and not game_over:
            player.release_jump()

    shake = max(0, shake - 1)
    banner = max(0, banner - 1)

    if not game_over:
        if hitstop > 0:
            hitstop -= 1
        else:
            frames += 1

            # ---- new wave? ----
            new_wave = frames // (WAVE_SECONDS * FPS) + 1
            if new_wave != wave:
                wave = new_wave
                banner = 120
                player.health = min(PLAYER_MAX_HP, player.health + HEAL_PER_WAVE)
                queue += min(2 + wave, 10)

            # ---- spawning ----
            spawn_timer += 1
            if spawn_timer >= spawn_interval(wave) and len(enemies) < MAX_ENEMIES:
                spawn_timer = 0
                enemies.append(spawn_enemy(wave))
            if queue > 0 and frames % 10 == 0 and len(enemies) < MAX_ENEMIES:
                enemies.append(spawn_enemy(wave))
                queue -= 1

            # ---- update ----
            player.update(keys)
            for e in enemies:
                e.update(player)

            if streak_timer > 0:
                streak_timer -= 1
            else:
                streak = 0

            # ---- slash hits enemies ----
            if player.attack_rect:
                atk = player.atk
                for e in enemies:
                    if e not in player.hit_enemies and player.attack_rect.colliderect(e.rect):
                        player.hit_enemies.append(e)
                        dmg = atk["damage"]
                        e.health -= dmg
                        e.flash = 6
                        away = 1 if e.center[0] > player.center[0] else -1
                        e.knock(away, player.attack_dir, atk["knock"])
                        spawn_sparks(*e.center, n=8 if dmg < 4 else 14)
                        popups.append([e.center[0], e.y - 6, str(dmg), 35, dmg >= 4])
                        hitstop = 3 if dmg < 4 else 5
                        if dmg >= 4:
                            shake = max(shake, 4)
                        streak += 1
                        streak_timer = 120
                        if player.attack_dir == "down":      # pogo bounce + refresh jumps
                            player.vy = -16 if atk["heavy"] else -14
                            player.on_ground = False
                            player.plunge = False
                            player.air_jumps = AIR_JUMPS
                            player.air_dash = True

            alive = []
            for e in enemies:
                if e.health <= 0:
                    kills += 1
                    spawn_sparks(*e.center, n=16)
                else:
                    alive.append(e)
            enemies = alive

            # ---- enemies hit the player ----
            if player.invincible == 0:
                for e in enemies:
                    if player.rect.colliderect(e.rect.inflate(-6, -6)):
                        player.take_hit(e)
                        shake = 10
                        streak = 0
                        spawn_sparks(*player.center, n=10)
                        break

            if player.health <= 0:
                game_over = True

    # particles + popups
    for p in particles:
        p[0] += p[2]
        p[1] += p[3]
        p[2] *= 0.9
        p[3] *= 0.9
        p[4] -= 1
    particles[:] = [p for p in particles if p[4] > 0]
    for pu in popups:
        pu[1] -= 0.8
        pu[3] -= 1
    popups[:] = [pu for pu in popups if pu[3] > 0]

    # =================================================================
    # DRAW
    # =================================================================
    world.blit(bg, (0, 0))
    for p in platforms:
        pygame.draw.rect(world, (18, 20, 32), p)
        pygame.draw.rect(world, (110, 125, 165), (p.x, p.y, p.w, 3))
    for e in enemies:
        e.draw(world)
    player.draw(world)
    draw_slash(world, player)
    for p in particles:
        pygame.draw.circle(world, (255, 255, 255), (int(p[0]), int(p[1])), p[4] // 5 + 1)
    for pu in popups:
        txt = dmg_font.render(pu[2], True, (255, 190, 90) if pu[4] else (255, 240, 200))
        world.blit(txt, txt.get_rect(center=(pu[0], pu[1])))

    ox = random.randint(-shake, shake) if shake else 0
    oy = random.randint(-shake, shake) if shake else 0
    screen.fill((0, 0, 0))
    screen.blit(world, (ox, oy))

    # ---- HUD ----
    for i in range(PLAYER_MAX_HP):
        pos = (28 + i * 28, 28)
        if i < player.health:
            pygame.draw.circle(screen, (240, 240, 245), pos, 10)
        else:
            pygame.draw.circle(screen, (110, 115, 140), pos, 10, 2)
    seconds = frames // FPS
    score = kills * 10 + seconds
    next_in = WAVE_SECONDS - (frames % (WAVE_SECONDS * FPS)) // FPS
    screen.blit(font.render(f"Wave {wave}   (next in {next_in}s)", True, (255, 255, 255)), (15, 50))
    screen.blit(font.render(f"Score: {score}   Kills: {kills}", True, (255, 255, 255)), (15, 78))
    dash_ready = player.dash_cd == 0 and (player.on_ground or player.air_dash)
    pygame.draw.rect(screen, (120, 200, 255) if dash_ready else (70, 80, 100), (15, 108, 60, 6), border_radius=3)
    screen.blit(small_font.render("DASH", True, (150, 155, 180)), (82, 104))
    if streak >= 2:
        st = font.render(f"{streak} HITS", True, (255, 210, 120))
        screen.blit(st, st.get_rect(topright=(WIDTH - 20, 15)))
    screen.blit(small_font.render(
        "A/D move   SPACE jump (press twice = double jump)   L dash/dodge   J light attack (chain 3 = finisher)   K heavy attack",
        True, (150, 155, 180)), (15, HEIGHT - 46))
    screen.blit(small_font.render(
        "Hold W + J/K = up attack   TAP S in the air = DOWN STRIKE   TAP S on a platform = drop through",
        True, (150, 155, 180)), (15, HEIGHT - 26))

    if banner > 0 and not game_over:
        txt = big_font.render(f"WAVE {wave}", True, (255, 255, 255))
        txt.set_alpha(min(255, banner * 6))
        screen.blit(txt, txt.get_rect(center=(WIDTH // 2, 130)))

    if game_over:
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 170))
        screen.blit(overlay, (0, 0))
        txt = big_font.render("GAME OVER", True, (255, 90, 90))
        screen.blit(txt, txt.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 40)))
        sub = font.render(f"You reached wave {wave}   -   Score: {score}   -   Press R to restart",
                          True, (255, 255, 255))
        screen.blit(sub, sub.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 25)))

    pygame.display.flip()