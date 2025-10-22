
import pygame
import sys
import random
import os
import json
import math
import glob

# ---------------- INIT ----------------
pygame.mixer.pre_init(44100, -16, 2, 512)
pygame.init()
WIDTH, HEIGHT = 1280, 720
FPS = 60

try:
    # у вебі canvas сам підлаштується під розмір сторінки
    screen = pygame.display.set_mode((0, 0), pygame.SCALED)
except Exception:
    # на ПК залишаємо фіксований
    screen = pygame.display.set_mode((WIDTH, HEIGHT))

pygame.display.set_caption("Mellstroy.Game (RU Mobile)")
clock = pygame.time.Clock()

ASSETS = "assets"

# ---------------- COLORS / FONTS ----------------
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
SKY = (130, 200, 255)
GREEN = (60, 200, 120)
RED = (220, 70, 70)
ORANGE = (255, 170, 60)
YELLOW = (255, 230, 80)
GRAY = (180, 180, 190)
PURPLE_DARK = (75, 0, 120)
PURPLE_GLOW = (160, 80, 220)

FONT = pygame.font.SysFont("Arial", 24, bold=True)
FONT_MED = pygame.font.SysFont("Arial", 32, bold=True)
FONT_BIG = pygame.font.SysFont("Arial", 56, bold=True)
FONT_LOGO = pygame.font.SysFont("Arial", 120, bold=True)

# ---------------- SETTINGS ----------------
SETTINGS_PATH = os.path.join(os.getcwd(), "settings.json")
DEFAULT_SETTINGS = {"master_volume": 0.6, "character_volume": 0.8, "show_touch": True}

def load_settings():
    s = DEFAULT_SETTINGS.copy()
    try:
        if os.path.exists(SETTINGS_PATH):
            with open(SETTINGS_PATH, "r", encoding="utf-8") as f:
                s.update(json.load(f))
    except Exception:
        pass
    return s

def save_settings(s):
    try:
        with open(SETTINGS_PATH, "w", encoding="utf-8") as f:
            json.dump(s, f, ensure_ascii=False, indent=2)
    except Exception:
        pass

SETTINGS = load_settings()

# ---------------- ASSETS HELPERS ----------------
class SilentSound:
    def play(self, *a, **k): return None
    def set_volume(self, *a, **k): pass
    def get_length(self): return 0
    def stop(self): pass

def load_sound(path, vol=1.0):
    try:
        s = pygame.mixer.Sound(path); s.set_volume(vol); return s
    except Exception:
        return SilentSound()

def load_image(path, size=None):
    try:
        img = pygame.image.load(path).convert_alpha()
        if size: img = pygame.transform.smoothscale(img, size)
        return img
    except Exception:
        return None

def any_exists(*names):
    for n in names:
        p = os.path.join(ASSETS, n)
        if os.path.exists(p): return n
    return None

IMAGES, SND, SND_BASE = {}, {}, {}
BG_IMAGE, MUSIC_BGM = None, None
SLOT_IMAGES, SLOT_IMAGES_REELS, SLOT_PRIZES = [], [[], [], []], []

def reload_assets():
    global IMAGES, SND, SND_BASE, BG_IMAGE, MUSIC_BGM, SLOT_IMAGES, SLOT_IMAGES_REELS, SLOT_PRIZES
    IMAGES = {
        "player": load_image(os.path.join(ASSETS, "player.png"), (40, 44)),
        "enemy_walker": load_image(os.path.join(ASSETS, "enemy_walker.png"), (40, 40)),
        "enemy_shooter": load_image(os.path.join(ASSETS, "enemy_shooter.png"), (40, 40)),
        "enemy_flyer": load_image(os.path.join(ASSETS, "enemy_flyer.png"), (40, 40)),
        "bullet": load_image(os.path.join(ASSETS, "bullet.png"), (14, 6)),
        "coin": load_image(os.path.join(ASSETS, "coin.png"), (32, 32)),
        "portal": load_image(os.path.join(ASSETS, "portal.png"), (48, 48)),
        "final": load_image(os.path.join(ASSETS, "final.png"), (720, 720)) or load_image(os.path.join(ASSETS, "best.png"), (720, 720)),
    }
    bg_name = any_exists("background.png", "bg.png", "menu_bg.png")
    BG_IMAGE = load_image(os.path.join(ASSETS, bg_name), (WIDTH, HEIGHT)) if bg_name else None

    pairs = {
        "jump": (os.path.join(ASSETS, "jump.wav"), 0.5),
        "coin": (os.path.join(ASSETS, "coin.wav"), 0.5),
        "hit": (os.path.join(ASSETS, "hit.wav"), 0.6),
        "shoot": (os.path.join(ASSETS, "shoot.wav"), 0.7),
        "enemy": (os.path.join(ASSETS, "enemy.wav"), 0.5),
        "enemy_walker_die": (os.path.join(ASSETS, "enemy_walker_die.wav"), 0.8),
        "enemy_shooter_die": (os.path.join(ASSETS, "enemy_shooter_die.wav"), 0.8),
        "enemy_flyer_die": (os.path.join(ASSETS, "enemy_flyer_die.wav"), 0.8),
        "enemy_combo": (os.path.join(ASSETS, "enemy_combo.wav"), 0.9),
        "slot_t": (os.path.join(ASSETS, "slot_tick.wav"), 0.4),
        "slot_e": (os.path.join(ASSETS, "slot_end.wav"), 0.7),
        "portal": (os.path.join(ASSETS, "portal.wav"), 0.7),
        "win": (os.path.join(ASSETS, "win.wav"), 0.8),
        "menu": (os.path.join(ASSETS, "menu.wav"), 0.4),
        "fall": (os.path.join(ASSETS, "fall.wav"), 0.8),
        "startup": (os.path.join(ASSETS, "start.wav"), 0.8) if os.path.exists(os.path.join(ASSETS, "start.wav")) else (os.path.join(ASSETS, "startup.wav"), 0.8),
        "player_die": (os.path.join(ASSETS, "player_die.wav"), 0.9),
        "slot_theme": (os.path.join(ASSETS, "slot_theme.wav"), 0.9),
    }
    SND.clear(); SND_BASE.clear()
    for k, (pth, vol) in pairs.items():
        s = load_sound(pth, vol); SND[k] = s; SND_BASE[k] = vol

    music_name = any_exists("bgm.ogg","bgm.mp3","bgm.wav","music.ogg","music.mp3","music.wav","background.wav")
    MUSIC_BGM = os.path.join(ASSETS, music_name) if music_name else None

    SLOT_IMAGES = []
    for p in sorted(glob.glob(os.path.join(ASSETS, "slot_*.png"))):
        img = load_image(p, (180, 180))
        if img: SLOT_IMAGES.append(img)

    SLOT_IMAGES_REELS = [[],[],[]]
    for i in range(3):
        mask = os.path.join(ASSETS, f"slot{i+1}_*.png")
        items = []
        for p in sorted(glob.glob(mask)):
            img = load_image(p, (180, 180))
            if img: items.append(img)
        SLOT_IMAGES_REELS[i] = items

    SLOT_PRIZES = []
    for p in sorted(glob.glob(os.path.join(ASSETS, "prize_*.png"))):
        img = load_image(p, (360, 360))
        if img: SLOT_PRIZES.append(img)

def apply_volumes():
    master = max(0.0, min(1.0, SETTINGS.get("master_volume", 1.0)))
    charv = max(0.0, min(1.0, SETTINGS.get("character_volume", 1.0)))
    try: pygame.mixer.music.set_volume(master * 0.10)
    except Exception: pass
    for k, s in SND.items():
        base = SND_BASE.get(k, 1.0)
        vol = base * master * (charv if k in ("jump","shoot","hit","player_die") else 1.0)
        try: s.set_volume(vol)
        except Exception: pass

def start_music(loop=True):
    if MUSIC_BGM and os.path.exists(MUSIC_BGM):
        try:
            pygame.mixer.music.load(MUSIC_BGM)
            pygame.mixer.music.set_volume(max(0.0, min(1.0, SETTINGS.get("master_volume",1.0))) * 0.10)
            pygame.mixer.music.play(-1 if loop else 0); return True
        except Exception: return False
    return False

reload_assets(); apply_volumes()

def play_enemy_die(kind):
    key = {"walker":"enemy_walker_die","shooter":"enemy_shooter_die","flyer":"enemy_flyer_die"}.get(kind,"enemy")
    ch = (SND.get(key) or SND["enemy"]).play(); return ch

# ---------------- UTILS ----------------
TILE = 48
def rect_from_grid(x,y,w=1,h=1): return pygame.Rect(x*TILE, y*TILE, w*TILE, h*TILE)

def draw_text(surf, text, x, y, col=BLACK, center=False, big=False, med=False, font=None):
    f = font or (FONT_BIG if big else (FONT_MED if med else FONT))
    r = f.render(text, True, col)
    surf.blit(r, r.get_rect(center=(x,y)) if center else (x,y))

def blit_with_outline(surf, img, pos, outline_color=(255,255,255), thickness=2):
    if not img: return False
    x,y = pos
    mask = pygame.mask.from_surface(img)
    outline_surface = mask.to_surface(setcolor=outline_color, unsetcolor=(0,0,0,0))
    outline_surface.set_colorkey((0,0,0))
    for ox in range(-thickness, thickness+1):
        for oy in range(-thickness, thickness+1):
            if ox==0 and oy==0: continue
            surf.blit(outline_surface, (x+ox, y+oy))
    surf.blit(img, (x,y)); return True

def draw_brand_banner_top(surf, t):
    text = "MELLSTROY.GAME"
    pulse = (math.sin(t*1.2)+1)/2
    base_alpha = int(110+60*pulse)
    txt = FONT_LOGO.render(text, True, PURPLE_DARK)
    glow = FONT_LOGO.render(text, True, PURPLE_GLOW)
    cx,cy = WIDTH//2,130
    tr = txt.get_rect(center=(cx,cy))
    for r in [(0,0),(2,0),(-2,0),(0,2),(0,-2),(3,3),(-3,-3)]:
        g = glow.copy(); g.set_alpha(80+int(50*pulse)); surf.blit(g, tr.move(r))
    tmain = txt.copy(); tmain.set_alpha(base_alpha); surf.blit(tmain, tr)

# ---------------- LEVELS ----------------
LEVELS = [
    """
................................................................................
..................................C......................F......................
..............####..............................................................
...........C.........................S..........................###.............
.....#####....................###...............................................
..............................###.......................................###.....
..P...........E.............C...................................................
#############.......#######.......######..............########.............#####
..........................O.....................................................
""",
    """
................................................................................
..........................C..............................................F......
.............#####..............................................................
......C......................F......................S....................H......
..P............E.....S.............H.....######.................######..........
#########...................######.............#######..........................
..............#####...........................................####..............
........C......................####..................C....................###...
.....#####.................................................................O....
################################################################################
""",
    """
................................................................................
...........C....S.....C..........####...............C..............F............
..P....######.............E...........#####..................E.................
.............##....C...........####.............S....................C.........
#######....................######...........######..............#######........
....C.......####.....................C...................####..................
.................E.............####.............F.......................###....
.....................####.............................................C........
..........S......................###...........E..............####.............
.....#####..............C.....................####....................C.....O..
################################################################################
""",
]

# ---------------- PARTICLES ----------------
class Particle:
    def __init__(self,pos,vel,life,col):
        self.x,self.y = pos; self.vx,self.vy = vel; self.life=life; self.col=col
    def update(self,dt):
        self.x += self.vx*dt; self.y += self.vy*dt; self.vy += 900*dt; self.life -= dt
    def draw(self,surf,cam):
        if self.life>0: pygame.draw.circle(surf,self.col,(int(self.x-cam.x),int(self.y-cam.y)),3)

# ---------------- ENTITIES ----------------
class Camera:
    def __init__(self): self.x=0; self.y=0
    def update(self,target_rect):
        self.x = max(0, target_rect.centerx - WIDTH//2)
        self.y = max(0, target_rect.centery - HEIGHT//2)

class Projectile:
    def __init__(self, x,y, direction):
        self.rect = pygame.Rect(x,y,14,6); self.vx = 700*direction; self.dead=False; self.owner="player"
    def update(self, dt, solids):
        self.rect.x += int(self.vx*dt)
        for s in solids:
            if self.rect.colliderect(s): self.dead=True; break
    def draw(self, surf, cam):
        img = IMAGES.get("bullet")
        if img: blit_with_outline(surf,img,(self.rect.x-cam.x,self.rect.y-cam.y))
        else: pygame.draw.rect(surf, ORANGE, self.rect.move(-cam.x,-cam.y))

class Enemy:
    def __init__(self,x,y,kind="walker"):
        self.kind=kind; self.rect=pygame.Rect(x,y,40,40); self.vx=120 if kind=="walker" else 0
        self.dir=-1; self.shoot_cd=0; self.hp=2 if kind!="flyer" else 1; self.fy=0
    def update(self, dt, solids, player_rect, player_projectiles, enemy_projectiles, particles):
        if self.kind=="walker":
            self.rect.x += int(self.dir*self.vx*dt); hit=False
            for s in solids:
                if self.rect.colliderect(s):
                    self.rect.x -= int(self.dir*self.vx*dt); self.dir*=-1; hit=True; break
            if (not hit) and random.random()<0.002: self.dir*=-1
        elif self.kind=="shooter":
            self.shoot_cd -= dt
            if random.random()<0.01: self.dir*=-1
            if self.shoot_cd<=0 and abs(player_rect.centery-self.rect.centery)<60:
                dir = 1 if player_rect.centerx>self.rect.centerx else -1
                b = Projectile(self.rect.centerx, self.rect.centery, dir); b.owner="enemy"; enemy_projectiles.append(b)
                self.shoot_cd = 1.2
        elif self.kind=="flyer":
            self.fy += dt*3
            self.rect.x += int((player_rect.centerx-self.rect.centerx)*0.6*dt)
            self.rect.y += int((player_rect.centery-self.rect.centery)*0.4*dt + 30*math.sin(self.fy))

        for p in player_projectiles[:]:
            if isinstance(p, Projectile) and p.owner=="player" and p.rect.colliderect(self.rect):
                self.hp -= 1; p.dead=True; SND["hit"].play()
                for _ in range(8):
                    particles.append(Particle(self.rect.center,(random.uniform(-150,150),random.uniform(-200,0)),0.6,RED))
        return self.hp<=0
    def draw(self,surf,cam):
        key = "enemy_walker" if self.kind=="walker" else ("enemy_shooter" if self.kind=="shooter" else "enemy_flyer")
        img = IMAGES.get(key); dest = self.rect.move(-cam.x,-cam.y)
        if img: blit_with_outline(surf,img,(dest.x,dest.y))
        else:
            col = (50,50,50) if self.kind=="walker" else (80,40,160) if self.kind=="shooter" else (40,160,200)
            pygame.draw.rect(surf, col, dest)

class Player:
    def __init__(self,x,y):
        self.rect=pygame.Rect(x,y,40,44); self.vx=0; self.vy=0; self.on_ground=False
        self.hp=5; self.maxhp=5; self.score=0; self.shoot_cd=0; self.jumps_left=2
    def move(self,dx,solids):
        self.rect.x += dx
        for s in solids:
            if self.rect.colliderect(s):
                if dx>0: self.rect.right=s.left
                else: self.rect.left=s.right
    def apply_gravity(self,solids,dt):
        self.vy += 1800*dt; self.rect.y += int(self.vy*dt)
        prev = self.on_ground; self.on_ground=False
        for s in solids:
            if self.rect.colliderect(s):
                if self.vy>0: self.rect.bottom=s.top; self.on_ground=True; self.vy=0
                elif self.vy<0: self.rect.top=s.bottom; self.vy=0
        if self.on_ground and not prev: self.jumps_left=2
    def jump(self):
        if self.jumps_left>0:
            self.vy=-700; self.jumps_left-=1; SND["jump"].play()
    def shoot(self,projs,direction):
        if self.shoot_cd<=0:
            p=Projectile(self.rect.centerx,self.rect.centery,direction); p.owner="player"; projs.append(p)
            SND["shoot"].play(); self.shoot_cd=0.25
    def stomp(self,enemy):
        self.vy=-600; SND["hit"].play()
    def dmg(self,a):
        self.hp-=a
        for _ in range(10): particles.append(Particle(self.rect.center,(random.uniform(-120,120),random.uniform(-220,0)),0.6,RED))
    def update(self,dt): self.shoot_cd=max(0,self.shoot_cd-dt)
    def draw(self,surf,cam):
        img=IMAGES.get("player"); dest=self.rect.move(-cam.x,-cam.y)
        if img: blit_with_outline(surf,img,(dest.x,dest.y))
        else:
            pygame.draw.rect(surf,(240,80,80),dest)
            pygame.draw.rect(surf,BLACK,(dest.x+8,dest.y+10,6,8))
            pygame.draw.rect(surf,BLACK,(dest.x+26,dest.y+10,6,8))

# ---------------- SLOT ----------------
class SlotMini:
    SPIN_TOTAL=16.0; STAGGER=0.9; HOLD_TIME=1.0; PRIZE_TIME=0.0
    def __init__(self):
        self.active=False; self.mode="emoji"; self.SYMBOLS=["🍒","🍋","🍉","⭐","🍇","🔔","💎","7️⃣","🍀"]
        self.reels=[]; self.opacity=0; self.prize_img=None; self.prize_timer=0.0; self.hold_timer=0.0
        self.await_exit=False; self.completed=False; self.phase="spin"; self.theme_ch=None
    def start(self,use_images=False):
        self.active=True; self.phase="spin"; self.prize_img=None; self.prize_timer=0.0; self.hold_timer=0.0
        self.await_exit=False; self.completed=False
        has_images = (any(len(x)>0 for x in SLOT_IMAGES_REELS) or len(SLOT_IMAGES)>0)
        self.mode = "images" if (use_images and has_images) else "emoji"
        self.opacity=0
        try:
            snd=SND.get("slot_theme")
            if hasattr(snd,"play"): self.theme_ch=snd.play()
        except Exception: self.theme_ch=None
        items_all=[]
        if self.mode=="images":
            for i in range(3):
                reel_items = SLOT_IMAGES_REELS[i] if len(SLOT_IMAGES_REELS[i])>0 else SLOT_IMAGES
                items_all.append(reel_items if len(reel_items)>0 else self.SYMBOLS)
        else:
            items_all=[self.SYMBOLS]*3
        self.reels=[]
        base_stop = self.SPIN_TOTAL - (self.STAGGER*2)
        for i in range(3):
            items=items_all[i]
            if self.mode=="images":
                if len(items)>=3: chosen=random.sample(items,3)
                elif len(items)>0:
                    chosen=items[:]
                    while len(chosen)<3: chosen.append(random.choice(items))
                else: chosen=random.sample(self.SYMBOLS,3)
            else: chosen=random.sample(self.SYMBOLS,3)
            self.reels.append({"items":chosen[:],"idx":random.randrange(len(chosen)),"timer":0.0,
                               "interval":0.05,"stop_t":base_stop+i*self.STAGGER,"elapsed":0.0,"stopped":False})
    def stop_sound(self):
        try:
            if self.theme_ch: self.theme_ch.stop()
        except Exception: pass
        self.theme_ch=None
    def update(self,dt,player):
        if not self.active: return
        if self.phase=="spin":
            all_stopped=True
            for r in self.reels:
                r["elapsed"]+=dt
                if not r["stopped"]:
                    all_stopped=False
                    if r["elapsed"]>0.8: r["interval"]=min(0.30, r["interval"]+dt*0.12)
                    r["timer"]+=dt
                    if r["timer"]>=r["interval"]:
                        r["timer"]=0.0; r["idx"]=(r["idx"]+1)%len(r["items"]); SND["slot_t"].play()
                    if r["elapsed"]>=r["stop_t"]: r["stopped"]=True
            self.opacity=min(200, self.opacity+dt*420)
            if all_stopped:
                player.score+=random.choice([15,25,35,50,75]); SND["slot_e"].play()
                self.hold_timer=self.HOLD_TIME; self.phase="hold"
        elif self.phase=="hold":
            self.hold_timer-=dt
            if self.hold_timer<=0:
                if len(SLOT_PRIZES)>0 and self.mode=="images":
                    self.prize_img=random.choice(SLOT_PRIZES); self.prize_timer=self.PRIZE_TIME; self.phase="prize"
                else:
                    self.await_exit=True; self.phase="prize"; self.stop_sound()
        elif self.phase=="prize":
            if self.PRIZE_TIME>0:
                self.prize_timer-=dt
                if self.prize_timer<=0: self.await_exit=True; self.stop_sound()
    def draw_cell(self,surf,rect,item,blur=False):
        if self.mode=="images" and hasattr(item,"get_width"):
            img=item
            if blur:
                ghost=img.copy(); ghost.set_alpha(90); surf.blit(ghost, rect.move(0,-26))
                ghost2=img.copy(); ghost2.set_alpha(60); surf.blit(ghost2, rect.move(0,26))
            surf.blit(img, img.get_rect(center=rect.center))
        else:
            txt=FONT_BIG.render(str(item),True,(0,0,0))
            if blur:
                g1=FONT_BIG.render(str(item),True,(0,0,0)); g1.set_alpha(90); surf.blit(g1, txt.get_rect(center=(rect.centerx, rect.centery-22)))
                g2=FONT_BIG.render(str(item),True,(0,0,0)); g2.set_alpha(60); surf.blit(g2, txt.get_rect(center=(rect.centerx, rect.centery+22)))
            surf.blit(txt, txt.get_rect(center=rect.center))
    def draw(self,surf):
        if not self.active: return
        overlay=pygame.Surface((WIDTH,HEIGHT), pygame.SRCALPHA); overlay.fill((0,0,0,int(self.opacity))); surf.blit(overlay,(0,0))
        w,h=900,340; x,y=(WIDTH-w)//2,(HEIGHT-h)//2-10
        pygame.draw.rect(surf,(25,25,30),(x-10,y-10,w+20,h+20),border_radius=18)
        pygame.draw.rect(surf,(245,245,245),(x,y,w,h),border_radius=16)
        pygame.draw.rect(surf,(200,200,210),(x+10,y+10,w-20,h-20),border_radius=12)
        title=FONT_MED.render("MELLSTROY.GAME",True,(20,20,25)); surf.blit(title,(x+20,y+12))
        window=pygame.Rect(x+30,y+54,w-60,h-110)
        pygame.draw.rect(surf,(15,15,18),window,border_radius=10)
        pygame.draw.rect(surf,(230,230,235),window,4,border_radius=10)
        cell_w=window.width//3
        for i,r in enumerate(self.reels):
            cell=pygame.Rect(window.x+i*cell_w, window.y, cell_w, window.height)
            center_rect=cell.inflate(-80,-44); item=r["items"][r["idx"]]; blur=(not r["stopped"]) and (self.phase=="spin")
            self.draw_cell(surf,center_rect,item,blur=blur)
        if self.phase=="prize" and self.prize_img is not None:
            pr=self.prize_img.get_rect(center=(x+w//2,y+h//2+10))
            frame=pygame.Surface((pr.width+20,pr.height+20),pygame.SRCALPHA); frame.fill((255,255,255,220)); surf.blit(frame,(pr.x-10,pr.y-10))
            surf.blit(self.prize_img, pr); cap=FONT.render("ПРИЗ!",True,(10,10,16)); surf.blit(cap,(pr.centerx-cap.get_width()//2, pr.y-26))
        if self.await_exit:
            hint=FONT.render("Нажми ENTER или SPACE",True,(20,20,25)); surf.blit(hint,(x+w//2-hint.get_width()//2, y+h+10))

# ---------------- BUILD/SAVE ----------------
def build_level(map_str):
    solids,coins,enemies=[],[],[]; checkpoint=None; portal=None; player_spawn=(64,64)
    y=0
    for line in map_str.strip("\n").split("\n"):
        for x,ch in enumerate(line):
            if ch=="#": solids.append(rect_from_grid(x,y))
            elif ch=="C": coins.append(rect_from_grid(x,y,1,1))
            elif ch=="E": enemies.append(Enemy(x*TILE,y*TILE,"walker"))
            elif ch=="S": enemies.append(Enemy(x*TILE,y*TILE,"shooter"))
            elif ch=="F": enemies.append(Enemy(x*TILE,y*TILE,"flyer"))
            elif ch=="P": player_spawn=(x*TILE,y*TILE)
            elif ch=="H": checkpoint=rect_from_grid(x,y,1,1)
            elif ch=="O": portal=rect_from_grid(x,y,1,1)
        y+=1
    return solids,coins,enemies,checkpoint,portal,player_spawn

SAVE_PATH = os.path.join(os.getcwd(), "save.json")
def save_game(level_idx, player):
    try:
        with open(SAVE_PATH,"w",encoding="utf-8") as f: json.dump({"level":level_idx,"hp":player.hp,"score":player.score},f)
    except Exception: pass
def load_game():
    if not os.path.exists(SAVE_PATH): return None
    try:
        with open(SAVE_PATH,"r",encoding="utf-8") as f: return json.load(f)
    except Exception: return None

# ---------------- SETTINGS PANEL ----------------
def draw_slider(surf, rect, value):
    pygame.draw.rect(surf,(235,235,240),rect,border_radius=6)
    pygame.draw.rect(surf,(180,180,190),rect,2,border_radius=6)
    fill_w=int(rect.width*max(0.0,min(1.0,value)))
    if fill_w>0: pygame.draw.rect(surf,(120,120,200),(rect.x,rect.y,fill_w,rect.height),border_radius=6)
    kx=rect.x+fill_w-8; pygame.draw.rect(surf,(40,40,60),(kx,rect.y-2,16,rect.height+4),border_radius=4)

class SettingsPanel:
    def __init__(self):
        self.open=False; self.dragging=None; self.xw=320
    def handle_event(self,ev):
        if ev.type==pygame.MOUSEBUTTONDOWN and ev.button==1:
            mx,my=ev.pos
            gear=pygame.Rect(WIDTH-52,12,40,40)
            if gear.collidepoint(mx,my): self.open=not self.open; return
            if self.open and self.get_rect().collidepoint(mx,my):
                r1=pygame.Rect(WIDTH-self.xw+24,260,self.xw-48,24)
                r2=pygame.Rect(WIDTH-self.xw+24,340,self.xw-48,24)
                if r1.collidepoint(mx,my): self.dragging="master"; self._update(mx,r1,"master_volume")
                elif r2.collidepoint(mx,my): self.dragging="char"; self._update(mx,r2,"character_volume")
                cb=pygame.Rect(WIDTH-self.xw+24,410,24,24)
                if cb.collidepoint(mx,my): SETTINGS["show_touch"]=not SETTINGS.get("show_touch",True); save_settings(SETTINGS)
        elif ev.type==pygame.MOUSEBUTTONUP and ev.button==1: self.dragging=None
        elif ev.type==pygame.MOUSEMOTION and self.open and self.dragging:
            mx,my=ev.pos
            r=pygame.Rect(WIDTH-self.xw+24,260,self.xw-48,24) if self.dragging=="master" else pygame.Rect(WIDTH-self.xw+24,340,self.xw-48,24)
            key="master_volume" if self.dragging=="master" else "character_volume"; self._update(mx,r,key)
    def _update(self,mx,rect,key):
        rel=(mx-rect.x)/float(rect.width); SETTINGS[key]=max(0.0,min(1.0,rel)); save_settings(SETTINGS); apply_volumes()
    def get_rect(self): return pygame.Rect(WIDTH-self.xw,0,self.xw,HEIGHT)
    def draw(self,surf):
        pygame.draw.rect(surf,(30,30,36),(WIDTH-52,12,40,40),border_radius=8); draw_text(surf,"⚙",WIDTH-32,30,WHITE,center=True)
        if not self.open: return
        r=self.get_rect(); panel=pygame.Surface((r.width,r.height),pygame.SRCALPHA); panel.fill((20,20,26,230)); surf.blit(panel,(r.x,r.y))
        draw_text(surf,"Настройки",r.centerx,60,WHITE,center=True,med=True)
        draw_text(surf,f"Общая громкость: {int(SETTINGS.get('master_volume',1)*100)}%",r.x+24,220,WHITE)
        draw_slider(surf, pygame.Rect(r.x+24,260,r.width-48,24), SETTINGS.get("master_volume",1.0))
        draw_text(surf,f"Громкость персонажа: {int(SETTINGS.get('character_volume',1)*100)}%",r.x+24,300,WHITE)
        draw_slider(surf, pygame.Rect(r.x+24,340,r.width-48,24), SETTINGS.get("character_volume",1.0))
        draw_text(surf,"Кнопки для телефона:", r.x+24, 380, WHITE)
        cb=pygame.Rect(r.x+24,410,24,24); pygame.draw.rect(surf,WHITE,cb,2,border_radius=4)
        if SETTINGS.get("show_touch",True): pygame.draw.rect(surf,(200,200,200),cb.inflate(-6,-6),border_radius=4)

# ---------------- TOUCH ----------------
def _glass_button(surf, center, radius, active=False):
    # shadow
    shadow=pygame.Surface((radius*2+16, radius*2+16), pygame.SRCALPHA)
    pygame.draw.circle(shadow,(0,0,0,140 if active else 100),(radius+8, radius+8), radius+6)
    surf.blit(shadow,(center[0]-radius-8, center[1]-radius-8))
    # base glass (white-gray)
    btn=pygame.Surface((radius*2, radius*2), pygame.SRCALPHA)
    pygame.draw.circle(btn,(255,255,255,125 if active else 110),(radius, radius), radius)
    # highlight
    highlight=pygame.Surface((radius*2, radius), pygame.SRCALPHA)
    pygame.draw.ellipse(highlight,(255,255,255,180),(radius*0.25,-radius*0.35, radius*1.5, radius*1.4))
    btn.blit(highlight,(0,0), special_flags=pygame.BLEND_PREMULTIPLIED)
    # inner ring
    pygame.draw.circle(btn,(255,255,255,70),(radius, radius), int(radius*0.84), width=4)
    surf.blit(btn,(center[0]-radius, center[1]-radius))

def _chevron_polygon(center, size, direction):
    cx,cy=center; s=size
    if direction=="left":
        return [(cx-s,cy),(cx,cy-s),(cx,cy-int(s*0.45)),(cx-int(s*0.55),cy),(cx,cy+int(s*0.45)),(cx,cy+s)]
    if direction=="up":
        return [(cx,cy-s),(cx-s,cy),(cx-int(s*0.45),cy),(cx,cy-int(s*0.55)),(cx+int(s*0.45),cy),(cx+s,cy)]
    # right
    return [(cx+s,cy),(cx,cy-s),(cx,cy-int(s*0.45)),(cx+int(s*0.55),cy),(cx,cy+int(s*0.45)),(cx,cy+s)]

def _draw_pause_icon(surf, center, size, color=(255,255,255)):
    bar_w=max(4,int(size*0.35)); gap=max(4,int(size*0.35)); x,y=center; h=int(size*1.2)
    r1=pygame.Rect(int(x-gap/2-bar_w), int(y-h/2), bar_w, h)
    r2=pygame.Rect(int(x+gap/2), int(y-h/2), bar_w, h)
    pygame.draw.rect(surf,color,r1,border_radius=4); pygame.draw.rect(surf,color,r2,border_radius=4)

class TouchControls:
    def __init__(self):
        self.r=44
        self.left_c=(40+self.r, HEIGHT-20-self.r)
        self.right_c=(40+self.r*3, HEIGHT-20-self.r)
        self.jump_c=(WIDTH-20-self.r, HEIGHT-20-self.r)
        self.shoot_c=(WIDTH-20-self.r*3, HEIGHT-20-self.r)
        self.down_c=(WIDTH-20-self.r*5, HEIGHT-20-self.r)
        self.pause_r=22; self.pause_c=(WIDTH-34,34)
        self.state={k:False for k in ["left","right","jump","shoot","down","pause"]}
        self.prev_state=self.state.copy()
        self.just={k:False for k in self.state}
    def _hit(self,c,r,mx,my): return (mx-c[0])**2 + (my-c[1])**2 <= r*r
    def update_from_mouse(self):
        self.just={k:False for k in self.state}
        if not SETTINGS.get("show_touch",True):
            self.prev_state=self.state={k:False for k in self.state}; return
        pressed=pygame.mouse.get_pressed()[0]; mx,my=pygame.mouse.get_pos()
        cur={k:False for k in self.state}
        if pressed:
            cur["left"]=self._hit(self.left_c,self.r,mx,my)
            cur["right"]=self._hit(self.right_c,self.r,mx,my)
            cur["jump"]=self._hit(self.jump_c,self.r,mx,my)
            cur["shoot"]=self._hit(self.shoot_c,self.r,mx,my)
            cur["down"]=self._hit(self.down_c,self.r,mx,my)
            cur["pause"]=self._hit(self.pause_c,self.pause_r,mx,my)
        for k in self.state: self.just[k]=(not self.prev_state.get(k,False)) and cur[k]
        self.prev_state=cur; self.state=cur
    def draw(self,surf):
        if not SETTINGS.get("show_touch",True): return
        _glass_button(surf,self.left_c,self.r,active=self.state["left"])
        pygame.draw.polygon(surf, (255,255,255), _chevron_polygon(self.left_c,int(self.r*0.6),"left"))
        _glass_button(surf,self.right_c,self.r,active=self.state["right"])
        pygame.draw.polygon(surf, (255,255,255), _chevron_polygon(self.right_c,int(self.r*0.6),"right"))
        _glass_button(surf,self.jump_c,self.r,active=self.state["jump"])
        pygame.draw.polygon(surf, (255,255,255), _chevron_polygon(self.jump_c,int(self.r*0.6),"up"))
        _glass_button(surf,self.shoot_c,self.r,active=self.state["shoot"])
        # bullet icon
        bx,by=self.shoot_c; pygame.draw.rect(surf,(255,255,255),(bx-18,by-6,36,12),border_radius=6); pygame.draw.circle(surf,(255,255,255),(bx+18,by),6)
        _glass_button(surf,self.down_c,self.r,active=self.state["down"])
        pygame.draw.polygon(surf,(255,255,255),[(self.down_c[0], self.down_c[1]+int(self.r*0.6)),
                                                (self.down_c[0]-int(self.r*0.6), self.down_c[1]-int(self.r*0.2)),
                                                (self.down_c[0]-int(self.r*0.25), self.down_c[1]-int(self.r*0.2)),
                                                (self.down_c[0]-2, self.down_c[1]+int(self.r*0.35)),
                                                (self.down_c[0]+int(self.r*0.25), self.down_c[1]-int(self.r*0.2)),
                                                (self.down_c[0]+int(self.r*0.6), self.down_c[1]-int(self.r*0.2))])
        _glass_button(surf,self.pause_c,self.pause_r,active=self.state["pause"])
        _draw_pause_icon(surf,self.pause_c,self.pause_r,(255,255,255))

# ---------------- RENDER ----------------
def draw_menu(selected, has_save, t):
    if BG_IMAGE:
        screen.blit(BG_IMAGE,(0,0))
        overlay=pygame.Surface((WIDTH,HEIGHT),pygame.SRCALPHA); overlay.fill((255,255,255,120)); screen.blit(overlay,(0,0))
    else:
        screen.fill(SKY)
    draw_brand_banner_top(screen,t)
    options=["НАЧАТЬ ИГРУ"]; 
    if has_save: options.append("Продолжить")
    options.append("Выход")
    base_y=420
    for i,opt in enumerate(options):
        col=ORANGE if i==selected else BLACK
        draw_text(screen,opt,WIDTH//2, base_y+i*50, col, center=True, med=True)
    draw_text(screen,"▲/▼ — выбор, Enter — подтвердить | F10 — перезагрузить ассеты | TAB/⚙ — Панель", WIDTH//2, HEIGHT-40, BLACK, center=True)

def draw_parallax(surf, cam, t):
    if BG_IMAGE: surf.blit(BG_IMAGE,(0,0))
    else:
        surf.fill(SKY)
        for i,col,h in [(0.2,(210,235,255),280),(0.5,(190,220,245),360),(1.0,(170,210,240),420)]:
            off=int(cam.x*i)%WIDTH; pygame.draw.rect(surf,col,(-off,HEIGHT-h,WIDTH,h)); pygame.draw.rect(surf,col,(WIDTH-off,HEIGHT-h,WIDTH,h))
    draw_brand_banner_top(surf,t)

def draw_world(surf, cam, solids, coins, enemies, checkpoint, portal):
    for r in solids:
        pygame.draw.rect(surf,(90,160,90),r.move(-cam.x,-cam.y)); pygame.draw.rect(surf,(70,130,70),r.move(-cam.x,-cam.y),3)
    for c in coins:
        pos=(c.x-cam.x+TILE//2, c.y-cam.y+TILE//2)
        if IMAGES.get("coin"): surf.blit(IMAGES["coin"], IMAGES["coin"].get_rect(center=pos))
        else: pygame.draw.circle(surf,YELLOW,pos,12); pygame.draw.circle(surf,ORANGE,pos,12,3)
    if checkpoint:
        r=checkpoint.move(-cam.x,-cam.y); pygame.draw.rect(surf,(60,60,60),r); draw_text(surf,"E", r.centerx, r.centery, WHITE, center=True)
    if portal:
        r=portal.move(-cam.x,-cam.y)
        if IMAGES.get("portal"): surf.blit(IMAGES["portal"], r)
        else: pygame.draw.rect(surf,(120,80,200),r); pygame.draw.rect(surf,WHITE,r,3)
    for e in enemies: e.draw(surf,cam)

def draw_hud(surf, player, level_idx):
    for i in range(player.maxhp):
        col = RED if i<player.hp else GRAY
        pygame.draw.rect(surf,col,(16+i*26,16,22,22),border_radius=4)
    draw_text(surf,f"УРОВЕНЬ {level_idx+1}/3",16,48,BLACK)
    draw_text(surf,f"ОЧКИ: {player.score}",16,72,BLACK)
    draw_text(surf,"A/D или ←/→ — движение | SPACE — двойной прыжок | J — стрелять | K — вниз | ESC — пауза | F5/F9 — сохранить/загрузить | F10 — ассеты | TAB/⚙ — Панель", 16, HEIGHT-30, BLACK)

def aabb_top_collision(a,b,tol=16):
    return a.bottom <= b.top+tol and a.bottom >= b.top-tol and a.centerx>b.left and a.centerx<b.right

# ---------------- MAIN ----------------
def main():
    global particles
    state="menu"; menu_sel=0
    level_idx=0
    solids,coins,enemies,checkpoint,portal,spawn = build_level(LEVELS[level_idx])
    player=Player(*spawn); cam=Camera(); slot=SlotMini()
    projectiles=[]; enemy_bullets=[]; particles=[]; paused=False; game_over=False; win=False; msg_timer=0

    settings=SettingsPanel(); touch=TouchControls()

    startup_len=0
    if isinstance(SND.get("startup"), pygame.mixer.Sound):
        SND["startup"].play(); startup_len=SND["startup"].get_length()
    bgm_pending=0.6 if startup_len>0 else 0.0; music_started=False

    kill_combo_timer=0.0; kills_in_window=0; last_die_channel=None

    while True:
        dt = clock.tick(FPS)/1000.0; t = pygame.time.get_ticks()/1000.0

        if not music_started:
            if bgm_pending>0: bgm_pending-=dt
            else: music_started=start_music(loop=True)

        touch.update_from_mouse()

        for e in pygame.event.get():
            if e.type==pygame.QUIT: pygame.quit(); sys.exit()
            if e.type==pygame.KEYDOWN and e.key==pygame.K_F10:
                reload_assets(); apply_volumes(); pygame.mixer.music.stop(); music_started=start_music(loop=True)
            settings.handle_event(e)

            if state=="menu":
                if e.type==pygame.KEYDOWN:
                    has_save=os.path.exists(SAVE_PATH); options_len=3 if has_save else 2
                    if e.key in (pygame.K_UP, pygame.K_w): menu_sel=(menu_sel-1)%options_len
                    elif e.key in (pygame.K_DOWN, pygame.K_s): menu_sel=(menu_sel+1)%options_len
                    elif e.key==pygame.K_TAB: settings.open=not settings.open
                    elif e.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                        options=["НАЧАТЬ ИГРУ"] + (["Continue"] if has_save else []) + ["Exit"]
                        choice=options[menu_sel]
                        if choice=="НАЧАТЬ ИГРУ":
                            state="game"; level_idx=0
                            solids,coins,enemies,checkpoint,portal,spawn = build_level(LEVELS[level_idx])
                            player=Player(*spawn); projectiles=[]; enemy_bullets=[]; particles=[]
                        elif choice=="Продолжить" and has_save:
                            data=load_game()
                            if data:
                                level_idx=max(0, min(len(LEVELS)-1, data.get("level",0)))
                                solids,coins,enemies,checkpoint,portal,spawn = build_level(LEVELS[level_idx])
                                player=Player(*spawn); player.hp=data.get("hp",5); player.score=data.get("score",0)
                                projectiles=[]; enemy_bullets=[]; particles=[]; state="game"
                            else: state="game"
                        elif choice=="Выход": pygame.quit(); sys.exit()
            else:
                if e.type==pygame.KEYDOWN:
                    if slot.active and e.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                        slot.stop_sound(); slot.active=False; slot.await_exit=False; continue
                    if e.key==pygame.K_ESCAPE: paused=not paused
                    if e.key==pygame.K_TAB: settings.open=not settings.open
                    if not paused and not game_over and not win and e.key==pygame.K_SPACE and not slot.active:
                        player.jump()
                    if e.key==pygame.K_F5: save_game(level_idx,player); msg_timer=1.5
                    if e.key==pygame.K_F9:
                        data=load_game()
                        if data:
                            level_idx=max(0,min(len(LEVELS)-1,data.get("level",0)))
                            solids,coins,enemies,checkpoint,portal,spawn = build_level(LEVELS[level_idx])
                            player=Player(*spawn); player.hp=data.get("hp",5); player.score=data.get("score",0)
                            projectiles=[]; enemy_bullets=[]; particles=[]; msg_timer=1.5

        if state=="menu":
            has_save=os.path.exists(SAVE_PATH); draw_menu(menu_sel,has_save,t); settings.draw(screen); pygame.display.flip(); continue

        # touch actions
        if touch.just["pause"]: paused=not paused
        left_p, right_p = touch.state["left"], touch.state["right"]
        jump_just, shoot_just, down_p = touch.just["jump"], touch.just["shoot"], touch.state["down"]

        keys=pygame.key.get_pressed()
        if paused:
            draw_parallax(screen,cam,t); draw_text(screen,"ПАУЗА",WIDTH//2,HEIGHT//2-30,BLACK,center=True,big=True)
            draw_text(screen,"ESC/⏸ — вернуться, TAB/⚙ — панель", WIDTH//2, HEIGHT//2+16, BLACK, center=True)
            settings.draw(screen); 
            if SETTINGS.get("show_touch",True): touch.draw(screen)
            pygame.display.flip(); continue

        if game_over or win:
            draw_parallax(screen,cam,t); draw_text(screen,"ЛУЧШИЙ" if win else "ТЫ ПРОИГРАЛ 💀", WIDTH//2, HEIGHT//2-60, BLACK, center=True, big=True)
            fin=IMAGES.get("final")
            if fin and win: screen.blit(fin, fin.get_rect(center=(WIDTH//2, HEIGHT//2+120)))
            draw_text(screen,"R — перезапуск | ENTER — меню | TAB/⚙ — Панель", WIDTH//2, HEIGHT-80, BLACK, center=True)
            settings.draw(screen); 
            if SETTINGS.get("show_touch",True): touch.draw(screen)
            if keys[pygame.K_r]:
                level_idx=0; solids,coins,enemies,checkpoint,portal,spawn = build_level(LEVELS[level_idx])
                player=Player(*spawn); projectiles=[]; enemy_bullets=[]; particles=[]; win=False; game_over=False
            if keys[pygame.K_RETURN]: state="menu"; paused=False; win=False; game_over=False
            pygame.display.flip(); continue

        # --- logic ---
        vx_dir = ((keys[pygame.K_d] or keys[pygame.K_RIGHT]) or right_p) - ((keys[pygame.K_a] or keys[pygame.K_LEFT]) or left_p)
        player.vx = 1 if vx_dir else 0
        if left_p and not right_p: player.vx=-1
        elif right_p and not left_p: player.vx=1
        elif not (left_p or right_p): player.vx=(keys[pygame.K_d] or keys[pygame.K_RIGHT]) - (keys[pygame.K_a] or keys[pygame.K_LEFT])

        player.move(int(player.vx*360*dt), solids); player.apply_gravity(solids,dt); player.update(dt)

        aim_dir = 1 if ((keys[pygame.K_d] or keys[pygame.K_RIGHT]) or right_p) else (-1 if ((keys[pygame.K_a] or keys[pygame.K_LEFT]) or left_p) else 1)
        if keys[pygame.K_j] and not slot.active: player.shoot(projectiles, aim_dir)
        if shoot_just and not slot.active: player.shoot(projectiles, aim_dir)
        if (keys[pygame.K_k] or down_p) and not slot.active: player.vy += 1800*dt
        if jump_just and not slot.active: player.jump()

        for c in coins[:]:
            if player.rect.colliderect(c):
                coins.remove(c); player.score+=10; SND["coin"].play()
                for _ in range(8): particles.append(Particle(c.center,(random.uniform(-100,100),random.uniform(-220,-60)),0.5,YELLOW))

        kill_combo_timer=max(0.0, kill_combo_timer-dt)
        if kill_combo_timer==0.0: kills_in_window=0

        for en in enemies[:]:
            died = False if slot.active else en.update(dt, solids, player.rect, projectiles, enemy_bullets, particles)
            if died:
                if en in enemies:
                    enemies.remove(en); player.score+=25
                    kills_in_window+=1; kill_combo_timer=1.5
                    if kills_in_window%2==0:
                        try:
                            if last_die_channel: last_die_channel.stop()
                        except Exception: pass
                        last_die_channel = (SND.get("enemy_combo") or SND.get("enemy")).play()
                    else:
                        last_die_channel = play_enemy_die(en.kind)
                    for _ in range(14): particles.append(Particle(en.rect.center,(random.uniform(-200,200),random.uniform(-300,-40)),0.7,RED))
            if player.rect.colliderect(en.rect) and not slot.active:
                if player.vy>100 and aabb_top_collision(player.rect,en.rect):
                    player.stomp(en); en.hp-=2
                    if en.hp<=0 and en in enemies:
                        enemies.remove(en); player.score+=25
                        kills_in_window+=1; kill_combo_timer=1.5
                        if kills_in_window%2==0:
                            try:
                                if last_die_channel: last_die_channel.stop()
                            except Exception: pass
                            last_die_channel = (SND.get("enemy_combo") or SND.get("enemy")).play()
                        else:
                            last_die_channel = play_enemy_die(en.kind)
                else:
                    player.dmg(1); player.rect.x += 40 if player.rect.centerx<en.rect.centerx else -40

        for p in projectiles[:]:
            p.update(dt, solids)
            if p.dead: projectiles.remove(p)

        for b in enemy_bullets[:]:
            if not slot.active: b.update(dt, solids)
            if b.dead: enemy_bullets.remove(b)
            elif b.rect.colliderect(player.rect):
                enemy_bullets.remove(b)
                if not slot.active: player.dmg(1)

        slot.update(dt, player)

        if player.rect.top > HEIGHT+400 and not slot.active: (SND.get("player_die") or SND["fall"]).play(); game_over=True

        if portal and player.rect.colliderect(portal) and not slot.active:
            level_idx += 1
            if level_idx >= len(LEVELS): win=True; SND["win"].play()
            else:
                SND["portal"].play()
                solids,coins,enemies,checkpoint,portal,spawn = build_level(LEVELS[level_idx])
                player.rect.topleft=spawn; projectiles=[]; enemy_bullets=[]; particles=[]
                if level_idx==1: slot.start(use_images=True)

        if player.hp<=0 and not game_over and not slot.active: (SND.get("player_die") or SND["fall"]).play(); game_over=True

        for pr in particles[:]: pr.update(dt)
        particles=[pr for pr in particles if pr.life>0]

        cam.update(player.rect)

        # render
        draw_parallax(screen, cam, t); draw_world(screen, cam, solids, coins, enemies, checkpoint, portal)
        for p in projectiles: p.draw(screen, cam)
        for b in enemy_bullets: b.draw(screen, cam)
        for pr in particles: pr.draw(screen, cam)
        player.draw(screen, cam); draw_hud(screen, player, level_idx); slot.draw(screen)
        settings.draw(screen)
        if SETTINGS.get("show_touch",True): touch.draw(screen)
        if msg_timer>0: draw_text(screen,"Сохранено/Загружено", WIDTH//2, 20, BLACK, center=True); msg_timer-=dt
        pygame.display.flip()

if __name__ == "__main__":
    import asyncio
    async def main_async():
        try:
            main()
        except Exception as e:
            print("ERROR:", e)
            pygame.quit()
    asyncio.run(main_async())
