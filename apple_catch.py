import pygame, random, sys, math, os, atexit
pygame.init()
try: pygame.mixer.init(22050,-16,2,512)
except: pass
info = pygame.display.Info()
SCREEN_W, SCREEN_H = info.current_w, info.current_h
screen = pygame.display.set_mode((SCREEN_W, SCREEN_H), pygame.RESIZABLE)
win_w, win_h = SCREEN_W, SCREEN_H
pygame.display.set_caption("Apple Catch")
clock = pygame.time.Clock()
PIXEL = 5
GW, GH = SCREEN_W // PIXEL, SCREEN_H // PIXEL
game_surface = pygame.Surface((GW, GH))
# Preallocated reusable buffers (avoid per-frame Surface allocation cost)
_sky_h_buf = GH - 23
_mt_dark_buf = pygame.Surface((GW, _sky_h_buf), pygame.SRCALPHA)
_overlay_buf = pygame.Surface((GW, GH), pygame.SRCALPHA)  # for night/sandstorm/etc overlays (mutually exclusive)
_star_surf_buf = pygame.Surface((GW, GH), pygame.SRCALPHA)
C_WHITE=(255,255,255); C_BLACK=(0,0,0); C_RED=(220,50,50)
C_GOLD=(255,215,0); C_GOLD_D=(200,170,0); C_GOLD_S=(255,240,130); C_STAR=(255,255,200)
C_HEART=(220,60,60); C_SKY_BLUE=(80,180,255); C_GREEN=(80,220,80); C_PURPLE=(180,100,255)
C_SKIN=(255,210,170); C_SKIN_S=(220,180,140); C_HAIR=(80,50,30)
C_SHIRT=(70,130,230); C_SHIRT_S=(50,100,190); C_PANTS=(60,60,120); C_PANTS_S=(45,45,95)
C_SHOE=(100,60,40); C_EYE=(30,30,30); C_MOUTH=(200,80,80)
C_BASKET=(190,130,60); C_BASKET_D=(150,100,40); C_BASKET_L=(220,170,90)
C_APPLE_R=(220,50,50); C_APPLE_RD=(180,30,30); C_APPLE_GL=(50,180,50); C_APPLE_GD=(30,130,30)
C_STEM=(100,70,30); C_LEAF=(60,160,40)
C_BG_GND=(90,138,60); C_GND_DARK=(70,118,45); C_GRASS=(110,170,60); C_UI_DIM=(80,80,100)
C_SHOP_BORDER=(120,100,200); C_SHOP_TITLE=(255,215,0)
C_SHOP_ITEM=(50,50,75); C_SHOP_ITEM_H=(80,70,120)
C_SHOP_CAN=(100,255,100); C_SHOP_CANT=(100,100,100); C_SHOP_HINT=(160,160,180)
C_SLOT_BG=(40,38,60); C_SLOT_BORDER=(100,90,160)
C_COUNT_BG=(30,30,50); C_COUNT_FG=(255,255,255)
C_DURATION_BG=(60,60,80); C_DURATION_FG=(100,255,100)
C_BULLET=(255,255,100); C_BULLET_GLOW=(255,200,50)
C_TAB_ACTIVE=(100,90,160); C_TAB_INACTIVE=(50,45,75)
C_UPGRADE=(60,80,140); C_UPGRADE_H=(90,80,160)
C_ORANGE=(255,165,0)
def _load_font(size):
    # 兼容性：优先微软雅黑，缺失时回退到 SysFont，再回退默认字体
    for path in ("C:/Windows/Fonts/msyh.ttc","C:/Windows/Fonts/simhei.ttf",
                 "/System/Library/Fonts/PingFang.ttc","/usr/share/fonts/truetype/wqy/wqy-microhei.ttc"):
        try:
            if os.path.exists(path): return pygame.font.Font(path,size)
        except Exception: pass
    try: return pygame.font.SysFont("microsoftyahei,simhei,pingfangsc,notosanscjksc,arial",size)
    except Exception: return pygame.font.Font(None,size)
font_big=_load_font(36)
C_WORM=(180,140,60);C_WORM_D=(120,90,30);C_WORM_SKIN=(220,180,120)
C_ICE=(150,220,255);C_ICE_D=(100,180,240);C_ICE_HL=(220,240,255)
C_DIAMOND=(220,240,255);C_DIAMOND_D=(180,200,240);C_DIAMOND_S=(255,255,255)
C_SPLIT=(255,160,50);C_SPLIT_D=(220,120,30)
C_RAINBOW_1=(255,100,100);C_RAINBOW_2=(255,200,50);C_RAINBOW_3=(100,255,100);C_RAINBOW_4=(100,150,255)
C_POISON=(180,50,220);C_POISON_D=(130,30,170);C_POISON_B=(80,200,80)
C_GHOST=(180,180,200);C_GHOST_D=(130,130,160)
C_CHERRY=(220,30,30);C_CHERRY_D=(160,20,20)
C_MAGNET_A=(255,100,255);C_MAGNET_A_D=(200,60,200)
C_BOMB=(50,50,50);C_BOMB_D=(30,30,30);C_BOMB_FUSE=(255,150,0)
C_DOUBLE_A=(255,200,0);C_DOUBLE_A_D=(200,150,0)
C_HEAVY=(100,100,110);C_HEAVY_D=(60,60,70);C_HEAVY_HL=(160,160,170);C_HEAVY_RIVET=(200,200,210)
C_SPEED_A=(0,255,200);C_SPEED_D=(0,200,150)
C_MINI=(255,180,220);C_MINI_D=(220,140,180)
C_FIRE=(255,100,0);C_FIRE_D=(200,60,0);C_FIRE_HL=(255,200,50)
C_FROST_A=(180,220,255);C_FROST_D=(130,180,240);C_FROST_HL=(220,240,255)
C_BUBBLE=(100,200,255);C_BUBBLE_D=(60,150,220);C_BUBBLE_HL=(200,240,255);C_BUBBLE_POP=(255,100,100)
font_med=_load_font(22)
font_sm=_load_font(14)
font_px=_load_font(10)
C_RUBY=(220,30,60);C_RUBY_D=(180,20,40);C_RUBY_HL=(255,100,120)
C_EMERALD=(30,200,80);C_EMERALD_D=(20,150,60);C_EMERALD_HL=(100,255,150)
C_SAPPHIRE=(30,80,220);C_SAPPHIRE_D=(20,50,180);C_SAPPHIRE_HL=(100,150,255)
C_AMETHYST=(180,60,220);C_AMETHYST_D=(140,40,180);C_AMETHYST_HL=(220,150,255)
C_TOPAZ=(220,180,30);C_TOPAZ_D=(180,140,20);C_TOPAZ_HL=(255,220,100)
C_OPAL=(200,200,255);C_OPAL_D=(160,160,220);C_OPAL_HL=(240,240,255)
C_CRYSTAL=(220,240,255);C_CRYSTAL_D=(180,200,240)
C_STAR2=(255,255,150);C_STAR2_D=(220,220,100)
C_HONEY=(255,200,50);C_HONEY_D=(220,160,30);C_HONEY_HL=(255,230,120)
C_PHOENIX=(255,100,0);C_PHOENIX_D=(200,60,0);C_PHOENIX_HL=(255,180,80)
C_MAGGOT=(200,200,180);C_MAGGOT_D=(160,160,140);C_MAGGOT_W=(240,240,220)
C_ACID=(100,255,50);C_ACID_D=(60,200,30)
C_SHADOW_A=(60,40,80);C_SHADOW_D=(30,20,50)
C_THORN_A=(180,60,60);C_THORN_D=(140,40,40);C_THORN_SP=(220,180,180)
C_TIME_A=(80,200,120);C_TIME_D=(40,150,80);C_TIME_H=(150,255,180)
C_PAINT_R=(255,80,80);C_PAINT_G=(80,255,80);C_PAINT_B=(80,80,255);C_PAINT_Y=(255,255,80)
C_MAGNET3=(200,80,255);C_MAGNET3_D=(150,40,200)
C_DOUBLO=(255,180,50);C_DOUBLO_D=(200,130,20)
C_INK=(20,20,30);C_INK_D=(10,10,15)
C_TRAP=(160,120,60);C_TRAP_D=(120,80,30);C_TRAP_SP=(200,180,140)
C_FOG=(180,180,200);C_FOG_D=(140,140,160)
C_ZOMBIE=(100,160,80);C_ZOMBIE_D=(60,120,40);C_ZOMBIE_E=(200,50,50)

C_MIMIC=(220,50,50);C_MIMIC_D=(180,30,30)
C_VORTEX=(100,50,200);C_VORTEX_D=(60,30,150)
C_CURSE=(80,0,120);C_CURSE_D=(50,0,80);C_CURSE_E=(150,50,200)
C_ROT=(100,120,40);C_ROT_D=(70,90,20)
C_SPIKE=(200,100,100);C_SPIKE_D=(160,70,70)
C_VOID_A=(30,10,50);C_VOID_D=(15,5,30);C_VOID_E=(80,30,120)
# New Good Apple Colors
C_CLOCK=(100,180,255);C_CLOCK_D=(60,130,200);C_CLOCK_HL=(180,220,255)
C_CLONE=(200,255,200);C_CLONE_D=(150,200,150)
C_SHIELD2=(100,200,255);C_SHIELD2_D=(60,150,200)
C_LUCKY=(255,255,100);C_LUCKY_D=(200,200,50)
C_X2=(255,200,255);C_X2_D=(200,150,200)
C_REVIVE=(255,200,100);C_REVIVE_D=(200,150,50)
C_MEGA=(255,100,50);C_MEGA_D=(200,60,30)
C_SPARK=(255,255,200);C_SPARK_D=(200,200,150)
C_WARP=(150,100,255);C_WARP_D=(100,60,200)
C_HEAL2=(100,255,150);C_HEAL2_D=(60,200,100)
C_COMBO=(255,150,0);C_COMBO_D=(200,100,0)
C_GOLDRAIN=(255,230,50);C_GOLDRAIN_D=(200,180,30)
C_BIGBASKET=(180,130,80);C_BIGBASKET_D=(140,100,50)
# New Bad Apple Colors
C_REVERSE=(200,50,50);C_REVERSE_D=(150,30,30)
C_SHRINK=(150,50,150);C_SHRINK_D=(100,30,100)
C_SLOW2=(80,80,120);C_SLOW2_D=(50,50,80)
C_CONFUSE=(200,150,50);C_CONFUSE_D=(150,100,30)
C_BLACKHOLE=(20,20,40);C_BLACKHOLE_D=(10,10,20);C_BLACKHOLE_E=(80,50,150)
C_CHAIN=(180,100,50);C_CHAIN_D=(130,70,30)
C_MIRROR=(200,200,220);C_MIRROR_D=(150,150,170)
C_GRAVITY=(80,40,120);C_GRAVITY_D=(50,20,80)
C_STEAL=(200,80,80);C_STEAL_D=(150,50,50)
C_QUAKE=(150,100,50);C_QUAKE_D=(100,70,30)
C_LOCK=(120,120,120);C_LOCK_D=(80,80,80)
C_DRAIN=(100,50,50);C_DRAIN_D=(60,30,30)
C_CORE=(180,140,80);C_CORE_D=(140,100,50);C_CORE_HL=(220,180,120)
C_LEAF=(80,180,50);C_LEAF_D=(50,140,30);C_LEAF_HL=(120,220,80)
C_ROTTEN=(100,120,40);C_ROTTEN_D=(70,90,20)
C_KING=(180,50,50);C_KING_D=(130,30,30);C_KING_HL=(255,100,100);C_KING_EYE=(255,255,0)
# === Game Modes ===
game_mode="normal"  # normal/time/level
time_diff=1  # 1-10
time_limit=0  # frames
time_target=0  # score target
time_max_score=0  # max score reached
level_current=1  # 1-50
level_stars=[0]*51  # stars for each level (1-50)
level_max_score=0  # max score in current level run
level_targets={
    1:30,2:50,3:80,4:120,5:170,6:230,7:300,8:380,9:470,10:570,
    11:680,12:800,13:930,14:1070,15:1220,16:1380,17:1550,18:1730,19:1920,20:2120,
    21:2330,22:2550,23:2780,24:3020,25:3270,26:3530,27:3800,28:4080,29:4370,30:4670,
    31:4980,32:5300,33:5630,34:5970,35:6320,36:6680,37:7050,38:7430,39:7820,40:8220,
    41:8630,42:9050,43:9480,44:9920,45:10370,46:10830,47:11300,48:11780,49:12270,50:99999
}
TIME_TARGETS={1:30,2:60,3:100,4:150,5:220,6:300,7:400,8:520,9:660,10:800}
TIME_DURATIONS={1:5400,2:5400,3:5400,4:6000,5:6600,6:7200,7:7800,8:8400,9:9000,10:9600}  # frames (60fps)
time_max_scores={1:0,2:0,3:0,4:0,5:0,6:0,7:0,8:0,9:0,10:0}
time_wins={}
# === Audio ===
def _res(name):
    import sys as _sys
    base=getattr(_sys,'_MEIPASS',os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base,name)
# Load grass background image
try:
    _grass_bg=pygame.image.load(_res("grass_bg.png")).convert()
    _grass_bg=pygame.transform.scale(_grass_bg,(GW,GH))
except Exception: _grass_bg=None
music_on=True
_log=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"audio_log.txt"),"w")
atexit.register(_log.close)
try:
    bgm_file=_res("bgm.wav")
    pygame.mixer.music.load(bgm_file)
    pygame.mixer.music.set_volume(0.25)
    pygame.mixer.music.play(-1)
except Exception as e:
    music_on=False
_sfx={}
for _n in ["catch","gold","bad","shoot","boom","buy","lvup","damage","diamond","frozen"]:
    try:
        _sf=_res("sfx_"+_n+".wav")
        _sfx[_n]=pygame.mixer.Sound(_sf)
        _sfx[_n].set_volume(0.6)
        _log.write("OK:"+_n+"\n")
    except Exception as e:
        _log.write("SFX fail: "+_n+" "+str(e)+"\n")
_log.write("Total SFX: "+str(len(_sfx))+"\n")
_log.flush()
def play_sfx(name):
    if name in _sfx:
        try:_sfx[name].play()
        except:pass
class Particle:
    def __init__(s,x,y,color,vx=None,vy=None,life=30,size=2):
        s.x=x;s.y=y;s.vx=vx if vx is not None else random.uniform(-2,2)
        s.vy=vy if vy is not None else random.uniform(-3,-0.5)
        s.color=color;s.life=life;s.max_life=life
    def update(s): s.x+=s.vx;s.y+=s.vy;s.vy+=0.1;s.life-=1
    def draw(s,sf):
        if s.life<=0:return
        sz=max(1,int(2*s.life/s.max_life))
        pygame.draw.rect(sf,s.color,(int(s.x),int(s.y),sz,sz))
particles=[]
# Cloud system - enhanced volumetric clouds
clouds=[]
for _c in range(7):
    clouds.append({"x":random.randint(0,GW),"y":random.randint(3,35),"w":random.randint(15,30),"h":random.randint(5,10),"spd":random.uniform(0.04,0.15),"puffs":random.randint(3,5),"depth":random.uniform(0.3,1.0)})
def update_clouds():
    for c in clouds:
        c["x"]+=c["spd"]
        if c["x"]>GW+40: c["x"]=-40; c["y"]=random.randint(3,35)
def _render_cloud_surf(c):
    # Render cloud body once and cache. Only depends on w/h/puffs/depth (constant per cloud).
    cw,ch=int(c["w"]),int(c["h"])
    ps=c["puffs"]
    alpha=int(50*c["depth"])
    cs=pygame.Surface((cw*2,ch*3),pygame.SRCALPHA)
    # Main body puffs (fixed seed-based shapes; no per-frame randomness -> no flicker)
    rng=random.Random(int(c["w"]*1000+c["h"]*10+ps*7+int(c["depth"]*100)))
    for i in range(ps):
        px=int(cw*(0.2+0.6*i/(ps-1)))
        py=int(ch*1.2-ch*0.3*(1-abs(i-(ps-1)/2)/((ps-1)/2+0.1)))
        pw=int(cw*0.4+rng.random()*cw*0.2)
        ph=int(ch*0.7+rng.random()*ch*0.3)
        pygame.draw.ellipse(cs,(245,248,255,alpha),(px-pw//2,py-ph//2,pw,ph))
    # Highlight top
    for i in range(ps):
        px=int(cw*(0.25+0.5*i/(ps-1)))
        py=int(ch*1.0-ch*0.3*(1-abs(i-(ps-1)/2)/((ps-1)/2+0.1)))
        pw=max(2,int(cw*0.25))
        ph=max(1,int(ch*0.35))
        pygame.draw.ellipse(cs,(255,255,255,alpha//2),(px-pw//2,py-ph//2,pw,ph))
    # Shadow bottom
    pygame.draw.ellipse(cs,(200,210,230,alpha//3),(cw//3,int(ch*1.8),cw,ch//2))
    return cs
def draw_clouds(surf):
    if _day_night>0.7: return
    for c in sorted(clouds,key=lambda c:c["depth"]):
        cw=int(c["w"]); ch=int(c["h"])
        cx,cy=int(c["x"]),int(c["y"])
        if "surf" not in c: c["surf"]=_render_cloud_surf(c)
        surf.blit(c["surf"],(cx-cw,cy-ch))
# Firefly system
_day_night=0.0  # 0=day peak, 1=night peak
fireflies=[]
for _ in range(12):
    fireflies.append({"x":random.randint(0,GW),"y":random.randint(GH-50,GH-10),"vx":random.uniform(-0.3,0.3),"vy":random.uniform(-0.2,0.2),"phase":random.uniform(0,6.28),"bright":random.uniform(0.3,1.0)})
def update_draw_fireflies(surf,frame,weather):
    _is_night_w = weather in ("night","aurora")
    _fade = max(0.0, (_day_night - 0.3) / 0.3) if _day_night > 0.3 else (1.0 if _is_night_w else 0.0)
    if _fade <= 0: return
    for f in fireflies:
        f["x"]+=f["vx"]+math.sin(frame*0.02+f["phase"])*0.2
        f["y"]+=f["vy"]+math.cos(frame*0.015+f["phase"])*0.15
        if f["x"]<0: f["x"]=GW
        if f["x"]>GW: f["x"]=0
        if f["y"]<GH-60: f["vy"]=abs(f["vy"])
        if f["y"]>GH-5: f["vy"]=-abs(f["vy"])
        brightness=int(f["bright"]*(128+127*math.sin(frame*0.1+f["phase"])))
        if brightness>100:
            pygame.draw.rect(surf,(255,255,150),(int(f["x"]),int(f["y"]),1,1))
            pygame.draw.rect(surf,(255,255,150),(int(f["x"]),int(f["y"]),1,1))

# Ladybug system
ladybugs=[]
for _ in range(3):
    ladybugs.append({"x":random.randint(20,GW-20),"y":GH-24,"vx":random.choice([-0.08,0.08])})

def update_draw_ladybugs(surf,frame):
    for lb in ladybugs:
        lb["x"]+=lb["vx"]
        if lb["x"]<5: lb["vx"]=0.08
        if lb["x"]>GW-5: lb["vx"]=-0.08
        lx,ly=int(lb["x"]),int(lb["y"])
        pygame.draw.rect(surf,(200,30,30),(lx,ly,3,2))
        pygame.draw.rect(surf,(30,30,30),(lx+2 if lb["vx"]>0 else lx-1,ly,1,2))
        pygame.draw.rect(surf,(30,30,30),(lx+1,ly,1,1))
        pygame.draw.rect(surf,(30,30,30),(lx+1,ly,1,2))
rabbits=[]
rabbit_timer=0
def update_draw_rabbits(surf,frame):
    global rabbits, rabbit_timer
    rabbit_timer+=1
    if rabbit_timer>600 and len(rabbits)<2:
        rabbit_timer=0
        rabbits.append({"x":random.choice([random.randint(10,40),random.randint(GW-40,GW-10)]),"y":GH-25,"vx":random.uniform(-0.3,0.3),"vy":0,"jump_t":0,"phase":random.uniform(0,6.28)})
    for r in rabbits[:]:
        r["jump_t"]+=1
        if r["jump_t"]%120<15:
            r["vy"]=-1.5
            r["y"]+=r["vy"]
        else:
            r["y"]+=0.3
        r["x"]+=r["vx"]
        if r["y"]>GH-23: r["y"]=GH-23
        if r["x"]<-10 or r["x"]>GW+10:
            rabbits.remove(r)
            continue
        rx,ry=int(r["x"]),int(r["y"])
        # Body
        pygame.draw.rect(surf,(220,200,180),(rx-2,ry-3,5,4))
        pygame.draw.rect(surf,(220,200,180),(rx-1,ry-4,3,5))
        # Head
        pygame.draw.rect(surf,(220,200,180),(rx-1,ry-6,3,3))
        # Ears
        pygame.draw.rect(surf,(220,200,180),(rx-2,ry-9,1,4))
        pygame.draw.rect(surf,(220,200,180),(rx+2,ry-9,1,4))
        pygame.draw.rect(surf,(255,180,180),(rx-1,ry-8,1,2))
        pygame.draw.rect(surf,(255,180,180),(rx+2,ry-8,1,2))
        # Eye
        pygame.draw.rect(surf,(30,30,30),(rx,ry-5,1,1))
        # Tail
        pygame.draw.rect(surf,(255,255,255),(rx+2,ry-2,2,2))
# Foot dust system
foot_dust=[]
prev_player_x=GW//2
def spawn_foot_dust(x,y,dx):
    if abs(dx)>1.5:
        for _ in range(2):
            foot_dust.append({"x":x+random.randint(-3,3),"y":y,"vx":dx*0.1+random.uniform(-0.3,0.3),"vy":random.uniform(-0.5,-0.2),"life":random.randint(10,20),"c":random.choice([(180,160,120),(160,140,100),(200,180,140)])})
def update_draw_foot_dust(surf):
    for d in foot_dust[:]:
        d["x"]+=d["vx"];d["y"]+=d["vy"];d["life"]-=1
        if d["life"]<=0:foot_dust.remove(d);continue
        a=min(255,d["life"]*18)
        ds=pygame.Surface((3,3),pygame.SRCALPHA)
        pygame.draw.rect(ds,(*d["c"],a),(0,0,3,3))
        surf.blit(ds,(int(d["x"]),int(d["y"])))
dandelions=[]
for _ in range(5):
    dandelions.append({"x":random.randint(5,GW-5),"y":GH-23,"seeds":[],"seed_cd":random.randint(200,500)})
def update_draw_dandelions(surf,frame,weather):
    if weather in ("storm","snow"): return
    for d in dandelions:
        d["seed_cd"]-=1
        if d["seed_cd"]<=0 and len(d["seeds"])<3:
            d["seed_cd"]=random.randint(300,600)
            d["seeds"].append({"x":d["x"],"y":d["y"]-4,"vx":random.uniform(-0.3,0.3),"vy":random.uniform(-0.4,-0.15),"life":random.randint(80,150)})
        dx,dy=int(d["x"]),int(d["y"])-2
        pygame.draw.rect(surf,(100,160,60),(dx,dy,1,4))
        pygame.draw.rect(surf,(100,160,60),(dx-1,dy+2,3,1))
        if frame%60<30:
            pygame.draw.circle(surf,(240,240,220),(dx,dy-1),2)
        for sd in d["seeds"][:]:
            sd["x"]+=sd["vx"]+math.sin(frame*0.05)*0.1;sd["y"]+=sd["vy"];sd["life"]-=1
            if sd["life"]<=0:d["seeds"].remove(sd);continue
            a=min(200,sd["life"]*3)
            pygame.draw.rect(surf,(255,255,240),(int(sd["x"]),int(sd["y"]),1,1))
            if frame%4==0: pygame.draw.rect(surf,(240,240,220),(int(sd["x"])+1,int(sd["y"]),1,1))
# Ground dust cloud
ground_dust=[]
def add_ground_dust(x):
    for _ in range(8):
        ground_dust.append({"x":x+random.randint(-8,8),"y":GH-23,"vx":random.uniform(-1,1),"vy":random.uniform(-1.5,-0.3),"life":random.randint(15,30),"sz":random.randint(2,4),"c":random.choice([(180,160,110),(160,140,90),(200,180,130)])})
def update_draw_ground_dust(surf):
    for g in ground_dust[:]:
        g["x"]+=g["vx"];g["y"]+=g["vy"];g["vy"]+=0.05;g["life"]-=1
        if g["life"]<=0:ground_dust.remove(g);continue
        a=min(180,g["life"]*10)
        ds=pygame.Surface((g["sz"],g["sz"]),pygame.SRCALPHA)
        pygame.draw.rect(ds,(*g["c"],a),(0,0,g["sz"],g["sz"]))
        surf.blit(ds,(int(g["x"]),int(g["y"])))
# Firework system
fireworks=[]
def add_firework(x,y):
    _colors=[(255,100,100),(100,255,100),(100,100,255),(255,255,100),(255,100,255),(100,255,255),(255,200,50)]
    _c=random.choice(_colors)
    for _ in range(20):
        _a=random.uniform(0,6.28)
        _sp=random.uniform(1,3)
        fireworks.append({"x":x,"y":y,"vx":math.cos(_a)*_sp,"vy":math.sin(_a)*_sp,"life":random.randint(25,45),"c":_c,"trail":[]})
def update_draw_fireworks(surf):
    for fw in fireworks[:]:
        fw["trail"].append((int(fw["x"]),int(fw["y"])))
        if len(fw["trail"])>5:fw["trail"].pop(0)
        fw["x"]+=fw["vx"];fw["y"]+=fw["vy"];fw["vy"]+=0.05;fw["life"]-=1
        if fw["life"]<=0:fireworks.remove(fw);continue
        a=min(255,fw["life"]*8)
        for ti,t in enumerate(fw["trail"]):
            ta=int(a*(ti+1)/len(fw["trail"]))//2
            pygame.draw.rect(surf,(*fw["c"],ta),(t[0],t[1],2,2))
        pygame.draw.rect(surf,(*fw["c"],a),(int(fw["x"]),int(fw["y"]),2,2))
# Weather vignette effect
WEATHER_VIGNETTE={"rain":(50,80,150),"storm":(100,50,50),"snow":(200,210,230),"night":(20,20,50),"eclipse":(80,20,60),"aurora":(20,80,60),"sandstorm":(150,120,60),"heatwave":(200,100,30),"fog":(150,150,160),"rainbow":(150,100,200)}
def draw_weather_vignette(surf,weather,wt,alpha_mul=1.0):
    vc=WEATHER_VIGNETTE.get(weather)
    if vc is None or wt<=0: return
    _a=min(60,int(wt*0.1*alpha_mul))
    vs=pygame.Surface((GW,GH),pygame.SRCALPHA)
    for vy in range(0,GH,4):
        _d=max(0,1.0-abs(vy-GH/2)/(GH/2))
        _va=int(_a*(1-_d))
        if _va>0: pygame.draw.line(vs,(*vc,_va),(0,vy),(GW,vy))
    surf.blit(vs,(0,0))

# === Weather Particle Effects ===
_rain_drops = []
_snow_flakes = []
_sand_particles = []
_meteor_list = []
_meteor_cd = 0

def draw_weather_effects(surf, frame, w, wt):
    global _rain_drops, _snow_flakes, _sand_particles, _meteor_list, _meteor_cd
    if w == 'none' or wt <= 0: return
    # Rain
    if w in ('rain','storm'):
        while len(_rain_drops) < 30: _rain_drops.append([random.randint(0,GW), random.randint(-10,0)])
        for rd in _rain_drops:
            rd[1] += 3; rd[0] -= 0.5
            if rd[1] > GH-23: rd[0] = random.randint(0,GW); rd[1] = -5
            pygame.draw.line(surf,(150,180,220),(int(rd[0]),int(rd[1])),(int(rd[0])-1,int(rd[1])+3))
        if w == 'storm' and frame%90==0 and random.random()<0.3:
            surf.fill((255,255,255,50))
    # Snow
    if w == 'snow':
        while len(_snow_flakes) < 25: _snow_flakes.append([random.randint(0,GW), random.randint(-10,0), random.uniform(0.3,0.8)])
        for sf2 in _snow_flakes:
            sf2[1] += sf2[2]; sf2[0] += math.sin(frame*0.03+sf2[0])*0.15
            if sf2[1] > GH-23: sf2[0] = random.randint(0,GW); sf2[1] = -5
            pygame.draw.circle(surf,(240,240,255),(int(sf2[0]),int(sf2[1])),1)
    # Sandstorm
    if w == 'sandstorm':
        while len(_sand_particles) < 20: _sand_particles.append([random.randint(0,GW), random.randint(0,GH)])
        for sp in _sand_particles:
            sp[0] += 2; sp[1] += random.uniform(-0.3,0.3)
            if sp[0] > GW: sp[0] = 0; sp[1] = random.randint(0,GH)
            pygame.draw.rect(surf,(200,180,120),(int(sp[0]),int(sp[1]),2,1))
    # Meteors
    if w == 'meteor':
        _meteor_cd -= 1
        if _meteor_cd <= 0 and random.random() < 0.015:
            _meteor_cd = random.randint(80,250)
            _meteor_list.append([random.randint(10,GW-10), 0, random.uniform(2,3), random.uniform(1,2)])
        for ml in _meteor_list[:]:
            ml[0] += ml[2]; ml[1] += ml[3]
            pygame.draw.circle(surf,(255,200,100),(int(ml[0]),int(ml[1])),2)
            pygame.draw.circle(surf,(255,150,50),(int(ml[0]-ml[2]),int(ml[1]-ml[3])),1)
            if ml[1] > GH or ml[0] > GW: _meteor_list.remove(ml)
    # Aurora
    if w == 'aurora':
        for ax in range(0,GW,12):
            ah = int(15+10*math.sin(ax*0.05+frame*0.02))
            ac = (50+int(80*math.sin(ax*0.03+frame*0.01)),180+int(40*math.sin(ax*0.02)),140+int(60*math.cos(ax*0.04)))
            pygame.draw.line(surf,ac,(ax,5),(ax,5+ah))
    # Eclipse
    if w == 'eclipse':
        pygame.draw.circle(surf,(255,255,200),(GW-20,15),8)
        pygame.draw.circle(surf,(30,30,60),(GW-17,15),7)
    # Wind
    if w == 'wind':
        for wi in range(3):
            wx = (frame*2+wi*100)%GW; wy = 40+wi*60
            pygame.draw.line(surf,(200,200,220),(wx,wy),(wx+12,wy-1))


# Pickup flash burst
pickup_flashes=[]
def add_pickup_flash(x,y,color):
    pickup_flashes.append({"x":x,"y":y,"r":2,"max_r":15,"color":color,"life":15})
def update_draw_pickup_flashes(surf):
    for pf in pickup_flashes[:]:
        pf["r"]+=1;pf["life"]-=1
        if pf["life"]<=0:pickup_flashes.remove(pf);continue
        a=int(pf["life"]*15)
        fs=pygame.Surface((pf["r"]*4,pf["r"]*4),pygame.SRCALPHA)
        pygame.draw.circle(fs,(*pf["color"],a),(pf["r"]*2,pf["r"]*2),pf["r"])
        pygame.draw.circle(fs,(*pf["color"],a//2),(pf["r"]*2,pf["r"]*2),pf["r"]*2)
        surf.blit(fs,(int(pf["x"])-pf["r"]*2,int(pf["y"])-pf["r"]*2))
# Shooting star system
shooting_stars=[]
ss_cd=0
def update_draw_shooting_stars(surf,frame,weather):
    global ss_cd
    if weather not in ("night","eclipse","aurora"): ss_cd=0; return
    ss_cd-=1
    if ss_cd<=0 and random.random()<0.01:
        ss_cd=random.randint(200,500)
        _sx=random.randint(0,GW//2)
        shooting_stars.append({"x":_sx,"y":random.randint(5,30),"vx":random.uniform(2,4),"vy":random.uniform(0.5,1.5),"life":random.randint(15,25),"trail":[]})
    for ss in shooting_stars[:]:
        ss["trail"].append((int(ss["x"]),int(ss["y"])))
        if len(ss["trail"])>6: ss["trail"].pop(0)
        ss["x"]+=ss["vx"];ss["y"]+=ss["vy"];ss["life"]-=1
        if ss["life"]<=0:shooting_stars.remove(ss);continue
        for ti,t in enumerate(ss["trail"]):
            ta=int(255*(ti+1)/len(ss["trail"]))//3
            pygame.draw.rect(surf,(255,255,220,ta),(t[0],t[1],1,1))
        pygame.draw.rect(surf,(255,255,255),(int(ss["x"]),int(ss["y"]),2,1))
# Boss storm clouds
boss_storm_clouds=[]
boss_storm_active=False
def spawn_boss_storm():
    global boss_storm_active
    boss_storm_active=True
    boss_storm_clouds.clear()
    for _ in range(8):
        boss_storm_clouds.append({"x":random.randint(-20,GW+20),"y":random.randint(0,25),"w":random.randint(20,40),"h":random.randint(8,15),"spd":random.uniform(0.3,0.8),"dark":random.randint(20,50)})
def update_draw_boss_storm(surf,frame,boss_active):
    global boss_storm_active
    if not boss_active and boss_storm_active:
        boss_storm_active=False; boss_storm_clouds.clear()
    if not boss_storm_active: return
    for c in boss_storm_clouds:
        c["x"]+=c["spd"]
        if c["x"]>GW+50: c["x"]=-50
        cx,cy=int(c["x"]),int(c["y"])
        cw,ch=int(c["w"]),int(c["h"])
        cs=pygame.Surface((cw*2,ch*2),pygame.SRCALPHA)
        d=c["dark"]+int(10*math.sin(frame*0.02))
        pygame.draw.ellipse(cs,(d,d,d+10,120),(0,0,cw*2,ch*2))
        pygame.draw.ellipse(cs,(d+10,d+10,d+20,80),(cw//3,0,cw,ch*2))
        surf.blit(cs,(cx-cw,cy-ch))
# Star system for night/eclipse
stars=[]
for _ in range(30):
    stars.append({"x":random.randint(0,GW),"y":random.randint(2,GH//3),"twinkle":random.uniform(0,6.28),"size":random.choice([1,1,1,2])})
def update_draw_stars(surf,frame,weather):
    if weather not in ("night","eclipse","storm"): return
    for s in stars:
        brightness=int(128+127*math.sin(frame*0.08+s["twinkle"]))
        if brightness>100:
            sc=(brightness,brightness,min(255,brightness+30))
            if s["size"]==1: pygame.draw.rect(surf,sc,(s["x"],s["y"],1,1))
            else:
                pygame.draw.rect(surf,sc,(s["x"],s["y"],2,2))
                pygame.draw.rect(surf,(255,255,255),(s["x"],s["y"],1,1))
# Butterfly system
butterflies=[]
for _ in range(4):
    butterflies.append({"x":random.randint(20,GW-20),"y":random.randint(GH-50,GH-25),"vx":random.uniform(-0.3,0.3),"vy":random.uniform(-0.2,0.15),"phase":random.uniform(0,6.28),"color":random.choice([(255,200,100),(255,150,200),(200,150,255),(255,255,150)])})
def update_draw_butterflies(surf,frame,weather):
    _is_bad_w = weather in ("night","eclipse","storm","snow")
    _fade = max(0.0, (0.6 - _day_night) / 0.3) if _day_night > 0.3 else (0.0 if _is_bad_w else 1.0)
    if _fade <= 0: return
    for b in butterflies:
        b["x"]+=b["vx"]+math.sin(frame*0.03+b["phase"])*0.3
        b["y"]+=b["vy"]+math.cos(frame*0.025+b["phase"])*0.2
        if b["x"]<10: b["vx"]=abs(b["vx"])
        if b["x"]>GW-10: b["vx"]=-abs(b["vx"])
        if b["y"]<GH-55: b["vy"]=abs(b["vy"])
        if b["y"]>GH-20: b["vy"]=-abs(b["vy"])
        bx,by=int(b["x"]),int(b["y"])
        # Wings flap
        flap=int(math.sin(frame*0.3+b["phase"])*2)
        pygame.draw.rect(surf,b["color"],(bx-2-flap,by-1,2,2))
        pygame.draw.rect(surf,b["color"],(bx+1+flap,by-1,2,2))
        pygame.draw.rect(surf,(30,30,30),(bx,by,1,2))
leaves=[]
for _ in range(8):
    leaves.append({"x":random.randint(0,GW),"y":random.randint(0,GH),"vx":random.uniform(-0.2,0.2),"vy":random.uniform(0.2,0.5),"rot":random.uniform(0,6.28),"color":random.choice([(200,100,30),(220,150,50),(180,80,20),(200,130,40)])})
def update_draw_leaves(surf,frame,weather):
    season=(frame//600)%4
    if season!=2: return
    for l in leaves:
        l["x"]+=l["vx"]+math.sin(frame*0.02+l["rot"])*0.3
        l["y"]+=l["vy"]
        l["rot"]+=0.03
        if l["y"]>GH:
            l["y"]=-5; l["x"]=random.randint(0,GW)
        lx,ly=int(l["x"]),int(l["y"])
        sway=int(math.sin(l["rot"])*2)
        pygame.draw.rect(surf,l["color"],(lx+sway,ly,3,2))
        pygame.draw.rect(surf,l["color"],(lx+1+sway,ly-1,1,1))
def burst(x,y,c,n=10):
    for _ in range(n): particles.append(Particle(x,y,c,random.uniform(-2.5,2.5),random.uniform(-4,-0.5),random.randint(20,40)))
float_texts=[]
def add_float(x,y,text,color): float_texts.append([x,y,text,color,50])
SHOP_CONSUMABLES = [
    {"id":"heal","name":"生命药水","icon":"+","base_cost":10,"cost_add":5,"desc":"恢复1点生命"},
    {"id":"shield","name":"护盾","icon":"D","base_cost":18,"cost_add":12,"desc":"抵挡一次惩罚"},
    {"id":"golden","name":"幸运药水","icon":"*","base_cost":15,"cost_add":10,"desc":"20秒金苹果榇率x3"},
    {"id":"bonus","name":"双倍积分","icon":"$","base_cost":20,"cost_add":15,"desc":"20秒积分翻倍"},
]
BUFF_DUR={"golden":1200,"bonus":1200}
UPGRADE_DEFS = [
    {"id":"gun","name":"枪械","icon":"G","base_cost":200,"cost_add":0,"max_lv":1,"desc":"按空格射击苹果"},
    {"id":"fire_rate","name":"射速","icon":"R","base_cost":25,"cost_add":25,"max_lv":6,"desc":"射击更快","need":"gun"},
    {"id":"bullet_spd","name":"子弹速度","icon":"V","base_cost":8,"cost_add":6,"max_lv":0,"desc":"子弹飞得更快","need":"gun"},
    {"id":"extra_life","name":"生命强化","icon":"H","base_cost":15,"cost_add":10,"max_lv":0,"desc":"最大生命+1"},
    {"id":"attract","name":"苹果吸引","icon":"T","base_cost":10,"cost_add":6,"max_lv":0,"desc":"苹果自动偏向篮子"},
    {"id":"combo","name":"连击","icon":"K","base_cost":18,"cost_add":10,"max_lv":0,"desc":"连击额外加分"},
    {"id":"thorns","name":"荆棘","icon":"X","base_cost":15,"cost_add":5,"max_lv":11,"desc":"坏苹果闪避+25%每级+5%"},
    {"id":"lucky_plus","name":"幸运+","icon":"Z","base_cost":25,"cost_add":18,"max_lv":0,"desc":"增加好苹果出现概率"},
    {"id":"coin_plus","name":"金币+","icon":"D","base_cost":25,"cost_add":0,"max_lv":0,"desc":"苹果获得的积分+50%/级"},
    {"id":"shield_start","name":"初始护盾","icon":"P","base_cost":20,"cost_add":15,"max_lv":0,"desc":"开局自带护盾"},
    {"id":"perm_basket","name":"篮子加大","icon":"B","base_cost":15,"cost_add":10,"max_lv":0,"desc":"永久篮子大小"},
    {"id":"perm_slow","name":"减速下落","icon":"F","base_cost":14,"cost_add":9,"max_lv":0,"desc":"苹果下落更慢"},
    {"id":"bullet_size","name":"子弹加大","icon":"N","base_cost":20,"cost_add":15,"max_lv":0,"desc":"子弹变得更大","need":"gun"},
    {"id":"bullet_dmg","name":"子弹伤害","icon":"D","base_cost":30,"cost_add":20,"max_lv":0,"desc":"子弹伤害+1","need":"gun"},]
class Inventory:
    def __init__(s): s.items={};s.buffs={}
    def add(s,iid): s.items[iid]=s.items.get(iid,0)+1
    def cnt(s,iid): return s.items.get(iid,0)
    def has_buff(s,iid): return iid in s.buffs
    def buff_remain(s,iid): return s.buffs.get(iid,0)
    def golden_bonus(s): return 0.16 if s.has_buff("golden") else 0.0
    def score_mult(s): return 2 if s.has_buff("bonus") else 1
    def update_buffs(s):
        exp=[]
        for b in list(s.buffs):
            s.buffs[b]-=1
            if s.buffs[b]<=0: exp.append(b); del s.buffs[b]
        return exp
class Upgrades:
    def __init__(s): s.levels={u["id"]:0 for u in UPGRADE_DEFS}
    def lv(s,uid): return s.levels.get(uid,0)
    def get_cost(s,uid):
        for u in UPGRADE_DEFS:
            if u["id"]==uid:
                if uid=="coin_plus": return int(25*(1.5**s.lv(uid)))+1
                return u["base_cost"]+s.lv(uid)*u["cost_add"]
        return 999
    def is_maxed(s,uid):
        for u in UPGRADE_DEFS:
            if u["id"]==uid:
                if u["max_lv"]==0: return False
                return s.lv(uid)>=u["max_lv"]
        return True
    def can_buy(s,uid,sc):
        if s.is_maxed(uid): return False
        for u in UPGRADE_DEFS:
            if u["id"]==uid:
                if "need" in u and s.lv(u["need"])<=0: return False
                if uid=="gun" and sc<200: return False
                break
        return sc>=s.get_cost(uid)
    def buy(s,uid,sc):
        if not s.can_buy(uid,sc): return sc,False
        cost=s.get_cost(uid); s.levels[uid]+=1
        return sc-cost,True
    def has_gun(s): return s.lv("gun")>0
    def fire_cd(s): return max(1,50-s.lv("fire_rate")*8)
    def bullet_spd(s): return 2.5+s.lv("bullet_spd")*0.7
    def hp_bonus(s): return s.lv("extra_life")
    def attract_range(s): return s.lv("attract")*5
    def combo_bonus(s): return s.lv("combo")
    def thorns_chance(s): return 0.25+(s.lv("thorns")-1)*0.05 if s.lv("thorns")>=1 else 0
    def lucky_plus(s): return s.lv("lucky_plus")*0.03
    def coin_plus_bonus(s): return s.lv("coin_plus")*0.5
    def start_shields(s): return s.lv("shield_start")
    def score_mul_bonus(s): return s.lv("score_mul")*0.10
    def perm_basket_bonus(s): return s.lv("perm_basket")*2
    def perm_slow_factor(s): return max(0.3, 1.0 - s.lv("perm_slow")*0.08)
    def bullet_size_bonus(s): return s.lv("bullet_size")*0.50 if s.lv("bullet_size")>0 else 0
    def bullet_dmg_bonus(s): return s.lv("bullet_dmg")

class Bullet:
    def __init__(s,x,y,spd,size_bonus=0):
        s.x=x;s.y=y;s.vy=-spd;s.active=True
        s.size_mult=1.0+size_bonus  # 25% bigger per level
        s.hit_r=3*s.size_mult  # hitbox scales with visual
    def update(s):
        s.y+=s.vy
        if s.y<-5: s.active=False
    def draw(s,sf,fr):
        ix=int(s.x); iy=int(s.y)
        sm=s.size_mult
        bw=max(3,int(4*sm)); bh=max(4,int(5*sm))
        # Bottle body
        pygame.draw.rect(sf,(40,140,40),(ix-bw//2, iy, bw, bh))
        pygame.draw.rect(sf,(25,90,25),(ix-bw//2, iy+bh-1, bw, 1))
        # Bottle neck
        nw=max(2,int(2*sm)); nh=max(2,int(2*sm))
        pygame.draw.rect(sf,(60,180,60),(ix-nw//2, iy-nh, nw, nh))
        # Cork
        pygame.draw.rect(sf,(200,140,60),(ix-1, iy-nh-1, 2, 1))
        # Skull mark
        pygame.draw.rect(sf,(255,255,255),(ix-1, iy+1, 1, 1))
        pygame.draw.rect(sf,(255,255,255),(ix+1, iy+1, 1, 1))
        pygame.draw.rect(sf,(255,255,255),(ix, iy+2, 1, 1))
        # Highlight
        pygame.draw.rect(sf,(100,230,100),(ix-bw//2, iy, 1, bh))
        # Green glow trail
        pygame.draw.rect(sf,(0,255,0),(ix, iy+bh, 1, 1))
        pygame.draw.rect(sf,(0,200,0),(ix, iy+bh+1, 1, 1))
SLOT_SIZE=14; SLOT_PAD=2; INV_Y=2
def get_slot_rect(i):
    tw=len(SHOP_CONSUMABLES)*(SLOT_SIZE+SLOT_PAD)-SLOT_PAD
    sx=(GW-tw)//2+i*(SLOT_SIZE+SLOT_PAD)
    return pygame.Rect(sx*PIXEL,INV_Y*PIXEL,SLOT_SIZE*PIXEL,SLOT_SIZE*PIXEL)
def draw_inv_slots(surf,inv,frame):
    tw=len(SHOP_CONSUMABLES)*(SLOT_SIZE+SLOT_PAD)-SLOT_PAD; sx=(GW-tw)//2; y=INV_Y
    pygame.draw.rect(surf,(25,23,40),(sx-2,y-1,tw+4,SLOT_SIZE+3))
    pygame.draw.rect(surf,(60,55,90),(sx-2,y-1,tw+4,SLOT_SIZE+3),1)
    for i,it in enumerate(SHOP_CONSUMABLES):
        x=sx+i*(SLOT_SIZE+SLOT_PAD); iid=it["id"]; c=inv.cnt(iid); hb=inv.has_buff(iid)
        if hb:
            g=abs(math.sin(frame*0.12))*30
            pygame.draw.rect(surf,(70+g,65+g*0.5,100+g),(x,y,SLOT_SIZE,SLOT_SIZE))
            pygame.draw.rect(surf,(150,130,255),(x,y,SLOT_SIZE,SLOT_SIZE),1)
        elif c>0:
            pygame.draw.rect(surf,C_SLOT_BG,(x,y,SLOT_SIZE,SLOT_SIZE))
            pygame.draw.rect(surf,C_SLOT_BORDER,(x,y,SLOT_SIZE,SLOT_SIZE),1)
        else:
            pygame.draw.rect(surf,(30,28,45),(x,y,SLOT_SIZE,SLOT_SIZE))
            pygame.draw.rect(surf,(45,42,65),(x,y,SLOT_SIZE,SLOT_SIZE),1)
        if c>0:
            ic=font_px.render(it["icon"],False,C_WHITE)
            surf.blit(ic,(x+SLOT_SIZE//2-ic.get_width()//2,y+SLOT_SIZE//2-ic.get_height()//2))
            if c>1:
                ct=font_px.render(str(c),False,C_COUNT_FG); cx2=x+SLOT_SIZE-ct.get_width()-1; cy2=y+SLOT_SIZE-ct.get_height()
                pygame.draw.rect(surf,C_COUNT_BG,(cx2-1,cy2-1,ct.get_width()+2,ct.get_height()+1)); surf.blit(ct,(cx2,cy2))
            if hb:
                rem=inv.buff_remain(iid); md=BUFF_DUR.get(iid,1200); bw=int(SLOT_SIZE*rem/md)
                pygame.draw.rect(surf,C_DURATION_BG,(x,y+SLOT_SIZE-2,SLOT_SIZE,2))
                pygame.draw.rect(surf,C_DURATION_FG,(x,y+SLOT_SIZE-2,bw,2))
        else:
            ic=font_px.render(it["icon"],False,(50,48,65))
            surf.blit(ic,(x+SLOT_SIZE//2-ic.get_width()//2,y+SLOT_SIZE//2-ic.get_height()//2))
def draw_player_shadow(surf,cx,gy,lightning_t):
    sw=10 if lightning_t<=0 else 14
    sh=3 if lightning_t<=0 else 4
    ss=pygame.Surface((sw,sh),pygame.SRCALPHA)
    pygame.draw.ellipse(ss,(0,0,0,35),(0,0,sw,sh))
    surf.blit(ss,(cx-sw//2,gy+19))
def draw_idle_glow(surf,cx,gy,frame,dx):
    if abs(dx)>0.5: return
    _pulse=0.5+0.5*math.sin(frame*0.06)
    _r=int(10+_pulse*5)
    gs=pygame.Surface((_r*2,_r*2),pygame.SRCALPHA)
    _a=int(15+_pulse*15)
    pygame.draw.circle(gs,(200,230,255,_a),(_r,_r),_r)
    surf.blit(gs,(cx-_r,gy+15-_r))
def draw_pixel_char(surf,cx,gy,frame,has_gun=False,face_timer=0,face_state=0,fire_rate_lv=0):
    wf=frame%30; bob=0 if wf<15 else 1; by=gy-22+bob; ls=1 if wf<15 else 0
    pygame.draw.rect(surf,C_PANTS,(cx-3-ls,by+15,2,4))
    pygame.draw.rect(surf,C_PANTS_S,(cx-3-ls,by+16,2,3))
    pygame.draw.rect(surf,C_SHOE,(cx-4-ls,by+19,3,2))
    pygame.draw.rect(surf,C_PANTS,(cx+1+ls,by+15,2,4))
    pygame.draw.rect(surf,C_PANTS_S,(cx+1+ls,by+16,2,3))
    pygame.draw.rect(surf,C_SHOE,(cx+1+ls,by+19,3,2))
    pygame.draw.rect(surf,C_SHIRT,(cx-4,by+8,8,7))
    pygame.draw.rect(surf,C_SHIRT_S,(cx-4,by+12,8,3))
    pygame.draw.rect(surf,C_SKIN,(cx-1,by+8,2,2))
    pygame.draw.rect(surf,C_SKIN,(cx-5,by+4,1,5))
    pygame.draw.rect(surf,C_SHIRT_S,(cx-5,by+8,1,3))
    pygame.draw.rect(surf,C_SKIN,(cx+4,by+4,1,5))
    pygame.draw.rect(surf,C_SHIRT_S,(cx+4,by+8,1,3))
    pygame.draw.rect(surf,C_HAIR,(cx-4,by,8,3))
    pygame.draw.rect(surf,C_HAIR,(cx-4,by+1,1,4))
    pygame.draw.rect(surf,C_SKIN,(cx-3,by+2,6,5))
    pygame.draw.rect(surf,C_SKIN_S,(cx-3,by+5,6,2))
    pygame.draw.rect(surf,C_EYE,(cx-2,by+3,1,1))
    pygame.draw.rect(surf,C_EYE,(cx+1,by+3,1,1))
    if face_timer>0 and face_state==1: pygame.draw.rect(surf,C_MOUTH,(cx-2,by+5,4,1))  # Smile
    elif face_timer>0 and face_state==-1: pygame.draw.rect(surf,C_MOUTH,(cx-1,by+6,2,1))  # Sad
    else: pygame.draw.rect(surf,C_MOUTH,(cx-1,by+5,2,1))
    # Draw gun in left hand when upgraded
    if has_gun:
        pygame.draw.rect(surf,(80,80,90),(cx-8,by+6,5,2))  # gun barrel
        pygame.draw.rect(surf,(60,60,70),(cx-9,by+7,3,2))  # grip
        pygame.draw.rect(surf,(100,100,110),(cx-7,by+6,1,1))  # barrel tip
    if has_gun and fire_rate_lv>=1:
        pygame.draw.rect(surf,(80,80,90),(cx+4,by+6,5,2))  # 2nd gun barrel
        pygame.draw.rect(surf,(60,60,70),(cx+7,by+7,3,2))  # 2nd grip
        pygame.draw.rect(surf,(100,100,110),(cx+8,by+6,1,1))  # 2nd barrel tip
    return cx,by+3
def draw_basket(surf,cx,ty,w=18,h=8):
    for r in range(h):
        rw=int(w*(0.6+0.4*r/h)); x=cx-rw//2
        pygame.draw.rect(surf,C_BASKET_L if r%2==0 else C_BASKET,(x,ty+r,rw,1))
    pygame.draw.rect(surf,C_BASKET_D,(cx-w//2+1,ty+2,w-2,1))
    pygame.draw.rect(surf,C_BASKET_D,(cx-w//3,ty+5,w*2//3,1))
    pygame.draw.rect(surf,C_BASKET_D,(cx-w//2,ty,w,1))
    return ty+h
def draw_apple(surf,x,y,kind,frame):
    if kind=="good":
        pygame.draw.rect(surf,C_APPLE_R,(x-2,y-1,5,4))
        pygame.draw.rect(surf,C_APPLE_R,(x-1,y-2,3,6))
        pygame.draw.rect(surf,C_APPLE_RD,(x,y+1,3,2))
        pygame.draw.rect(surf,C_STEM,(x,y-3,1,2))
        pygame.draw.rect(surf,C_LEAF,(x+1,y-3,2,1))
        pygame.draw.rect(surf,(255,180,180),(x-1,y-1,1,1))
    elif kind=="bad":
        pygame.draw.rect(surf,C_APPLE_GL,(x-2,y-1,5,4))
        pygame.draw.rect(surf,C_APPLE_GL,(x-1,y-2,3,6))
        pygame.draw.rect(surf,C_APPLE_GD,(x,y+1,3,2))
        pygame.draw.rect(surf,C_STEM,(x,y-3,1,2))
        pygame.draw.rect(surf,C_LEAF,(x+1,y-3,2,1))
        pygame.draw.rect(surf,(100,80,30),(x-1,y,2,1))
        pygame.draw.rect(surf,(80,60,20),(x+1,y+1,1,1))
    elif kind=="golden":
        gw=abs(math.sin(frame*0.15))*40
        gc=(min(255,255+gw),min(255,215+gw),0)
        pygame.draw.rect(surf,gc,(x-2,y-1,5,4))
        pygame.draw.rect(surf,gc,(x-1,y-2,3,6))
        pygame.draw.rect(surf,C_GOLD_D,(x,y+1,3,2))
        pygame.draw.rect(surf,C_STEM,(x,y-3,1,2))
        pygame.draw.rect(surf,(255,255,100),(x+1,y-3,2,1))
        pygame.draw.rect(surf,C_GOLD_S,(x-1,y-1,1,1))
        if frame%20<10:
            pygame.draw.rect(surf,C_STAR,(x-3,y-2,1,1))
            pygame.draw.rect(surf,C_STAR,(x+3,y,1,1))
    elif kind=="worm":
        pygame.draw.rect(surf,C_WORM,(x-2,y-1,5,4))
        pygame.draw.rect(surf,C_WORM,(x-1,y-2,3,6))
        pygame.draw.rect(surf,C_WORM_D,(x,y+1,3,2))
        pygame.draw.rect(surf,C_STEM,(x,y-3,1,2))
        pygame.draw.rect(surf,(140,110,50),(x-1,y,2,1))
        wy=y-4+int(math.sin(frame*0.3)*1)
        pygame.draw.rect(surf,C_WORM_SKIN,(x-1,wy,2,3))
        pygame.draw.rect(surf,C_WORM_SKIN,(x,wy-1,2,2))
        pygame.draw.rect(surf,C_EYE,(x,wy-1,1,1))
        pygame.draw.rect(surf,(160,120,60),(x+1,wy+1,1,1))
    elif kind=="bubble":
        sz=4
        pygame.draw.rect(surf,C_BUBBLE,(x-sz,y-sz,sz*2,sz*2))
        pygame.draw.rect(surf,C_BUBBLE_D,(x-sz,y-sz,sz*2,1))
        pygame.draw.rect(surf,C_BUBBLE_D,(x-sz,y+sz-1,sz*2,1))
        pygame.draw.rect(surf,C_BUBBLE_D,(x-sz,y-sz,1,sz*2))
        pygame.draw.rect(surf,C_BUBBLE_D,(x+sz-1,y-sz,1,sz*2))
        pygame.draw.rect(surf,C_BUBBLE_HL,(x-sz+1,y-sz+1,2,2))
        pygame.draw.rect(surf,C_BUBBLE_HL,(x+sz-3,y-sz+1,1,1))
        if frame%10<5:pygame.draw.rect(surf,(150,220,255),(x-sz+2,y+sz-3,1,1))
        pygame.draw.rect(surf,(80,180,240),(x-sz+1,y,sz*2-2,1))
    elif kind=="frozen":
        pygame.draw.rect(surf,C_ICE,(x-2,y-1,5,4))
        pygame.draw.rect(surf,C_ICE,(x-1,y-2,3,6))
        pygame.draw.rect(surf,C_ICE_D,(x,y+1,3,2))
        pygame.draw.rect(surf,C_STEM,(x,y-3,1,2))
        pygame.draw.rect(surf,C_ICE_HL,(x-1,y-1,1,1))
        pygame.draw.rect(surf,C_ICE_HL,(x+1,y-2,1,1))
        if frame%8<4:pygame.draw.rect(surf,C_WHITE,(x-3,y-2,1,1))
    elif kind=="diamond":
        gl=abs(math.sin(frame*0.2))*50
        dc=(min(255,220+gl),min(255,240+gl),255)
        pygame.draw.rect(surf,dc,(x-2,y-2,5,5))
        pygame.draw.rect(surf,C_DIAMOND_D,(x-2,y-2,5,1))
        pygame.draw.rect(surf,C_DIAMOND_D,(x-2,y+2,5,1))
        pygame.draw.rect(surf,C_DIAMOND_S,(x-1,y-1,1,1))
        pygame.draw.rect(surf,C_DIAMOND_S,(x+1,y,1,1))
        if frame%6<3:
            pygame.draw.rect(surf,C_WHITE,(x-3,y-1,1,1))
            pygame.draw.rect(surf,C_WHITE,(x+3,y+1,1,1))
    elif kind=="split":
        pygame.draw.rect(surf,C_SPLIT,(x-2,y-1,5,4))
        pygame.draw.rect(surf,C_SPLIT,(x-1,y-2,3,6))
        pygame.draw.rect(surf,C_SPLIT_D,(x,y+1,3,2))
        pygame.draw.rect(surf,C_STEM,(x,y-3,1,2))
        pygame.draw.rect(surf,(255,200,120),(x-1,y-1,1,1))
        pygame.draw.rect(surf,C_WHITE,(x,y,2,1))
    elif kind=="rainbow":
        rc=[C_RAINBOW_1,C_RAINBOW_2,C_RAINBOW_3,C_RAINBOW_4]
        ci=rc[(frame//4)%4]
        pygame.draw.rect(surf,ci,(x-2,y-1,5,4))
        pygame.draw.rect(surf,ci,(x-1,y-2,3,6))
        pygame.draw.rect(surf,ci,(x,y+1,3,2))
        pygame.draw.rect(surf,C_STEM,(x,y-3,1,2))
        pygame.draw.rect(surf,C_WHITE,(x-1,y-1,1,1))
    elif kind=="poison":
        sz=4
        pygame.draw.rect(surf,C_POISON,(x-sz,y-sz,sz*2,sz*2))
        pygame.draw.rect(surf,C_POISON,(x-sz+1,y-sz+1,sz*2-2,sz*2-2))
        pygame.draw.rect(surf,C_POISON_D,(x,y+sz-2,sz,2))
        pygame.draw.rect(surf,C_STEM,(x,y-sz-1,1,2))
        pygame.draw.rect(surf,C_POISON_B,(x-sz+1,y,1,1))
        pygame.draw.rect(surf,C_POISON_B,(x+sz-2,y+1,1,1))
        if frame%10<5:pygame.draw.rect(surf,(220,100,255),(x-sz,y-sz,1,1))
    elif kind=="ghost":
        vis=frame%40
        if vis<30:
            ga=max(40,180-vis*5)
            gc=(C_GHOST[0],C_GHOST[1],C_GHOST[2])
            pygame.draw.rect(surf,(gc[0],gc[1],gc[2]),(x-2,y-1,5,4))
            pygame.draw.rect(surf,(gc[0],gc[1],gc[2]),(x-1,y-2,3,6))
            pygame.draw.rect(surf,C_GHOST_D,(x,y+1,3,2))
            pygame.draw.rect(surf,C_EYE,(x-1,y,1,1))
            pygame.draw.rect(surf,C_EYE,(x+1,y,1,1))
            pygame.draw.rect(surf,C_WHITE,(x-1,y-1,1,1))
    # === NEW GOOD APPLES ===
    elif kind=="ruby_a":
        gl=abs(math.sin(frame*0.2))*40
        rc=(min(255,220+gl),30,60)
        pygame.draw.rect(surf,rc,(x-2,y-2,5,5))
        pygame.draw.rect(surf,C_RUBY_D,(x-2,y-2,5,1))
        pygame.draw.rect(surf,C_RUBY_D,(x-2,y+2,5,1))
        pygame.draw.rect(surf,C_RUBY_HL,(x-1,y-1,1,1))
        pygame.draw.rect(surf,C_RUBY_HL,(x+1,y,1,1))
        if frame%6<3:
            pygame.draw.rect(surf,(255,200,200),(x-3,y,1,1))
            pygame.draw.rect(surf,(255,200,200),(x+3,y-1,1,1))
    elif kind=="emerald_a":
        gl=abs(math.sin(frame*0.18))*30
        ec=(30,min(255,200+gl),80)
        pygame.draw.rect(surf,ec,(x-2,y-2,5,5))
        pygame.draw.rect(surf,C_EMERALD_D,(x-2,y-2,5,1))
        pygame.draw.rect(surf,C_EMERALD_D,(x-2,y+2,5,1))
        pygame.draw.rect(surf,C_EMERALD_HL,(x-1,y-1,1,1))
        pygame.draw.rect(surf,C_STEM,(x,y-3,1,2))
        pygame.draw.rect(surf,C_LEAF,(x+1,y-3,2,1))
    elif kind=="sapphire_a":
        gl=abs(math.sin(frame*0.15))*30
        sc2=(30,80,min(255,220+gl))
        pygame.draw.rect(surf,sc2,(x-2,y-2,5,5))
        pygame.draw.rect(surf,C_SAPPHIRE_D,(x-2,y-2,5,1))
        pygame.draw.rect(surf,C_SAPPHIRE_HL,(x-1,y-1,1,1))
        pygame.draw.rect(surf,C_STEM,(x,y-3,1,2))
        if frame%8<4:pygame.draw.rect(surf,(180,200,255),(x+2,y+1,1,1))
    elif kind=="amethyst_a":
        gl=abs(math.sin(frame*0.2))*35
        ac=(min(255,180+gl),60,min(255,220+gl))
        pygame.draw.rect(surf,ac,(x-2,y-2,5,5))
        pygame.draw.rect(surf,C_AMETHYST_D,(x-2,y-2,5,1))
        pygame.draw.rect(surf,C_AMETHYST_HL,(x-1,y-1,1,1))
        pygame.draw.rect(surf,C_STEM,(x,y-3,1,2))
        if frame%10<5:pygame.draw.rect(surf,(220,150,255),(x-3,y+1,1,1))
    elif kind=="topaz_a":
        gl=abs(math.sin(frame*0.17))*30
        tc=(min(255,220+gl),min(255,180+gl),30)
        pygame.draw.rect(surf,tc,(x-2,y-1,5,4))
        pygame.draw.rect(surf,tc,(x-1,y-2,3,6))
        pygame.draw.rect(surf,C_TOPAZ_D,(x,y+1,3,2))
        pygame.draw.rect(surf,C_STEM,(x,y-3,1,2))
        pygame.draw.rect(surf,C_TOPAZ_HL,(x-1,y-1,1,1))
        if frame%12<6:pygame.draw.rect(surf,(255,240,150),(x+2,y-2,1,1))
    elif kind=="opal_a":
        ci=C_OPAL if frame%12<4 else (C_OPAL_D if frame%12<8 else C_OPAL_HL)
        pygame.draw.rect(surf,ci,(x-2,y-2,5,5))
        pygame.draw.rect(surf,(180,180,220),(x-2,y-2,5,1))
        pygame.draw.rect(surf,(220,220,255),(x-1,y-1,2,2))
        pygame.draw.rect(surf,C_STEM,(x,y-3,1,2))
    elif kind=="crystal_a":
        pygame.draw.rect(surf,C_CRYSTAL,(x-2,y-2,5,5))
        pygame.draw.rect(surf,C_CRYSTAL_D,(x-2,y-2,5,1))
        pygame.draw.rect(surf,C_CRYSTAL_D,(x-2,y+2,5,1))
        pygame.draw.rect(surf,(255,255,255),(x-1,y-1,1,1))
        pygame.draw.rect(surf,(255,255,255),(x+1,y+1,1,1))
        if frame%4<2:
            pygame.draw.rect(surf,(255,255,255),(x-3,y-1,1,1))
            pygame.draw.rect(surf,(255,255,255),(x+3,y+1,1,1))
    elif kind=="star_a":
        ci=C_STAR2 if frame%10<5 else C_STAR2_D
        pygame.draw.rect(surf,ci,(x-2,y-1,5,4))
        pygame.draw.rect(surf,ci,(x-1,y-2,3,6))
        pygame.draw.rect(surf,C_GOLD_D,(x,y+1,3,2))
        pygame.draw.rect(surf,C_STEM,(x,y-3,1,2))
        # Star sparkle
        if frame%8<4:
            pygame.draw.rect(surf,(255,255,200),(x-3,y-2,1,1))
            pygame.draw.rect(surf,(255,255,200),(x+3,y+1,1,1))
            pygame.draw.rect(surf,(255,255,200),(x,y-4,1,1))
            pygame.draw.rect(surf,(255,255,200),(x,y+3,1,1))
    elif kind=="honey_a":
        gl=abs(math.sin(frame*0.12))*20
        hc=(min(255,255+gl),min(255,200+gl),50)
        pygame.draw.rect(surf,hc,(x-2,y-1,5,4))
        pygame.draw.rect(surf,hc,(x-1,y-2,3,6))
        pygame.draw.rect(surf,C_HONEY_D,(x,y+1,3,2))
        pygame.draw.rect(surf,C_STEM,(x,y-3,1,2))
        pygame.draw.rect(surf,C_HONEY_HL,(x-1,y-1,1,1))
        # Drip
        if frame%20<10:pygame.draw.rect(surf,C_HONEY,(x,y+3,1,2))
    elif kind=="phoenix_a":
        ci=C_PHOENIX if frame%8<4 else C_PHOENIX_HL
        pygame.draw.rect(surf,ci,(x-2,y-1,5,4))
        pygame.draw.rect(surf,ci,(x-1,y-2,3,6))
        pygame.draw.rect(surf,C_PHOENIX_D,(x,y+1,3,2))
        pygame.draw.rect(surf,(255,200,50),(x,y-3,1,2))
        # Flame particles
        if frame%6<3:
            pygame.draw.rect(surf,(255,150,0),(x-2,y-4,1,1))
            pygame.draw.rect(surf,(255,100,0),(x+2,y-3,1,1))
            pygame.draw.rect(surf,(255,200,50),(x,y-5,1,1))
    # === NEW BAD APPLES ===
    elif kind=="maggot_a":
        pygame.draw.rect(surf,C_MAGGOT,(x-2,y-1,5,4))
        pygame.draw.rect(surf,C_MAGGOT,(x-1,y-2,3,6))
        pygame.draw.rect(surf,C_MAGGOT_D,(x,y+1,3,2))
        pygame.draw.rect(surf,(160,140,100),(x,y-3,1,2))
        # Maggot on apple
        wy=y-4+int(math.sin(frame*0.4)*2)
        pygame.draw.rect(surf,C_MAGGOT_W,(x-1,wy,2,4))
        pygame.draw.rect(surf,C_MAGGOT_W,(x,wy-1,2,2))
        pygame.draw.rect(surf,(100,80,60),(x,wy-1,1,1))
        pygame.draw.rect(surf,C_MAGGOT_D,(x-1,wy+3,3,1))
    elif kind=="acid_a":
        pygame.draw.rect(surf,C_ACID,(x-2,y-1,5,4))
        pygame.draw.rect(surf,C_ACID,(x-1,y-2,3,6))
        pygame.draw.rect(surf,C_ACID_D,(x,y+1,3,2))
        pygame.draw.rect(surf,(80,180,30),(x,y-3,1,2))
        # Dripping acid
        if frame%10<5:
            pygame.draw.rect(surf,(150,255,80),(x-2,y+3,1,2))
            pygame.draw.rect(surf,(150,255,80),(x+2,y+2,1,2))
    elif kind=="shadow_a":
        sa2=max(30,100-frame%40*2)
        pygame.draw.rect(surf,(sa2,sa2-20,sa2+30),(x-2,y-1,5,4))
        pygame.draw.rect(surf,(sa2,sa2-20,sa2+30),(x-1,y-2,3,6))
        pygame.draw.rect(surf,C_SHADOW_D,(x,y+1,3,2))
        pygame.draw.rect(surf,(80,60,120),(x,y-3,1,2))
        pygame.draw.rect(surf,(100,50,150),(x-1,y,1,1))
        pygame.draw.rect(surf,(100,50,150),(x+1,y,1,1))
    elif kind=="thorn_a":
        pygame.draw.rect(surf,C_THORN_A,(x-2,y-1,5,4))
        pygame.draw.rect(surf,C_THORN_A,(x-1,y-2,3,6))
        pygame.draw.rect(surf,C_THORN_D,(x,y+1,3,2))
        pygame.draw.rect(surf,(120,40,40),(x,y-3,1,2))
        # Thorns sticking out
        pygame.draw.rect(surf,C_THORN_SP,(x-3,y,1,1))
        pygame.draw.rect(surf,C_THORN_SP,(x+3,y,1,1))
        pygame.draw.rect(surf,C_THORN_SP,(x,y-4,1,1))
        pygame.draw.rect(surf,C_THORN_SP,(x-2,y+3,1,1))
        pygame.draw.rect(surf,C_THORN_SP,(x+2,y+3,1,1))
    elif kind=="mimic_a":
        # Looks like a good apple but slightly off
        pygame.draw.rect(surf,C_MIMIC,(x-2,y-1,5,4))
        pygame.draw.rect(surf,C_MIMIC,(x-1,y-2,3,6))
        pygame.draw.rect(surf,C_MIMIC_D,(x,y+1,3,2))
        pygame.draw.rect(surf,C_STEM,(x,y-3,1,2))
        pygame.draw.rect(surf,C_LEAF,(x+1,y-3,2,1))
        # Evil eyes (subtle)
        if frame%30<15:
            pygame.draw.rect(surf,(255,200,200),(x-1,y,1,1))
            pygame.draw.rect(surf,(255,200,200),(x+1,y,1,1))
    elif kind=="vortex_a":
        ci=C_VORTEX if frame%6<3 else C_VORTEX_D
        pygame.draw.rect(surf,ci,(x-2,y-1,5,4))
        pygame.draw.rect(surf,ci,(x-1,y-2,3,6))
        pygame.draw.rect(surf,C_VORTEX_D,(x,y+1,3,2))
        # Spinning effect
        ang=frame*0.3
        for si in range(4):
            sx2=x+int(math.cos(ang+si*1.5)*3)
            sy2=y+int(math.sin(ang+si*1.5)*3)
            pygame.draw.rect(surf,(150,80,255),(sx2,sy2,1,1))
    elif kind=="curse_a":
        ci=C_CURSE if frame%8<4 else C_CURSE_E
        pygame.draw.rect(surf,ci,(x-2,y-1,5,4))
        pygame.draw.rect(surf,ci,(x-1,y-2,3,6))
        pygame.draw.rect(surf,C_CURSE_D,(x,y+1,3,2))
        pygame.draw.rect(surf,(120,40,180),(x,y-3,1,2))
        # Curse symbols
        if frame%20<10:
            pygame.draw.rect(surf,(200,100,255),(x-2,y-3,1,1))
            pygame.draw.rect(surf,(200,100,255),(x+2,y-3,1,1))
    elif kind=="rot_a":
        pygame.draw.rect(surf,C_ROT,(x-2,y-1,5,4))
        pygame.draw.rect(surf,C_ROT,(x-1,y-2,3,6))
        pygame.draw.rect(surf,C_ROT_D,(x,y+1,3,2))
        pygame.draw.rect(surf,(80,100,30),(x,y-3,1,2))
        # Rot spots
        pygame.draw.rect(surf,(60,80,20),(x-1,y+1,1,1))
        pygame.draw.rect(surf,(60,80,20),(x+1,y-1,1,1))
        pygame.draw.rect(surf,(50,70,15),(x+2,y+2,1,1))
    elif kind=="spike_a":
        pygame.draw.rect(surf,C_SPIKE,(x-2,y-1,5,4))
        pygame.draw.rect(surf,C_SPIKE,(x-1,y-2,3,6))
        pygame.draw.rect(surf,C_SPIKE_D,(x,y+1,3,2))
        pygame.draw.rect(surf,(160,80,80),(x,y-3,1,2))
        # Spikes
        pygame.draw.rect(surf,(255,150,150),(x-3,y-1,1,1))
        pygame.draw.rect(surf,(255,150,150),(x+3,y-1,1,1))
        pygame.draw.rect(surf,(255,150,150),(x-2,y-3,1,1))
        pygame.draw.rect(surf,(255,150,150),(x+2,y-3,1,1))
    elif kind=="void_a":
        gl=abs(math.sin(frame*0.25))*30
        vc=(min(80,30+gl),min(30,10+gl),min(120,50+gl))
        pygame.draw.rect(surf,vc,(x-3,y-3,7,7))
        pygame.draw.rect(surf,C_VOID_D,(x-2,y-2,5,5))
        pygame.draw.rect(surf,C_VOID_E,(x-1,y-1,3,3))
        pygame.draw.rect(surf,(60,20,90),(x,y,1,1))
        # Void particles
        if frame%4<2:
            pygame.draw.rect(surf,(120,50,180),(x-4,y,1,1))
    elif kind=="core_a":
        # 果核 - small brown core, 0.5x size
        pygame.draw.rect(surf,C_CORE,(x-1,y-1,3,3))
        pygame.draw.rect(surf,C_CORE_D,(x,y,1,1))
        pygame.draw.rect(surf,C_CORE_HL,(x-1,y-1,1,1))
    elif kind=="leaf_a":
        # 苹果叶 - green leaf shape
        pygame.draw.rect(surf,C_LEAF,(x-2,y-1,5,3))
        pygame.draw.rect(surf,C_LEAF,(x-1,y-2,3,5))
        pygame.draw.rect(surf,C_LEAF_D,(x,y-1,1,3))
        pygame.draw.rect(surf,C_LEAF_HL,(x-1,y-2,1,1))
        pygame.draw.rect(surf,(60,120,30),(x+1,y,1,1))
    elif kind=="clock_a":
        pygame.draw.rect(surf,C_CLOCK,(x-3,y-3,7,7))
        pygame.draw.rect(surf,C_CLOCK_D,(x-2,y-2,5,5))
        pygame.draw.rect(surf,C_WHITE,(x,y-2,1,3))
        pygame.draw.rect(surf,C_WHITE,(x,y,3,1))
    elif kind=="clone_a":
        pygame.draw.rect(surf,C_CLONE,(x-3,y-2,7,5))
        pygame.draw.rect(surf,C_CLONE_D,(x-2,y-1,5,3))
        pygame.draw.rect(surf,C_WHITE,(x-1,y-1,1,1))
    elif kind=="shield2_a":
        pygame.draw.rect(surf,C_SHIELD2,(x-3,y-3,7,7))
        pygame.draw.rect(surf,C_SHIELD2_D,(x-2,y-2,5,5))
        pygame.draw.rect(surf,C_WHITE,(x-1,y-1,2,2))
    elif kind=="lucky_a":
        gl=abs(math.sin(frame*0.2))*30
        lc=(min(255,255+gl//2),min(255,255+gl//2),min(255,100+gl))
        pygame.draw.rect(surf,lc,(x-2,y-1,5,4))
        pygame.draw.rect(surf,lc,(x-1,y-2,3,6))
        surf.blit(font_px.render("7",False,C_RED),(x-2,y-3))
    elif kind=="x2_a":
        pygame.draw.rect(surf,C_X2,(x-3,y-2,7,5))
        pygame.draw.rect(surf,C_X2_D,(x-2,y-1,5,3))
        surf.blit(font_px.render("x2",False,C_WHITE),(x-3,y-3))
    elif kind=="revive_a":
        pygame.draw.rect(surf,C_REVIVE,(x-3,y-3,7,7))
        pygame.draw.rect(surf,C_REVIVE_D,(x-2,y-2,5,5))
        pygame.draw.rect(surf,C_WHITE,(x-1,y-2,1,3))
        pygame.draw.rect(surf,C_WHITE,(x-2,y-1,3,1))
    elif kind=="mega_a":
        pygame.draw.rect(surf,C_MEGA,(x-4,y-3,9,7))
        pygame.draw.rect(surf,C_MEGA_D,(x-3,y-2,7,5))
        pygame.draw.rect(surf,C_STEM,(x,y-4,1,2))
        if frame%8<4:pygame.draw.rect(surf,(255,200,100),(x-5,y-2,1,1))
    elif kind=="spark_a":
        pygame.draw.rect(surf,C_SPARK,(x-2,y-2,5,5))
        if frame%6<3:
            pygame.draw.rect(surf,C_WHITE,(x-3,y,1,1))
            pygame.draw.rect(surf,C_WHITE,(x+3,y,1,1))
            pygame.draw.rect(surf,C_WHITE,(x,y-3,1,1))
    elif kind=="warp_a":
        wc=C_WARP if frame%10<5 else C_WARP_D
        pygame.draw.rect(surf,wc,(x-3,y-3,7,7))
        pygame.draw.rect(surf,C_WHITE,(x-1,y-1,3,3))
        pygame.draw.rect(surf,wc,(x,y,1,1))
    elif kind=="heal2_a":
        pygame.draw.rect(surf,C_HEAL2,(x-2,y-1,5,4))
        pygame.draw.rect(surf,C_HEAL2,(x-1,y-2,3,6))
        pygame.draw.rect(surf,C_HEAL2_D,(x,y+1,3,2))
        surf.blit(font_px.render("+",False,C_WHITE),(x-2,y-3))
    elif kind=="combo_a":
        pygame.draw.rect(surf,C_COMBO,(x-2,y-1,5,4))
        pygame.draw.rect(surf,C_COMBO,(x-1,y-2,3,6))
        pygame.draw.rect(surf,C_COMBO_D,(x,y+1,3,2))
        if frame%12<6:pygame.draw.rect(surf,C_GOLD,(x-3,y,1,1))
    elif kind=="goldrain_a":
        gl=abs(math.sin(frame*0.18))*40
        gc=(min(255,255+gl//3),min(255,230+gl//3),50)
        pygame.draw.rect(surf,gc,(x-2,y-1,5,4))
        pygame.draw.rect(surf,gc,(x-1,y-2,3,6))
        for _g in range(3):pygame.draw.rect(surf,C_GOLD_S,(x-2+_g*2,y-4+(_g+frame//4)%2,1,1))
    elif kind=="bigbasket_a":
        pygame.draw.rect(surf,C_BIGBASKET,(x-4,y-2,9,5))
        pygame.draw.rect(surf,C_BIGBASKET_D,(x-3,y-1,7,3))
        surf.blit(font_px.render("W",False,C_WHITE),(x-3,y-3))
    elif kind=="reverse_a":
        pygame.draw.rect(surf,C_REVERSE,(x-2,y-1,5,4))
        pygame.draw.rect(surf,C_REVERSE,(x-1,y-2,3,6))
        pygame.draw.rect(surf,C_REVERSE_D,(x,y+1,3,2))
        surf.blit(font_px.render("<>",False,C_WHITE),(x-4,y-3))
    elif kind=="shrink_a":
        pygame.draw.rect(surf,C_SHRINK,(x-2,y-2,5,5))
        pygame.draw.rect(surf,C_SHRINK_D,(x-1,y-1,3,3))
        pygame.draw.rect(surf,C_WHITE,(x,y,1,1))
    elif kind=="slow2_a":
        pygame.draw.rect(surf,C_SLOW2,(x-3,y-3,7,7))
        pygame.draw.rect(surf,C_SLOW2_D,(x-2,y-2,5,5))
        surf.blit(font_px.render("S",False,C_WHITE),(x-2,y-2))
    elif kind=="confuse_a":
        cc=C_CONFUSE if frame%8<4 else C_CONFUSE_D
        pygame.draw.rect(surf,cc,(x-3,y-2,7,5))
        pygame.draw.rect(surf,cc,(x-2,y-3,5,7))
        surf.blit(font_px.render("?",False,C_WHITE),(x-2,y-2))
    elif kind=="blackhole_a":
        pygame.draw.rect(surf,C_BLACKHOLE,(x-4,y-4,9,9))
        pygame.draw.rect(surf,C_BLACKHOLE_D,(x-3,y-3,7,7))
        pygame.draw.rect(surf,C_BLACKHOLE_E,(x-1,y-1,3,3))
        if frame%6<3:pygame.draw.rect(surf,(120,80,200),(x-5,y,1,1))
    elif kind=="chain_a":
        pygame.draw.rect(surf,C_CHAIN,(x-3,y-2,7,5))
        pygame.draw.rect(surf,C_CHAIN_D,(x-2,y-1,5,3))
        pygame.draw.rect(surf,(200,150,80),(x-4,y,2,1))
        pygame.draw.rect(surf,(200,150,80),(x+3,y,2,1))
    elif kind=="mirror_a":
        gl=abs(math.sin(frame*0.15))*30
        mc=(min(255,200+gl),min(255,200+gl),min(255,220+gl))
        pygame.draw.rect(surf,mc,(x-3,y-3,7,7))
        pygame.draw.rect(surf,C_MIRROR_D,(x-2,y-2,5,5))
        pygame.draw.rect(surf,C_WHITE,(x-1,y-1,1,3))
    elif kind=="gravity_a":
        pygame.draw.rect(surf,C_GRAVITY,(x-3,y-3,7,7))
        pygame.draw.rect(surf,C_GRAVITY_D,(x-2,y-2,5,5))
        pygame.draw.rect(surf,(150,100,255),(x,y+2,1,2))
    elif kind=="steal_a":
        pygame.draw.rect(surf,C_STEAL,(x-2,y-1,5,4))
        pygame.draw.rect(surf,C_STEAL,(x-1,y-2,3,6))
        surf.blit(font_px.render("$",False,C_GOLD),(x-2,y-3))
    elif kind=="quake_a":
        pygame.draw.rect(surf,C_QUAKE,(x-3,y-3,7,7))
        pygame.draw.rect(surf,C_QUAKE_D,(x-2,y-2,5,5))
        if frame%6<3:
            pygame.draw.line(surf,(200,150,80),(x-4,y+2),(x+4,y-2))
    elif kind=="lock_a":
        pygame.draw.rect(surf,C_LOCK,(x-3,y-3,7,7))
        pygame.draw.rect(surf,C_LOCK_D,(x-2,y-2,5,5))
        pygame.draw.rect(surf,(180,180,180),(x-1,y-3,3,2))
        pygame.draw.rect(surf,(180,180,180),(x-2,y-1,5,3))
    elif kind=="drain_a":
        pygame.draw.rect(surf,C_DRAIN,(x-3,y-3,7,7))
        pygame.draw.rect(surf,C_DRAIN_D,(x-2,y-2,5,5))
        if frame%8<4:pygame.draw.rect(surf,(200,100,100),(x-1,y+3,3,1))
    elif kind=="cherry_x":
        pygame.draw.rect(surf,C_CHERRY,(x,y,2,2))
        pygame.draw.rect(surf,C_CHERRY_D,(x+1,y,1,1))
        pygame.draw.rect(surf,C_STEM,(x,y-1,1,1))
        if frame%10<5: pygame.draw.rect(surf,C_STAR,(x+2,y-1,1,1))
    elif kind=="time_a":
        pygame.draw.rect(surf,C_TIME_A,(x-3,y-3,7,7))
        pygame.draw.rect(surf,C_TIME_D,(x-2,y-2,5,5))
        pygame.draw.rect(surf,C_TIME_H,(x,y-2,1,3))
        pygame.draw.rect(surf,C_TIME_H,(x,y,3,1))
    elif kind=="paint_a":
        c=[C_PAINT_R,C_PAINT_G,C_PAINT_B,C_PAINT_Y]
        for i in range(4):
            pygame.draw.rect(surf,c[(i+frame//8)%4],(x-3+i*2,y-3,2,7))
        pygame.draw.rect(surf,C_WHITE,(x-1,y-1,3,3))
    elif kind=="magnet3_a":
        pygame.draw.rect(surf,C_MAGNET3,(x-3,y-3,7,7))
        pygame.draw.rect(surf,C_MAGNET3_D,(x-2,y-2,5,5))
        pygame.draw.rect(surf,C_WHITE,(x-1,y-1,3,3))
        if frame%6<3: pygame.draw.rect(surf,C_MAGNET3,(x-4,y,1,1))
        if frame%6<3: pygame.draw.rect(surf,C_MAGNET3,(x+4,y,1,1))
    elif kind=="dublo_a":
        pygame.draw.rect(surf,C_DOUBLO,(x-3,y-3,7,7))
        pygame.draw.rect(surf,C_DOUBLO_D,(x-2,y-2,5,5))
        pygame.draw.rect(surf,C_WHITE,(x-1,y-2,1,1))
        pygame.draw.rect(surf,C_WHITE,(x+1,y+1,1,1))
    elif kind=="ink_a":
        pygame.draw.rect(surf,C_INK,(x-3,y-3,7,7))
        pygame.draw.rect(surf,C_INK_D,(x-2,y-2,5,5))
        if frame%10<5: pygame.draw.rect(surf,(60,60,80),(x-1,y+2,3,1))
    elif kind=="trap_a":
        pygame.draw.rect(surf,C_TRAP,(x-3,y-2,7,5))
        pygame.draw.rect(surf,C_TRAP_D,(x-2,y-1,5,3))
        pygame.draw.rect(surf,C_TRAP_SP,(x-4,y-3,1,1))
        pygame.draw.rect(surf,C_TRAP_SP,(x+4,y-3,1,1))
        pygame.draw.rect(surf,C_TRAP_SP,(x-3,y+3,1,1))
        pygame.draw.rect(surf,C_TRAP_SP,(x+3,y+3,1,1))
    elif kind=="fog_a":
        a=120+int(40*math.sin(frame*0.1))
        pygame.draw.rect(surf,(*C_FOG[:3],a),(x-4,y-4,9,9))
        pygame.draw.rect(surf,(*C_FOG_D[:3],a),(x-3,y-3,7,7))
    elif kind=="zombie_a":
        pygame.draw.rect(surf,C_ZOMBIE,(x-3,y-3,7,7))
        pygame.draw.rect(surf,C_ZOMBIE_D,(x-2,y-2,5,5))
        pygame.draw.rect(surf,C_ZOMBIE_E,(x-2,y-2,2,1))
        pygame.draw.rect(surf,C_ZOMBIE_E,(x+1,y-2,2,1))

class Apple:
    def __init__(s,diff,gb=0,game_time=0,lucky=0):
        r=random.random()
        sec=game_time/60.0
        gc=(0.08+gb) if sec>=74 else 0
        bc=0.10+diff*0.008
        wc=(0.05+diff*0.004) if sec>=181 else 0
        bu=(0.03+diff*0.002) if sec>=313 else 0
        fr=(0.03+diff*0.002) if sec>=457 else 0
        di=0.015 if sec>=601 else 0
        sp=(0.03+diff*0.001) if sec>=217 else 0
        rb=0.02 if sec>=721 else 0
        po=(0.025+diff*0.002) if sec>=146 else 0
        gh=0.02+diff*0.001 if sec>=409 else 0
        ch=0.04 if sec>=265 else 0
        mg2=0.025 if sec>=505 else 0
        bm=0.02 if sec>=553 else 0
        db=0.02 if sec>=649 else 0
        hv=(0.015+diff*0.001) if sec>=865 else 0
        sa=0.03 if sec>=361 else 0
        mi=0.02 if sec>=553 else 0
        fi=0.025 if sec>=721 else 0
        fr2=0.02 if sec>=793 else 0
        # New good apples
        ru=0.05 if sec>=721 else 0
        ea=0.05 if sec>=110 else 0
        sa2=0.02 if sec>=721 else 0
        am=0.03 if sec>=217 else 0
        to=0.025 if sec>=505 else 0
        op=0.02 if sec>=409 else 0
        cr=0.015 if sec>=865 else 0
        st=0.02 if sec>=649 else 0
        ho=0.025 if sec>=313 else 0
        ph=0.01 if sec>=1080 else 0
        # New bad apples
        ma=0.025 if sec>=181 else 0
        ac=0.02 if sec>=409 else 0
        sh=0.02 if sec>=361 else 0
        th=0.025 if sec>=265 else 0
        mc=0.015 if sec>=505 else 0
        vo=0.02 if sec>=313 else 0
        cu=0.015 if sec>=721 else 0
        ro=0.025 if sec>=217 else 0
        sk=0.02 if sec>=457 else 0
        vd=0.01 if sec>=937 else 0
        co=0.04 if sec>=74 else 0  # 果核
        lf=0.035 if sec>=50 else 0  # 苹果叶
        # New good apple probs
        ck=0.025 if sec>=146 else 0  # clock
        cl2=0.02 if sec>=217 else 0  # clone
        sd2=0.02 if sec>=181 else 0  # shield2
        lk=0.015 if sec>=313 else 0  # lucky
        x2=0.02 if sec>=265 else 0  # x2
        rv=0.01 if sec>=721 else 0  # revive
        mg=0.015 if sec>=409 else 0  # mega
        sk2=0.02 if sec>=110 else 0  # spark
        wp=0.015 if sec>=505 else 0  # warp
        hl2=0.025 if sec>=74 else 0  # heal2
        cb=0.02 if sec>=181 else 0  # combo
        gr=0.015 if sec>=601 else 0
        bb=0.015 if sec>=361 else 0
        rv2=0.02 if sec>=265 else 0  # reverse
        sk3=0.02 if sec>=313 else 0  # shrink
        sl2=0.025 if sec>=146 else 0  # slow2
        cf=0.015 if sec>=409 else 0  # confuse
        bh=0.01 if sec>=505 else 0
        ch2=0.015 if sec>=361 else 0  # chain
        mi2=0.015 if sec>=457 else 0  # mirror
        gv=0.02 if sec>=265 else 0  # gravity
        st2=0.02 if sec>=217 else 0
        qk=0.015 if sec>=409 else 0  # quake
        lk2=0.015 if sec>=361 else 0  # lock
        dr=0.015 if sec>=505 else 0
        # === New apple types ===
        ta=0.015 if sec>=241 else 0   # time_a - slows game
        pa=0.012 if sec>=289 else 0   # paint_a - converts bad to good
        mg3=0.01 if sec>=337 else 0   # magnet3_a - attract all
        dl=0.015 if sec>=409 else 0   # dublo_a - double score
        ik=0.015 if sec>=193 else 0   # ink_a - darkens screen
        tr=0.012 if sec>=265 else 0   # trap_a - disables shooting
        fg=0.01 if sec>=313 else 0    # fog_a - reduces visibility
        zb=0.012 if sec>=385 else 0   # zombie_a - reverses controls
  # drain
        cum=0
        for kind,prob in [("golden",gc),("bad",bc),("worm",wc),("bubble",bu),
                          ("frozen",fr),("diamond",di),("split",sp),("rainbow",rb),
                          ("poison",po),("ghost",gh),("cherry",ch),("magnet_a",mg2),
                          ("bomb",bm),("double_a",db),("heavy",hv),("speed_a",sa),
                          ("mini",mi),("fire_a",fi),("frost_a",fr2),
                          ("ruby_a",ru),("emerald_a",ea),("sapphire_a",sa2),
                          ("amethyst_a",am),("topaz_a",to),("opal_a",op),
                          ("crystal_a",cr),("star_a",st),("honey_a",ho),("phoenix_a",ph),
                          ("maggot_a",ma),("acid_a",ac),("shadow_a",sh),("thorn_a",th),
                          ("mimic_a",mc),("vortex_a",vo),("curse_a",cu),("rot_a",ro),
                          ("spike_a",sk),("void_a",vd),
                          ("core_a",co),("leaf_a",lf),
                          ("clock_a",ck),("clone_a",cl2),("shield2_a",sd2),
                          ("lucky_a",lk),("x2_a",x2),("revive_a",rv),
                          ("mega_a",mg),("spark_a",sk2),("warp_a",wp),
                          ("heal2_a",hl2),("combo_a",cb),("goldrain_a",gr),
                          ("bigbasket_a",bb),
                          ("reverse_a",rv2),("shrink_a",sk3),
                          ("slow2_a",sl2),("confuse_a",cf),("blackhole_a",bh),
                          ("chain_a",ch2),("mirror_a",mi2),
                          ("gravity_a",gv),("steal_a",st2),
                          ("quake_a",qk),("lock_a",lk2),("drain_a",dr),
                          ("time_a",ta),("paint_a",pa),("magnet3_a",mg3),("dublo_a",dl),
                          ("ink_a",ik),("trap_a",tr),("fog_a",fg),("zombie_a",zb)]:
            cum+=prob
            if r<cum:s.kind=kind;break
        else:s.kind="good"
        if lucky>0 and s.kind in ("bad","rot_a","spike_a","maggot_a","acid_a","shadow_a","curse_a","thorn_a","core_a","ink_a","trap_a","fog_a","zombie_a"):
            if random.random()<lucky:
                s.kind="good"
        s.x=random.randint(15,GW-15);s.y=random.randint(-20,-5)
        s.vy=0.25+diff*0.05+random.uniform(0,0.18)
        if s.kind=="diamond":s.vy*=0.7
        if s.kind=="poison":s.vy*=1.3
        if s.kind=="bomb":s.vy*=1.2
        if s.kind=="speed_a":s.vy*=2.5
        if s.kind=="heavy":s.vy*=0.4
        if s.kind=="sapphire_a":s.vy*=0.5
        if s.kind=="crystal_a":s.vy*=2.0
        if s.kind=="spike_a":s.vy*=1.5
        if s.kind=="void_a":s.vy*=0.6
        if s.kind=="core_a":s.vy*=3.0  # 3x speed
        if s.kind=="leaf_a":s.vy*=1.5  # 1.5x speed
        if s.kind=="gravity_a":s.vy*=1.8
        if s.kind=="mega_a":s.vy*=0.6
        if s.kind=="blackhole_a":s.vy*=0.5
        if s.kind=="slow2_a":s.vy*=0.7
        if s.kind=="clock_a":s.vy*=0.8
        if s.kind=="bigbasket_a":s.vy*=0.7
        if s.kind=="chain_a":s.vy*=1.2
        if s.kind=="steal_a":s.vy*=1.5
        if s.kind=="time_a":s.vy*=0.8
        if s.kind=="paint_a":s.vy*=0.9
        if s.kind=="magnet3_a":s.vy*=0.7
        if s.kind=="dublo_a":s.vy*=1.1
        if s.kind=="ink_a":s.vy*=1.3
        if s.kind=="trap_a":s.vy*=1.2
        if s.kind=="fog_a":s.vy*=0.6
        if s.kind=="zombie_a":s.vy*=1.4
        s.wobble=random.uniform(0,6.28)
        s.points={"good":1,"bad":-2,"golden":10,"worm":-5,"bubble":0,
                  "frozen":2,"diamond":20,"split":1,"rainbow":0,"poison":-3,"ghost":5,
                  "cherry":3,"cherry_x":50,"magnet_a":0,"bomb":0,"double_a":0,
                  "heavy":-8,"speed_a":4,"mini":8,"fire_a":3,"frost_a":2,
                  "ruby_a":200,"emerald_a":2,"sapphire_a":50,"amethyst_a":3,
                  "topaz_a":15,"opal_a":8,"crystal_a":30,"star_a":25,
                  "honey_a":5,"phoenix_a":40,
                  "maggot_a":-5,"acid_a":-10,"shadow_a":-8,"thorn_a":-6,
                  "mimic_a":-5,"vortex_a":-4,"curse_a":-15,"rot_a":-3,
                  "spike_a":-7,"void_a":-20,"core_a":-8,"leaf_a":5,"clock_a":8,"clone_a":6,"shield2_a":7,"lucky_a":10,"x2_a":8,"revive_a":15,"mega_a":20,"spark_a":5,"warp_a":12,"heal2_a":6,"combo_a":7,"goldrain_a":15,"bigbasket_a":8,"reverse_a":-5,"shrink_a":-4,"slow2_a":-5,"confuse_a":-7,"blackhole_a":-15,"chain_a":-8,"mirror_a":-5,"gravity_a":-6,"steal_a":-10,"quake_a":-7,"lock_a":-5,"drain_a":-8,"time_a":10,"paint_a":15,"magnet3_a":8,"dublo_a":12,"ink_a":-8,"trap_a":-6,"fog_a":-5,"zombie_a":-10}[s.kind]
        s.is_bubble=(s.kind=="bubble")
        s.is_poison=(s.kind=="poison")
        s.is_ghost=(s.kind=="ghost")
        s.is_bomb=(s.kind=="bomb")
        s.is_heavy=(s.kind=="heavy")
        s.is_mini=(s.kind=="mini")
        s.is_ruby=(s.kind=="ruby_a")
        s.is_emerald=(s.kind=="emerald_a")
        s.is_star=(s.kind=="star_a")
        s.is_phoenix=(s.kind=="phoenix_a")
        s.is_maggot=(s.kind=="maggot_a")
        s.is_acid=(s.kind=="acid_a")
        s.is_shadow=(s.kind=="shadow_a")
        s.is_curse=(s.kind=="curse_a")
        s.is_void=(s.kind=="void_a")
        s.is_honey=(s.kind=="honey_a")
        s.is_mimic=(s.kind=="mimic_a")
        s.is_core=(s.kind=="core_a")
        s.is_leaf=(s.kind=="leaf_a")
        s.is_clock=(s.kind=="clock_a")
        s.is_clone=(s.kind=="clone_a")
        s.is_shield2=(s.kind=="shield2_a")
        s.is_lucky=(s.kind=="lucky_a")
        s.is_x2=(s.kind=="x2_a")
        s.is_revive=(s.kind=="revive_a")
        s.is_mega=(s.kind=="mega_a")
        s.is_spark=(s.kind=="spark_a")
        s.is_warp=(s.kind=="warp_a")
        s.is_heal2=(s.kind=="heal2_a")
        s.is_combo=(s.kind=="combo_a")
        s.is_goldrain=(s.kind=="goldrain_a")
        s.is_bigbasket=(s.kind=="bigbasket_a")
        s.is_reverse=(s.kind=="reverse_a")
        s.is_shrink=(s.kind=="shrink_a")
        s.is_slow2=(s.kind=="slow2_a")
        s.is_confuse=(s.kind=="confuse_a")
        s.is_blackhole=(s.kind=="blackhole_a")
        s.is_chain=(s.kind=="chain_a")
        s.is_mirror=(s.kind=="mirror_a")
        s.is_gravity=(s.kind=="gravity_a")
        s.is_steal=(s.kind=="steal_a")
        s.is_quake=(s.kind=="quake_a")
        s.is_lock=(s.kind=="lock_a")
        s.is_drain=(s.kind=="drain_a")
        s.is_cherry_x=(s.kind=="cherry_x")
        s.is_vortex=(s.kind=="vortex_a")
        s.is_time_a=(s.kind=="time_a")
        s.is_paint_a=(s.kind=="paint_a")
        s.is_magnet3_a=(s.kind=="magnet3_a")
        s.is_dublo_a=(s.kind=="dublo_a")
        s.is_ink_a=(s.kind=="ink_a")
        s.is_trap_a=(s.kind=="trap_a")
        s.is_fog_a=(s.kind=="fog_a")
        s.is_zombie_a=(s.kind=="zombie_a")
        s.maggot_timer=0
        if s.kind=="heavy": s.radius=15
        elif s.is_bubble or s.is_poison or s.is_bomb: s.radius=4
        elif s.is_mini: s.radius=1
        elif s.kind=="ruby_a" or s.kind=="void_a": s.radius=5
        elif s.kind in ("emerald_a","sapphire_a","amethyst_a","topaz_a","opal_a","crystal_a"): s.radius=4
        elif s.kind=="core_a": s.radius=2  # 0.5x size
        elif s.kind=="cherry_x": s.radius=1
        elif s.kind=="leaf_a": s.radius=3
        elif s.kind in ("mega_a","blackhole_a"): s.radius=6
        elif s.kind in ("time_a","paint_a","magnet3_a","dublo_a"): s.radius=4
        elif s.kind in ("ink_a","trap_a","fog_a","zombie_a"): s.radius=3
        elif s.kind in ("clock_a","shield2_a","revive_a","warp_a","mirror_a","quake_a"): s.radius=4
        elif s.kind in ("spark_a","lucky_a","x2_a","combo_a","shrink_a","confuse_a"): s.radius=3
        elif s.kind in ("clone_a","shield2_a","heal2_a","goldrain_a","bigbasket_a","magnet2_a"): s.radius=4
        else: s.radius=3
    def update(s,sm=1.0): s.y+=s.vy*sm;s.wobble+=0.05;s.x+=math.sin(s.wobble)*(1.5 if s.kind=="cherry_x" else (0 if s.kind=="core_a" else 0.2))
    RARE_KINDS=("diamond","ruby_a","emerald_a","sapphire_a","opal_a","amethyst_a","topaz_a","crystal_a","void_a")
    def draw_trail(s,sf,frame): pass
    def draw_shadow(s,sf):
        ss=pygame.Surface((8,3),pygame.SRCALPHA)
        pygame.draw.ellipse(ss,(0,0,0,25),(0,0,8,3))
        sf.blit(ss,(int(s.x)-4,int(s.y)+s.radius+2))
    def draw(s,sf,fr): draw_apple(sf,int(s.x),int(s.y),s.kind,fr)
    def bottom(s): return s.y+s.radius
class Maggot:
    def __init__(s,x,y):
        s.x=float(x);s.y=float(y);s.vx=random.uniform(-0.3,0.3);s.vy=0.3;s.hp=1;s.active=True;s.wobble=random.uniform(0,6.28)
    def update(s,target_x,target_y):
        s.wobble+=0.1
        dx=target_x-s.x; dy=target_y-s.y; dist=max(0.1,math.hypot(dx,dy))
        spd=0.6
        s.x+=dx/dist*spd+math.sin(s.wobble)*0.1
        s.y+=dy/dist*spd
    def draw(s,sf,fr):
        pygame.draw.rect(sf,C_MAGGOT_W,(int(s.x),int(s.y)-3,2,2))
        pygame.draw.rect(sf,(100,80,60),(int(s.x),int(s.y)-3,1,1))
        pygame.draw.rect(sf,C_MAGGOT_D,(int(s.x)-1,int(s.y)+2,3,1))
        if fr%6<3: pygame.draw.rect(sf,(220,220,200),(int(s.x)+1,int(s.y),1,1))
class Boss:
    """烂苹果大王 - Boss at 300 seconds"""
    def __init__(s):
        s.x=GW//2; s.y=-30; s.target_y=40
        s.hp=100; s.max_hp=100; s.phase=1
        s.move_timer=0; s.move_dir=1; s.speed=0.8
        s.atk_timer=0; s.atk_cd=120  # 2 seconds
        s.apple_cd=30; s.maggot_cd=300
        s.bullet_cd=0; s.active=True; s.entering=True
        s.boss_apples=[]; s.boss_bullets=[]; s.boss_maggots=[]
        s.wobble=0; s.flash=0; s.warnings=[]
    def update(s):
        if s.entering:
            s.y+=0.5
            if s.y>=s.target_y: s.entering=False
            return
        # Movement - hover and drift
        s.wobble+=0.03
        s.x+=math.sin(s.wobble)*0.5+s.move_dir*s.speed
        if s.x<30: s.move_dir=1
        if s.x>GW-30: s.move_dir=-1
        # Phase-based attack timing
        s.atk_timer+=1
        s.apple_cd-=1
        s.maggot_cd-=1
        s.bullet_cd-=1
        if s.flash>0: s.flash-=1
        # Phase-dependent attack intervals
        atk_interval=max(30,120-s.phase*18)
        apple_interval=max(15,60-s.phase*10)
        maggot_interval=max(120,360-s.phase*60)
        # Fire core/leaf attack
        # Warning markers before attack (trigger when approaching threshold, before reset)
        if s.atk_timer>=atk_interval-30 and len(s.warnings)<s.phase:
            s.warnings.append({"x":random.randint(20,GW-20),"y":GH-25,"timer":30})
        if s.atk_timer>=atk_interval:
            s.atk_timer=0
            s._fire_attack()
        # Spawn random apple at top
        if s.apple_cd<=0:
            s.apple_cd=apple_interval
            s._spawn_random_apple()
        # Spawn maggots (phase 3+)
        if s.phase>=3 and s.maggot_cd<=0:
            s.maggot_cd=maggot_interval
            for _ in range(s.phase-1):
                s.boss_maggots.append(Maggot(random.randint(20,GW-20),10))
        # Bullet hell (phase 2+)
        if s.phase>=2 and s.bullet_cd<=0:
            s.bullet_cd=max(10,40-s.phase*8)
            s._fire_bullets()
    def _fire_attack(s):
        # Fire cores and leaves
        n_cores=s.phase
        n_leaves=max(0,s.phase-1)
        for _ in range(n_cores):
            s.boss_apples.append({"x":s.x+random.randint(-20,20),"y":s.y+10,
                                  "vx":random.uniform(-1,1),"vy":1.5+random.uniform(0,s.phase*0.3),
                                  "kind":"core_a","life":600})
        for _ in range(n_leaves):
            s.boss_apples.append({"x":s.x+random.randint(-20,20),"y":s.y+10,
                                  "vx":random.uniform(-0.5,0.5),"vy":1.0+random.uniform(0,s.phase*0.2),
                                  "kind":"leaf_a","life":600})
    def _spawn_random_apple(s):
        kinds=["bad","rot_a","spike_a","maggot_a","acid_a","shadow_a","curse_a","thorn_a","ink_a","trap_a","fog_a","zombie_a"]
        k=random.choice(kinds)
        s.boss_apples.append({"x":random.randint(15,GW-15),"y":-5,
                              "vx":0,"vy":0.4+random.uniform(0,0.3),
                              "kind":k,"life":900})
    def _fire_bullets(s):
        import math as _m
        n=4+s.phase*2
        for i in range(n):
            angle=2*_m.pi*i/n
            vx=_m.cos(angle)*(0.8+s.phase*0.2)
            vy=_m.sin(angle)*(0.8+s.phase*0.2)+0.5
            s.boss_bullets.append({"x":s.x,"y":s.y+10,"vx":vx,"vy":vy,"life":300})
    def take_damage(s,dmg=1):
        s.hp-=dmg; s.flash=8
        if s.hp<=0: s.active=False
        # Update phase
        if s.hp>80: s.phase=1
        elif s.hp>60: s.phase=2
        elif s.hp>40: s.phase=3
        elif s.hp>20: s.phase=4
        else: s.phase=5
    def draw(s,surf,frame):
        x=int(s.x); y=int(s.y)
        # Body - large rotten apple
        bc=C_KING_HL if s.flash>0 else C_KING
        pygame.draw.rect(surf,bc,(x-8,y-6,17,14))
        pygame.draw.rect(surf,bc,(x-6,y-8,13,18))
        pygame.draw.rect(surf,C_KING_D,(x-5,y+4,11,4))
        # Crown
        pygame.draw.rect(surf,C_GOLD,(x-6,y-10,13,2))
        pygame.draw.rect(surf,C_GOLD,(x-4,y-12,9,2))
        pygame.draw.rect(surf,C_GOLD_S,(x-2,y-13,5,1))
        pygame.draw.rect(surf,C_GOLD,(x-8,y-9,2,1))
        pygame.draw.rect(surf,C_GOLD,(x+7,y-9,2,1))
        # Eyes - angry
        pygame.draw.rect(surf,C_KING_EYE,(x-4,y-4,2,2))
        pygame.draw.rect(surf,C_KING_EYE,(x+3,y-4,2,2))
        pygame.draw.rect(surf,C_BLACK,(x-3,y-3,1,1))
        pygame.draw.rect(surf,C_BLACK,(x+4,y-3,1,1))
        # Angry eyebrows
        pygame.draw.rect(surf,C_BLACK,(x-5,y-6,3,1))
        pygame.draw.rect(surf,C_BLACK,(x+3,y-6,3,1))
        # Mouth
        pygame.draw.rect(surf,C_BLACK,(x-2,y,5,1))
        pygame.draw.rect(surf,C_RED,(x-1,y+1,3,1))
        # Rot spots
        if frame%30<15:
            pygame.draw.rect(surf,C_ROTTEN_D,(x-6,y-2,2,2))
            pygame.draw.rect(surf,C_ROTTEN_D,(x+5,y+1,2,2))
        # Phase indicator glow
        if s.phase>=4:
            gl=abs(math.sin(frame*0.15))*80
            pygame.draw.rect(surf,(int(200+gl),50,50),(x-9,y-7,19,16),1)
    def draw_hp(s,surf):
        bw=GW-40; bh=8; bx=20; by=GH-16
        pygame.draw.rect(surf,(40,40,40),(bx-1,by-1,bw+2,bh+2))
        pygame.draw.rect(surf,(60,20,20),(bx,by,bw,bh))
        hw=max(0,int(bw*s.hp/s.max_hp))
        # Animated gradient hp bar
        if s.hp>60:hc=(200,50,50)
        elif s.hp>30:hc=(200,150,50)
        else:hc=(255,80,80)
        # Flowing animation
        for px in range(0,hw,2):
            flow=int(30*math.sin(px*0.1+s.wobble*10))
            fc=(min(255,hc[0]+flow),min(255,hc[1]+flow//2),hc[2])
            pygame.draw.rect(surf,fc,(bx+px,by,2,bh))
        # Phase label with color
        phase_colors={1:C_GREEN,2:C_ORANGE,3:C_RED,4:C_PURPLE,5:(255,50,50)}
        pc=phase_colors.get(s.phase,C_WHITE)
        pt=font_px.render("KING P"+str(s.phase)+" HP:"+str(s.hp),False,pc)
        surf.blit(pt,(bx,by-12))
    def update_projectiles(s,player_x,player_y):
        for ba in s.boss_apples[:]:
            ba["x"]+=ba["vx"]; ba["y"]+=ba["vy"]; ba["life"]-=1
            if ba["y"]>GH+10 or ba["x"]<-10 or ba["x"]>GW+10 or ba["life"]<=0:
                s.boss_apples.remove(ba)
        for bb in s.boss_bullets[:]:
            bb["x"]+=bb["vx"]; bb["y"]+=bb["vy"]; bb["life"]-=1
            if bb["y"]>GH+10 or bb["y"]<-10 or bb["x"]<-10 or bb["x"]>GW+10 or bb["life"]<=0:
                s.boss_bullets.remove(bb)
        for mg in s.boss_maggots[:]:
            mg.update(player_x,player_y)
            if mg.y>GH+5:
                s.boss_maggots.remove(mg); continue
    def update_warnings(s):
        for w in s.warnings[:]:
            w["timer"]-=1
            if w["timer"]<=0: s.warnings.remove(w)
    def draw_warnings(s,surf,frame):
        for w in s.warnings:
            t=w["timer"]
            r=15-t//2
            if r>0:
                ws=pygame.Surface((r*2,r*2),pygame.SRCALPHA)
                a=min(120,t*8)
                pygame.draw.circle(ws,(255,50,50,a),(r,r),r,2)
                surf.blit(ws,(int(w["x"])-r,int(w["y"])-r))
    def draw_projectiles(s,surf,frame):
        for ba in s.boss_apples:
            draw_apple(surf,int(ba["x"]),int(ba["y"]),ba["kind"],frame)
        for bb in s.boss_bullets:
            pygame.draw.rect(surf,C_ROTTEN,(int(bb["x"])-1,int(bb["y"])-1,3,3))
            pygame.draw.rect(surf,C_ROTTEN_D,(int(bb["x"]),int(bb["y"]),1,1))
# === Background system with caching ===
_bg_cache_season=-1
_bg_sky_surf=None
_bg_mountain_surf=None
_bg_treeline_surf=None
_bg_cloud_cache={}
_night_sky_cache_season = -1
_night_sky_cache_n = -1
_night_sky_surf = None
_bg_hills_cache={}  # keyed by (season, night_key) -> Surface (GW, 45) blitted at y=ground_y-20
def _build_bg_hills_layer(season, nightness):
    """Cache: rolling hills + ground base. Static per (season, nightness bucket).
    Returns Surface of size (GW, 45) to be blitted at y=ground_y-20."""
    ground_y=GH-23
    _oy=ground_y-20  # origin y on main surface; surface y=0 -> main y=_oy
    surf=pygame.Surface((GW,45),pygame.SRCALPHA)
    _hf_r=int(120*(1-nightness)+30*nightness)
    _hf_g=int(175*(1-nightness)+50*nightness)
    _hf_b=int(95*(1-nightness)+40*nightness)
    hill_far=(_hf_r,_hf_g,_hf_b)
    _hm_r=int(105*(1-nightness)+25*nightness)
    _hm_g=int(165*(1-nightness)+45*nightness)
    _hm_b=int(80*(1-nightness)+35*nightness)
    hill_mid=(_hm_r,_hm_g,_hm_b)
    for hx in range(GW):
        hy=ground_y-int(6*math.sin(hx*0.02)*math.sin(hx*0.007+1.5))-5
        pygame.draw.line(surf,hill_far,(hx,hy-_oy),(hx,ground_y-_oy))
    for hx in range(GW):
        hy=ground_y-int(10*math.sin(hx*0.015+2)*math.sin(hx*0.005+0.8))-2
        pygame.draw.line(surf,hill_mid,(hx,hy-_oy),(hx,ground_y-_oy))
    _gd_r=int(85*(1-nightness)+25*nightness)
    _gd_g=int(140*(1-nightness)+50*nightness)
    _gd_b=int(45*(1-nightness)+20*nightness)
    pygame.draw.rect(surf,(_gd_r,_gd_g,_gd_b),(0,ground_y-_oy,GW,23))
    for gy in range(5):
        shade=max(0,30-gy*6)
        _gr=int((85+shade//2)*(1-nightness)+20*nightness)
        _gg=int((145+shade)*(1-nightness)+55*nightness)
        _gb=int((48+shade//3)*(1-nightness)+18*nightness)
        pygame.draw.line(surf,(_gr,_gg,_gb),(0,ground_y-_oy+gy),(GW,ground_y-_oy+gy))
    return surf

weather="none"
wind_force=0
def _build_sky_gradient(top,mid,bot,h):
    s=pygame.Surface((1,h))
    for y in range(h):
        t=y/(h-1) if h>1 else 0
        if t<0.5:
            u=t*2
            r=int(top[0]+(mid[0]-top[0])*u)
            g=int(top[1]+(mid[1]-top[1])*u)
            b=int(top[2]+(mid[2]-top[2])*u)
        else:
            u=(t-0.5)*2
            r=int(mid[0]+(bot[0]-mid[0])*u)
            g=int(mid[1]+(bot[1]-mid[1])*u)
            b=int(mid[2]+(bot[2]-mid[2])*u)
        r=max(0,min(255,r));g=max(0,min(255,g));b=max(0,min(255,b))
        s.set_at((0,y),(r,g,b))
    return s

SKY_PALETTES={
    0: ((120,180,255),(170,215,255),(220,240,255)),   # spring: blue sky -> warm horizon
    1: ((90,160,255),(180,220,255),(255,235,200)),    # summer: deep blue -> golden horizon
    2: ((140,150,200),(210,170,140),(255,190,120)),   # autumn: muted purple -> orange
    3: ((160,180,210),(195,205,220),(225,225,235)),   # winter: grey-blue -> pale
}

def _build_mountain_layer(gw,gh,ground_y,freq1,freq2,amp,base_h,color,detail_color):
    s=pygame.Surface((gw,ground_y),pygame.SRCALPHA)
    pts=[(0,ground_y)]
    for x in range(gw):
        h1=math.sin(x*freq1)*amp
        h2=math.sin(x*freq2+1.3)*(amp*0.4)
        h3=math.sin(x*freq1*2.7+0.8)*(amp*0.15)
        y=ground_y-int(base_h+h1+h2+h3)
        y=max(5,min(ground_y-2,y))
        pts.append((x,y))
    pts.append((gw-1,ground_y))
    pygame.draw.polygon(s,color,pts)
    # Snow caps on peaks
    if color[0]<160 and amp>3:
        for x in range(0,gw,2):
            h1=math.sin(x*freq1)*amp;h2=math.sin(x*freq2+1.3)*(amp*0.4);h3=math.sin(x*freq1*2.7+0.8)*(amp*0.15)
            peak_y=ground_y-int(base_h+h1+h2+h3)
            if peak_y<ground_y-base_h-amp*0.3:
                for dy in range(int(min(3,(ground_y-base_h-amp*0.3-peak_y)//2+1))):
                    pygame.draw.line(s,(240,245,255,180-dy*50),(x,peak_y+dy),(x+1,peak_y+dy))
    return s

def _build_treeline(gw,gh,ground_y,mountain_base_y,color_base):
    s=pygame.Surface((gw,ground_y),pygame.SRCALPHA)
    for x in range(3,gw,5):
        seed=(x*2654435761)&0xFFFFFFFF
        if (seed%100)>55: continue
        th=4+(seed%6)
        tw=2+(seed%3)
        ty=mountain_base_y+(seed%4)-2
        shade=(seed%20)-10
        tc=(max(0,min(255,color_base[0]+shade)),max(0,min(255,color_base[1]+shade)),max(0,min(255,color_base[2]+shade)))
        pygame.draw.rect(s,(tc[0]//2,tc[1]//2,tc[2]//2),(x+tw//2,ty-th+2,1,th-2))
        for dy in range(th-2):
            w=max(1,tw-abs(dy*2-th//2))
            pygame.draw.line(s,tc,(x+tw//2-w//2,ty-th+2+dy),(x+tw//2+w//2,ty-th+2+dy))
    return s

def draw_bg(surf,frame,gt=0):
    global _bg_cache_season,_bg_sky_surf,_bg_mountain_surf,_bg_treeline_surf,_day_night,_night_sky_cache_n,_night_sky_surf,_night_sky_cache_season
    _season=(frame//600)%4
    _sky_h=GH-23
    # Rebuild cache on season change
    if _season!=_bg_cache_season:
        _bg_cache_season=_season
        top,mid,bot=SKY_PALETTES[_season]
        _bg_sky_surf=_build_sky_gradient(top,mid,bot,_sky_h)
        mt_colors=[
            ((140,160,180),(170,190,200),(120,160,150)),
            ((160,175,140),(180,195,160),(130,170,120)),
            ((170,160,130),(195,185,155),(140,160,110)),
            ((165,175,190),(190,198,210),(135,160,170)),
        ][_season]
        _bg_mountain_surf=pygame.Surface((GW,_sky_h),pygame.SRCALPHA)
        m1=_build_mountain_layer(GW,GH,_sky_h,0.008,0.022,12,20,mt_colors[0],(255,255,255))
        m2=_build_mountain_layer(GW,GH,_sky_h,0.012,0.03,8,10,mt_colors[1],(240,245,250))
        m3=_build_mountain_layer(GW,GH,_sky_h,0.018,0.04,5,5,mt_colors[2],(230,235,240))
        _bg_mountain_surf.blit(m1,(0,0))
        _bg_mountain_surf.blit(m2,(0,0))
        _bg_mountain_surf.blit(m3,(0,0))
        _bg_treeline_surf=_build_treeline(GW,GH,_sky_h,_sky_h-6,mt_colors[2])

    # --- Day/Night cycle: 10 stages, 10 min total (36000 frames) ---
    _cycle = gt % 36000
    _stage = min(9, _cycle // 3600)  # 0-9, each stage = 1 min
    _stage_prog = (_cycle % 3600) / 3600.0  # 0.0-1.0 progress within stage
    # nightness: 0=bright day, 1=pitch night
    # Stages: 0=dawn, 1=morning, 2=noon, 3=afternoon, 4=dusk
    #         5=evening, 6=night, 7=deep_night, 8=late_night, 9=predawn
    _stage_night = [0.85, 0.05, 0.0, 0.05, 0.25, 0.55, 0.85, 1.0, 1.0, 0.5]
    _n0 = _stage_night[_stage]
    _n1 = _stage_night[(_stage + 1) % 10]
    _nightness = _n0 + (_n1 - _n0) * _stage_prog
    _day_night = _nightness

    # --- Sky gradient with day/night tint (cached) ---
    _night_key = int(_nightness * 20)
    if _night_key != _night_sky_cache_n or _night_sky_cache_season != _season:
        _night_sky_cache_n = _night_key
        _night_sky_cache_season = _season
        top,mid,bot = SKY_PALETTES[_season]
        _nt = (int(top[0]*(1-_nightness)+8*_nightness), int(top[1]*(1-_nightness)+8*_nightness), int(top[2]*(1-_nightness)+25*_nightness))
        _nm = (int(mid[0]*(1-_nightness)+5*_nightness), int(mid[1]*(1-_nightness)+5*_nightness), int(mid[2]*(1-_nightness)+18*_nightness))
        _nb = (int(bot[0]*(1-_nightness)+12*_nightness), int(bot[1]*(1-_nightness)+8*_nightness), int(bot[2]*(1-_nightness)+15*_nightness))
        _sky_s = pygame.Surface((1, _sky_h))
        for _y in range(_sky_h):
            _t = _y / (_sky_h - 1) if _sky_h > 1 else 0
            if _t < 0.5:
                _u = _t * 2
                _r = int(_nt[0] + (_nm[0] - _nt[0]) * _u)
                _g = int(_nt[1] + (_nm[1] - _nt[1]) * _u)
                _b = int(_nt[2] + (_nm[2] - _nt[2]) * _u)
            else:
                _u = (_t - 0.5) * 2
                _r = int(_nm[0] + (_nb[0] - _nm[0]) * _u)
                _g = int(_nm[1] + (_nb[1] - _nm[1]) * _u)
                _b = int(_nm[2] + (_nb[2] - _nm[2]) * _u)
            _sky_s.set_at((0, _y), (max(0, min(255, _r)), max(0, min(255, _g)), max(0, min(255, _b))))
        _night_sky_surf = pygame.transform.scale(_sky_s, (GW, _sky_h))
    surf.blit(_night_sky_surf, (0, 0))
    # --- Sun (visible during day) ---
    _sx_pos=int(GW*0.82+math.sin(_cycle/36000*2*math.pi)*GW*0.2)
    _arc_h=_sky_h*0.25
    _sy_pos=int(_sky_h*0.22-_arc_h*math.sin(_cycle/36000*math.pi))
    if _nightness<0.6:
        _sun_a=int(255*max(0,(1-_nightness/0.6)))
        gs=pygame.Surface((24,24),pygame.SRCALPHA)
        pygame.draw.circle(gs,(255,240,180,min(_sun_a,_sun_a//3)),(12,12),12)
        pygame.draw.circle(gs,(255,230,150,min(_sun_a,_sun_a//5)),(12,12),8)
        surf.blit(gs,(_sx_pos-12,_sy_pos-12))
        pygame.draw.circle(surf,(255,240,180),(_sx_pos,_sy_pos),3)
        pygame.draw.circle(surf,(255,250,220),(_sx_pos,_sy_pos),2)

    # --- Mountains + treeline (darken at night) ---
    _mt_dark=_mt_dark_buf
    _mt_dark.fill((10,10,30,int(_nightness*120)))
    surf.blit(_bg_mountain_surf,(0,0))
    surf.blit(_mt_dark,(0,0))
    surf.blit(_bg_treeline_surf,(0,0))

    # --- Rolling foreground hills + ground base (cached per season/nightness bucket) ---
    ground_y=GH-23
    _hills_key=(_season,_night_key)
    if _hills_key not in _bg_hills_cache:
        _bg_hills_cache[_hills_key]=_build_bg_hills_layer(_season,_nightness)
    surf.blit(_bg_hills_cache[_hills_key],(0,ground_y-20))

    # --- Animated grass blades ---
    _wf=wind_force if weather=="wind" else (0.5 if weather=="storm" else 0)
    for gx in range(0,GW,2):
        sway=int(math.sin((gx*0.3+frame*0.08))*(2+_wf*3))
        gh=4+((gx*7+frame//8)%4)
        _gc_r=int((95+((gx*13)%40))*(1-_nightness)+25*_nightness)
        _gc_g=int((165+((gx*17)%45))*(1-_nightness)+60*_nightness)
        _gc_b=int((45+((gx*11)%25))*(1-_nightness)+18*_nightness)
        pygame.draw.rect(surf,(_gc_r,_gc_g,_gc_b),(gx+sway,ground_y-gh,1,gh))
    for gx in range(0,GW,7):
        sway=int(math.sin((gx*0.5+frame*0.06))*(3+_wf*4))
        gh2=8+((gx*11+frame//5)%5)
        _tr=int(115*(1-_nightness)+30*_nightness)
        _tg=int(185*(1-_nightness)+65*_nightness)
        _tb=int(55*(1-_nightness)+20*_nightness)
        pygame.draw.rect(surf,(_tr,_tg,_tb),(gx+sway,ground_y-gh2,2,gh2))
        pygame.draw.rect(surf,(min(255,_tr+20),min(255,_tg+20),min(255,_tb+20)),(gx+1+sway,ground_y-gh2+2,1,gh2-3))

    # --- Puddles ---
    for px in range(0,GW,28):
        py=ground_y-1
        pw=5+((px*7)%4)
        pygame.draw.ellipse(surf,(90,130,175),(px,py,pw,2))
        pygame.draw.ellipse(surf,(110,155,200),(px+1,py,pw-2,1))
        if weather in ("rain","storm"):
            pygame.draw.ellipse(surf,(130,175,220),(px+1,py,pw-2,1))

    # --- Reflective pond ---
    _pond_x=GW-35; _pond_w=25; _pond_y=ground_y-2
    pygame.draw.ellipse(surf,(50,90,150),(_pond_x,_pond_y,_pond_w,4))
    pygame.draw.ellipse(surf,(70,110,170),(_pond_x+2,_pond_y,_pond_w-4,3))
    _sky_top=(180,210,240) if _season!=2 else (220,190,150)
    _ref_y=_pond_y+1
    for rx in range(_pond_x+3,_pond_x+_pond_w-3,2):
        _rsky=(min(255,_sky_top[0]//2+30),min(255,_sky_top[1]//2+40),min(255,_sky_top[2]//2+50))
        pygame.draw.rect(surf,_rsky,(rx,_ref_y,2,1))
    _rip=int(math.sin(frame*0.08)*2)
    pygame.draw.line(surf,(200,220,255),(_pond_x+5+_rip,_pond_y+1),(_pond_x+_pond_w-5+_rip,_pond_y+1))

    # --- Foreground saplings ---
    for tx in range(0,GW,48):
        ty=ground_y-1-((tx*19)%4)
        trunk_c=(100+((tx*3)%30),70+((tx*5)%20),30+((tx*7)%15))
        pygame.draw.rect(surf,trunk_c,(tx+2,ty-5,1,6))
        leaf_c=(75+((tx*7)%35),155+((tx*11)%35),45+((tx*3)%25))
        leaf_h=(8+((tx*13)%4))
        for dy in range(leaf_h):
            w=max(1,5-abs(dy*2-leaf_h//2))
            pygame.draw.line(surf,(leaf_c[0]+dy*2,leaf_c[1]+dy*2,leaf_c[2]+dy),(tx+2-w//2,ty-5-leaf_h+dy),(tx+2+w//2,ty-5-leaf_h+dy))

    # --- Fence posts ---
    for fx in range(0,GW,60):
        fy=ground_y-6
        pygame.draw.rect(surf,(155,115,55),(fx,fy,2,8))
        pygame.draw.rect(surf,(135,95,35),(fx,fy,2,1))
        pygame.draw.rect(surf,(175,135,75),(fx,fy-1,2,1))
        if fx+60<GW:
            pygame.draw.rect(surf,(145,105,45),(fx+2,fy+2,58,1))
            pygame.draw.rect(surf,(145,105,45),(fx+2,fy+5,58,1))

    # --- Stones ---
    for sx in range(0,GW,40):
        sy=ground_y-1-((sx*17)%3)
        sc2=(135+((sx*13)%35),125+((sx*11)%30),115+((sx*7)%25))
        sw=3+((sx*3)%2)
        pygame.draw.rect(surf,sc2,(sx,sy,sw,2))
        pygame.draw.rect(surf,(sc2[0]-25,sc2[1]-25,sc2[2]-25),(sx,sy+1,sw,1))
        pygame.draw.rect(surf,(min(255,sc2[0]+30),min(255,sc2[1]+30),min(255,sc2[2]+30)),(sx,sy,1,1))

    # --- Mushrooms ---
    for mx in range(0,GW,32):
        my=ground_y-3-((mx*13)%5)
        pygame.draw.rect(surf,(215,205,185),(mx,my,2,3))
        cap_c=[(195,45,45),(175,125,55),(195,175,95)][(mx//32)%3]
        pygame.draw.rect(surf,cap_c,(mx-1,my-2,4,2))
        pygame.draw.rect(surf,cap_c,(mx,my-3,2,1))
        pygame.draw.rect(surf,(min(255,cap_c[0]+60),min(255,cap_c[1]+60),min(255,cap_c[2]+60)),(mx,my-2,1,1))
        if (mx//32)%3==0:
            pygame.draw.rect(surf,(255,255,255),(mx+1,my-2,1,1))

    # --- Wildflowers ---
    _flower_colors=[(255,230,100),(255,160,200),(220,170,255),(255,100,100),(255,255,255),(255,200,150),(180,220,255)]
    for gx in range(0,GW,14):
        fy=ground_y-3-((gx*7)%4)
        fc=_flower_colors[(gx//14)%len(_flower_colors)]
        sway_fx=int(math.sin(gx*0.1+frame*0.05)*(1+_wf*2))
        pygame.draw.rect(surf,(80,140,50),(gx+sway_fx,fy,1,2))
        _fc_dim=(int(fc[0]*(0.3+_nightness*0.3)),int(fc[1]*(0.3+_nightness*0.3)),int(fc[2]*(0.3+_nightness*0.3)))
        pygame.draw.rect(surf,_fc_dim,(gx+sway_fx,fy-1,2,2))
        if (gx*3)%5==0:
            pygame.draw.rect(surf,(min(255,_fc_dim[0]+40),min(255,_fc_dim[1]+40),min(255,_fc_dim[2]+40)),(gx+sway_fx,fy-1,1,1))

    # --- Clouds ---
    update_clouds()
    draw_clouds(surf)

    # --- Stage name indicator ---
    _stage_names = ["将晓","早晨","上午","中午","下午","傍晚","夜晚","深夜","午夜","凌晨"]
    _stage_colors=[(255,200,100),(255,220,150),(255,240,200),(255,255,220),(255,180,80),(180,120,80),(60,60,120),(20,20,60),(15,15,50),(100,80,120)]
    _sn=_stage_names[_stage]
    _sc=_stage_colors[_stage]
    surf.blit(font_px.render(_sn,False,_sc),(GW-30,2))
    # --- Moon (visible during night) ---
    if _nightness>=0.3:
        _moon_a=int(min(255,(_nightness-0.3)/0.4*255))
        _mx=int(GW*0.7+math.sin((_cycle+18000)/36000*2*math.pi)*GW*0.2)
        _my=int(_sky_h*0.15-_arc_h*0.4*math.sin((_cycle+18000)/36000*math.pi))
        gs2=pygame.Surface((20,20),pygame.SRCALPHA)
        pygame.draw.circle(gs2,(200,210,240,min(60,_moon_a//4)),(10,10),10)
        surf.blit(gs2,(_mx-10,_my-10))
        pygame.draw.circle(surf,(230,235,250),(_mx,_my),3)
        pygame.draw.circle(surf,(250,250,255),(_mx-1,_my-1),2)
    # Stars during night
    if _nightness>0.5:
        _star_a=int((_nightness-0.5)/0.5*200)
        _star_surf=_star_surf_buf
        _star_surf.fill((0,0,0,0))
        for _si in range(30):
            _stx=(_si*137+50)%GW
            _sty=(_si*89+20)%int(_sky_h*0.6)
            _blink=int((_star_a+math.sin(frame*0.05+_si)*40))
            _blink=max(0,min(255,_blink))
            _star_surf.set_at((_stx,_sty),(255,255,220,_blink))
        surf.blit(_star_surf,(0,0))
def draw_hud(surf,sc,lvs,lv,sh,timer=0,gm="normal",tl=0,tt=0,lc=1,lt=0,combo=0,mult=1.0):
    if sc<100: _sc=C_WHITE
    elif sc<500: _sc=C_GREEN
    elif sc<2000: _sc=C_GOLD
    elif sc<5000: _sc=C_PURPLE
    else: _sc=C_RED
    surf.blit(font_sm.render("Score:"+str(sc),False,_sc),(2,2))
    surf.blit(font_px.render("LV"+str(lv),False,C_GOLD),(GW-22,18))
    disp_t = tl if gm=="time" else timer
    sec=max(0,int(disp_t/60))
    m=sec//60;s=sec%60
    if gm=="time":
        tenth=int((disp_t%60)/6); ts=str(m)+":"+str(s).zfill(2)+"."+str(tenth)
    else: ts="T:"+str(m)+":"+str(s).zfill(2)
    if weather!="none":
        wt={"rain":"RAIN","fog":"FOG","wind":"WIND","storm":"STORM","snow":"SNOW","heatwave":"HEAT","night":"NIGHT"}.get(weather,"")
        ts+=" "+wt
    surf.blit(font_px.render(ts,False,C_WHITE),(GW//2-font_px.size(ts)[0]//2,18))
    for i in range(lvs):
        hx=2+i*8;hy=28
        pygame.draw.rect(surf,C_HEART,(hx,hy,2,1));pygame.draw.rect(surf,C_HEART,(hx+4,hy,2,1))
        pygame.draw.rect(surf,C_HEART,(hx-1,hy+1,8,1));pygame.draw.rect(surf,C_HEART,(hx,hy+2,6,1))
        pygame.draw.rect(surf,C_HEART,(hx+1,hy+3,4,1));pygame.draw.rect(surf,C_HEART,(hx+2,hy+4,2,1))
    if sh>0:
        for i in range(sh):
            sx=2+i*8;sy=38
            pygame.draw.rect(surf,C_SKY_BLUE,(sx,sy,5,5))
            pygame.draw.rect(surf,(150,220,255),(sx+1,sy+1,3,1))
            pygame.draw.rect(surf,(60,140,220),(sx+1,sy+3,3,1))
def get_diff(sc): return min(max(0,(sc-5)*0.3),10)
def get_spawn(di): return max(25,int(65-di*4))
def get_lv(sc):
    if sc<=5:return 1
    if sc<=15:return 2
    if sc<=30:return 3
    if sc<=50:return 4
    if sc<=80:return 5
    return min(6+(sc-80)//40,10)
# === Slot Machine ===
SLOT_APPLES = [
    ("good",3,C_APPLE_R),("golden",10,C_GOLD),("bad",-3,C_APPLE_GL),
    ("worm",-5,C_WORM),("diamond",25,(200,220,255)),("ruby",15,(255,50,80)),
    ("emerald",8,C_EMERALD),("frozen",5,C_SKY_BLUE),("rotten",-8,(100,80,30)),
    ("bomb",-10,(80,80,80)),("cherry",20,C_CHERRY),("core",-12,C_CORE),
    ("star",30,C_STAR2),("leaf",2,C_LEAF)
]
class SlotMachine:
    def __init__(s): s.credits=100; s.reels=[None,None,None]; s.spinning=False; s.spin_t=0; s.result=None; s.items={"respin":0,"lucky":0,"shield":0,"full_resp":0,"double":0,"guarantee":0}; s.cost=10; s.bonus_mult=1.0
    def spin(s):
        if s.credits<s.cost or s.spinning: return
        s.credits-=s.cost; s.spinning=True; s.spin_t=90; s.result=None
        if s.items["guarantee"]>0:
            good=[a for a in SLOT_APPLES if a[1]>0]
            s.reels=[random.choice(good) for _ in range(3)]; s.items["guarantee"]-=1
        else: s.reels=[random.choice(SLOT_APPLES) for _ in range(3)]
    def update(s):
        if not s.spinning: return
        s.spin_t-=1
        if s.spin_t%6==0: s.reels=[random.choice(SLOT_APPLES) for _ in range(3)]
        if s.spin_t<=0:
            s.spinning=False
            if s.items["guarantee"]<=0: s.reels=[random.choice(SLOT_APPLES) for _ in range(3)]
            pts=sum(r[1] for r in s.reels)
            if s.items["lucky"]>0: pts=int(pts*1.5); s.items["lucky"]-=1
            if s.items["shield"]>0 and pts<0: pts=pts//2; s.items["shield"]-=1
            if s.items["double"]>0 and pts>0: pts*=2; s.items["double"]-=1
            pts=int(pts*s.bonus_mult)
            s.credits+=pts; s.result=pts
    def respin_one(s,idx):
        if s.items["respin"]<=0 or s.spinning or s.result is None: return
        if s.reels[idx][1]>=0: return
        s.items["respin"]-=1; s.reels[idx]=random.choice(SLOT_APPLES)
        old=s.result; s.result=sum(r[1] for r in s.reels)
        s.credits=s.credits-old+s.result
    def full_respin(s):
        if s.items["full_resp"]<=0 or s.spinning or s.result is None: return
        s.items["full_resp"]-=1; s.credits-=s.result
        s.reels=[random.choice(SLOT_APPLES) for _ in range(3)]
        s.spinning=True; s.spin_t=90; s.result=None

slot_machine = SlotMachine()

SLOT_SHOP = [
    {"id":"s_lucky","name":"幸运符","desc":"下次奖励+50%","cost":15,"key":"lucky"},
    {"id":"s_respin","name":"重摇券","desc":"重摇一个坏结果","cost":20,"key":"respin"},
    {"id":"s_shield","name":"护盾券","desc":"下次亏损减半","cost":12,"key":"shield"},
    {"id":"s_full","name":"全重摇","desc":"三个全重摇","cost":35,"key":"full_resp"},
    {"id":"s_double","name":"双倍卡","desc":"下次奖励翻倍","cost":25,"key":"double"},
    {"id":"s_guarantee","name":"保底券","desc":"下次全出好苹果","cost":40,"key":"guarantee"},
]

def draw_slot_machine(surf,frame):
    ov=pygame.Surface((GW,GH),pygame.SRCALPHA);ov.fill((5,5,20,220));surf.blit(ov,(0,0))
    surf.blit(font_sm.render("苹果摇摇乐",True,C_GOLD),(GW//2-35,5))
    surf.blit(font_px.render("积分:"+str(slot_machine.credits)+"  每次:"+str(slot_machine.cost),True,C_WHITE),(10,22))
    # Reels
    rw=30;rh=30;gap=8;rx0=(GW-rw*3-gap*2)//2;ry=40
    for i in range(3):
        rx=rx0+i*(rw+gap)
        pygame.draw.rect(surf,(40,40,60),(rx,ry,rw,rh))
        pygame.draw.rect(surf,C_SLOT_BORDER,(rx,ry,rw,rh),1)
        if slot_machine.reels[i]:
            nm,pts,clr=slot_machine.reels[i]
            pygame.draw.rect(surf,clr,(rx+8,ry+8,rw-16,rh-16))
            pt_s=str(pts) if pts<=0 else "+"+str(pts)
            surf.blit(font_px.render(pt_s,False,C_WHITE),(rx+2,ry+rh-10))
    # Result
    if slot_machine.result is not None and not slot_machine.spinning:
        rc=C_GREEN if slot_machine.result>0 else C_RED
        rt="WIN +"+str(slot_machine.result) if slot_machine.result>0 else "LOSE "+str(slot_machine.result)
        surf.blit(font_sm.render(rt,True,rc),(GW//2-30,ry+rh+5))
    # Items at bottom
    iy=ry+rh+25;col=0
    for it in SLOT_SHOP:
        cnt=slot_machine.items.get(it["key"],0)
        surf.blit(font_px.render(it["name"]+":"+str(cnt)+" "+str(it["cost"])+"p",True,C_WHITE),(10+col*80,iy))
        col+=1
        if col>=3: col=0;iy+=12
    surf.blit(font_px.render("SPACE摇  1-3重摇  回车买道具  F全重摇  ESC关",True,C_GOLD_S),(3,GH-10))

def draw_shop(surf,inv,upg,sc,tab,sel,frame):
    ov=pygame.Surface((GW,GH),pygame.SRCALPHA);ov.fill((10,10,25,210));surf.blit(ov,(0,0))
    tw2=(GW-20)//2
    for t,lbl in enumerate(["消耗品","升级"]):
        tx=10+t*(tw2+1);bg=C_TAB_ACTIVE if t==tab else C_TAB_INACTIVE
        pygame.draw.rect(surf,bg,(tx,4,tw2,10));pygame.draw.rect(surf,C_SHOP_BORDER,(tx,4,tw2,10),1)
        tt=font_px.render(lbl,False,C_WHITE if t==tab else (120,120,140))
        surf.blit(tt,(tx+tw2//2-tt.get_width()//2,5))
    pygame.draw.line(surf,C_SHOP_BORDER,(10,16),(GW-10,16))
    ih=17;sy=19
    if tab==0:
        items=SHOP_CONSUMABLES
        for i,it in enumerate(items):
            y=sy+i*ih
            if y>GH-28:break
            iid=it["id"];cost=it["base_cost"]+inv.cnt(iid)*it["cost_add"]
            ok=sc>=cost;is_sel=(i==sel)
            pygame.draw.rect(surf,C_SHOP_ITEM_H if is_sel else C_SHOP_ITEM,(10,y,GW-20,ih-1))
            if is_sel:pygame.draw.rect(surf,C_SHOP_BORDER,(10,y,GW-20,ih-1),1)
            surf.blit(font_px.render(it["icon"],False,C_WHITE),(13,y+3))
            surf.blit(font_px.render(it["name"],False,C_WHITE),(23,y+3))
            oc=inv.cnt(iid)
            if oc>0:surf.blit(font_px.render("x"+str(oc),False,C_GOLD),(75,y+4))
            surf.blit(font_px.render("$"+str(cost),False,C_SHOP_CAN if ok else C_SHOP_CANT),(GW-28,y+4))
            if is_sel and frame%20<14:pygame.draw.rect(surf,C_GOLD_S,(11,y+1,2,ih-3))
    else:
        items=UPGRADE_DEFS
        max_vis=(GH-28-sy)//ih
        scroll=max(0,sel-max_vis+2)
        for idx in range(scroll,min(scroll+max_vis,len(items))):
            it=items[idx];i=idx
            y=sy+(idx-scroll)*ih
            if y>GH-28:break
            uid=it["id"];lv=upg.lv(uid);mx=upg.is_maxed(uid)
            cost=upg.get_cost(uid);ok=upg.can_buy(uid,sc)
            need_ok=True
            if "need" in it and upg.lv(it["need"])<=0:need_ok=False
            is_sel=(i==sel)
            pygame.draw.rect(surf,C_UPGRADE_H if is_sel else C_UPGRADE,(10,y,GW-20,ih-1))
            if is_sel:pygame.draw.rect(surf,C_SHOP_BORDER,(10,y,GW-20,ih-1),1)
            ci=C_WHITE if need_ok else (60,60,80)
            surf.blit(font_px.render(it["icon"],False,ci),(13,y+3))
            surf.blit(font_px.render(it["name"],False,ci),(23,y+3))
            if it["max_lv"]==0:
                lt=font_px.render("Lv"+str(lv),False,C_GOLD);surf.blit(lt,(78,y+4))
            else:
                for d in range(it["max_lv"]):
                    dx=78+d*5;pygame.draw.rect(surf,C_GOLD if d<lv else C_UI_DIM,(dx,y+4,3,3))
            if mx:surf.blit(font_px.render("满级",False,C_GOLD),(GW-25,y+4))
            elif not need_ok:surf.blit(font_px.render("未解锁",False,(100,60,60)),(GW-28,y+4))
            else:surf.blit(font_px.render("$"+str(cost),False,C_SHOP_CAN if ok else C_SHOP_CANT),(GW-28,y+4))
            if is_sel and frame%20<14:pygame.draw.rect(surf,C_GOLD_S,(11,y+1,2,ih-3))
    if tab==1 and len(UPGRADE_DEFS)>(GH-28-sy)//ih:
        max_vis=(GH-28-sy)//ih;scroll=max(0,sel-max_vis+2)
        bar_h=max(8,int(max_vis/len(UPGRADE_DEFS)*30))
        bar_y=sy+int(scroll/len(UPGRADE_DEFS)*30)
        pygame.draw.rect(surf,(50,48,70),(GW-6,sy,3,30))
        pygame.draw.rect(surf,C_GOLD,(GW-6,bar_y,3,bar_h))
    descs=SHOP_CONSUMABLES if tab==0 else UPGRADE_DEFS
    if 0<=sel<len(descs):
        pygame.draw.rect(surf,(25,23,42),(8,GH-22,GW-16,16))
        dt=font_px.render(descs[sel]["desc"],False,(180,180,200))
        surf.blit(dt,(GW//2-dt.get_width()//2,GH-20))
    ht=font_px.render("Q/E切换  ↑↓选择  回车购买  B关闭",False,C_SHOP_HINT)
    surf.blit(ht,(GW//2-ht.get_width()//2,GH-8))
def draw_menu(surf,frame):
    draw_bg(surf,frame);ty=40+int(math.sin(frame*0.05)*3)
    t1=font_big.render("接苹果",True,C_WHITE);surf.blit(t1,(GW//2-t1.get_width()//2,ty))
    iy=ty+32
    draw_apple(surf,GW//2-10,iy,"good",frame)
    draw_apple(surf,GW//2,iy-2,"golden",frame)
    draw_apple(surf,GW//2+10,iy+1,"bad",frame)
    for i,(t,c) in enumerate([
        ("方向键移动  空格射击",C_WHITE),
        ("红苹果 +1  绿苹果 -2  金苹果 +10",C_GOLD),
        ("30s金 40s毒 45s虫 50s分 60s泡 70s幽灵",C_SKY_BLUE),
        ("B=商店  买枪射击苹果!",C_ORANGE),
        ("点击道具栏使用",C_SHOP_HINT),
        ("",C_WHITE),("按空格开始游戏",(200,200,200))
    ]):
        if not t:continue
        surf.blit(font_sm.render(t,False,c),(GW//2-font_sm.size(t)[0]//2,95+i*16))
    bp=draw_pixel_char(surf,GW//2,GH-22,frame);draw_basket(surf,bp[0],bp[1]-10)
    if frame%40<25:surf.blit(font_px.render("按空格开始",False,C_GOLD_S),(GW//2-font_px.size("按空格开始")[0]//2,GH-35))
def draw_gameover(surf,sc,frame):
    draw_bg(surf,frame)
    surf.blit(font_big.render("游戏结束",True,C_RED),(GW//2-font_big.size("游戏结束")[0]//2,50))
    surf.blit(font_med.render("SCORE: "+str(sc),True,C_GOLD),(GW//2-font_med.size("SCORE: "+str(sc))[0]//2,100))
    surf.blit(font_med.render("LV: "+str(get_lv(sc)),True,C_WHITE),(GW//2-font_med.size("LV: "+str(get_lv(sc)))[0]//2,130))
    if frame%40<25:surf.blit(font_px.render("按空格重新开始",False,C_GOLD_S),(GW//2-font_px.size("按空格重新开始")[0]//2,170))
def draw_mode_select(surf,frame,sel):
    draw_bg(surf,frame)
    surf.blit(font_big.render("选择模式",True,C_WHITE),(GW//2-font_big.size("选择模式")[0]//2,20))
    surf.blit(font_big.render("选择模式",True,C_WHITE),(GW//2-font_big.size("选择模式")[0]//2,20))
    modes=[("普通模式","打败Boss通关!",C_GREEN),
           ("时间模式","限时挑战 收集积分!",C_ORANGE),
           ("闯关模式","50关挑战 最终Boss!",C_PURPLE),
           ("休闲模式","无尽模式 每15波出Boss!",C_SKY_BLUE),
           ("苹果摇摇乐","转盘抽奖 赢取积分!",C_GOLD)]
    for i,(name,desc,c) in enumerate(modes):
        y=55+i*40
        bg=C_SLOT_BORDER if i==sel else C_SLOT_BG
        pygame.draw.rect(surf,bg,(20,y,GW-40,36))
        pygame.draw.rect(surf,c if i==sel else C_UI_DIM,(20,y,GW-40,36),1)
        surf.blit(font_sm.render(name,True,c if i==sel else (150,150,150)),(30,y+3))
        surf.blit(font_px.render(desc,False,(180,180,180)),(30,y+18))
    surf.blit(font_px.render("上下选择  回车确认",False,C_GOLD_S),(GW//2-45,GH-15))
def draw_time_select(surf,frame,sel):
    draw_bg(surf,frame)
    surf.blit(font_big.render("时间模式",True,C_ORANGE),(GW//2-font_big.size("时间模式")[0]//2,10))
    for i in range(1,11):
        y=50+(i-1)*22
        bg=C_SLOT_BORDER if i==sel else C_SLOT_BG
        dur=TIME_DURATIONS[i]//60
        tgt=TIME_TARGETS[i]
        mx=time_max_scores.get(i,0)
        won="V" if time_wins.get(i,False) else ""
        txt=f"Lv{i} {dur}s 目标:{tgt} 最高:{mx} {won}"
        c=C_GREEN if time_wins.get(i,False) else (C_GOLD if i==sel else C_WHITE)
        surf.blit(font_px.render(txt,False,c),(15,y+5))
    surf.blit(font_px.render("上下选择  回车开始  ESC返回",False,C_GOLD_S),(GW//2-70,GH-15))
def draw_level_select(surf,frame,sel):
    draw_bg(surf,frame)
    surf.blit(font_sm.render("闯关模式 - 选择关卡",True,C_PURPLE),(GW//2-60,5))
    cols=10;rows=5;cell_w=(GW-20)//cols;cell_h=40;ox=10;oy=25
    for i in range(1,51):
        r=(i-1)//cols;c2=(i-1)%cols
        x=ox+c2*cell_w;y=oy+r*cell_h
        st=level_stars[i]
        bg=C_SLOT_BORDER if i==sel else C_SLOT_BG
        pygame.draw.rect(surf,bg,(x+1,y+1,cell_w-2,cell_h-2))
        nl=str(i)
        surf.blit(font_px.render(nl,False,C_WHITE if i==sel else (150,150,150)),(x+cell_w//2-4,y+5))
        star_s=""
        for si in range(3): star_s+="*" if si<st else "."
        sc=C_GOLD if st>0 else (80,80,80)
        surf.blit(font_px.render(star_s,False,sc),(x+cell_w//2-6,y+18))
    surf.blit(font_px.render("方向键选择  回车开始  ESC返回",False,C_GOLD_S),(GW//2-70,GH-15))
def draw_victory(surf,sc,frame):
    draw_bg(surf,frame)
    surf.blit(font_big.render("通关!",True,C_GOLD),(GW//2-font_big.size("通关!")[0]//2,40))
    surf.blit(font_med.render("SCORE: "+str(sc),True,C_WHITE),(GW//2-font_med.size("SCORE: "+str(sc))[0]//2,90))
    surf.blit(font_med.render("LV: "+str(get_lv(sc)),True,C_GREEN),(GW//2-font_med.size("LV: "+str(get_lv(sc)))[0]//2,120))
    if frame%40<25:surf.blit(font_px.render("按空格返回菜单",False,C_GOLD_S),(GW//2-50,160))
def draw_time_result(surf,sc,target,won,frame):
    draw_bg(surf,frame)
    t="挑战成功!" if won else "时间到!"
    c=C_GOLD if won else C_RED
    surf.blit(font_big.render(t,True,c),(GW//2-font_big.size(t)[0]//2,30))
    surf.blit(font_med.render("SCORE: "+str(sc),True,C_WHITE),(GW//2-font_med.size("SCORE: "+str(sc))[0]//2,80))
    surf.blit(font_med.render("TARGET: "+str(target),True,C_ORANGE),(GW//2-font_med.size("TARGET: "+str(target))[0]//2,110))
    if frame%40<25:surf.blit(font_px.render("按空格返回菜单",False,C_GOLD_S),(GW//2-50,150))
def draw_pause_menu(surf,frame,sel):
    ov=pygame.Surface((GW,GH),pygame.SRCALPHA);ov.fill((0,0,0,140));surf.blit(ov,(0,0))
    t="游戏暂停";surf.blit(font_med.render(t,True,C_GOLD),(GW//2-font_med.size(t)[0]//2,GH//2-50))
    opts=[("继续游戏",C_GREEN),("返回主菜单",C_SKY_BLUE),("退出游戏",C_RED)]
    for i,(name,c) in enumerate(opts):
        y=GH//2-20+i*22;bg=C_SLOT_BORDER if i==sel else C_SLOT_BG
        pygame.draw.rect(surf,bg,(30,y,GW-60,18))
        pygame.draw.rect(surf,c if i==sel else (100,100,100),(30,y,GW-60,18),1)
        surf.blit(font_sm.render(name,True,c if i==sel else (180,180,180)),(40,y+2))
    h="上下选择 回车确认 ESC继续";surf.blit(font_px.render(h,False,C_GOLD_S),(GW//2-font_px.size(h)[0]//2,GH-12))
def draw_level_result(surf,sc,target,stars,frame):
    draw_bg(surf,frame)
    surf.blit(font_big.render("关卡 "+str(level_current),True,C_PURPLE),(GW//2-font_big.size("关卡 "+str(level_current))[0]//2,30))
    surf.blit(font_med.render("SCORE: "+str(sc),True,C_WHITE),(GW//2-font_med.size("SCORE: "+str(sc))[0]//2,70))
    surf.blit(font_med.render("TARGET: "+str(target),True,C_ORANGE),(GW//2-font_med.size("TARGET: "+str(target))[0]//2,100))
    star_s="*" * stars + "." * (3-stars)
    surf.blit(font_big.render(star_s,True,C_GOLD),(GW//2-font_big.size(star_s)[0]//2,130))
    if frame%40<25:surf.blit(font_px.render("按空格返回关卡选择",False,C_GOLD_S),(GW//2-55,170))
def game_loop():
    global win_w, win_h, screen, slot_open, game_mode
    a = None  # prevent UnboundLocalError
    global music_on
    global game_timer
    global weather,weather_timer,rain_momentum,rain_spd_mul,wind_dir,wind_force,fog_vis,lightning_t,snow_spd,heat_wave,night_alpha,slippery,gust_cd,snow_accum,shrink_map,shake_x,shake_y
    state="mode_select";mode_sel=0;score=5;lives=5;player_x=GW//2;prev_player_x=GW//2
    base_bw=18;bh=8;base_spd=1.0;apples=[];bullets=[];maggots=[]
    spawn_t=0;frame=0;shields=0;shoot_cd=0
    inv=Inventory();upg=Upgrades()
    shop_open=False;shop_tab=0;shop_sel=0;lvl_text=None;combo_count=0;frozen_timer=0;game_timer=0;magnet_pull=0;double_timer=0;zoom_level=1.0;curse_count=0;phoenix_used=False;honey_timer=0;acid_timer=0;shadow_timer=0;topaz_timer=0;topaz_tick=0;topaz_timer=0;topaz_tick=0;stun_timer=0;boss=None;casual_wave=0;casual_boss_cd=0;reverse_timer=0;confuse_timer=0;lock_timer=0;shake_x=0;shake_y=0;time_limit=0;time_target=0;time_max_score=0;level_max_score=0;level_current=1;level_max_score=0;time_diff=1;time_sel=1;level_sel=1;sand_alpha=0;tornado_angle=0;tornado_radius=0;meteor_cd=0;rainbow_hue=0;eclipse_alpha=0;aurora_hue=0;aurora_alpha=0;flash_timer=0;last_score_milestone=0;last_score_milestone=0;basket_bounce=0;invincible_t=0;face_state=0;face_timer=0;border_flash=0;border_color=C_GOLD;slowmo_t=0;night_alpha=0;prev_player_x=GW//2;slot_open=False;pause_sel=0

    while True:
        frame+=1
        for ev in pygame.event.get():
            if ev.type==pygame.QUIT:pygame.quit();sys.exit()
            if ev.type==pygame.VIDEORESIZE: win_w,win_h=ev.w,ev.h; screen=pygame.display.set_mode((win_w,win_h),pygame.RESIZABLE)
            if ev.type==pygame.KEYDOWN:
                if state=="playing" and shop_open:
                    if ev.key in (pygame.K_b,pygame.K_ESCAPE) or ev.scancode==5:shop_open=False
                    elif ev.key==pygame.K_q:shop_tab=0;shop_sel=0
                    elif ev.key==pygame.K_e:shop_tab=1;shop_sel=0
                    elif ev.key==pygame.K_UP:
                        mx=len(SHOP_CONSUMABLES if shop_tab==0 else UPGRADE_DEFS)
                        shop_sel=(shop_sel-1)%mx
                    elif ev.key==pygame.K_DOWN:
                        mx=len(SHOP_CONSUMABLES if shop_tab==0 else UPGRADE_DEFS)
                        shop_sel=(shop_sel+1)%mx
                    elif ev.key in (pygame.K_RETURN,pygame.K_SPACE):
                        if shop_tab==0:
                            it=SHOP_CONSUMABLES[shop_sel];iid=it["id"]
                            cost=it["base_cost"]+inv.cnt(iid)*it["cost_add"]
                            if score>=cost:
                                if iid=="heal":
                                    ml=5+upg.hp_bonus()
                                    if lives<ml:score-=cost;lives+=1;burst(GW//2,GH//2,C_HEART,12);add_float(GW//2,GH//2-5,"+1生命",C_HEART)
                                elif iid=="shield":
                                    score-=cost;inv.add(iid);burst(GW//2,GH//2,C_SKY_BLUE,12);add_float(GW//2,GH//2-5,"+护盾",C_SKY_BLUE)
                                else:
                                    score-=cost;inv.add(iid);burst(GW//2,GH//2,C_GOLD_S,12);add_float(GW//2,GH//2-5,"已购买!",C_GOLD)
                        else:
                            uid=UPGRADE_DEFS[shop_sel]["id"]
                            ns,ok=upg.buy(uid,score)
                            if ok:score=ns;add_float(GW//2,GH//2-5,"\u5df2\u5347\u7ea7!",C_GREEN)
                    continue













                if state=="playing":
                    if ev.key==pygame.K_b or ev.scancode==5:shop_open=True;shop_tab=0;shop_sel=0
                    elif ev.key in (pygame.K_EQUALS,pygame.K_PLUS): zoom_level=min(2.0, zoom_level+0.1)
                    elif ev.key==pygame.K_MINUS: zoom_level=max(0.5, zoom_level-0.1)
                    elif ev.key==pygame.K_ESCAPE:
                        state="pause_menu";pause_sel=0
                if state=="slot":
                    if ev.key==pygame.K_ESCAPE: state="mode_select"
                    elif ev.key==pygame.K_SPACE: slot_machine.spin()
                    elif ev.key==pygame.K_1: slot_machine.respin_one(0)
                    elif ev.key==pygame.K_2: slot_machine.respin_one(1)
                    elif ev.key==pygame.K_3: slot_machine.respin_one(2)
                    elif ev.key==pygame.K_f: slot_machine.full_respin()
                    elif ev.key==pygame.K_UP: slot_shop_sel=max(0,slot_shop_sel-1)
                    elif ev.key==pygame.K_DOWN: slot_shop_sel=min(len(SLOT_SHOP)-1,slot_shop_sel+1)
                    elif ev.key==pygame.K_RETURN:
                        it=SLOT_SHOP[slot_shop_sel]
                        if slot_machine.credits>=it["cost"]: slot_machine.credits-=it["cost"]; slot_machine.items[it["key"]]+=1
                elif state=="mode_select":
                    if ev.key==pygame.K_ESCAPE: pygame.quit();sys.exit()
                    elif ev.key==pygame.K_UP: mode_sel=(mode_sel-1)%5
                    elif ev.key==pygame.K_DOWN: mode_sel=(mode_sel+1)%5
                    elif ev.key in (pygame.K_SPACE,pygame.K_RETURN):
                        if mode_sel==0: game_mode="normal"; state="playing"
                        elif mode_sel==1: game_mode="time"; state="time_select"; time_sel=1
                        elif mode_sel==2: game_mode="level"; state="level_select"; level_sel=1
                        elif mode_sel==3: game_mode="casual"; state="playing"
                        elif mode_sel==4: state="slot"; continue
                        score=5;lives=5;shields=0;base_bw=18;base_spd=1.0
                        spawn_t=0;game_timer=0;freeze_all=0;weather="none";weather_timer=0;rain_momentum=0;rain_spd_mul=0.5;wind_dir=0;wind_force=0;fog_vis=1.0;lightning_t=0;snow_spd=1.0;heat_wave=0;night_alpha=0;slippery=0;gust_cd=0;snow_accum=0;shrink_map={};shake_x=0;shake_y=0;magnet_pull=0;double_timer=0;player_x=GW//2;shoot_cd=0;curse_count=0;phoenix_used=False;honey_timer=0;acid_timer=0;shadow_timer=0;topaz_timer=0;topaz_tick=0;stun_timer=0;boss=None;reverse_timer=0;confuse_timer=0;lock_timer=0;time_limit=0;time_target=0;time_max_score=0;level_max_score=0;level_current=1;level_max_score=0;time_diff=1;time_sel=1;level_sel=1;sand_alpha=0;tornado_angle=0;tornado_radius=0;meteor_cd=0;rainbow_hue=0;eclipse_alpha=0;aurora_hue=0;aurora_alpha=0;flash_timer=0;last_score_milestone=0;basket_bounce=0;invincible_t=0;face_state=0;face_timer=0;border_flash=0;border_color=C_GOLD;prev_player_x=GW//2;slowmo_t=0

                        inv=Inventory();upg=Upgrades();shop_open=False
                        shields=upg.start_shields();combo_count=0;level_max_score=score
                        if game_mode=="time":
                            time_limit=TIME_DURATIONS[time_diff]
                            time_target=TIME_TARGETS[time_diff]
                            time_max_score=score
                        if game_mode=="level":
                            level_current=level_sel
                elif state=="time_select":
                    if ev.key==pygame.K_UP: time_sel=max(1,time_sel-1)
                    elif ev.key==pygame.K_DOWN: time_sel=min(10,time_sel+1)
                    elif ev.key in (pygame.K_SPACE,pygame.K_RETURN):
                        time_diff=time_sel; game_mode="time"; state="playing"
                        score=5;lives=5;shields=0;base_bw=18;base_spd=1.0
                        apples.clear();bullets.clear();particles.clear();maggots.clear();float_texts.clear()
                        spawn_t=0;game_timer=0;freeze_all=0;weather="none";weather_timer=0;rain_momentum=0;rain_spd_mul=0.5;wind_dir=0;wind_force=0;fog_vis=1.0;lightning_t=0;snow_spd=1.0;heat_wave=0;night_alpha=0;slippery=0;gust_cd=0;snow_accum=0;shrink_map={};shake_x=0;shake_y=0;magnet_pull=0;double_timer=0;player_x=GW//2;shoot_cd=0;curse_count=0;phoenix_used=False;honey_timer=0;acid_timer=0;shadow_timer=0;topaz_timer=0;topaz_tick=0;stun_timer=0;boss=None;reverse_timer=0;confuse_timer=0;lock_timer=0;time_limit=0;time_target=0;time_max_score=0;level_max_score=0;level_current=1;level_max_score=0;time_diff=1;time_sel=1;level_sel=1;sand_alpha=0;tornado_angle=0;tornado_radius=0;meteor_cd=0;rainbow_hue=0;eclipse_alpha=0;aurora_hue=0;aurora_alpha=0;flash_timer=0;last_score_milestone=0;basket_bounce=0;invincible_t=0;face_state=0;face_timer=0;border_flash=0;border_color=C_GOLD;prev_player_x=GW//2;slowmo_t=0

                        inv=Inventory();upg=Upgrades();shop_open=False
                        shields=upg.start_shields();combo_count=0
                        time_limit=TIME_DURATIONS[time_diff];time_target=TIME_TARGETS[time_diff];time_max_score=score
                    elif ev.key==pygame.K_ESCAPE: state="mode_select"
                elif state=="level_select":
                    if ev.key==pygame.K_UP: level_sel=max(1,level_sel-10)
                    elif ev.key==pygame.K_DOWN: level_sel=min(50,level_sel+10)
                    elif ev.key==pygame.K_LEFT: level_sel=max(1,level_sel-1)
                    elif ev.key==pygame.K_RIGHT: level_sel=min(50,level_sel+1)
                    elif ev.key in (pygame.K_SPACE,pygame.K_RETURN):
                        game_mode="level"; level_current=level_sel; state="playing"
                        score=5;lives=5;shields=0;base_bw=18;base_spd=1.0
                        apples.clear();bullets.clear();particles.clear();maggots.clear();float_texts.clear()
                        spawn_t=0;game_timer=0;freeze_all=0;weather="none";weather_timer=0;rain_momentum=0;rain_spd_mul=0.5;wind_dir=0;wind_force=0;fog_vis=1.0;lightning_t=0;snow_spd=1.0;heat_wave=0;night_alpha=0;slippery=0;gust_cd=0;snow_accum=0;shrink_map={};shake_x=0;shake_y=0;magnet_pull=0;double_timer=0;player_x=GW//2;shoot_cd=0;curse_count=0;phoenix_used=False;honey_timer=0;acid_timer=0;shadow_timer=0;topaz_timer=0;topaz_tick=0;stun_timer=0;boss=None;reverse_timer=0;confuse_timer=0;lock_timer=0;time_limit=0;time_target=0;time_max_score=0;level_max_score=0;level_current=1;level_max_score=0;time_diff=1;time_sel=1;level_sel=1;sand_alpha=0;tornado_angle=0;tornado_radius=0;meteor_cd=0;rainbow_hue=0;eclipse_alpha=0;aurora_hue=0;aurora_alpha=0;flash_timer=0;last_score_milestone=0;basket_bounce=0;invincible_t=0;face_state=0;face_timer=0;border_flash=0;border_color=C_GOLD;prev_player_x=GW//2;slowmo_t=0

                        inv=Inventory();upg=Upgrades();shop_open=False
                        shields=upg.start_shields();combo_count=0;level_max_score=score
                    elif ev.key==pygame.K_ESCAPE: state="mode_select"
                elif state=="pause_menu":
                    if ev.key==pygame.K_ESCAPE: state="playing"
                    elif ev.key==pygame.K_UP: pause_sel=(pause_sel-1)%3
                    elif ev.key==pygame.K_DOWN: pause_sel=(pause_sel+1)%3
                    elif ev.key in (pygame.K_SPACE,pygame.K_RETURN):
                        if pause_sel==0: state="playing"
                        elif pause_sel==1: state="mode_select";apples.clear();bullets.clear();particles.clear();float_texts.clear()
                        else: pygame.quit();sys.exit()
                elif state=="gameover" and ev.key in (pygame.K_SPACE,pygame.K_RETURN):
                    if game_mode=="level": state="level_select"
                    else: state="mode_select"
                    apples.clear();bullets.clear();particles.clear();float_texts.clear()
                elif state=="victory" and ev.key in (pygame.K_SPACE,pygame.K_RETURN):
                    state="mode_select"; apples.clear();bullets.clear();particles.clear();float_texts.clear()
                elif state=="time_result" and ev.key in (pygame.K_SPACE,pygame.K_RETURN):
                    state="time_select"; apples.clear();bullets.clear();particles.clear();float_texts.clear()
                elif state=="level_result" and ev.key in (pygame.K_SPACE,pygame.K_RETURN):
                    state="level_select"; apples.clear();bullets.clear();particles.clear();float_texts.clear()
                elif state=="gameover" and ev.key in (pygame.K_SPACE,pygame.K_RETURN):
                    state="menu";apples.clear();bullets.clear();particles.clear();float_texts.clear()
            if ev.type==pygame.MOUSEBUTTONDOWN and ev.button==1 and state=="playing" and not shop_open:
                mx2,my2=ev.pos
                gw2=int(GW*zoom_level);gh2=int(GH*zoom_level);sc=min(win_w/gw2,win_h/gh2)
                zw2=max(1,int(gw2*sc));zh2=max(1,int(gh2*sc));ox=(win_w-zw2)//2;oy=(win_h-zh2)//2
                mx2=int((mx2-ox)/sc/zoom_level);my2=int((my2-oy)/sc/zoom_level)
                if mx2>=GW-14 and mx2<=GW-2 and my2>=2 and my2<=14:
                    state="pause_menu";pause_sel=0
                else:
                    for i,it in enumerate(SHOP_CONSUMABLES):
                        if get_slot_rect(i).collidepoint(mx2,my2):
                            iid=it["id"]
                            if iid=="heal" and inv.cnt("heal")>0:
                                ml=5+upg.hp_bonus()
                                if lives<ml:
                                    inv.items["heal"]-=1
                                    if inv.items["heal"]<=0:del inv.items["heal"]
                                    lives+=1;burst(GW//2,GH//2,C_HEART,10);add_float(GW//2,GH//2,"+1生命",C_HEART)
                            elif iid=="shield" and inv.cnt("shield")>0:
                                inv.items["shield"]-=1
                                if inv.items["shield"]<=0:del inv.items["shield"]
                                shields+=1;burst(GW//2,GH//2,C_SKY_BLUE,10);add_float(GW//2,GH//2,"+护盾",C_SKY_BLUE)
                            elif inv.cnt(iid)>0 and not inv.has_buff(iid):
                                inv.items[iid]-=1
                                if inv.items[iid]<=0:del inv.items[iid]
                                inv.buffs[iid]=BUFF_DUR.get(iid,1200)
                                burst(GW//2,GH//2,C_GOLD_S,10);add_float(GW//2,GH//2,it["icon"]+" ON!",C_GREEN)
                            break
            if ev.type==pygame.MOUSEBUTTONDOWN and ev.button==1 and state=="pause_menu":
                mx2,my2=ev.pos
                gw2=int(GW*zoom_level);gh2=int(GH*zoom_level);sc=min(win_w/gw2,win_h/gh2)
                zw2=max(1,int(gw2*sc));zh2=max(1,int(gh2*sc));ox=(win_w-zw2)//2;oy=(win_h-zh2)//2
                mx2=int((mx2-ox)/sc/zoom_level);my2=int((my2-oy)/sc/zoom_level)
                for i in range(3):
                    ry=GH//2-20+i*22
                    if 30<=mx2<=GW-30 and ry<=my2<=ry+18:
                        if i==0: state="playing"
                        elif i==1: state="mode_select";apples.clear();bullets.clear();particles.clear();float_texts.clear()
                        else: pygame.quit();sys.exit()
                        break
        keys=pygame.key.get_pressed()
        game_surface.fill((0,0,0))
        if state=="mode_select":
            draw_mode_select(game_surface,frame,mode_sel)
            draw_mode_select(game_surface,frame,mode_sel)
        elif state=="slot":
            slot_machine.update()
            draw_slot_machine(game_surface,frame)
        elif state=="time_select":
            draw_time_select(game_surface,frame,time_sel)
            draw_level_select(game_surface,frame,level_sel)
        elif state=="victory":
            draw_victory(game_surface,score,frame)
            for p in particles[:]:p.update()
            particles[:]=[p for p in particles if p.life>0]
            for p in particles:p.draw(game_surface)
        elif state=="time_result":
            won=score>=time_target
            won=score>=time_target; time_wins[time_diff]=won
            draw_time_result(game_surface,score,time_target,won,frame)
        elif state=="level_result":
            tgt=level_targets.get(level_current,99999)
            stars=0
            if score>=tgt: stars=1
            if score>=int(tgt*1.5): stars=2
            if score>=int(tgt*2): stars=3
            if stars>level_stars[level_current]: level_stars[level_current]=stars
            draw_level_result(game_surface,score,tgt,stars,frame)
        elif state=="menu":
            draw_mode_select(game_surface,frame,0)
        elif state=="playing":
            if not shop_open and upg.has_gun() and shoot_cd<=0:
                if keys[pygame.K_SPACE]:
                    bullets.append(Bullet(player_x,GH-50,upg.bullet_spd(),upg.bullet_size_bonus()));play_sfx("shoot");shoot_cd=upg.fire_cd()
            if shoot_cd>0:shoot_cd-=1
            if not shop_open : game_timer+=1
            # Time mode countdown
            if game_mode=="time":
                if not shop_open: time_limit-=1
                if score>time_max_score: time_max_score=score
                if score>=time_target and time_target>0: time_wins[time_diff]=True; state="time_select"; continue
                if time_limit<=0:
                    score=time_max_score
                    state="time_result"; continue
            # Level mode
            if game_mode=="level":
                if score>level_max_score: level_max_score=score
                if level_current==50 and boss is None and game_timer>=600:
                    boss=Boss()
                    boss.hp=500; boss.max_hp=500
                    add_float(GW//2,30,"GARBAGE KING!",C_KING)
            # Weather system
            if weather=="none" and game_timer>300 and game_timer%300==0 and random.random()<0.10:
                wx=random.choice(["rain","fog","wind","storm","snow","heatwave","night","sandstorm","tornado","meteor","rainbow","eclipse","aurora"])
                weather=wx;weather_timer=900
                rain_momentum=0;rain_spd_mul=0.5
                wind_dir=random.choice([-1,1]);wind_force=0
                fog_vis=1.0;lightning_t=0;snow_spd=0.5
            if weather!="none":
                if not shop_open : weather_timer-=1
            # --- Weather parameter updates ---
            if weather=="rain": rain_spd_mul=min(3.0, rain_spd_mul+0.003); slippery=min(0.5, slippery+0.002)
            elif weather=="storm": lightning_t+=1; rain_spd_mul=min(2.5, rain_spd_mul+0.002)
            elif weather=="wind": gust_cd+=1; wind_force=min(2.0, wind_force+0.005)
            elif weather=="fog": fog_vis=max(0.1, fog_vis-0.003)
            elif weather=="snow": snow_accum=min(15, snow_accum+0.05); snow_spd=max(0.2, snow_spd-0.001)
            elif weather=="heatwave": heat_wave=min(1.5, heat_wave+0.01)
            elif weather=="night": night_alpha=min(200, night_alpha+1.5)
            elif weather=="sandstorm": sand_alpha=min(150, sand_alpha+1.2); wind_force=min(1.5, wind_force+0.004)
            elif weather=="tornado": tornado_angle+=0.05; tornado_radius=min(40, tornado_radius+0.1)
            elif weather=="meteor": meteor_cd-=1
            elif weather=="rainbow": rainbow_hue=(rainbow_hue+2)%360
            elif weather=="eclipse": eclipse_alpha=min(180, eclipse_alpha+1.5)
            elif weather=="aurora": aurora_hue=(aurora_hue+3)%360; aurora_alpha=min(80, aurora_alpha+0.5)
            if weather_timer<=0:
                # Gradual fade out
                rain_spd_mul=max(0.5, rain_spd_mul-0.008)
                wind_force=max(0, wind_force-0.008)
                fog_vis=min(1.0, fog_vis+0.004)
                snow_spd=min(1.0, snow_spd+0.004)
                heat_wave=max(0, heat_wave-0.008)
                night_alpha=max(0, night_alpha-1.5)
                slippery=max(0, slippery-0.004)
                sand_alpha=max(0, sand_alpha-1)
                tornado_radius=max(0, tornado_radius-0.2)
                eclipse_alpha=max(0, eclipse_alpha-1.5)
                aurora_alpha=max(0, aurora_alpha-0.8)
                snow_accum=max(0, snow_accum-0.08)
                # Check if fully faded
                _faded = (rain_spd_mul<=0.51 and wind_force<=0.01 and fog_vis>=0.99 and heat_wave<=0.01 and night_alpha<=1 and slippery<=0.01 and sand_alpha<=1 and tornado_radius<=0.2 and eclipse_alpha<=1 and aurora_alpha<=1 and snow_accum<=0.1)
                if _faded:
                    weather="none"; weather_timer=0; rain_momentum=0; rain_spd_mul=0.5
                    wind_force=0; fog_vis=1.0; lightning_t=0; snow_spd=1.0
                    heat_wave=0; night_alpha=0; slippery=0; gust_cd=0; snow_accum=0; shrink_map={}; sand_alpha=0; tornado_angle=0; tornado_radius=0; meteor_cd=0; rainbow_hue=0; eclipse_alpha=0; aurora_hue=0; aurora_alpha=0; flash_timer=0
            # Normal mode: boss every 5 minutes (300s=18000f), final boss at 20 min
            if game_mode=="normal" and boss is None:
                _boss_times=[18000,36000,54000,72000]  # 5,10,15,20 min
                for _bt in _boss_times:
                    if game_timer>=_bt and game_timer<_bt+60 and game_timer%60==0:
                        boss=Boss()
                        if _bt==72000: boss.hp=500; boss.max_hp=500  # Final boss
                        else: boss.hp=100+(_bt//18000)*30; boss.max_hp=boss.hp
                        _bn="FINAL BOSS!" if _bt==72000 else "BOSS "+str(_bt//18000)+"!"
                        add_float(GW//2,30,_bn,C_KING)
                        spawn_boss_storm()
                        break
            # Victory: final boss defeated in normal mode
            if game_mode=="normal" and game_timer>=72000 and boss is None and not any(game_timer>=_bt and game_timer<_bt+60 for _bt in [18000,36000,54000,72000]):
                pass  # Victory handled in boss defeat
                add_float(GW//2,30,"BOSS!",C_KING)
            # --- Weather HUD ---
            if weather!="none":
                _wn={"rain":"RAIN","fog":"FOG","wind":"WIND","storm":"STORM","snow":"SNOW","heatwave":"HEAT","night":"NIGHT","sandstorm":"SAND","tornado":"TORNADO","meteor":"METEOR","rainbow":"RAINBOW","eclipse":"ECLIPSE","aurora":"AURORA"}
                _wc={"rain":(150,180,220),"fog":(200,200,210),"wind":(200,200,180),"storm":(180,150,255),"snow":(220,220,255),"heatwave":(255,150,50),"night":(100,100,180),"sandstorm":(200,180,120),"tornado":(150,150,180),"meteor":(255,150,50),"rainbow":(255,200,255),"eclipse":(60,40,80),"aurora":(100,255,200)}
                wt=font_sm.render(_wn.get(weather,""),False,_wc.get(weather,C_WHITE))
                game_surface.blit(wt,(GW//2-wt.get_width()//2,30))
                _tbw=max(1,int(60*weather_timer/900))
                pygame.draw.rect(game_surface,(50,50,50),(GW//2-30,48,60,4))
                pygame.draw.rect(game_surface,_wc.get(weather,C_WHITE),(GW//2-30,48,_tbw,4))
            # --- Weather visual effects ---
            if weather=="rain":
                for _ri in range(45):
                    _rx=random.randint(0,GW-1);_ry=random.randint(0,GH-1)
                    pygame.draw.line(game_surface,(150,180,220),(_rx,_ry),(_rx-1,_ry+random.randint(5,12)))
                for _pi in range(8):
                    _px=random.randint(5,GW-5);_py=GH-20+random.randint(0,5)
                    pygame.draw.ellipse(game_surface,(150,180,220),(_px-3,_py,6,2))
            elif weather=="fog":
                fog_s=pygame.Surface((GW,GH),pygame.SRCALPHA)
                fog_a=int((1.0-fog_vis)*220)
                fog_s.fill((200,200,210,min(200,fog_a)))
                for _fi in range(6):
                    _fx=random.randint(0,GW-1);_fy=random.randint(0,GH-1)
                    _fr=10+int(math.sin(frame*0.05+_fi)*5)
                    pygame.draw.circle(fog_s,(220,220,230,min(150,fog_a)),(int(_fx),int(_fy)),_fr)
                game_surface.blit(fog_s,(0,0))
            elif weather=="wind":
                for _wi in range(30):
                    _wx=random.randint(0,GW-1);_wy=random.randint(0,GH-1)
                    _wl=random.randint(6,18)*wind_dir
                    pygame.draw.line(game_surface,(200,200,180),(_wx,_wy),(_wx+_wl,_wy+1),1)
                if gust_cd>0 and gust_cd%180<15:
                    gs=pygame.Surface((GW,GH),pygame.SRCALPHA);gs.fill((200,200,180,40));game_surface.blit(gs,(0,0))
            elif weather=="storm":
                for _ri in range(35):
                    _rx=random.randint(0,GW-1);_ry=random.randint(0,GH-1)
                    pygame.draw.line(game_surface,(120,150,200),(_rx,_ry),(_rx-2,_ry+random.randint(5,12)))
                if lightning_t>0 and lightning_t%90<3:
                    flash_s=pygame.Surface((GW,GH),pygame.SRCALPHA);flash_s.fill((255,255,255,120));game_surface.blit(flash_s,(0,0))
                    _lx=random.randint(20,GW-20);_ly=0
                    for _seg in range(8):
                        _nx=_lx+random.randint(-10,10);_ny=_ly+random.randint(10,18)
                        pygame.draw.line(game_surface,(255,255,200),(_lx,_ly),(_nx,_ny),2)
                        _lx=_nx;_ly=_ny
                elif lightning_t>0 and lightning_t%90<5:
                    ls=pygame.Surface((GW,GH),pygame.SRCALPHA);ls.fill((255,255,255,50));game_surface.blit(ls,(0,0))
                if lightning_t>0 and lightning_t%90==20 and len(apples)>0:
                    _la=random.choice(apples)
                    burst(int(_la.x),int(_la.y),(255,255,200),15)
                    add_float(int(_la.x),int(_la.y),"ZAP!",(255,255,200))
                    if _la in apples: apples.remove(_la)
            elif weather=="snow":
                for _si in range(45):
                    _sx=random.randint(0,GW-1);_sy=random.randint(0,GH-1)
                    _ss=random.choice([(2,2),(3,3),(2,3)])
                    pygame.draw.rect(game_surface,C_WHITE,(_sx,_sy,_ss[0],_ss[1]))
                if snow_accum>2:
                    pygame.draw.rect(game_surface,(230,230,240),(0,GH-20-int(snow_accum),GW,int(snow_accum)))
            elif weather=="heatwave":
                for _hi in range(0,GW,12):
                    _ho=int(2*math.sin(_hi*0.1+frame*0.1))
                    pygame.draw.line(game_surface,(255,255,200),(_hi,GH-24+_ho),(_hi+6,GH-24+_ho+1))
            elif weather=="night":
                ns=_overlay_buf
                ns.fill((10,10,40,int(min(200,night_alpha))))
                _bx=int(player_x);_by=GH-40
                _sr=max(20,55-int(night_alpha*0.15))
                pygame.draw.circle(ns,(0,0,0,0),(_bx,_by),_sr)
                for _gr in range(4):
                    _r=_sr+_gr*6
                    _a=int(min(200,night_alpha*(0.2+_gr*0.2)))
                    pygame.draw.circle(ns,(10,10,40,_a),(_bx,_by),_r,4)
                game_surface.blit(ns,(0,0))
            elif weather=="sandstorm":
                for _si in range(20):
                    _sx=random.randint(0,GW-1);_sy=random.randint(0,GH-1)
                    pygame.draw.line(game_surface,(200,180,120),(_sx,_sy),(_sx+random.randint(3,10),_sy+1))
                ss=_overlay_buf
                ss.fill((200,180,120,min(60,int(sand_alpha))))
                game_surface.blit(ss,(0,0))
            elif weather=="tornado":
                for _ti in range(8):
                    _tx=GW//2+int(math.cos(tornado_angle+_ti*0.8)*tornado_radius)
                    _ty=GH//2+int(math.sin(tornado_angle+_ti*0.8)*tornado_radius*0.5)
                    pygame.draw.circle(game_surface,(150,150,180),(_tx,_ty),3+int(tornado_radius//10))
            elif weather=="meteor":
                if meteor_cd<=0:
                    meteor_cd=random.randint(30,90)
                    _mx=random.randint(10,GW-10)
                    pygame.draw.line(game_surface,(255,200,100),(_mx,0),(_mx+random.randint(-5,5),random.randint(10,40)))
                    pygame.draw.rect(game_surface,(255,150,50),(_mx-1,0,3,3))
                else:
                    meteor_cd-=1
            elif weather=="rainbow":
                for _ri in range(7):
                    _rh=(rainbow_hue+_ri*40)%360
                    _rc=pygame.Color(0)
                    _rc.hsva=(_rh,80,90,30)
                    pygame.draw.arc(game_surface,_rc,(GW//4,GH//4,GW//2,GH//2),math.radians(_ri*15),math.radians(_ri*15+20),2)
            elif weather=="eclipse":
                es=pygame.Surface((GW,GH),pygame.SRCALPHA)
                es.fill((30,20,60,min(160,int(eclipse_alpha))))
                game_surface.blit(es,(0,0))
                pygame.draw.circle(game_surface,(255,255,200),(GW//2,20),15)
                pygame.draw.circle(game_surface,(30,20,60),(GW//2+5,20),13)
            elif weather=="aurora":
                for _ai in range(5):
                    _ah=(aurora_hue+_ai*60)%360
                    _ac=pygame.Color(0)
                    _ac.hsva=(_ah,70,90,min(60,int(aurora_alpha)))
                    _ay=20+_ai*15
                    pygame.draw.arc(game_surface,_ac,(GW//6,_ay,GW*2//3,30),0,math.pi,2)
                for _nf in range(8):
                    _nfx=int((math.sin(frame*0.02+_nf*2.5)*0.5+0.5)*(GW-10))+5
                    _nfy=int((math.cos(frame*0.018+_nf*3.1)*0.5+0.5)*(GH-40))+15
                    if frame%30<20:
                        _fc=(200+int(55*math.sin(frame*0.1+_nf)),255,100)
                        pygame.draw.rect(game_surface,_fc,(_nfx,_nfy,2,2))
            if double_timer>0:
                dbl=pygame.Surface((GW,GH),pygame.SRCALPHA);dbl.fill((255,200,0,15));game_surface.blit(dbl,(0,0))
            if not shop_open and frozen_timer>0:frozen_timer-=1
            if not shop_open and stun_timer>0: stun_timer-=1  # 眩晕计时
            if not shop_open and magnet_pull>0:magnet_pull-=1
            if not shop_open and double_timer>0:double_timer-=1
            if not shop_open and freeze_all>0:freeze_all-=1
            if not shop_open and invincible_t>0:invincible_t-=1
            if face_timer>0:face_timer-=1
            if shop_open:
                draw_bg(game_surface,frame,game_timer)
                draw_shop(game_surface,inv,upg,score,shop_tab,shop_sel,frame)
                draw_inv_slots(game_surface,inv,frame)
                gw2=int(GW*zoom_level);gh2=int(GH*zoom_level)
                sc=min(win_w/gw2,win_h/gh2)
                zw=max(1,int(gw2*sc));zh=max(1,int(gh2*sc))
                zs=pygame.transform.scale(game_surface,(zw,zh))
                screen.fill((0,0,0))
                screen.blit(zs,((win_w-zw)//2,(win_h-zh)//2))
                pygame.display.flip();clock.tick(60);continue
            if False:  # slot removed
                slot_machine.update()
                draw_bg(game_surface,frame,game_timer)
                draw_slot_machine(game_surface,frame)
                gw2=int(GW*zoom_level);gh2=int(GH*zoom_level)
                sc2=min(win_w/gw2,win_h/gh2)
                zw2=max(1,int(gw2*sc2));zh2=max(1,int(gh2*sc2))
                zs2=pygame.transform.scale(game_surface,(zw2,zh2))
                screen.fill((0,0,0))
                screen.blit(zs2,((win_w-zw2)//2,(win_h-zh2)//2))
                pygame.display.flip();clock.tick(60);continue

            # Boss drawing
            if boss is not None and boss.active:
                boss.draw(game_surface,frame)
                boss.draw_projectiles(game_surface,frame)
                boss.draw_hp(game_surface)
                # Boss maggot drawing
                if boss is not None:
                    for mg in boss.boss_maggots: mg.draw(game_surface,frame)
                cg=GH-22;bw=int((base_bw+upg.perm_basket_bonus()))
                bp=draw_pixel_char(game_surface,int(player_x),cg,frame,has_gun=upg.has_gun(),face_timer=face_timer,face_state=face_state,fire_rate_lv=upg.lv("fire_rate"))
                draw_basket(game_surface,bp[0],bp[1]-10,bw,bh)
                for b in bullets:b.draw(game_surface,frame)
            md=0
            if reverse_timer>0: md=-md  # Reverse controls
            if keys[pygame.K_LEFT] or keys[pygame.K_a]:md=-1
            if keys[pygame.K_RIGHT] or keys[pygame.K_d]:md=1
            ft_mult=0.4 if frozen_timer>0 else 1.0
            if slowmo_t>0:
                slowmo_t-=1
                ft_mult*=0.3
            if stun_timer>0: ft_mult=0  # 眩晕时无法移动
            weather_mult=1.0;wind_push=0
            if weather=="rain":
                if md!=0: rain_momentum=min(2.0, rain_momentum+0.05)
                else: rain_momentum=max(0, rain_momentum-0.08)
                weather_mult=0.5+rain_momentum
            elif weather=="wind":
                _gf=1.0
                if gust_cd>0 and gust_cd%180<15: _gf=3.0
                wind_push=wind_force*wind_dir*0.5*_gf
            elif weather=="snow":
                weather_mult=0.6
            elif weather=="storm":
                if md!=0: rain_momentum=min(1.5, rain_momentum+0.04)
                else: rain_momentum=max(0, rain_momentum-0.06)
                weather_mult=0.7+rain_momentum*0.5
            if weather=="heatwave": weather_mult*=1.2
            if weather=="night": weather_mult*=0.9
            if weather=="sandstorm": weather_mult*=0.85
            if weather=="tornado": weather_mult*=0.95
            if weather=="meteor": weather_mult*=1.1
            if weather=="rainbow": weather_mult*=0.8  # slower = more catch time
            if weather=="eclipse": weather_mult*=0.9
            if weather=="aurora": weather_mult*=0.85
            if topaz_timer>0: ft_mult*=0.5
            sp=base_spd*ft_mult*weather_mult
            player_x+=md*sp+wind_push;player_x=max(10,min(GW-10,player_x))
            player_x+=md*sp;player_x=max(10,min(GW-10,player_x))
            diff=get_diff(score);level=get_lv(score);si=get_spawn(diff)
            spawn_t+=1
            if spawn_t>=si:apples.append(Apple(diff,inv.golden_bonus(),game_timer,upg.lucky_plus()));spawn_t=0
            if game_timer>0 and game_timer%3600==0: _cx=Apple.__new__(Apple);_cx.kind="cherry_x";_cx.x=random.randint(20,GW-20);_cx.y=-10;_cx.vy=1.25;_cx.radius=1;_cx.wobble=random.uniform(0,6.28);_cx.maggot_timer=0;_cx.points=50;_cx.is_bubble=False;_cx.is_poison=False;_cx.is_ghost=False;_cx.is_bomb=False;_cx.is_heavy=False;_cx.is_mini=False;_cx.is_ruby=False;_cx.is_emerald=False;_cx.is_star=False;_cx.is_phoenix=False;_cx.is_maggot=False;_cx.is_acid=False;_cx.is_shadow=False;_cx.is_curse=False;_cx.is_void=False;_cx.is_honey=False;_cx.is_mimic=False;_cx.is_vortex=False;_cx.is_core=False;_cx.is_leaf=False;_cx.is_cherry_x=True;_cx.is_clock=False;_cx.is_clone=False;_cx.is_shield2=False;_cx.is_lucky=False;_cx.is_x2=False;_cx.is_revive=False;_cx.is_mega=False;_cx.is_spark=False;_cx.is_warp=False;_cx.is_heal2=False;_cx.is_combo=False;_cx.is_goldrain=False;_cx.is_bigbasket=False;_cx.is_reverse=False;_cx.is_shrink=False;_cx.is_slow2=False;_cx.is_confuse=False;_cx.is_blackhole=False;_cx.is_chain=False;_cx.is_mirror=False;_cx.is_gravity=False;_cx.is_steal=False;_cx.is_quake=False;_cx.is_lock=False;_cx.is_drain=False;_cx.is_honey=False;_cx.is_thorn=False;_cx.is_time_a=False;_cx.is_paint_a=False;_cx.is_magnet3_a=False;_cx.is_dublo_a=False;_cx.is_ink_a=False;_cx.is_trap_a=False;_cx.is_fog_a=False;_cx.is_zombie_a=False;apples.append(_cx)
            cg=GH-22;bw=int((base_bw+upg.perm_basket_bonus()))
            bcx=player_x;btop=cg-22-10;bbot=btop+bh
            sm=upg.perm_slow_factor()
            if topaz_timer>0: sm*=0.5
            if weather=="rain": sm*=rain_spd_mul
            elif weather=="storm": sm*=rain_spd_mul
            elif weather=="snow": sm*=snow_spd
            elif weather=="fog": sm*=0.8
            elif weather=="sandstorm": sm*=1.2
            elif weather=="tornado": sm*=0.9
            elif weather=="meteor": sm*=1.3
            elif weather=="rainbow": sm*=0.7
            elif weather=="eclipse": sm*=0.85
            elif weather=="aurora": sm*=0.75
            elif weather=="heatwave": sm*=1.3
            mg=False;scm=inv.score_mult();cc=0
            for b in bullets[:]:
                b.update()
                if not b.active:bullets.remove(b);continue
                for a in apples[:]:
                    base_hit=6 if (a.is_bubble or a.is_poison) else 5
                    hit_r=int(base_hit + b.hit_r)
                    # Leaf blocks bullets
                    if a.is_leaf and abs(b.x-a.x)<hit_r and abs(b.y-a.y)<hit_r:
                        burst(int(a.x),int(a.y),C_LEAF,6)
                        add_float(int(a.x),int(a.y),"BLOCK!",C_LEAF)
                        b.active=False
                        if b in bullets: bullets.remove(b)
                        break
                    if abs(b.x-a.x)<hit_r and abs(b.y-a.y)<hit_r and not a.is_heavy:
                        # Poison smoke effect
                        for _sm in range(12):
                            particles.append(Particle(int(a.x),int(a.y),(30,120+random.randint(0,60),30),random.uniform(-1.5,1.5),random.uniform(-2,-0.2),random.randint(25,45),3))
                        for _sm in range(6):
                            particles.append(Particle(int(a.x)+random.randint(-3,3),int(a.y)+random.randint(-3,3),(60,180+random.randint(0,40),60),random.uniform(-0.8,0.8),random.uniform(-1.5,-0.3),random.randint(30,50),2))
                        add_float(int(a.x),int(a.y),"毒雾",(50,200,50))
                        if a in apples:apples.remove(a)
                        if not a.is_heavy:
                            b.active=False;break
                        else:
                            burst(int(b.x),int(b.y),C_HEAVY,4)
                            add_float(int(a.x),int(a.y),"DEFLECT",C_HEAVY)
                            b.active=False;break
                if not b.active:
                    if b in bullets:bullets.remove(b)
            for a in apples[:]:
                if freeze_all<=0:a.update(sm)
                if weather=="wind": a.x+=wind_force*wind_dir*0.3
                # #04: Maggot apples infect nearby good apples
                if a.is_maggot:
                    for other in apples:
                        if other.points>0 and other is not a:
                            if abs(a.x-other.x)<8 and abs(a.y-other.y)<8:
                                # Convert good apple to bad
                                other.kind="bad"
                                other.points=-2
                                other.is_ruby=False; other.is_emerald=False; other.is_star=False; other.is_phoenix=False
                                other.is_honey=False
                                burst(int(other.x),int(other.y),(180,50,50),6)
                if weather=="tornado":
                    a.x+=math.sin(tornado_angle+a.y*0.1)*0.5
                if weather=="sandstorm":
                    a.x+=wind_force*0.3
                if weather=="heatwave":
                    if id(a) not in shrink_map: shrink_map[id(a)]=1.0
                    shrink_map[id(a)]=max(0.3, shrink_map[id(a)]-0.002)
                    a.radius=max(1, int(3*shrink_map[id(a)]))
                atr=upg.attract_range()
                mp_range=30 if magnet_pull>0 else 0
                should_attract=False
                if a.points>0 and not a.is_bubble:
                    if atr>0 and math.hypot(a.x-bcx,a.y-cg)<atr and a.y>30: should_attract=True
                    if mp_range>0 and math.hypot(a.x-bcx,a.y-cg)<mp_range and a.y>btop-30: should_attract=True
                if should_attract:
                    pull=0.05+0.04*upg.lv("attract")
                    a.x+=(bcx-a.x)*pull
                    a.y+=(cg-a.y)*pull
                catch_r=bw//2+3+a.radius
                ghost_ok=not a.is_ghost or (frame%40<30)
                _slip=False
                if weather=="rain" and a.points>0 and random.random()<slippery: _slip=True
                if btop<=a.bottom()<=bbot+2 and abs(a.x-bcx)<catch_r and ghost_ok and not _slip:
                    if a.is_bubble:
                        rr=random.random()
                        if rr<0.10:act=2;cl=C_GREEN;burst(int(a.x),int(a.y),C_GREEN,10);add_float(int(a.x),int(a.y),"+2 lucky!",C_GREEN)
                        elif rr<0.60:act=-5;cl=C_BUBBLE_POP;burst(int(a.x),int(a.y),C_BUBBLE_POP,8);add_float(int(a.x),int(a.y),"-5 pop!",C_BUBBLE_POP)
                        else:act=-10;cl=C_RED;burst(int(a.x),int(a.y),C_RED,12);add_float(int(a.x),int(a.y),"-10 OUCH!",C_RED)
                        score+=act
                    if score<=0:
                        if inv.has_buff("star_inv"): apples.remove(a); continue
                        keep=5;lives-=1;score=keep;play_sfx("damage");burst(GW//2,GH//2,C_RED,15); burst(GW//2,GH//2,C_HEART,8); flash_timer=20; shake_x=6; shake_y=4; add_float(GW//2,GH//2-8,"-1 HP! Reset "+str(keep)+"分",C_HEART);invincible_t=90
                    else:
                        bp2=a.points
                        if bp2>0:
                            act=bp2*scm
                            bonus=max(1,int(act*upg.coin_plus_bonus())); act=int(act)+bonus
                            if weather=="snow" and act>0: act*=2;add_float(int(a.x),int(a.y)-5,"FROST!",C_FROST_A)
                            if weather=="rainbow" and act>0: act=int(act*1.5); add_float(int(a.x),int(a.y),"RAINBOW!",(255,200,255))
                            if weather=="aurora" and act>0: act=int(act*1.3); add_float(int(a.x),int(a.y),"AURORA!",(100,255,200))
                            if random.random()<cc:act*=2;add_float(int(a.x),int(a.y)-5,"暴击!",C_ORANGE)
                            combo_count+=1
                            # Combo milestone effects
                            if combo_count in (5,10,20,50,100):
                                for _ in range(combo_count): burst(int(a.x)+random.randint(-30,30),int(a.y)+random.randint(-20,10),random.choice([C_GOLD,C_ORANGE,C_PURPLE,C_WHITE]),8)
                                play_sfx("lvup")
                                flash_timer=15
                            cb=combo_count//3*upg.combo_bonus()
                            if cb>0:act+=cb;add_float(int(a.x),int(a.y)-8,"连击 x"+str(combo_count),C_PURPLE)
                            burst(int(a.x),int(a.y),C_GOLD_S if a.kind=="golden" else (255,150,150),12 if a.kind=="golden" else 8)
                            cl=C_GOLD if a.kind=="golden" else C_GREEN;play_sfx("gold" if a.kind=="golden" else "catch")
                            add_pickup_flash(int(a.x),int(a.y),C_GOLD if a.kind=="golden" else C_GREEN)
                            if curse_count>0: act=act//2; curse_count-=1
                            score += int(act)
                            # #07: Floating score with color
                            _fc=C_GOLD if a.kind=="golden" else C_PURPLE if a.kind in ("diamond","ruby_a","emerald_a","sapphire_a") else C_GREEN
                            add_float(int(a.x),int(a.y)-5,"+"+str(int(act)),_fc)
                            basket_bounce=5  # Basket bounce effect
                            face_state=1; face_timer=30  # Happy face
                            catch_glow=10  # Glow when catching good apple
                            # Score milestone fireworks
                            milestones=[100,250,500,1000,2000,5000,10000]
                            for ms in milestones:
                                if score>=ms and last_score_milestone<ms:
                                    last_score_milestone=ms
                                    for _ in range(25): burst(GW//2+random.randint(-60,60),GH//3+random.randint(-30,30),random.choice([C_GOLD,C_ORANGE,C_PURPLE,C_WHITE,C_GOLD_S]),12)
                                    play_sfx("lvup"); play_sfx("gold")
                                    add_float(GW//2,GH//3,"MILESTONE "+str(ms)+"!",C_GOLD)
                                    flash_timer=20
                                    add_firework(random.randint(30,GW-30),random.randint(30,GH//3))
                            # Special good apple effects
                            if a.is_emerald: ml=5+upg.hp_bonus(); restored=min(5,ml-lives); lives=min(ml,lives+5); add_float(int(a.x),int(a.y),"+"+str(restored)+" HP!",C_EMERALD)
                            if a.is_star: inv.buffs["star_inv"]=180; add_float(int(a.x),int(a.y),"INVINCIBLE!",C_STAR2)
                            add_pickup_flash(int(a.x),int(a.y),C_STAR2)
                            if a.is_phoenix and not phoenix_used: phoenix_used=True; add_float(int(a.x),int(a.y),"PHOENIX!",C_PHOENIX)

                            if a.is_leaf:
                                rr=random.random()
                                if rr<0.15: lives=min(5+upg.hp_bonus(),lives+1); add_float(int(a.x),int(a.y),"+1 HP!",C_EMERALD)
                                elif rr<0.30: shields+=1; add_float(int(a.x),int(a.y),"+SHIELD!",C_AMETHYST)
                                elif rr<0.45: inv.buffs["star_inv"]=120; add_float(int(a.x),int(a.y),"INVINCIBLE!",C_STAR2)
                                elif rr<0.60: topaz_timer=120; topaz_tick=0; add_float(int(a.x),int(a.y),"GOLD RUSH!",C_TOPAZ)
                                elif rr<0.75: honey_timer=180; add_float(int(a.x),int(a.y),"HONEY!",C_HONEY)
                                else: score+=10; add_float(int(a.x),int(a.y),"+10!",C_GOLD)
                            if a.is_honey: honey_timer=300; add_float(int(a.x),int(a.y),"HONEY SLOW!",C_HONEY)
                            if a.kind=="amethyst_a": shields+=3; add_float(int(a.x),int(a.y),"+3 SHIELD!",C_AMETHYST)
                            if a.kind=="opal_a": inv.buffs["lucky"]=600; add_float(int(a.x),int(a.y),"LUCKY!",C_OPAL)
                            if a.kind=="topaz_a": topaz_timer=180; topaz_tick=0; add_float(int(a.x),int(a.y),"GOLD RUSH!",C_TOPAZ)
                            if a.is_clock: frozen_timer=180; add_float(int(a.x),int(a.y),"TIME SLOW!",C_CLOCK)
                            if a.is_clone:
                                for _a in apples[:]:
                                    if _a.points>0 and _a is not a: score+=_a.points; burst(int(_a.x),int(_a.y),C_CLONE,6)
                                add_float(int(a.x),int(a.y),"CLONE!",C_CLONE)
                            if a.is_shield2: shields+=5; add_float(int(a.x),int(a.y),"+5 SHIELD!",C_SHIELD2)
                            if a.is_lucky: inv.buffs["lucky"]=900; add_float(int(a.x),int(a.y),"LUCKY 7!",C_LUCKY)
                            if a.is_x2: double_timer=600; add_float(int(a.x),int(a.y),"x2 SCORE!",C_X2)
                            if a.is_revive: phoenix_used=True; add_float(int(a.x),int(a.y),"REVIVE!",C_REVIVE)
                            if a.is_mega:
                                for _a in apples[:]:
                                    if _a.points<0: burst(int(_a.x),int(_a.y),C_MEGA,8); apples.remove(_a)
                                add_float(int(a.x),int(a.y),"MEGA CLEAR!",C_MEGA)
                            if a.is_spark:
                                for _a in apples:
                                    if _a.points>0: score+=_a.points
                                add_float(int(a.x),int(a.y),"SPARK!",C_SPARK)
                            if a.is_warp:
                                player_x=GW//2+random.randint(-50,50)
                                add_float(int(a.x),int(a.y),"WARP!",C_WARP)
                            if a.is_heal2: ml=5+upg.hp_bonus(); lives=min(ml,lives+2); add_float(int(a.x),int(a.y),"+2 HP!",C_HEAL2)
                            if a.is_combo: combo_count+=10; add_float(int(a.x),int(a.y),"COMBO+10!",C_COMBO)
                            if a.is_goldrain:
                                for _ in range(20): add_float(random.randint(10,GW-10),random.randint(20,GH-40),"+1",C_GOLD_S)
                                score+=20; add_float(int(a.x),int(a.y),"GOLD RAIN!",C_GOLDRAIN)
                            if a.is_bigbasket: base_bw=min(40,base_bw+5); add_float(int(a.x),int(a.y),"BASKET+5!",C_BIGBASKET)
                            if a.is_cherry_x: score+=100; ml=5+upg.hp_bonus(); lives=min(ml,lives+5); play_sfx('gold');
                            if a.is_time_a:
                                slowmo_t=300; play_sfx("frozen")
                                add_float(int(a.x),int(a.y),"TIME SLOW!",C_TIME_A)
                            if a.is_paint_a:
                                for _a in apples[:]:
                                    if _a.points<0 and _a.kind not in ("core_a","leaf_a"):
                                        burst(int(_a.x),int(_a.y),C_PAINT_R,6)
                                        _a.kind="good"; _a.points=1
                                add_float(int(a.x),int(a.y),"PAINT!",C_PAINT_G)
                            if a.is_magnet3_a:
                                magnet_pull=180
                                add_float(int(a.x),int(a.y),"SUPER MAGNET!",C_MAGNET3)
                            if a.is_dublo_a:
                                double_timer=300
                                add_float(int(a.x),int(a.y),"DOUBLE SCORE!",C_DOUBLO)
                            if a.is_cherry_x: score+=100; ml=5+upg.hp_bonus(); lives=min(ml,lives+5); play_sfx('gold'); burst(int(a.x),int(a.y),C_CHERRY,20); burst(int(a.x),int(a.y),C_CHERRY_D,12); add_float(int(a.x),int(a.y),'+100 +5HP!',C_CHERRY)
                        else:
                            combo_count=0; play_sfx("bad"); score=max(0,score+(a.points))
                            face_state=-1; face_timer=30  # Sad face
                            burst(int(a.x),int(a.y),(180,220,60),18)  # bright green
                            burst(int(a.x),int(a.y),(200,200,100),6)  # yellow
                            burst(int(a.x),int(a.y),(40,100,20),12)  # dark green
                            # Special bad apple effects
                            if a.is_core: stun_timer=120; play_sfx('damage'); burst(int(a.x),int(a.y),C_CORE,15); add_float(int(a.x),int(a.y),'STUN!',C_CORE)  # 2秒眩晕
                            if a.is_acid: acid_timer=300; add_float(int(a.x),int(a.y),"ACID!",C_ACID)
                            if a.is_shadow: shadow_timer=180; add_float(int(a.x),int(a.y),"DARK!",C_SHADOW_A)
                            if a.is_curse: curse_count=3; add_float(int(a.x),int(a.y),"CURSED!",C_CURSE_E)
                            if a.is_void: lives-=1; play_sfx("damage"); add_float(int(a.x),int(a.y),"VOID!",C_VOID_E)
                            if a.is_mimic: add_float(int(a.x),int(a.y),"TRICKED!",C_MIMIC)
                            if a.is_reverse:
                                reverse_timer=300
                                add_float(int(a.x),int(a.y),"REVERSE!",C_REVERSE)
                            if a.is_shrink:
                                base_bw=max(8,base_bw-3)
                                add_float(int(a.x),int(a.y),"SHRINK!",C_SHRINK)
                            if a.is_slow2:
                                base_spd=max(0.3,base_spd-0.3)
                                add_float(int(a.x),int(a.y),"SLOW!",C_SLOW2)
                            if a.is_confuse:
                                confuse_timer=240
                                add_float(int(a.x),int(a.y),"CONFUSE!",C_CONFUSE)
                            if a.is_blackhole:
                                for _a in apples:
                                    if _a.points>0: _a.x+=(_a.x-player_x)*0.1
                                add_float(int(a.x),int(a.y),"BLACK HOLE!",C_BLACKHOLE_E)
                            if a.is_chain:
                                for _ in range(3):
                                    na=Apple.__new__(Apple)
                                    na.kind="bad"; na.x=random.randint(15,GW-15); na.y=random.randint(-20,-5)
                                    na.vy=0.3; na.radius=3; na.points=-2; na.is_bubble=False; na.is_poison=False
                                    na.is_ghost=False; na.is_bomb=False; na.is_heavy=False; na.is_mini=False
                                    na.is_ruby=False; na.is_emerald=False; na.is_star=False; na.is_phoenix=False
                                    na.is_maggot=False; na.is_acid=False; na.is_shadow=False; na.is_curse=False
                                    na.is_void=False; na.is_honey=False; na.is_mimic=False; na.is_vortex=False
                                    na.is_core=False; na.is_leaf=False; na.is_time_a=False; na.is_paint_a=False; na.is_magnet3_a=False; na.is_dublo_a=False; na.is_ink_a=False; na.is_trap_a=False; na.is_fog_a=False; na.is_zombie_a=False; na.wobble=random.uniform(0,6.28); na.maggot_timer=0
                                    apples.append(na)
                                add_float(int(a.x),int(a.y),"CHAIN!",C_CHAIN)
                            if a.is_mirror:
                                shake_x=10; shake_y=5
                                add_float(int(a.x),int(a.y),"MIRROR!",C_MIRROR)
                            if a.is_gravity:
                                for _a in apples: _a.vy=min(3.0,_a.vy*1.5)
                                add_float(int(a.x),int(a.y),"GRAVITY!",C_GRAVITY)
                            if a.is_steal:
                                score=max(0,score-20)
                                add_float(int(a.x),int(a.y),"-20 SCORE!",C_STEAL)
                            if a.is_quake:
                                shake_x=15; shake_y=10
                                add_float(int(a.x),int(a.y),"QUAKE!",C_QUAKE)
                            if a.is_lock:
                                lock_timer=600
                                add_float(int(a.x),int(a.y),"SHOP LOCKED!",C_LOCK)
                            if a.is_drain:
                                inv.buffs.clear()
                                add_float(int(a.x),int(a.y),"BUFF DRAIN!",C_DRAIN)
                            if a.is_ink_a:
                                flash_timer=90
                                add_float(int(a.x),int(a.y),"INK!",C_INK)
                            if a.is_trap_a:
                                shoot_cd=max(shoot_cd,180)
                                add_float(int(a.x),int(a.y),"TRAP!",C_TRAP)
                            if a.is_fog_a:
                                flash_timer=120
                                add_float(int(a.x),int(a.y),"FOG!",C_FOG)
                            if a.is_zombie_a:
                                reverse_timer=180; confuse_timer=180
                                add_float(int(a.x),int(a.y),"ZOMBIE!",C_ZOMBIE)
                            th=upg.thorns_chance()
                            if th>0 and random.random()<th:
                                burst(int(a.x),int(a.y),(200,180,255),10)
                                add_float(int(a.x),int(a.y),"荆棘!",(200,180,255))
                                apples.remove(a);continue
                        apples.remove(a);continue
                if _slip:
                    a.y=btop-5;a.vy=-abs(a.vy)*0.5
                    add_float(int(a.x),int(a.y),"SLIP!",C_SKY_BLUE)
                    continue
                if a.y>=GH-23 and a.points<=0:  # Bad apple hits grass - explode
                    burst(int(a.x),GH-23,C_APPLE_GL,10)
                    burst(int(a.x),GH-23,C_APPLE_GD,6)
                    add_ground_dust(int(a.x))
                    play_sfx("bad")
                    apples.remove(a); continue
                if a.y>=GH-23 and a.points>0:  # Good apple hits grass - poof
                    burst(int(a.x),GH-23,C_GOLD_S,8)
                    burst(int(a.x),GH-23,C_APPLE_R,6)
                    add_ground_dust(int(a.x))
                    play_sfx("catch")
                    apples.remove(a); continue
                if a.y>GH+5:
                    if a.points>0:combo_count=0
                    apples.remove(a)
            # Topaz gold rush effect
            if topaz_timer>0:
                topaz_timer-=1
                topaz_tick+=1
                if topaz_tick>=6:  # every 0.1s (6 frames)
                    topaz_tick=0; score+=1
                    add_float(GW//2,GH//4,"+1",C_TOPAZ)
                # Visual effect
                tp_s=pygame.Surface((GW,GH),pygame.SRCALPHA)
                tp_s.fill((255,220,50,min(20,topaz_timer//3)))
                game_surface.blit(tp_s,(0,0))
            # Maggot spawning from maggot apples
            for a in apples:
                if a.is_maggot:
                    a.maggot_timer+=1
                    if a.maggot_timer>=120 and a.y>10 and a.y<GH-30:
                        a.maggot_timer=0
                        maggots.append(Maggot(a.x,a.y))
            # Update maggots
            for mg in maggots[:]:
                mg.update(player_x,GH-30)
                mg.draw(game_surface,frame)
                if mg.y>GH+5: maggots.remove(mg); continue
                # Check collision with player
                if abs(mg.x-player_x)<10 and abs(mg.y-(GH-30))<10:
                    lives-=1; play_sfx("damage"); burst(int(mg.x),int(mg.y),C_MAGGOT,8)
                    add_float(int(mg.x),int(mg.y),"-1 HP!",C_RED)
                    maggots.remove(mg)
            # Honey effect: slow all apples
            if honey_timer>0:
                honey_timer-=1
                for a in apples: a.vy=max(0.1,a.vy*0.98)
            # Acid effect: visual
            if acid_timer>0: acid_timer-=1
            if reverse_timer>0: reverse_timer-=1
            if confuse_timer>0:
                confuse_timer-=1
                if confuse_timer%20<10:
                    cf_s=pygame.Surface((GW,GH),pygame.SRCALPHA)
                    cf_s.fill((200,150,50,20))
                    game_surface.blit(cf_s,(0,0))
            if lock_timer>0: lock_timer-=1
            if flash_timer>0:
                flash_timer-=1
                fl_s=pygame.Surface((GW,GH),pygame.SRCALPHA)
                fl_s.fill((255,255,200,min(80,flash_timer*6)))
                game_surface.blit(fl_s,(0,0))
            # Shadow effect: darken screen
            if shadow_timer>0:
                shadow_timer-=1
                sh_s=pygame.Surface((GW,GH),pygame.SRCALPHA)
                sh_s.fill((0,0,0,min(100,shadow_timer)))
                game_surface.blit(sh_s,(0,0))
            # Curse effect: visual
            if curse_count>0:
                cu_s=pygame.Surface((GW,GH),pygame.SRCALPHA)
                cu_s.fill((80,0,120,min(30,curse_count*10)))
                game_surface.blit(cu_s,(0,0))
            for bid in inv.update_buffs():add_float(GW//2,GH//3,bid+" end",C_UI_DIM)
            nlv=get_lv(score)
            if nlv>level and lvl_text is None:
                lvl_text=["LV."+str(nlv)+"!",90];play_sfx("lvup")
                for _ in range(40): burst(random.randint(10,GW-10),random.randint(10,GH-30),random.choice([C_GOLD,C_GOLD_S,C_ORANGE,C_WHITE,C_PURPLE]),10)
                flash_timer=25
                shake_x=8; shake_y=5
            if lives<=0 and phoenix_used:
                lives=1; phoenix_used=False; score=5; play_sfx("gold"); burst(GW//2,GH//2,C_PHOENIX,20)
                add_float(GW//2,GH//2,"PHOENIX REVIVE!",C_PHOENIX)
            # Level completion check (non-boss levels)
            if game_mode=="level" and level_current<50 and level_max_score>=level_targets.get(level_current,99999):
                tgt=level_targets.get(level_current,99999)
                stars=1
                if level_max_score>=int(tgt*1.5): stars=2
                if level_max_score>=int(tgt*2): stars=3
                if stars>level_stars[level_current]: level_stars[level_current]=stars
                score=level_max_score
                state="level_result"; continue
            if lives<=0:state="gameover";continue
            # Boss update (after apple loop for catch_r)
            if boss is not None and boss.active:
                boss.update()
                boss.update_projectiles(player_x,GH-30)
                boss.update_warnings()
                boss.draw_warnings(game_surface,frame)
                _player_cy = GH-22
                # Boss apple collision with player
                for ba in boss.boss_apples[:]:
                    if abs(ba["x"]-player_x)<bw//2+6 and abs(ba["y"]-_player_cy)<18:
                        if ba["kind"]=="core_a":
                            stun_timer=120; play_sfx("damage")
                            burst(int(ba["x"]),int(ba["y"]),C_CORE,15)
                            add_float(int(ba["x"]),int(ba["y"]),"STUN!",C_CORE)
                        elif ba["kind"]=="leaf_a":
                            score+=5; play_sfx("catch")
                            burst(int(ba["x"]),int(ba["y"]),C_LEAF,10)

                        else:
                            lives-=1; play_sfx("damage"); play_sfx("bad")
                            burst(int(ba["x"]),int(ba["y"]),(180,220,60),20)  # bright green rotten
                            burst(int(ba["x"]),int(ba["y"]),(255,80,80),15)  # red impact
                            burst(int(ba["x"]),int(ba["y"]),(200,200,100),8)  # yellow splash
                        if ba in boss.boss_apples: boss.boss_apples.remove(ba)
                # Boss bullet collision
                for bb in boss.boss_bullets[:]:
                    if abs(bb["x"]-player_x)<bw//2+4 and abs(bb["y"]-_player_cy)<15:
                        if shields>0:
                            shields-=1; play_sfx("frozen")
                            burst(int(bb["x"]),int(bb["y"]),C_SKY_BLUE,8)
                            add_float(int(bb["x"]),int(bb["y"]),"-SHIELD",C_SKY_BLUE)
                        else:
                            lives-=1; play_sfx("damage")
                            burst(int(bb["x"]),int(bb["y"]),C_ROTTEN,12)
                            burst(int(bb["x"]),int(bb["y"]),C_RED,8)
                            add_float(int(bb["x"]),int(bb["y"]),"-1 HP!",C_RED)
                        if bb in boss.boss_bullets: boss.boss_bullets.remove(bb)
                # Bullet hits boss body
                for b in bullets[:]:
                    if abs(b.x-boss.x)<12 and abs(b.y-boss.y)<12:
                        boss.take_damage(1+upg.bullet_dmg_bonus())
                        burst(int(b.x),int(b.y),C_KING_HL,6)
                        play_sfx("boom")
                        add_float(int(b.x),int(b.y),"-1",C_KING_HL)
                        b.active=False
                        if b in bullets: bullets.remove(b)
                        if not boss.active:
                            score+=500
                            for _ in range(50): burst(int(boss.x)+random.randint(-40,40),int(boss.y)+random.randint(-30,30),random.choice([C_GOLD,C_KING_HL,C_ORANGE,C_WHITE,C_PURPLE,C_GOLD_S,C_EMERALD,C_RUBY]),12)
                            play_sfx("boom"); play_sfx("gold"); play_sfx("lvup")
                            add_float(GW//2,GH//2,"KING DEFEATED! +500",C_GOLD)
                            boss=None; flash_timer=40; shake_x=15; shake_y=10
                            if game_mode=="normal" and game_timer>=70000: state="victory"
                            if game_mode=="level" and level_current==50:
                                tgt=level_targets.get(50,99999)
                                stars=1 if score>=tgt else 0
                                if score>=int(tgt*1.5): stars=2
                                if score>=int(tgt*2): stars=3
                                if stars>level_stars[50]: level_stars[50]=stars
                                state="level_result"
                            break
                if boss is not None:
                    for mg in boss.boss_maggots[:]:
                        if abs(mg.x-player_x)<10 and abs(mg.y-(GH-30))<10:
                            lives-=1; play_sfx("damage"); burst(int(mg.x),int(mg.y),C_MAGGOT,8)
                            add_float(int(mg.x),int(mg.y),"-1 HP!",C_RED)
                            boss.boss_maggots.remove(mg)
                        for b in bullets[:]:
                            if abs(b.x-mg.x)<6 and abs(b.y-mg.y)<6:
                                burst(int(mg.x),int(mg.y),C_MAGGOT,6)
                                play_sfx("boom")
                                if mg in boss.boss_maggots: boss.boss_maggots.remove(mg)
                                b.active=False
                                if b in bullets: bullets.remove(b)
                                break
            for p in particles[:]:p.update()
            particles[:]=[p for p in particles if p.life>0]
            for ft in float_texts[:]:ft[1]-=0.5;ft[4]-=1
            float_texts[:]=[f for f in float_texts if f[4]>0]
            if lvl_text:
                lvl_text[1]-=1
                if lvl_text[1]<=0:lvl_text=None
            draw_bg(game_surface,frame,game_timer)
            update_draw_fireflies(game_surface,frame,weather)
            update_draw_ladybugs(game_surface,frame)
            update_draw_foot_dust(game_surface)
            update_draw_rabbits(game_surface,frame)
            update_draw_ground_dust(game_surface)
            update_draw_stars(game_surface,frame,weather)
            update_draw_butterflies(game_surface,frame,weather)
            update_draw_shooting_stars(game_surface,frame,weather)
            update_draw_dandelions(game_surface,frame,weather)
            update_draw_fireworks(game_surface)
            update_draw_boss_storm(game_surface,frame,boss is not None)
            draw_weather_vignette(game_surface,weather,weather_timer)
            draw_weather_effects(game_surface,frame,weather,weather_timer)
            update_draw_leaves(game_surface,frame,weather)
            update_draw_pickup_flashes(game_surface)
            for a in apples:
                a.draw(game_surface,frame)
            for b in bullets:b.draw(game_surface,frame)
            for mg in maggots: mg.draw(game_surface,frame)
            if invincible_t>0 and frame%6<3:  # Blink during invincibility
                bl_s=pygame.Surface((20,25),pygame.SRCALPHA)
                bl_s.fill((255,255,255,60))
                game_surface.blit(bl_s,(int(player_x)-10,cg-5))
            bp=draw_pixel_char(game_surface,int(player_x),cg,frame,has_gun=upg.has_gun(),face_timer=face_timer,face_state=face_state,fire_rate_lv=upg.lv("fire_rate"))
            # draw_idle_glow removed per user request
            spawn_foot_dust(int(player_x),GH-23,player_x-prev_player_x); prev_player_x=player_x
            _bbo= -basket_bounce if basket_bounce>0 else 0
            draw_basket(game_surface,bp[0],bp[1]-10+_bbo,bw,bh)
            if basket_bounce>0: basket_bounce-=1
            for p in particles:p.draw(game_surface)
            for ft in float_texts:
                t=font_px.render(ft[2],False,ft[3]);t.set_alpha(min(255,ft[4]*6))
                game_surface.blit(t,(int(ft[0])-t.get_width()//2,int(ft[1])))
            if frozen_timer>0:
                frz=pygame.Surface((GW,GH),pygame.SRCALPHA);frz.fill((100,180,255,30));game_surface.blit(frz,(0,0))
            draw_hud(game_surface,score,lives,level,shields,game_timer,gm=game_mode,tl=time_limit,tt=time_target,lc=level_current,lt=level_targets.get(level_current,0),combo=combo_count,mult=inv.score_mult())
            # Mode-specific HUD
            if game_mode=="time":
                total_secs=time_limit/60.0
                secs=max(0,int(total_secs))
                m=secs//60;s=secs%60;ds=int((total_secs-int(total_secs))*10)
                tc=C_ORANGE if secs>30 else C_RED
                ts="TIME:"+str(m)+":"+str(s).zfill(2)+"."+str(ds)+" TGT:"+str(time_target)
            if game_mode=="level":
                lt2="LV"+str(level_current)+" TGT:"+str(level_targets.get(level_current,0))
                game_surface.blit(font_px.render(lt2,False,C_PURPLE),(GW//2-font_px.size(lt2)[0]//2,30))
            if game_mode=="casual":
                cwt="WAVE:"+str(casual_wave)+" (Boss every 15)"
                game_surface.blit(font_px.render(cwt,False,C_SKY_BLUE),(GW//2-font_px.size(cwt)[0]//2,30))
            draw_inv_slots(game_surface,inv,frame)
            if lvl_text:
                lt=font_med.render(lvl_text[0],True,C_GOLD);lt.set_alpha(min(255,int(lvl_text[1]*3)))
                game_surface.blit(lt,(GW//2-lt.get_width()//2,int(lvl_text[1])))
            dw=int(diff/10*30);pygame.draw.rect(game_surface,C_UI_DIM,(GW-36,18,32,3))
            if dw>0:pygame.draw.rect(game_surface,(int(255*diff/10),int(255*(1-diff/10)),50),(GW-36,18,dw,3))
            # Border flash effect
            if border_flash>0:
                border_flash-=1
                ba=min(60,border_flash*6)
                bs=pygame.Surface((GW,GH),pygame.SRCALPHA)
                pygame.draw.rect(bs,(*border_color[:3],ba),(0,0,GW,3))
                pygame.draw.rect(bs,(*border_color[:3],ba),(0,GH-3,GW,3))
                pygame.draw.rect(bs,(*border_color[:3],ba),(0,0,3,GH))
                pygame.draw.rect(bs,(*border_color[:3],ba),(GW-3,0,3,GH))
                game_surface.blit(bs,(0,0))
            hint="B:Shop M:Music SPACE:Gun" if upg.has_gun() else "B:Shop M:Music"
            game_surface.blit(font_px.render(hint,False,(140,140,100)),(GW//2-font_px.size(hint)[0]//2,GH-8))
            pygame.draw.rect(game_surface,(60,30,30),(GW-14,2,12,12))
            pygame.draw.rect(game_surface,C_RED,(GW-14,2,12,12),1)
            xt=font_px.render("X",True,C_RED)
            game_surface.blit(xt,(GW-8-xt.get_width()//2,8-xt.get_height()//2))
        elif state=="pause_menu":
            draw_pause_menu(game_surface,frame,pause_sel)
        elif state=="gameover":
            draw_gameover(game_surface,score,frame)
            for p in particles[:]:p.update()
            particles[:]=[p for p in particles if p.life>0]
            for p in particles:p.draw(game_surface)
        gw2=int(GW*zoom_level);gh2=int(GH*zoom_level)
        sc=min(win_w/gw2,win_h/gh2)
        zw=max(1,int(gw2*sc));zh=max(1,int(gh2*sc))
        zs=pygame.transform.scale(game_surface,(zw,zh))
        screen.fill((0,0,0))
        screen.blit(zs,((win_w-zw)//2,(win_h-zh)//2))
        pygame.display.flip();clock.tick(60)
if __name__=="__main__":
    game_loop()
