#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
REGALO -> CORIANDOLI -> ORSO COL CUORE  (tutto in ASCII colorato)
 
Come funziona
-------------
Ogni fotogramma viene prima "disegnato" normalmente (poligoni ed ellissi) su una
superficie nascosta, poi ridotta a una griglia di celle (una per carattere).
Per ogni cella si guarda colore e luminosita':
    - la luminosita' sceglie il carattere  (. : - = + * # % @ ...)
    - il colore tinge il carattere
Il risultato e' un'immagine fatta solo di lettere colorate.
 
Sequenza:  regalo -> click -> il fiocco si scioglie -> il coperchio vola via,
le pareti si aprono -> esplosione di coriandoli ASCII -> l'orso esce con il cuore.
 
Requisiti:   pip install pygame
Avvio:       python regalo_orso_ascii.py
 
Comandi:  click sul regalo (o SPAZIO) = apri   |   R o click a fine animazione = ricomincia
          F = schermo intero             |   ESC = esci
"""
import math
import random
import sys
import time
 
import pygame
 
# ----------------------------------------------------------------------------
# Impostazioni
# ----------------------------------------------------------------------------
W, H = 1000, 700          # dimensione finestra
FPS = 30
FONT_SIZE = 12            # piu' piccolo = piu' dettaglio ASCII (e piu' pesante)
LOVE_TEXT = "I LOVE YOU"
 
# 8 livelli di luminosita'; ogni livello ha 4 caratteri tra cui sceglie a caso
# (fisso per cella) per dare l'effetto "codice che brilla"
RAMP = [".'`,", ":;!i", "-~=_", "+<>1", "*x?/", "o0O#", "%&8B", "@WM#"]
 
CONFETTI_CHARS = "*+o~^x#%&@=<>/\\|$?"
CONFETTI_COLORS = [
    (255, 80, 120), (80, 200, 255), (255, 220, 60), (120, 255, 140),
    (200, 120, 255), (255, 150, 50), (255, 255, 255), (60, 255, 220),
]
 
# Colori scena
BOX = (225, 60, 110)
BOX_D = (185, 40, 90)
LID = (248, 98, 142)
RIB = (250, 235, 245)
 
# Geometria regalo
GX = W // 2
GYB = 560                 # base del regalo
GH = 190                  # altezza scatola
GW = 150                  # mezza larghezza scatola
 
# Tempi (secondi dal click)
T_SHAKE = 0.5
T_UNTIE = 1.2             # durata scioglimento fiocco (parte dopo T_SHAKE)
T_OPEN_AT = 1.7
T_OPEN = 1.1
T_BURST = 2.0
T_BEAR_AT = 3.6
T_BEAR = 1.3
T_END = 6.0               # dopo questo istante un click ricomincia
 
 
# ----------------------------------------------------------------------------
# Utilita'
# ----------------------------------------------------------------------------
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))
 
 
def ease_io(x):
    return x * x * (3 - 2 * x)
 
 
def ease_back(x):
    c1 = 1.70158
    c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2
 
 
def dim(c, k):
    return tuple(int(clamp(v * k, 0, 255)) for v in c)
 
 
def ep(cx, cy, rx, ry, ang=0.0, n=36):
    """Punti di un'ellisse ruotata."""
    ca, sa = math.cos(ang), math.sin(ang)
    pts = []
    for i in range(n):
        t = 2 * math.pi * i / n
        x, y = rx * math.cos(t), ry * math.sin(t)
        pts.append((cx + x * ca - y * sa, cy + x * sa + y * ca))
    return pts
 
 
def rot(pts, ang, pivot, off=(0.0, 0.0)):
    ca, sa = math.cos(ang), math.sin(ang)
    px, py = pivot
    return [(px + (x - px) * ca - (y - py) * sa + off[0],
             py + (x - px) * sa + (y - py) * ca + off[1]) for x, y in pts]
 
 
def heart(cx, cy, k, n=64):
    pts = []
    for i in range(n):
        t = 2 * math.pi * i / n
        x = 16 * math.sin(t) ** 3
        y = (13 * math.cos(t) - 5 * math.cos(2 * t)
             - 2 * math.cos(3 * t) - math.cos(4 * t))
        pts.append((cx + x * k, cy - y * k))
    return pts
 
 
# ----------------------------------------------------------------------------
# Disegno delle scene (su superficie nascosta, poi trasformata in ASCII)
# ----------------------------------------------------------------------------
def draw_bow(s, cx, cy, ut, wig):
    """Fiocco: due anelli + nodo + code. ut = 0..1 (scioglimento)."""
    if ut >= 1:
        return
    k = (1 - ut) ** 1.5            # dissolvenza
    sc = 1 + 0.35 * ut
    spread = 90 * ut
    for sg in (-1, 1):             # code
        tail = [(cx, cy + 4), (cx + sg * 18, cy + 10),
                (cx + sg * (70 + spread * 1.4), cy + 78 + 80 * ut),
                (cx + sg * (48 + spread * 1.4), cy + 84 + 80 * ut)]
        pygame.draw.polygon(s, dim((235, 225, 255), k), tail)
    for sg, col in ((-1, (255, 255, 255)), (1, (205, 215, 255))):   # anelli
        ang = -sg * (0.48 + 0.5 * ut) + wig
        pts = ep(cx + sg * (62 * sc + spread), cy - 30 * sc + 55 * ut,
                 64 * sc, 34 * sc, ang)
        pygame.draw.polygon(s, dim(col, k), pts, 12)
    pygame.draw.polygon(s, dim((255, 255, 255), k), ep(cx, cy - 8, 26, 22))
 
 
def draw_gift(s, T, ut, ot, now, idle):
    """Regalo completo. ut = scioglimento fiocco, ot = apertura (0..1)."""
    dx = dy = wig = 0.0
    if idle:
        dy = math.sin(now * 2.4) * 4
        wig = math.sin(now * 3) * 0.03
    elif T < T_SHAKE:
        dx = math.sin(T * 70) * 9 * (T / T_SHAKE)
        wig = math.sin(T * 50) * 0.12 * (T / T_SHAKE)
 
    cx, yb = GX + dx, GYB + dy
    x0, x1 = cx - GW, cx + GW
    ytop = yb - GH
    e = ease_io(ot)
    th = e * math.pi / 2
 
    # pavimento interno (visibile solo a scatola aperta)
    pygame.draw.polygon(s, dim(BOX_D, 0.7),
                        [(x0, yb), (x1, yb), (x1 - 18, yb - 48), (x0 + 18, yb - 48)])
 
    # pareti laterali che si abbattono verso l'esterno
    if e > 0.02:
        for sg in (-1, 1):
            xe = cx + sg * GW
            b = (xe + sg * GH * math.sin(th), yb - GH * math.cos(th))
            pts = [(xe, yb), b, (b[0], b[1] - 48), (xe, yb - 48)]
            pygame.draw.polygon(s, BOX_D, pts)
 
    # parete frontale che si abbatte in avanti
    topy = yb - GH * (1 - e) + 70 * e
    ext = 60 * e
    pygame.draw.polygon(s, BOX, [(x0, yb), (x1, yb), (x1 + ext, topy), (x0 - ext, topy)])
    pygame.draw.polygon(s, dim(BOX, 0.62), [(x1 - 55, yb), (x1, yb), (x1 + ext, topy), (x1 - 55 + ext * 0.6, topy)])
    r = (2 * GW + 2 * ext) / (2 * GW)
    bw = 30
    pygame.draw.polygon(s, RIB, [(cx - bw, yb), (cx + bw, yb),
                                 (cx + bw * r, topy), (cx - bw * r, topy)])
 
    # bagliore dorato all'apertura
    if 0 < ot < 1:
        inten = math.sin(math.pi * ot) * 0.9
        pygame.draw.polygon(s, dim((255, 225, 120), inten),
                            ep(cx, ytop - 10, 150, 38))
        pygame.draw.polygon(s, dim((255, 255, 220), inten),
                            ep(cx, ytop - 10, 80, 20))
 
    # coperchio (vola via ruotando e sparisce)
    lw, lh = GW + 22, 56
    fade = 1 - clamp((e - 0.6) / 0.4)
    if fade > 0:
        lid = [(cx - lw, ytop - lh), (cx + lw, ytop - lh), (cx + lw, ytop), (cx - lw, ytop)]
        band = [(cx - bw, ytop - lh), (cx + bw, ytop - lh), (cx + bw, ytop), (cx - bw, ytop)]
        piv = (cx, ytop - lh / 2)
        off = (e * 170, -e * 260)
        pygame.draw.polygon(s, dim(LID, fade), rot(lid, e * 0.7, piv, off))
        pygame.draw.polygon(s, dim(RIB, fade), rot(band, e * 0.7, piv, off))
 
    # fiocco
    draw_bow(s, cx, ytop - lh, ut, wig)
 
 
def draw_bear(s, ax, ay, k, t):
    """Orso seduto che tiene il cuore. (ax, ay) = punto sul pavimento, k = scala.
    Ritorna centro e larghezza del cuore (per scriverci sopra il testo)."""
    body = (84, 62, 150)
    dark = (62, 44, 118)
    belly = (215, 195, 250)
    light = (232, 214, 252)
    pink = (255, 140, 180)
 
    def P(x, y):
        return ax + x * k, ay + y * k
 
    def E(x, y, rx, ry, ang=0.0):
        c = P(x, y)
        return ep(c[0], c[1], rx * k, ry * k, ang)
 
    poly = pygame.draw.polygon
    # orecchie
    for sg in (-1, 1):
        poly(s, (100, 76, 172), E(sg * 74, -392, 38, 38))
        poly(s, light, E(sg * 74, -392, 20, 20))
    # corpo + pancia
    poly(s, body, E(0, -135, 120, 138))
    poly(s, belly, E(0, -122, 80, 100))
    # gambe e piedi
    for sg in (-1, 1):
        poly(s, dark, E(sg * 98, -30, 62, 44))
        poly(s, light, E(sg * 104, -28, 34, 26))
    # testa
    poly(s, (100, 76, 172), E(0, -322, 94, 88))
    poly(s, light, E(0, -296, 52, 38))                     # muso
    poly(s, (170, 60, 120), E(0, -312, 20, 13))            # naso
    for sg in (-1, 1):
        poly(s, (0, 0, 0), E(sg * 38, -340, 15, 19))        # occhi (buchi neri)
        poly(s, pink, E(sg * 64, -300, 13, 9))             # guance
    pygame.draw.lines(s, (170, 60, 120), False,
                      [P(-14, -293), P(-7, -285), P(0, -293), P(7, -285), P(14, -293)],
                      max(1, int(3 * k)))
    # braccia (inclinate verso il cuore)
    for sg in (-1, 1):
        poly(s, dark, E(sg * 112, -175, 34, 88, sg * 0.35))
    # cuore che pulsa
    hk = 5.4 * (1 + 0.07 * max(0.0, math.sin(t * 6)))
    hc = P(0, -170)
    poly(s, (160, 20, 40), heart(hc[0], hc[1], hk * 1.09 * k))
    poly(s, (236, 40, 72), heart(hc[0], hc[1], hk * k))
    poly(s, (255, 130, 150), E(-40, -200, 16, 9, -0.6))
    return hc[0], hc[1] + hk * k * 1.0, 32 * hk * k
 
 
# ----------------------------------------------------------------------------
# Coriandoli
# ----------------------------------------------------------------------------
class Confetto:
    __slots__ = ("x", "y", "vx", "vy", "ch", "col", "ph", "age")
 
    def __init__(self, x, y, vx, vy):
        self.x, self.y, self.vx, self.vy = x, y, vx, vy
        self.ch = random.choice(CONFETTI_CHARS)
        self.col = random.choice(CONFETTI_COLORS)
        self.ph = random.uniform(0, 6.28)
        self.age = 0.0
 
    def update(self, dt):
        self.age += dt
        self.vy += 500 * dt
        self.vx *= max(0.0, 1 - 0.9 * dt)
        if self.vy > 130:                       # cadono lenti, svolazzando
            self.vy += (130 - self.vy) * min(1.0, 4 * dt)
        self.x += (self.vx + math.sin(self.age * 6 + self.ph) * 40) * dt
        self.y += self.vy * dt
        if random.random() < 0.05:              # ogni tanto cambia simbolo
            self.ch = random.choice(CONFETTI_CHARS)
 
 
# ----------------------------------------------------------------------------
# Applicazione
# ----------------------------------------------------------------------------
class App:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((W, H))
        pygame.display.set_caption("Regalo ASCII")
        self.font = self._load_font()
        self.cw, self.ch = self.font.size("M")
        self.cols, self.rows = W // self.cw, H // self.ch
        self.sx, self.sy = W / self.cols, H / self.rows
        self.ox = (W - self.cols * self.cw) // 2
        self.oy = (H - self.rows * self.ch) // 2
        self.scene = pygame.Surface((W, H))
        self.cache = {}
        n = self.cols * self.rows
        self.pick = [random.randrange(4) for _ in range(n)]
        self.stars = [(random.randrange(self.cols), random.randrange(self.rows),
                       random.uniform(0, 6.28), random.random() < 0.25) for _ in range(90)]
        self.tobytes = getattr(pygame.image, "tobytes", None) or pygame.image.tostring
        self.clock = pygame.time.Clock()
        self.fullscreen = False
        self.reset()
 
    @staticmethod
    def _load_font():
        names = "dejavusansmono,consolas,couriernew,menlo,liberationmono,monospace"
        path = pygame.font.match_font(names)
        if path:
            return pygame.font.Font(path, FONT_SIZE)
        return pygame.font.Font(None, FONT_SIZE + 4)
 
    def reset(self):
        self.state = "idle"
        self.T = 0.0
        self.parts = []
        self.burst_done = False
        self.rain_acc = 0.0
 
    def start(self):
        self.state = "play"
        self.T = 0.0
 
    # ---- input ------------------------------------------------------------
    def on_click(self, pos):
        if self.state == "idle":
            if GX - GW - 40 <= pos[0] <= GX + GW + 40 and 200 <= pos[1] <= GYB + 20:
                self.start()
        elif self.T > T_END:
            self.reset()
 
    def handle_events(self):
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                return False
            if ev.type == pygame.KEYDOWN:
                if ev.key == pygame.K_ESCAPE:
                    return False
                if ev.key == pygame.K_r:
                    self.reset()
                if ev.key in (pygame.K_SPACE, pygame.K_RETURN) and self.state == "idle":
                    self.start()
                if ev.key == pygame.K_f:
                    self.fullscreen = not self.fullscreen
                    flags = pygame.FULLSCREEN | pygame.SCALED if self.fullscreen else 0
                    self.screen = pygame.display.set_mode((W, H), flags)
            if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
                self.on_click(ev.pos)
        return True
 
    # ---- logica -----------------------------------------------------------
    def spawn_burst(self):
        cx, y = GX, GYB - GH - 20
        for _ in range(380):
            a = random.uniform(-math.pi * 0.95, -math.pi * 0.05)
            sp = random.uniform(300, 850)
            self.parts.append(Confetto(cx + random.uniform(-70, 70), y,
                                       math.cos(a) * sp, math.sin(a) * sp))
 
    def update(self, dt):
        if self.state == "play":
            self.T += dt
            if self.T >= T_BURST and not self.burst_done:
                self.burst_done = True
                self.spawn_burst()
            if self.T >= T_BEAR_AT + 0.6:           # pioggia leggera di coriandoli
                self.rain_acc += dt * 28
                while self.rain_acc >= 1 and len(self.parts) < 900:
                    self.rain_acc -= 1
                    self.parts.append(Confetto(random.uniform(0, W), -10,
                                               random.uniform(-20, 20),
                                               random.uniform(60, 130)))
        for p in self.parts:
            p.update(dt)
        self.parts = [p for p in self.parts if p.y < H + 20 and -60 < p.x < W + 60]
 
    # ---- render -----------------------------------------------------------
    def glyph(self, c, col):
        key = (c, col[0] // 24, col[1] // 24, col[2] // 24)
        g = self.cache.get(key)
        if g is None:
            q = tuple(min(255, k * 24 + 12) for k in key[1:])
            g = self.font.render(c, True, q)
            self.cache[key] = g
        return g
 
    def draw_scene(self, now):
        s = self.scene
        s.fill((0, 0, 0))
        text_info = None
        if self.state == "idle":
            draw_gift(s, 0, 0, 0, now, True)
        else:
            T = self.T
            ut = clamp((T - T_SHAKE) / T_UNTIE)
            ot = clamp((T - T_OPEN_AT) / T_OPEN)
            bu = clamp((T - T_BEAR_AT) / T_BEAR)
            draw_gift(s, T, ut, ot, now, False)
            if bu > 0:
                k = max(0.02, ease_back(bu))
                ay = (GYB - 90) + 90 * ease_io(bu) + 0   # esce dalla scatola e si posa
                ax = GX + math.sin(T * 2) * 5 * bu
                hx, hy, hw = draw_bear(s, ax, ay, k, T)
                if k > 0.75:
                    text_info = (hx, hy)
        return text_info
 
    def render(self):
        now = time.time()
        text_info = self.draw_scene(now)
        cols, rows = self.cols, self.rows
        small = pygame.transform.smoothscale(self.scene, (cols, rows))
        data = self.tobytes(small, "RGB")
 
        N = cols * rows
        chars = [" "] * N
        colors = [None] * N
        pick = self.pick
        for i in range(N):
            j = i * 3
            r, g, b = data[j], data[j + 1], data[j + 2]
            m = r if r > g else g
            if b > m:
                m = b
            if m < 22:
                continue
            v = m / 255.0
            chars[i] = RAMP[min(7, int(v * 8))][pick[i]]
            f = 255.0 / m * (0.6 + 0.4 * v)
            colors[i] = (min(255, int(r * f)), min(255, int(g * f)), min(255, int(b * f)))
 
        # stelline di sfondo
        for (c, rw, ph, big) in self.stars:
            i = rw * cols + c
            if chars[i] == " ":
                tw = math.sin(now * 2 + ph)
                if tw > 0.15:
                    chars[i] = "*" if big else "."
                    lv = int(110 + 120 * tw)
                    colors[i] = (lv, lv, min(255, lv + 30))
 
        # coriandoli
        for p in self.parts:
            c, rw = int(p.x / self.sx), int(p.y / self.sy)
            if 0 <= c < cols and 0 <= rw < rows:
                i = rw * cols + c
                chars[i] = p.ch
                colors[i] = p.col
 
        # scritta sul cuore
        if text_info:
            c0 = int(text_info[0] / self.sx) - len(LOVE_TEXT) // 2
            rw = int(text_info[1] / self.sy)
            for n, chx in enumerate(LOVE_TEXT):
                c = c0 + n
                if chx != " " and 0 <= c < cols and 0 <= rw < rows:
                    chars[rw * cols + c] = chx
                    colors[rw * cols + c] = (255, 255, 255)
 
        # suggerimenti in basso
        hint = None
        if self.state == "idle" and int(now * 1.6) % 2 == 0:
            hint = "[ clicca il regalo ]"
        elif self.state == "play" and self.T > T_END:
            hint = "[ clicca per ricominciare ]"
        if hint:
            c0 = (cols - len(hint)) // 2
            rw = rows - 2
            for n, chx in enumerate(hint):
                chars[rw * cols + c0 + n] = chx
                colors[rw * cols + c0 + n] = (255, 205, 230) if chx != " " else None
 
        # disegno finale dei caratteri
        scr = self.screen
        scr.fill((0, 0, 0))
        cw, ch, ox, oy = self.cw, self.ch, self.ox, self.oy
        glyph = self.glyph
        for i in range(N):
            col = colors[i]
            if col is not None:
                scr.blit(glyph(chars[i], col), (ox + (i % cols) * cw, oy + (i // cols) * ch))
        pygame.display.flip()
 
    def run(self):
        running = True
        while running:
            dt = min(0.1, self.clock.tick(FPS) / 1000.0)
            running = self.handle_events()
            self.update(dt)
            self.render()
        pygame.quit()
 
 
if __name__ == "__main__":
    App().run()
    sys.exit(0)
 