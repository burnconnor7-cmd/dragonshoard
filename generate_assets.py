from PIL import Image, ImageDraw, ImageFilter, ImageFont
import numpy as np
from pathlib import Path
import random, math, json, os

ROOT = Path('/mnt/data/dnd_live_store')
IMG = ROOT/'public'/'images'
DATA = ROOT/'data'
IMG.mkdir(parents=True, exist_ok=True)
DATA.mkdir(exist_ok=True)

try:
    FONT_BIG = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf', 56)
    FONT_MED = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf', 34)
    FONT_SMALL = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf', 24)
except:
    FONT_BIG = FONT_MED = FONT_SMALL = ImageFont.load_default()

items = [
    # weapons
    dict(id='iron-longsword', name='Iron Longsword', category='weapons', rarity='Common', price=45, stock=6, type='sword', tags=['melee','blade'], desc='A reliable battlefield sword with a worn leather grip.'),
    dict(id='hunters-shortbow', name="Hunter's Shortbow", category='weapons', rarity='Common', price=35, stock=4, type='bow', tags=['ranged','wood'], desc='Light yew bow, quiet enough for forest work.'),
    dict(id='dwarven-war-axe', name='Dwarven War Axe', category='weapons', rarity='Uncommon', price=120, stock=3, type='axe', tags=['melee','heavy'], desc='Broad iron head, rune-notched by a mountain smith.'),
    dict(id='shadowed-twin-dagger', name='Shadowed Twin Dagger', category='weapons', rarity='Rare', price=420, stock=2, type='dagger', tags=['stealth','dual'], desc='Paired black-steel daggers that drink the torchlight.'),
    dict(id='oathfire-greatsword', name='Oathfire Greatsword', category='weapons', rarity='Rare', price=690, stock=1, type='rare_sword', tags=['two-handed','fire'], desc='A silver blade with an ember glow along the fuller.'),
    dict(id='dragonbone-spear', name='Dragonbone Spear', category='weapons', rarity='Very Rare', price=950, stock=1, type='spear', tags=['reach','dragon'], desc='A pale spear carved from ancient dragonbone.'),
    # armour
    dict(id='chainmail-hauberk', name='Chainmail Hauberk', category='armour', rarity='Common', price=75, stock=5, type='chainmail', tags=['medium','steel'], desc='Interlocking rings with patched shoulders.'),
    dict(id='steel-kite-shield', name='Steel Kite Shield', category='armour', rarity='Common', price=55, stock=4, type='shield', tags=['shield','steel'], desc='Tall steel shield with a blackened wooden core.'),
    dict(id='ranger-leather-armour', name='Ranger Leather Armour', category='armour', rarity='Uncommon', price=110, stock=3, type='leather', tags=['light','stealth'], desc='Boiled leather armour with green travelling straps.'),
    dict(id='guardian-plate-armour', name='Guardian Plate Armour', category='armour', rarity='Rare', price=780, stock=2, type='plate', tags=['heavy','plate'], desc='Mirror-bright plate with engraved warding lines.'),
    dict(id='helm-of-night-watch', name='Helm of Night Watch', category='armour', rarity='Uncommon', price=180, stock=2, type='helm', tags=['helmet','vision'], desc='A closed helm with a crescent eye slit.'),
    dict(id='frostguard-tower-shield', name='Frostguard Tower Shield', category='armour', rarity='Rare', price=540, stock=1, type='rare_shield', tags=['shield','frost'], desc='A heavy shield rimed with pale blue cold.'),
    # potions
    dict(id='minor-healing-potion', name='Minor Healing Potion', category='potions', rarity='Common', price=50, stock=10, type='red_potion', tags=['healing','red'], desc='A warm red potion that smells faintly of cinnamon.'),
    dict(id='greater-healing-potion', name='Greater Healing Potion', category='potions', rarity='Uncommon', price=150, stock=5, type='red_potion_big', tags=['healing','greater'], desc='Thicker than a normal healing draught and brighter at the edge.'),
    dict(id='potion-giant-strength', name='Potion of Giant Strength', category='potions', rarity='Rare', price=480, stock=2, type='orange_potion', tags=['strength','buff'], desc='Amber liquid that pulses like a giant heartbeat.'),
    dict(id='elixir-invisibility', name='Elixir of Invisibility', category='potions', rarity='Rare', price=520, stock=2, type='clear_potion', tags=['stealth','magic'], desc='A glassy potion that vanishes when left still.'),
    dict(id='moonlight-mana-draught', name='Moonlight Mana Draught', category='potions', rarity='Uncommon', price=210, stock=4, type='blue_potion', tags=['mana','arcane'], desc='Blue liquid filled with drifting silver flecks.'),
    dict(id='dragonblood-flask', name='Dragonblood Flask', category='potions', rarity='Very Rare', price=900, stock=1, type='dragon_potion', tags=['dragon','fire'], desc='Black-red ichor sealed in dragonhide cord.'),
    # rare
    dict(id='ring-spell-turning', name='Ring of Spell Turning', category='rare', rarity='Rare', price=760, stock=1, type='ring', tags=['ring','defence'], desc='A gold ring set with a mirrored violet stone.'),
    dict(id='amulet-sun-warden', name='Amulet of the Sun Warden', category='rare', rarity='Rare', price=640, stock=1, type='amulet', tags=['holy','light'], desc='A sun-shaped pendant that stays warm at night.'),
    dict(id='crystal-seers-orb', name="Crystal Seer's Orb", category='rare', rarity='Very Rare', price=1150, stock=1, type='orb', tags=['divination','crystal'], desc='A smoky crystal sphere with a storm trapped inside.'),
    dict(id='cloak-raven-lord', name='Cloak of the Raven Lord', category='rare', rarity='Rare', price=830, stock=1, type='cloak', tags=['cloak','stealth'], desc='A black feathered cloak that rustles without wind.'),
    dict(id='tome-forbidden-embers', name='Tome of Forbidden Embers', category='rare', rarity='Very Rare', price=1250, stock=1, type='tome', tags=['book','fire'], desc='A sealed tome with glowing cracks across its spine.'),
    dict(id='boots-silent-steps', name='Boots of Silent Steps', category='rare', rarity='Uncommon', price=290, stock=2, type='boots', tags=['stealth','boots'], desc='Soft black boots lined with moonmoth silk.'),
    # common
    dict(id='rope-bundle', name='Rope Bundle', category='common', rarity='Common', price=10, stock=8, type='rope', tags=['utility','rope'], desc='Fifty feet of hemp rope, oiled against rain.'),
    dict(id='iron-rations', name='Iron Rations', category='common', rarity='Common', price=6, stock=10, type='rations', tags=['food','travel'], desc='Wrapped hardbread, dried meat and travel cheese.'),
    dict(id='torch-pack', name='Torch Pack', category='common', rarity='Common', price=5, stock=12, type='torch', tags=['light','fire'], desc='Five pitch-soaked torches bound with twine.'),
    dict(id='bedroll-strap', name='Bedroll & Strap', category='common', rarity='Common', price=15, stock=6, type='bedroll', tags=['camp','travel'], desc='A rolled wool blanket with weathered leather straps.'),
    dict(id='lockpick-set', name='Lockpick Set', category='common', rarity='Common', price=30, stock=4, type='lockpick', tags=['tools','thieves'], desc='Slender picks hidden inside a brass clasp case.'),
    dict(id='simple-map-case', name='Simple Map Case', category='common', rarity='Common', price=18, stock=4, type='mapcase', tags=['travel','maps'], desc='Waxed leather tube for maps and contracts.'),
    # gear
    dict(id='adventurers-backpack', name="Adventurer's Backpack", category='gear', rarity='Common', price=25, stock=5, type='backpack', tags=['travel','storage'], desc='Sturdy pack with loops for tools and bedrolls.'),
    dict(id='grappling-hook', name='Grappling Hook', category='gear', rarity='Common', price=20, stock=5, type='hook', tags=['climbing','metal'], desc='Four-pronged hook with scratched iron points.'),
    dict(id='lantern-clear-oil', name='Lantern of Clear Oil', category='gear', rarity='Common', price=28, stock=4, type='lantern', tags=['light','oil'], desc='A brass lantern with thick rippled glass.'),
    dict(id='alchemist-kit', name="Alchemist's Kit", category='gear', rarity='Uncommon', price=190, stock=2, type='alchemy', tags=['crafting','glass'], desc='Bottles, burners and powders packed in a velvet tray.'),
    dict(id='climbers-spikes', name="Climber's Spikes", category='gear', rarity='Common', price=22, stock=5, type='spikes', tags=['climbing','metal'], desc='Iron boot spikes and hand pins for stone walls.'),
    dict(id='enchanted-compass', name='Enchanted Compass', category='gear', rarity='Rare', price=360, stock=1, type='compass', tags=['navigation','magic'], desc='The needle points to whatever its holder fears most.'),
    # tavern
    dict(id='honeyed-mead-jug', name='Honeyed Mead Jug', category='tavern', rarity='Common', price=8, stock=8, type='jug', tags=['drink','tavern'], desc='Sweet mead in a clay jug sealed with red wax.'),
    dict(id='roast-boar-platter', name='Roast Boar Platter', category='tavern', rarity='Common', price=18, stock=6, type='boar', tags=['food','feast'], desc='A hot platter of roast boar, apples and crackling.'),
    dict(id='elven-sweetbread', name='Elven Sweetbread', category='tavern', rarity='Common', price=12, stock=6, type='bread', tags=['food','elven'], desc='Soft sweetbread glazed with forest honey.'),
    dict(id='dwarven-stew-bowl', name='Dwarven Stew Bowl', category='tavern', rarity='Common', price=10, stock=6, type='stew', tags=['food','warm'], desc='Thick stew with root veg, pepper and dark beer.'),
    dict(id='dragon-pepper-jerky', name='Dragon Pepper Jerky', category='tavern', rarity='Uncommon', price=25, stock=4, type='jerky', tags=['food','spicy'], desc='Smoked meat dusted with dragon pepper ash.'),
    dict(id='feast-token', name='Feast Token', category='tavern', rarity='Rare', price=80, stock=2, type='token', tags=['service','party'], desc='A stamped coin good for one hero’s feast at the bar.'),
]

# Add stable image paths and base stock
for it in items:
    it['baseStock'] = it['stock']
    it['image'] = f"/images/{it['id']}.png"

rarity_col = {
    'Common': (210, 190, 150),
    'Uncommon': (73, 173, 117),
    'Rare': (92, 131, 255),
    'Very Rare': (174, 84, 255),
    'Legendary': (255, 183, 58)
}
cat_base = {
    'weapons': ((92,54,30), (34,18,13)),
    'armour': ((82,94,100), (23,27,31)),
    'potions': ((42,78,69), (17,19,25)),
    'rare': ((71,45,96), (17,13,28)),
    'common': ((124,95,56), (43,33,23)),
    'gear': ((109,72,44), (35,26,21)),
    'tavern': ((130,75,37), (45,25,18)),
}

def texture_bg(category, w=900, h=650, glow=None):
    c1, c2 = cat_base.get(category, ((90,70,50),(20,20,20)))
    y = np.linspace(0, 1, h, dtype=np.float32)[:, None]
    x = np.linspace(0, 1, w, dtype=np.float32)[None, :]
    dx = (x - 0.5) / 0.5
    dy = (y - 0.5) / 0.5
    vign = np.minimum(1.0, (dx*dx + dy*dy) * 0.55)
    noise = np.random.randint(-7, 8, (h, w, 1), dtype=np.int16)
    c1a = np.array(c1, dtype=np.float32).reshape(1,1,3)
    c2a = np.array(c2, dtype=np.float32).reshape(1,1,3)
    arr = c1a * (1-y[...,None]) + c2a * y[...,None] - 45 * vign[...,None] + noise
    arr = np.clip(arr, 0, 255).astype(np.uint8)
    im = Image.fromarray(arr, 'RGB')
    overlay = Image.new('RGBA',(w,h),(0,0,0,0))
    d = ImageDraw.Draw(overlay)
    d.rectangle([22,22,w-22,h-22], outline=(230,196,116,90), width=4)
    d.rectangle([36,36,w-36,h-36], outline=(255,238,185,45), width=1)
    for _ in range(70):
        x0=random.randint(0,w); y0=random.randint(0,h); rr=random.randint(1,3)
        d.ellipse([x0-rr,y0-rr,x0+rr,y0+rr], fill=(255,240,190,random.randint(10,30)))
    if glow:
        gx, gy, color = glow
        for r in range(260,20,-15):
            a=int(60*(1-r/280))
            d.ellipse([gx-r,gy-r,gx+r,gy+r], fill=(*color,a))
    return Image.alpha_composite(im.convert('RGBA'), overlay)

def add_shadow(im, mask, offset=(16,18), blur=18, alpha=140):
    sh = Image.new('RGBA', im.size, (0,0,0,0))
    black = Image.new('RGBA', im.size, (0,0,0,alpha))
    sh.paste(black, offset, mask)
    sh = sh.filter(ImageFilter.GaussianBlur(blur))
    im.alpha_composite(sh)


def polygon_mask(size, points):
    m=Image.new('L', size,0); d=ImageDraw.Draw(m); d.polygon(points, fill=255); return m

def line_mask(size, pts, width):
    m=Image.new('L',size,0); d=ImageDraw.Draw(m); d.line(pts, fill=255,width=width,joint='curve'); return m

metal_light=(225,232,225,255); metal_mid=(150,158,160,255); metal_dark=(55,60,64,255)
gold=(205,155,58,255); leather=(92,52,29,255); wood=(112,64,33,255)

def draw_sword(im, rare=False, spear=False):
    w,h=im.size; d=ImageDraw.Draw(im)
    glow = Image.new('RGBA', im.size, (0,0,0,0))
    gd=ImageDraw.Draw(glow)
    if rare:
        gd.line([(w*0.50,h*0.15),(w*0.52,h*0.77)], fill=(255,90,35,160), width=44)
        glow = glow.filter(ImageFilter.GaussianBlur(18)); im.alpha_composite(glow)
    if spear:
        d.line([(w*0.33,h*0.80),(w*0.70,h*0.17)], fill=(93,55,32,255), width=26)
        d.line([(w*0.33,h*0.80),(w*0.70,h*0.17)], fill=(161,102,55,255), width=8)
        pts=[(w*0.67,h*0.15),(w*0.76,h*0.08),(w*0.75,h*0.24),(w*0.70,h*0.34),(w*0.63,h*0.24)]
        mask=polygon_mask(im.size, pts); add_shadow(im,mask)
        d.polygon(pts, fill=(217,205,180,255)); d.line([(w*0.69,h*0.16),(w*0.71,h*0.31)], fill=(255,255,230,220), width=4)
        return
    # blade
    pts=[(w*0.48,h*0.12),(w*0.58,h*0.12),(w*0.56,h*0.67),(w*0.53,h*0.77),(w*0.50,h*0.67)]
    mask=polygon_mask(im.size, pts); add_shadow(im, mask)
    d.polygon(pts, fill=metal_mid)
    d.polygon([(w*0.48,h*0.12),(w*0.53,h*0.12),(w*0.53,h*0.75),(w*0.50,h*0.67)], fill=(238,244,240,255))
    d.line([(w*0.53,h*0.13),(w*0.53,h*0.70)], fill=(82,90,95,190), width=3)
    # guard/hilt
    d.rounded_rectangle([w*0.39,h*0.66,w*0.67,h*0.72], radius=18, fill=gold)
    d.rounded_rectangle([w*0.50,h*0.70,w*0.56,h*0.88], radius=16, fill=leather)
    d.line([(w*0.51,h*0.73),(w*0.55,h*0.86)], fill=(160,100,56,255), width=5)
    d.ellipse([w*0.485,h*0.86,w*0.575,h*0.95], fill=gold)


def draw_dagger(im):
    w,h=im.size; d=ImageDraw.Draw(im)
    for off in [-80,80]:
        x=w/2+off
        pts=[(x,h*0.18),(x+45,h*0.48),(x+20,h*0.70),(x-20,h*0.70),(x-45,h*0.48)]
        mask=polygon_mask(im.size, pts); add_shadow(im, mask, offset=(10,14), blur=12)
        d.polygon(pts, fill=(45,48,55,255))
        d.polygon([(x,h*0.18),(x+7,h*0.65),(x-20,h*0.70),(x-45,h*0.48)], fill=(117,126,145,255))
        d.rounded_rectangle([x-70,h*0.67,x+70,h*0.73], radius=12, fill=(55,42,30,255))
        d.rounded_rectangle([x-18,h*0.72,x+18,h*0.90], radius=11, fill=(27,20,17,255))
        d.ellipse([x-25,h*0.88,x+25,h*0.96], fill=(87,66,42,255))


def draw_axe(im):
    w,h=im.size; d=ImageDraw.Draw(im)
    d.line([(w*0.43,h*0.86),(w*0.58,h*0.18)], fill=(84,47,24,255), width=30)
    d.line([(w*0.43,h*0.86),(w*0.58,h*0.18)], fill=(166,94,46,255), width=8)
    pts=[(w*0.50,h*0.18),(w*0.72,h*0.24),(w*0.76,h*0.42),(w*0.62,h*0.52),(w*0.50,h*0.44),(w*0.38,h*0.52),(w*0.25,h*0.41),(w*0.29,h*0.23)]
    mask=polygon_mask(im.size,pts); add_shadow(im,mask)
    d.polygon(pts, fill=(139,145,145,255))
    d.polygon([(w*0.50,h*0.18),(w*0.72,h*0.24),(w*0.63,h*0.35),(w*0.50,h*0.31),(w*0.29,h*0.23)], fill=(222,229,226,255))
    d.ellipse([w*0.47,h*0.30,w*0.56,h*0.42], fill=(55,57,61,255))


def draw_bow(im):
    w,h=im.size; d=ImageDraw.Draw(im)
    pts=[]
    for t in [i/100 for i in range(101)]:
        y=h*(0.15+0.72*t); x=w*(0.58 + 0.15*math.sin((t-0.5)*math.pi))
        pts.append((x,y))
    mask=line_mask(im.size, pts, 36); add_shadow(im, mask)
    d.line(pts, fill=(105,58,30,255), width=36)
    d.line(pts, fill=(190,122,54,255), width=12)
    d.line([(w*0.58,h*0.15),(w*0.58,h*0.87)], fill=(233,221,194,255), width=3)
    d.line([(w*0.38,h*0.48),(w*0.75,h*0.48)], fill=(170,174,170,255), width=8)
    d.polygon([(w*0.75,h*0.48),(w*0.69,h*0.43),(w*0.71,h*0.48),(w*0.69,h*0.53)], fill=(225,225,210,255))
    d.line([(w*0.40,h*0.48),(w*0.33,h*0.43)], fill=(245,245,230,255), width=4)
    d.line([(w*0.40,h*0.48),(w*0.33,h*0.53)], fill=(245,245,230,255), width=4)


def draw_armor(im, kind):
    w,h=im.size; d=ImageDraw.Draw(im)
    if kind in ['shield','rare_shield']:
        if kind=='rare_shield':
            gl=Image.new('RGBA',im.size,(0,0,0,0)); gd=ImageDraw.Draw(gl); gd.ellipse([w*0.27,h*0.10,w*0.73,h*0.85], fill=(84,200,255,85)); im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(30)))
        pts=[(w*0.50,h*0.13),(w*0.72,h*0.23),(w*0.69,h*0.63),(w*0.50,h*0.88),(w*0.31,h*0.63),(w*0.28,h*0.23)]
        mask=polygon_mask(im.size,pts); add_shadow(im,mask)
        d.polygon(pts, fill=(58,64,69,255))
        d.polygon([(w*0.50,h*0.17),(w*0.67,h*0.25),(w*0.64,h*0.59),(w*0.50,h*0.78),(w*0.50,h*0.17)], fill=(174,181,184,255))
        d.line([(w*0.50,h*0.17),(w*0.50,h*0.78)], fill=(230,230,220,210), width=7)
        d.rectangle([w*0.38,h*0.38,w*0.62,h*0.48], fill=(156,112,47,255))
        return
    if kind=='helm':
        pts=[(w*0.36,h*0.34),(w*0.43,h*0.20),(w*0.57,h*0.20),(w*0.64,h*0.34),(w*0.65,h*0.65),(w*0.54,h*0.77),(w*0.46,h*0.77),(w*0.35,h*0.65)]
        mask=polygon_mask(im.size,pts); add_shadow(im,mask)
        d.polygon(pts, fill=(125,132,136,255))
        d.pieslice([w*0.36,h*0.15,w*0.64,h*0.45], 180,360, fill=(190,198,200,255))
        d.rectangle([w*0.37,h*0.44,w*0.63,h*0.52], fill=(29,25,25,255))
        d.line([(w*0.49,h*0.21),(w*0.49,h*0.76)], fill=(235,238,230,200), width=5)
        return
    # body armour
    pts=[(w*0.36,h*0.18),(w*0.64,h*0.18),(w*0.72,h*0.38),(w*0.66,h*0.82),(w*0.50,h*0.90),(w*0.34,h*0.82),(w*0.28,h*0.38)]
    mask=polygon_mask(im.size,pts); add_shadow(im,mask)
    fill=(150,156,158,255) if kind!='leather' else (105,64,37,255)
    d.polygon(pts, fill=fill)
    if kind=='chainmail':
        for yy in range(int(h*0.28),int(h*0.78),22):
            for xx in range(int(w*0.34),int(w*0.66),24):
                d.arc([xx-9,yy-9,xx+9,yy+9], 0, 300, fill=(218,218,208,155), width=2)
    elif kind=='leather':
        d.line([(w*0.33,h*0.28),(w*0.67,h*0.70)], fill=(190,122,63,255), width=12)
        d.line([(w*0.67,h*0.28),(w*0.33,h*0.70)], fill=(190,122,63,255), width=12)
        d.ellipse([w*0.47,h*0.47,w*0.53,h*0.55], fill=gold)
    else:
        for xx in [0.42,0.50,0.58]:
            d.line([(w*xx,h*0.22),(w*(xx-0.02),h*0.84)], fill=(236,240,238,210), width=5)
        d.arc([w*0.33,h*0.22,w*0.67,h*0.82], 10,170, fill=(72,77,83,180), width=5)


def draw_potion(im, color, big=False, rare=False):
    w,h=im.size; d=ImageDraw.Draw(im)
    gl=Image.new('RGBA',im.size,(0,0,0,0)); gd=ImageDraw.Draw(gl)
    gd.ellipse([w*0.25,h*0.20,w*0.75,h*0.92], fill=(*color[:3],110 if rare else 70))
    im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(36)))
    # bottle body
    cx=w*0.5; top=h*(0.20 if big else 0.24); neckw=w*0.12
    d.rounded_rectangle([cx-neckw/2,top,cx+neckw/2,h*0.40], radius=12, fill=(220,240,245,75), outline=(235,255,255,150), width=3)
    d.rounded_rectangle([cx-w*0.21,h*0.36,cx+w*0.21,h*0.82], radius=62, fill=(235,250,255,65), outline=(240,255,255,170), width=4)
    liquid_y=h*0.49
    d.rounded_rectangle([cx-w*0.18,liquid_y,cx+w*0.18,h*0.80], radius=54, fill=color)
    d.ellipse([cx-w*0.17,liquid_y-18,cx+w*0.17,liquid_y+20], fill=tuple(min(255,int(c*1.25)) for c in color[:3])+(210,))
    d.rounded_rectangle([cx-neckw/2-10,top-28,cx+neckw/2+10,top+8], radius=10, fill=(94,58,31,255))
    d.arc([cx-w*0.16,h*0.44,cx+w*0.16,h*0.74], 100, 255, fill=(255,255,255,130), width=5)
    for _ in range(10 if rare else 5):
        x=random.randint(int(cx-w*0.15),int(cx+w*0.15)); y=random.randint(int(liquid_y),int(h*0.78))
        d.ellipse([x-4,y-4,x+4,y+4], fill=(255,255,255,120))


def draw_relic(im, kind):
    w,h=im.size; d=ImageDraw.Draw(im)
    gl=Image.new('RGBA',im.size,(0,0,0,0)); gd=ImageDraw.Draw(gl)
    if kind=='ring':
        gd.ellipse([w*0.27,h*0.18,w*0.73,h*0.84], fill=(180,86,255,100)); im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(30)))
        d.ellipse([w*0.34,h*0.30,w*0.66,h*0.72], outline=(232,174,62,255), width=42)
        d.ellipse([w*0.43,h*0.39,w*0.57,h*0.61], fill=(40,23,45,255))
        d.polygon([(w*0.50,h*0.20),(w*0.59,h*0.33),(w*0.50,h*0.42),(w*0.41,h*0.33)], fill=(168,80,255,255), outline=(250,220,255,200))
    elif kind=='amulet':
        gd.ellipse([w*0.30,h*0.22,w*0.70,h*0.80], fill=(255,199,62,120)); im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(30)))
        d.arc([w*0.36,h*0.12,w*0.64,h*0.55], 185,355, fill=(215,183,120,255), width=8)
        d.ellipse([w*0.38,h*0.36,w*0.62,h*0.70], fill=(208,143,42,255), outline=(255,235,140,255), width=5)
        for a in range(0,360,45):
            x1=w*0.50+math.cos(math.radians(a))*34; y1=h*0.53+math.sin(math.radians(a))*34
            x2=w*0.50+math.cos(math.radians(a))*86; y2=h*0.53+math.sin(math.radians(a))*86
            d.line([(x1,y1),(x2,y2)], fill=(255,221,94,255), width=8)
        d.ellipse([w*0.455,h*0.475,w*0.545,h*0.595], fill=(255,238,150,255))
    elif kind=='orb':
        gd.ellipse([w*0.25,h*0.12,w*0.75,h*0.78], fill=(95,168,255,110)); im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(30)))
        d.ellipse([w*0.31,h*0.17,w*0.69,h*0.69], fill=(145,205,250,130), outline=(240,255,255,180), width=5)
        for _ in range(9):
            pts=[]
            for i in range(20):
                x=w*0.36+i*w*0.015; y=h*(0.30+random.random()*0.25)+math.sin(i*0.8)*10
                pts.append((x,y))
            d.line(pts, fill=(45,45,95,120), width=random.randint(3,7))
        d.polygon([(w*0.38,h*0.70),(w*0.62,h*0.70),(w*0.68,h*0.83),(w*0.32,h*0.83)], fill=(97,63,36,255))
        d.rectangle([w*0.30,h*0.82,w*0.70,h*0.88], fill=(172,122,56,255))
    elif kind=='cloak':
        gd.ellipse([w*0.22,h*0.14,w*0.78,h*0.90], fill=(55,55,80,95)); im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(28)))
        pts=[(w*0.50,h*0.16),(w*0.68,h*0.34),(w*0.75,h*0.88),(w*0.50,h*0.76),(w*0.25,h*0.88),(w*0.32,h*0.34)]
        mask=polygon_mask(im.size,pts); add_shadow(im,mask)
        d.polygon(pts, fill=(23,23,31,255))
        d.polygon([(w*0.50,h*0.18),(w*0.60,h*0.34),(w*0.52,h*0.74),(w*0.39,h*0.36)], fill=(55,53,71,255))
        for i in range(11):
            x=w*(0.28+i*0.044); d.line([(x,h*0.40),(x+random.randint(-25,25),h*0.84)], fill=(85,85,100,130), width=4)
    elif kind=='tome':
        gd.ellipse([w*0.25,h*0.18,w*0.75,h*0.82], fill=(255,73,32,105)); im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(30)))
        d.polygon([(w*0.32,h*0.25),(w*0.68,h*0.18),(w*0.72,h*0.72),(w*0.35,h*0.80)], fill=(78,30,18,255), outline=(181,98,48,255))
        d.polygon([(w*0.36,h*0.30),(w*0.65,h*0.25),(w*0.67,h*0.66),(w*0.38,h*0.72)], fill=(58,20,16,255))
        for i in range(6):
            x1=w*random.uniform(0.40,0.62); y1=h*random.uniform(0.31,0.68)
            d.line([(x1,y1),(x1+random.randint(-30,40),y1+random.randint(-20,40))], fill=(255,101,32,220), width=5)
        d.line([(w*0.34,h*0.27),(w*0.37,h*0.78)], fill=(145,88,44,255), width=10)
    elif kind=='boots':
        d.polygon([(w*0.35,h*0.30),(w*0.49,h*0.30),(w*0.48,h*0.69),(w*0.36,h*0.75)], fill=(29,28,32,255), outline=(92,88,91,255))
        d.polygon([(w*0.52,h*0.30),(w*0.66,h*0.30),(w*0.66,h*0.71),(w*0.54,h*0.75)], fill=(29,28,32,255), outline=(92,88,91,255))
        d.ellipse([w*0.26,h*0.68,w*0.49,h*0.81], fill=(25,25,27,255))
        d.ellipse([w*0.48,h*0.69,w*0.72,h*0.82], fill=(25,25,27,255))
        for x in [0.42,0.59]:
            d.line([(w*x,h*0.33),(w*x,h*0.65)], fill=(120,114,110,180), width=3)


def draw_common(im, kind):
    w,h=im.size; d=ImageDraw.Draw(im)
    if kind=='rope':
        for r in [170,135,100]:
            d.ellipse([w*0.5-r,h*0.52-r,w*0.5+r,h*0.52+r], outline=(172,123,63,255), width=32)
        for r in [151,116,81]:
            d.ellipse([w*0.5-r,h*0.52-r,w*0.5+r,h*0.52+r], outline=(103,70,35,180), width=4)
    elif kind=='rations':
        d.rounded_rectangle([w*0.28,h*0.34,w*0.72,h*0.69], radius=25, fill=(150,99,54,255), outline=(223,187,117,255), width=4)
        for i in range(5):
            d.rectangle([w*(0.33+i*.07),h*0.40,w*(0.36+i*.07),h*0.58], fill=(214,180,108,255))
        d.ellipse([w*0.43,h*0.20,w*0.60,h*0.40], fill=(103,50,32,255))
        d.rectangle([w*0.36,h*0.63,w*0.65,h*0.75], fill=(225,210,150,255))
    elif kind=='torch':
        for x in [0.38,0.49,0.60]:
            d.line([(w*x,h*0.80),(w*(x+.04),h*0.28)], fill=(109,62,30,255), width=24)
            d.polygon([(w*(x+.025),h*0.20),(w*(x+.09),h*0.31),(w*(x+.03),h*0.39),(w*(x-.03),h*0.31)], fill=(255,135,35,255))
            d.polygon([(w*(x+.025),h*0.23),(w*(x+.06),h*0.31),(w*(x+.02),h*0.36)], fill=(255,224,82,255))
    elif kind=='bedroll':
        d.rounded_rectangle([w*0.28,h*0.32,w*0.72,h*0.66], radius=58, fill=(89,86,75,255), outline=(164,155,125,255), width=5)
        for x in [0.36,0.50,0.64]:
            d.line([(w*x,h*0.30),(w*x,h*0.68)], fill=(111,60,35,255), width=18)
        d.ellipse([w*0.64,h*0.34,w*0.72,h*0.64], fill=(55,55,49,255))
    elif kind=='lockpick':
        d.rounded_rectangle([w*0.32,h*0.35,w*0.68,h*0.67], radius=18, fill=(82,51,34,255), outline=(176,122,62,255), width=5)
        for i in range(6):
            x=w*(0.38+i*.045)
            d.line([(x,h*0.43),(x+w*0.14,h*0.59)], fill=(194,199,193,255), width=5)
            d.ellipse([x-4,h*0.42-4,x+4,h*0.42+4], fill=(230,230,220,255))
    elif kind=='mapcase':
        d.rounded_rectangle([w*0.28,h*0.43,w*0.72,h*0.61], radius=45, fill=(105,61,33,255), outline=(200,147,74,255), width=5)
        d.rectangle([w*0.45,h*0.31,w*0.58,h*0.73], fill=(70,39,23,255))
        d.line([(w*0.31,h*0.53),(w*0.69,h*0.53)], fill=(182,132,70,255), width=4)


def draw_gear(im, kind):
    w,h=im.size; d=ImageDraw.Draw(im)
    if kind=='backpack':
        d.rounded_rectangle([w*0.34,h*0.22,w*0.66,h*0.78], radius=35, fill=(86,55,35,255), outline=(170,108,58,255), width=5)
        d.rounded_rectangle([w*0.38,h*0.40,w*0.62,h*0.66], radius=18, fill=(117,71,39,255), outline=(196,132,70,255), width=3)
        d.line([(w*0.37,h*0.28),(w*0.63,h*0.28)], fill=(212,166,94,255), width=10)
    elif kind=='hook':
        d.line([(w*0.50,h*0.82),(w*0.50,h*0.32)], fill=(157,162,160,255), width=18)
        for angle in [0,90,180,270]:
            # draw hook arms
            cx=w*0.50; cy=h*0.32
            x=cx+math.cos(math.radians(angle))*120; y=cy+math.sin(math.radians(angle))*90
            d.line([(cx,cy),(x,y)], fill=(190,195,190,255), width=15)
            d.ellipse([x-18,y-18,x+18,y+18], fill=(205,208,202,255))
        d.ellipse([w*0.46,h*0.76,w*0.54,h*0.88], outline=(200,195,180,255), width=8)
    elif kind=='lantern':
        gd=ImageDraw.Draw(im)
        gl=Image.new('RGBA',im.size,(0,0,0,0)); gd2=ImageDraw.Draw(gl); gd2.ellipse([w*0.31,h*0.23,w*0.69,h*0.75], fill=(255,190,75,105)); im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(28)))
        d.arc([w*0.40,h*0.16,w*0.60,h*0.36], 180,360, fill=(193,145,71,255), width=8)
        d.rounded_rectangle([w*0.37,h*0.30,w*0.63,h*0.76], radius=20, fill=(67,51,37,255), outline=(206,155,75,255), width=6)
        d.rounded_rectangle([w*0.42,h*0.37,w*0.58,h*0.66], radius=12, fill=(255,220,102,150), outline=(255,238,150,190), width=3)
    elif kind=='alchemy':
        for i,(x,c) in enumerate([(0.38,(85,190,255,220)),(0.50,(255,95,160,220)),(0.62,(80,230,125,220))]):
            draw_potion(im, c, big=False, rare=True)
            break
        # overlay tray and small vials
        d.rounded_rectangle([w*0.24,h*0.68,w*0.76,h*0.82], radius=22, fill=(80,45,28,255), outline=(192,129,62,255), width=5)
        for x,c in [(0.38,(85,190,255,220)),(0.50,(255,95,160,220)),(0.62,(80,230,125,220))]:
            d.rounded_rectangle([w*x-22,h*0.42,w*x+22,h*0.69], radius=12, fill=(240,255,255,70), outline=(240,255,255,150), width=3)
            d.rectangle([w*x-16,h*0.54,w*x+16,h*0.68], fill=c)
    elif kind=='spikes':
        for i,x in enumerate([0.34,0.43,0.52,0.61]):
            d.polygon([(w*x,h*0.25),(w*(x+0.06),h*0.63),(w*(x-0.05),h*0.63)], fill=(181,185,181,255), outline=(66,69,72,255))
            d.rectangle([w*(x-0.055),h*0.62,w*(x+0.065),h*0.72], fill=(85,58,34,255))
    elif kind=='compass':
        gl=Image.new('RGBA',im.size,(0,0,0,0)); gd=ImageDraw.Draw(gl); gd.ellipse([w*0.28,h*0.18,w*0.72,h*0.78], fill=(84,160,255,80)); im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(24)))
        d.ellipse([w*0.32,h*0.22,w*0.68,h*0.72], fill=(42,31,25,255), outline=(218,157,65,255), width=13)
        d.ellipse([w*0.39,h*0.31,w*0.61,h*0.63], fill=(219,201,150,255))
        d.polygon([(w*0.50,h*0.35),(w*0.55,h*0.55),(w*0.50,h*0.50),(w*0.45,h*0.55)], fill=(190,38,38,255))
        d.polygon([(w*0.50,h*0.35),(w*0.52,h*0.50),(w*0.50,h*0.63),(w*0.48,h*0.50)], fill=(50,69,130,255))


def draw_tavern(im, kind):
    w,h=im.size; d=ImageDraw.Draw(im)
    if kind=='jug':
        d.rounded_rectangle([w*0.38,h*0.24,w*0.62,h*0.72], radius=55, fill=(128,75,42,255), outline=(210,155,76,255), width=5)
        d.arc([w*0.58,h*0.36,w*0.78,h*0.64], -85,85, fill=(128,75,42,255), width=22)
        d.rectangle([w*0.42,h*0.16,w*0.58,h*0.28], fill=(91,55,34,255))
        d.rectangle([w*0.41,h*0.13,w*0.59,h*0.18], fill=(185,28,30,255))
    elif kind=='boar':
        d.ellipse([w*0.27,h*0.49,w*0.73,h*0.70], fill=(100,64,38,255), outline=(210,145,70,255), width=5)
        d.ellipse([w*0.37,h*0.34,w*0.63,h*0.61], fill=(154,82,42,255))
        d.polygon([(w*0.32,h*0.48),(w*0.20,h*0.40),(w*0.24,h*0.58)], fill=(226,218,190,255))
        d.polygon([(w*0.68,h*0.48),(w*0.80,h*0.40),(w*0.76,h*0.58)], fill=(226,218,190,255))
        for i in range(5):
            d.ellipse([w*(0.34+i*0.07),h*0.70,w*(0.38+i*0.07),h*0.75], fill=(100,150,70,255))
    elif kind=='bread':
        d.rounded_rectangle([w*0.28,h*0.45,w*0.72,h*0.68], radius=70, fill=(215,158,69,255), outline=(251,218,135,255), width=5)
        for x in [0.39,0.50,0.61]:
            d.arc([w*x-55,h*0.43,w*x+55,h*0.64], 200,340, fill=(255,233,157,255), width=8)
    elif kind=='stew':
        d.ellipse([w*0.29,h*0.50,w*0.71,h*0.76], fill=(97,60,38,255), outline=(181,128,65,255), width=8)
        d.ellipse([w*0.34,h*0.43,w*0.66,h*0.60], fill=(107,60,31,255), outline=(220,156,78,255), width=5)
        for _ in range(14):
            x=random.randint(int(w*.38),int(w*.62)); y=random.randint(int(h*.47),int(h*.57));
            d.ellipse([x-8,y-5,x+8,y+5], fill=random.choice([(204,146,65,255),(86,130,62,255),(155,85,44,255)]))
    elif kind=='jerky':
        for i in range(5):
            x=w*(0.34+i*0.065)
            d.rounded_rectangle([x,h*0.30,x+w*0.045,h*0.74], radius=18, fill=(103,42,25,255), outline=(193,83,44,255), width=3)
            d.line([(x+8,h*0.35),(x+w*.035,h*0.70)], fill=(223,122,54,160), width=4)
    elif kind=='token':
        gd=ImageDraw.Draw(im); gl=Image.new('RGBA',im.size,(0,0,0,0)); g=ImageDraw.Draw(gl); g.ellipse([w*.28,h*.22,w*.72,h*.74], fill=(255,200,80,90)); im.alpha_composite(gl.filter(ImageFilter.GaussianBlur(25)))
        d.ellipse([w*0.34,h*0.25,w*0.66,h*0.70], fill=(205,151,58,255), outline=(255,230,133,255), width=9)
        d.ellipse([w*0.41,h*0.35,w*0.59,h*0.60], outline=(97,55,20,255), width=6)
        d.text((w*0.50,h*0.49),'F', anchor='mm', font=FONT_BIG, fill=(87,50,18,255))

def draw_item(item):
    im=texture_bg(item['category'], glow=None)
    kind=item['type']
    if kind=='sword': draw_sword(im)
    elif kind=='rare_sword': draw_sword(im, rare=True)
    elif kind=='spear': draw_sword(im, spear=True)
    elif kind=='dagger': draw_dagger(im)
    elif kind=='axe': draw_axe(im)
    elif kind=='bow': draw_bow(im)
    elif kind in ['chainmail','shield','leather','plate','helm','rare_shield']: draw_armor(im, kind)
    elif kind=='red_potion': draw_potion(im, (205,28,38,225), big=False)
    elif kind=='red_potion_big': draw_potion(im, (240,35,55,225), big=True, rare=True)
    elif kind=='orange_potion': draw_potion(im, (255,126,35,230), big=True, rare=True)
    elif kind=='clear_potion': draw_potion(im, (185,245,255,135), big=True, rare=True)
    elif kind=='blue_potion': draw_potion(im, (65,150,255,220), big=False, rare=True)
    elif kind=='dragon_potion': draw_potion(im, (138,12,18,235), big=True, rare=True)
    elif kind in ['ring','amulet','orb','cloak','tome','boots']: draw_relic(im, kind)
    elif kind in ['rope','rations','torch','bedroll','lockpick','mapcase']: draw_common(im, kind)
    elif kind in ['backpack','hook','lantern','alchemy','spikes','compass']: draw_gear(im, kind)
    elif kind in ['jug','boar','bread','stew','jerky','token']: draw_tavern(im, kind)
    # rarity label at bottom of image
    d=ImageDraw.Draw(im)
    rc=rarity_col.get(item['rarity'], (220,220,220))
    d.rounded_rectangle([34, 560, 332, 612], radius=18, fill=(0,0,0,115), outline=(*rc,180), width=2)
    d.text((58,585), item['rarity'], font=FONT_MED, fill=(*rc,255), anchor='lm')
    im = im.convert('RGB')
    im.save(IMG/f"{item['id']}.png", quality=92)

for it in items:
    random.seed(hash(it['id']) & 0xffffffff)
    draw_item(it)

# hero/category banners
cat_labels = {
    'weapons': ('ARMOURY OF BLADES', 'Steel, ash wood and old blood'),
    'armour': ('THE IRON WARD', 'Shields, helms and plate for the brave'),
    'potions': ('THE ALCHEMIST SHELF', 'Glowing draughts and bottled miracles'),
    'rare': ('RELIC VAULT', 'One-of-a-kind magic pulled from deep ruins'),
    'common': ('COMMON GOODS', 'Reliable tools for every adventurer'),
    'gear': ('ADVENTURING GEAR', 'Rope, lanterns, packs and clever kit'),
    'tavern': ('TAVERN STORES', 'Food, drink and comforts for the road'),
}

def hero(category, label, sub):
    w,h=1600,460
    im=texture_bg(category,w,h)
    d=ImageDraw.Draw(im)
    # dark overlay
    d.rectangle([0,0,w,h], fill=(0,0,0,55))
    # big symbol/theme object
    if category=='weapons':
        d.line([(1100,380),(1400,70)], fill=(210,210,200,210), width=42)
        d.line([(1100,380),(1400,70)], fill=(255,255,240,180), width=10)
        d.rounded_rectangle([1020,340,1220,390], radius=14, fill=(202,151,63,255))
    elif category=='armour':
        pts=[(1240,70),(1430,130),(1410,330),(1240,420),(1070,330),(1050,130)]
        d.polygon(pts, fill=(150,160,160,190), outline=(240,230,190,160))
        d.line([(1240,80),(1240,410)], fill=(245,245,230,150), width=9)
    elif category=='potions':
        for x,c in [(1100,(230,50,75,180)),(1250,(75,180,255,180)),(1400,(100,245,140,180))]:
            d.ellipse([x-85,165,x+85,365], fill=c, outline=(240,255,255,160), width=5)
            d.rectangle([x-28,110,x+28,190], fill=(230,245,250,80), outline=(240,255,255,120), width=4)
            d.ellipse([x-170,80,x+170,420], fill=(*c[:3],30))
    elif category=='rare':
        d.ellipse([1110,90,1440,390], fill=(120,96,255,70), outline=(235,210,255,160), width=6)
        d.polygon([(1275,80),(1385,230),(1275,395),(1165,230)], fill=(190,92,255,150), outline=(255,238,255,180))
    elif category=='tavern':
        d.ellipse([1080,250,1450,390], fill=(100,60,35,220), outline=(210,150,80,180), width=8)
        d.rectangle([1160,120,1330,300], fill=(130,76,42,230), outline=(220,165,85,200), width=6)
        d.arc([1300,170,1480,290], -80,95, fill=(130,76,42,230), width=22)
    else:
        d.rounded_rectangle([1120,120,1420,350], radius=34, fill=(92,58,34,200), outline=(225,170,90,180), width=7)
        d.line([(1160,175),(1380,175)], fill=(225,170,90,180), width=6)
        d.line([(1160,235),(1380,235)], fill=(225,170,90,180), width=6)
        d.line([(1160,295),(1380,295)], fill=(225,170,90,180), width=6)
    # text
    d.rounded_rectangle([85,80,850,360], radius=22, fill=(0,0,0,100), outline=(230,186,92,120), width=3)
    d.text((128,160), label, font=FONT_BIG, fill=(246,224,160,255))
    d.text((134,238), sub, font=FONT_SMALL, fill=(235,224,200,245))
    im.convert('RGB').save(IMG/f'hero-{category}.png', quality=92)

for k,(lab,sub) in cat_labels.items():
    random.seed(hash('hero'+k)&0xffffffff)
    hero(k,lab,sub)

# Main dragon-ish banner
w,h=1600,320
x = np.linspace(0,1,w,dtype=np.float32)[None,:]
noise = np.random.randint(-8,9,(h,w),dtype=np.int16)
base = np.clip((245-34*x)+noise,0,255).astype(np.uint8)
arr = np.stack([base, np.clip(base.astype(np.int16)-8,0,255).astype(np.uint8), np.clip(base.astype(np.int16)-25,0,255).astype(np.uint8)], axis=2)
im=Image.fromarray(arr,'RGB').convert('RGBA'); d=ImageDraw.Draw(im)
# smoky dragon head silhouette on right
for i in range(10):
    alpha=30+i*8
    d.ellipse([820+i*4, -120+i*2, 1660-i*10, 420-i*4], fill=(85,79,67,alpha))
d.polygon([(1080,90),(1480,20),(1390,140),(1580,190),(1320,210),(1230,300),(1170,220),(940,230)], fill=(65,58,49,105))
d.ellipse([1280,95,1375,155], fill=(255,206,50,210))
d.ellipse([1320,112,1355,145], fill=(35,31,24,230))
# horn
for pts in [[(1120,65),(980,20),(1090,125)],[(1340,50),(1490,-5),(1390,125)]]:
    d.polygon(pts, fill=(206,192,158,120))
# decorative logo sign left
# no text here (HTML renders text)
im.convert('RGB').save(IMG/'dragon-banner.png', quality=92)

# wood texture small
woodimg=Image.new('RGB',(1000,500),(91,52,28)); px=woodimg.load()
for y in range(500):
    for x in range(1000):
        stripe=int(18*math.sin(y/23)+12*math.sin((x+y)/59)+random.randint(-9,9))
        px[x,y]=(max(0,min(255,96+stripe)),max(0,min(255,55+stripe//2)),max(0,min(255,29+stripe//3)))
woodimg.save(IMG/'wood.jpg', quality=88)

with open(DATA/'catalog.json','w') as f:
    json.dump(items,f,indent=2)
print(f'Generated {len(items)} item images and assets in {IMG}')
