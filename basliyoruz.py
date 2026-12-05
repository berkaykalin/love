import math
import random
import pygame

                                                              
                                                               
                               
                                       
                                                              

W, H = 430, 764
STAGE_H = 430                                                              
TEXT = "BAŞLIYORUZ"
SUB = "@teknokodhane"
FPS = 60

BG = (3, 5, 10)
CENTER_BG = (15, 23, 42)
BLUE = (56, 189, 248)
PURPLE = (192, 132, 252)
GREEN = (52, 211, 153)
ORANGE = (251, 146, 60)
YELLOW = (251, 191, 36)
PINK = (244, 114, 182)
GRAY = (100, 116, 139)
LINE_NUM = (71, 85, 105)
TEXT_COL = (226, 232, 240)
COLORS = [BLUE, PURPLE, GREEN, YELLOW, PINK]

                    
T_FLOAT = 2.5                                  
T_GATHER = 6.5                           
T_BANG = 7.6                                 
T_END = 15.5                                               

pygame.init()
screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("TeknoKodhane - BAŞLIYORUZ")
clock = pygame.time.Clock()

MONO = "consolas,couriernew,lucidaconsole,monospace"
mono = pygame.font.SysFont(MONO, 13)
small = pygame.font.SysFont(MONO, 11)
sub_font = pygame.font.SysFont("arial", 20, bold=True)


def clamp01(v):
    return max(0.0, min(1.0, v))


def scale(c, k):
    return (int(c[0] * k), int(c[1] * k), int(c[2] * k))


                                 
def make_bg():
    s = pygame.Surface((W, H))
    s.fill(BG)
    cx, cy = W // 2, int(STAGE_H * 0.45)
    maxr = 340
    for r in range(maxr, 0, -3):
        k = (1 - r / maxr) ** 2
        c = tuple(int(BG[i] + (CENTER_BG[i] - BG[i]) * k) for i in range(3))
        pygame.draw.circle(s, c, (cx, cy), r)
    return s


bg = make_bg()
stars = [(random.uniform(0, W), random.uniform(0, STAGE_H), random.uniform(0, 6.28))
         for _ in range(45)]


                                               
def build_targets():
    font = pygame.font.SysFont("arial", 50, bold=True)
    surf = font.render(TEXT, True, (255, 255, 255)).convert_alpha()
    tw, th = surf.get_size()
    ox, oy = (W - tw) // 2, (STAGE_H - th) // 2 - 10
    pts = []
    for y in range(0, th, 2):
        for x in range(0, tw, 2):
            if surf.get_at((x, y))[3] > 120:
                pts.append((ox + x, oy + y))
    return pts


targets = build_targets()
TX = sum(p[0] for p in targets) / len(targets)
TY = sum(p[1] for p in targets) / len(targets)


                                
class Bubble:
    def __init__(self, tx, ty):
        self.x = random.uniform(0, W)
        self.y = random.uniform(0, STAGE_H)
        self.tx, self.ty = tx, ty
        self.vx = random.uniform(-0.5, 0.5)
        self.vy = random.uniform(-0.8, -0.2)
        self.r = random.uniform(2, 5)
        self.r_draw = self.r
        self.color = random.choice(COLORS)
        self.phase = random.uniform(0, 6.28)
        self.delay = random.uniform(0, 1.0)                                   
        self.born = random.uniform(0, 1.6)                         
        self.appear = 0.0
        self.ease = 0.0

    def update(self, t):
        self.appear = clamp01((t - self.born) / 0.7)
        k = clamp01((t - T_FLOAT - self.delay) / (T_GATHER - T_FLOAT))
        ease = k * k * (3 - 2 * k)
        self.ease = ease

        shimmer = ease * 0.7
        gx = self.tx + math.sin(t * 4 + self.phase) * shimmer
        gy = self.ty + math.cos(t * 3.3 + self.phase) * shimmer
        pull = 0.0 if t < T_FLOAT else 0.01 + 0.09 * ease

        drift = 1 - ease
        self.x += (gx - self.x) * pull + (self.vx + math.sin(t * 2 + self.phase) * 0.3) * drift
        self.y += (gy - self.y) * pull + self.vy * drift

        if t < T_FLOAT:
            if self.y < -10:
                self.y = STAGE_H + 10
            if self.x < -10:
                self.x = W + 10
            if self.x > W + 10:
                self.x = -10

        self.r_draw = (self.r + (1.1 - self.r) * ease) * self.appear

    def draw(self, surf):
        if self.appear <= 0:
            return
        mix = self.ease * 0.55
        base = self.color
        c = (int(base[0] * (1 - mix) + 210 * mix),
             int(base[1] * (1 - mix) + 240 * mix),
             int(base[2] * (1 - mix) + 255 * mix))
        c = scale(c, self.appear)
        r = int(self.r_draw)
        x, y = int(self.x), int(self.y)
        if r <= 1:
            surf.fill(c, (x, y, 2, 2))
        else:
            pygame.draw.circle(surf, c, (x, y), r)
            if r > 2:
                pygame.draw.circle(surf, (255, 255, 255),
                                   (int(x - r * 0.3), int(y - r * 0.3)), max(1, r // 3))


class Spark:
    def __init__(self, x, y, color, vx, vy, life=None):
        self.x, self.y = x, y
        self.vx, self.vy = vx, vy
        self.life = life if life else random.uniform(0.9, 1.6)
        self.max = self.life
        self.color = color

    def update(self, dt):
        self.x += self.vx
        self.y += self.vy
        self.vy += 0.035
        self.vx *= 0.985
        self.vy *= 0.99
        self.life -= dt

    def draw(self, surf):
        if random.random() < 0.08:                  
            return
        k = clamp01(self.life / self.max)
        surf.fill(scale(self.color, k), (int(self.x), int(self.y), 2, 2))


class Rocket:
    def __init__(self):
        self.x = random.uniform(50, W - 50)
        self.y = STAGE_H + 5
        self.ty = random.uniform(50, 190)
        self.vy = -random.uniform(6, 8)
        self.color = random.choice(COLORS)

    def update(self):
        self.y += self.vy
        self.vy *= 0.985
        return self.y <= self.ty or abs(self.vy) < 1.0

    def draw(self, surf):
        surf.fill((255, 225, 170), (int(self.x), int(self.y), 2, 5))


class Ring:
    def __init__(self, x, y, color, delay=0.0):
        self.x, self.y = x, y
        self.r = 4.0
        self.color = color
        self.delay = delay
        self.life = 1.0

    def update(self, dt):
        if self.delay > 0:
            self.delay -= dt
            return
        self.r += 7
        self.life -= dt * 1.1

    def draw(self, surf):
        if self.delay > 0 or self.life <= 0:
            return
        pygame.draw.circle(surf, scale(self.color, clamp01(self.life)),
                           (int(self.x), int(self.y)), int(self.r), 3)


                             
bubbles, sparks, rockets, rings = [], [], [], []
t = 0.0
next_fw = 1.2
banged = False
flash = 0.0
shake = 0.0

trail = pygame.Surface((W, STAGE_H))
flash_surf = pygame.Surface((W, STAGE_H))
flash_surf.fill((255, 255, 255))
sub_img = sub_font.render(SUB, True, (186, 230, 253))


def reset():
    global bubbles, sparks, rockets, rings, t, next_fw, banged, flash, shake
    bubbles = [Bubble(x, y) for x, y in targets]
    sparks, rockets, rings = [], [], []
    t = 0.0
    next_fw = 1.2
    banged = False
    flash = 0.0
    shake = 0.0
    trail.fill((0, 0, 0))


def explode(x, y, color, ring=False):
    n = random.randint(45, 70)
    col2 = random.choice(COLORS)
    for i in range(n):
        a = (i / n) * 6.283 if ring else random.uniform(0, 6.283)
        s = 2.7 if ring else random.uniform(0.8, 3.4)
        c = color if random.random() < 0.7 else col2
        sparks.append(Spark(x, y, c, math.cos(a) * s, math.sin(a) * s))


def bang():
    global banged, flash, shake
    banged = True
    flash = 1.0
    shake = 0.45
    rings.append(Ring(TX, TY, BLUE))
    rings.append(Ring(TX, TY, PURPLE, delay=0.12))
    for _ in range(150):
        px, py = random.choice(targets)
        dx, dy = px - TX, py - TY
        d = math.hypot(dx, dy) or 1
        s = random.uniform(1.5, 4.5)
        sparks.append(Spark(px, py, random.choice(COLORS), dx / d * s, dy / d * s - 0.5))
    explode(80, 110, PINK, ring=True)
    explode(350, 100, YELLOW, ring=True)
    explode(W / 2, 70, GREEN)


                                     
CODE = [
    [("// TeknoKodhane Yayında", GRAY)],
    [("const ", PURPLE), ("start", BLUE), (" = () => {", TEXT_COL)],
    [("  const ", PURPLE), ("channel = ", TEXT_COL), ('"@teknokodhane"', GREEN), (";", TEXT_COL)],
    [("  const ", PURPLE), ("label = ", TEXT_COL), ('"BAŞLIYORUZ"', GREEN), (";", TEXT_COL)],
    [("  render", BLUE), ("({ fps: ", TEXT_COL), ("60", ORANGE), (", mode: ", TEXT_COL),
     ('"NEON"', GREEN), (" });", TEXT_COL)],
    [("};", TEXT_COL)],
    [("function ", PURPLE), ("assemble", BLUE), ("(word) {", TEXT_COL)],
    [("  return ", PURPLE), ("word.", TEXT_COL), ("split", BLUE), ("(", TEXT_COL),
     ('""', GREEN), (");", TEXT_COL)],
    [("}", TEXT_COL)],
    [("start", BLUE), ("();", TEXT_COL)],
]
LINE_H = 19
TOTAL_H = LINE_H * len(CODE)
HEADER_H = 32

EDITOR = pygame.Rect(17, STAGE_H + 8, W - 34, 205)
TERM = pygame.Rect(17, EDITOR.bottom + 8, W - 34, H - 16 - (EDITOR.bottom + 8))
CODE_AREA = pygame.Rect(EDITOR.x + 1, EDITOR.y + HEADER_H, EDITOR.w - 2, EDITOR.h - HEADER_H - 1)
scroll = 0.0


def draw_editor(fps_val):
    pygame.draw.rect(screen, (10, 15, 28), EDITOR, border_radius=12)
    header = pygame.Rect(EDITOR.x, EDITOR.y, EDITOR.w, HEADER_H)
    pygame.draw.rect(screen, (15, 23, 42), header,
                     border_top_left_radius=12, border_top_right_radius=12)
    pygame.draw.line(screen, (24, 52, 74), (EDITOR.x, EDITOR.y + HEADER_H),
                     (EDITOR.right - 1, EDITOR.y + HEADER_H))
    cy = EDITOR.y + HEADER_H // 2
    for i, c in enumerate([(239, 68, 68), (245, 158, 11), (16, 185, 129)]):
        pygame.draw.circle(screen, c, (EDITOR.x + 18 + i * 15, cy), 4)
    title = small.render("basliyoruz.js", True, (148, 163, 184))
    screen.blit(title, title.get_rect(center=(EDITOR.centerx, cy)))
    status = small.render("● %d FPS" % round(fps_val), True, GREEN)
    screen.blit(status, status.get_rect(midright=(EDITOR.right - 12, cy)))
    pygame.draw.rect(screen, (30, 80, 115), EDITOR, width=1, border_radius=12)

    screen.set_clip(CODE_AREA)
    for k in range(len(CODE) * 3):
        y = CODE_AREA.y + 8 + k * LINE_H - scroll
        if y < CODE_AREA.y - LINE_H or y > CODE_AREA.bottom:
            continue
        idx = k % len(CODE)
        screen.blit(mono.render("%02d" % (idx + 1), True, LINE_NUM), (CODE_AREA.x + 12, y))
        x = CODE_AREA.x + 12 + 30
        for text, color in CODE[idx]:
            img = mono.render(text, True, color)
            screen.blit(img, (x, y))
            x += img.get_width()
    screen.set_clip(None)


                                
TERM_LINES = [
    (0.6, "$ node basliyoruz.js", TEXT_COL),
    (1.5, "> baloncuklar olusturuluyor...", BLUE),
    (3.0, "> parcaciklar birlesiyor...", PURPLE),
    (5.0, "> havai fisekler hazir", YELLOW),
    (6.4, "> yazi olusuyor...", ORANGE),
    (7.7, "> BAŞLIYORUZ  [OK]", GREEN),
]


def draw_terminal(tm):
    pygame.draw.rect(screen, (6, 10, 20), TERM, border_radius=10)
    pygame.draw.rect(screen, (30, 80, 115), TERM, width=1, border_radius=10)
    screen.blit(small.render("terminal", True, (148, 163, 184)), (TERM.x + 12, TERM.y + 6))
    screen.set_clip(TERM)

    lines = []
    for start, text, color in TERM_LINES:
        if tm >= start:
            n = int((tm - start) * 45)
            lines.append((text[:n], color))
    visible = lines[-4:] if lines else [("$ ", TEXT_COL)]

    y = TERM.y + 26
    end_x = TERM.x + 12
    for txt, col in visible:
        end_x = TERM.x + 12
        if txt:
            img = mono.render(txt, True, col)
            screen.blit(img, (end_x, y))
            end_x += img.get_width()
        y += 16
    if int(tm * 2) % 2 == 0:
        pygame.draw.rect(screen, GREEN, (end_x + 2, y - 16 + 2, 7, 11))
    screen.set_clip(None)


                                 
reset()
running = True
while running:
    dt = clock.tick(FPS) / 1000.0
    t += dt
    for e in pygame.event.get():
        if e.type == pygame.QUIT:
            running = False
        elif e.type == pygame.KEYDOWN:
            if e.key == pygame.K_ESCAPE:
                running = False
            elif e.key == pygame.K_r:
                reset()

    if t > T_END:
        reset()

                                                              
    if t > next_fw:
        rockets.append(Rocket())
        next_fw = t + (random.uniform(0.25, 0.5) if t > T_BANG else random.uniform(1.2, 2.2))

    if t >= T_BANG and not banged:
        bang()

                                                    
    trail.fill((16, 16, 16), special_flags=pygame.BLEND_RGB_SUB)

    for r in rockets[:]:
        if r.update():
            explode(r.x, r.y, r.color, ring=random.random() < 0.3)
            rockets.remove(r)
        else:
            r.draw(trail)

    for s in sparks:
        s.update(dt)
        s.draw(trail)
    sparks = [s for s in sparks if s.life > 0]

    for b in bubbles:
        b.update(t)
        b.draw(trail)

    for ring in rings:
        ring.update(dt)
        ring.draw(trail)
    rings = [r for r in rings if r.life > 0]

                                                  
    glow = pygame.transform.smoothscale(
        pygame.transform.smoothscale(trail, (W // 6, STAGE_H // 6)), (W, STAGE_H))

    ox = oy = 0
    if shake > 0:
        shake = max(0.0, shake - dt)
        amp = int(5 * shake / 0.45) + 1
        ox, oy = random.randint(-amp, amp), random.randint(-amp, amp)

    screen.blit(bg, (0, 0))
    screen.set_clip((0, 0, W, STAGE_H))
    for sx, sy, ph in stars:
        k = 0.35 + 0.35 * math.sin(t * 2 + ph)
        screen.fill(scale((200, 220, 255), k), (int(sx), int(sy), 1, 1))
    screen.blit(trail, (ox, oy), special_flags=pygame.BLEND_RGB_ADD)
    screen.blit(glow, (ox, oy), special_flags=pygame.BLEND_RGB_ADD)
    screen.blit(glow, (ox, oy), special_flags=pygame.BLEND_RGB_ADD)

                                                

    if banged:
        a = clamp01((t - T_BANG) / 0.8)
        sub_img.set_alpha(int(255 * a))
        screen.blit(sub_img, sub_img.get_rect(center=(W // 2, int(TY) + 55)))

                   
    if flash > 0:
        flash = max(0.0, flash - dt * 2.5)
        flash_surf.set_alpha(int(150 * flash))
        screen.blit(flash_surf, (0, 0))
    screen.set_clip(None)

                                                 
    scroll += 0.6
    if scroll >= TOTAL_H:
        scroll = 0.0
    draw_editor(clock.get_fps())
    draw_terminal(t)

    pygame.display.flip()

pygame.quit()