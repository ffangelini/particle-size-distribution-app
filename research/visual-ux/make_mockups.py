"""PIL illustrative mockups for W11 (generate_image balance-blocked; see walkthrough)."""
import math, random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter

OUT = Path(__file__).parent

def blob(draw, cx, cy, r, fill, outline=None, width=1, seed=0):
    rng = random.Random(seed)
    n = rng.randint(7, 10)
    pts = []
    for i in range(n):
        a = 2*math.pi*i/n
        rr = r * rng.uniform(0.55, 1.15)
        pts.append((cx+rr*math.cos(a)*rng.uniform(0.8,1.2), cy+rr*math.sin(a)*rng.uniform(0.7,1.1)))
    draw.polygon(pts, fill=fill, outline=outline, width=width)
    return pts

# ---------- 01 capture rig (overhead illustration) ----------
W,H = 1600,900
img = Image.new("RGB",(W,H),(24,20,17))
d = ImageDraw.Draw(img,"RGBA")
rng = random.Random(7)
# desk subtle planks
for y in range(0,H,150):
    d.line([(0,y),(W,y)], fill=(32,27,22), width=3)
# copy stand column + base (right)
d.rectangle([1330,120,1370,760], fill=(60,60,64))
d.rectangle([1240,740,1460,780], fill=(50,50,54))
d.rectangle([1150,120,1350,160], fill=(60,60,64))  # arm
# camera body top-down-ish, centred over laptop
cx,cy = 800,190
d.rounded_rectangle([cx-240,cy-95,cx+240,cy+95], 18, fill=(28,28,30), outline=(150,150,155), width=3)
d.rectangle([cx-240,cy-95,cx+240,cy-45], fill=(185,185,188))  # silver top plate
for x in (cx-180,cx+140):
    d.ellipse([x-28,cy-78,x+28,cy-22], fill=(40,40,42), outline=(200,200,203), width=2)
d.ellipse([cx-105,cy-70,cx+105,cy+70], fill=(15,15,16), outline=(120,120,125), width=4)  # lens barrel seen head-on/down
d.ellipse([cx-55,cy-35,cx+55,cy+35], fill=(35,45,70), outline=(90,110,150), width=2)
d.ellipse([cx-22,cy-18,cx+22,cy+18], fill=(70,100,150))
# laptop
lx0,ly0,lx1,ly1 = 300,330,1300,820
d.rounded_rectangle([lx0-18,ly0-18,lx1+18,ly1+28], 14, fill=(35,35,38), outline=(110,110,115), width=2)
d.rectangle([lx0,ly0,lx1,ly1], fill=(252,252,248))
# template border + corner L marks + scale bar
bx0,by0,bx1,by1 = lx0+45,ly0+35,lx1-45,ly1-45
d.rectangle([bx0,by0,bx1,by1], outline=(10,10,10), width=3)
for (x,y,sx,sy) in [(bx0,by0,1,1),(bx1,by0,-1,1),(bx0,by1,1,-1),(bx1,by1,-1,-1)]:
    d.line([(x,y),(x+55*sx,y)], fill=(10,10,10), width=4)
    d.line([(x,y),(x,y+55*sy)], fill=(10,10,10), width=4)
sb_y = by1-30
d.rectangle([bx0+120,sb_y,bx0+120+420,sb_y+14], fill=(10,10,10))
for x in (bx0+120,bx0+120+420):
    d.line([(x,sb_y-14),(x,sb_y+28)], fill=(10,10,10), width=3)
# translucent tray over screen centre
tx0,ty0,tx1,ty1 = lx0+180,ly0+90,lx1-180,ly1-130
overlay = Image.new("RGBA", img.size, (0,0,0,0))
od = ImageDraw.Draw(overlay)
od.rounded_rectangle([tx0,ty0,tx1,ty1], 12, fill=(190,210,220,70), outline=(140,160,170,220), width=3)
img = Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB")
d = ImageDraw.Draw(img)
browns = [(122,74,40),(105,62,32),(140,88,50),(90,52,26),(160,105,62)]
for i in range(240):
    x = rng.uniform(tx0+25,tx1-25); y = rng.uniform(ty0+25,ty1-25)
    r = rng.uniform(4,13)
    blob(d,x,y,r, rng.choice(browns), seed=1000+i)
# glow vignette: soften edges dark
vig = Image.new("L",(W,H),0)
vd = ImageDraw.Draw(vig); vd.ellipse([-300,-200,W+300,H+200], fill=255)
vig = vig.filter(ImageFilter.GaussianBlur(180))
dark = Image.new("RGB",(W,H),(10,8,6))
img = Image.composite(img, dark, vig)
img.save(OUT/"01-capture-template.png")

# ---------- 02 segmentation overlay ----------
img = Image.new("RGB",(1600,900),(255,255,255))
d = ImageDraw.Draw(img)
rng = random.Random(42)
placed=[]
for i in range(150):
    for _ in range(20):
        x=rng.uniform(60,1540); y=rng.uniform(50,850); r=rng.uniform(14,42)
        if (x-800)**2+(y-450)**2 < 190**2: continue
        if all((x-px)**2+(y-py)**2 > (r+pr+8)**2 for px,py,pr in placed):
            placed.append((x,y,r)); break
    else:
        continue
    col = (0,200,230) if i%2==0 else (255,0,180)
    blob(d,x,y,r, rng.choice(browns), outline=col, width=3, seed=5000+i)
# central touching pair split by dividing line
px,py = 800,450
left  = [(px-95,py-45),(px-30,py-70),(px-5,py-30),(px-5,py+35),(px-35,py+65),(px-90,py+40)]
right = [(px-5,py-30),(px+55,py-65),(px+100,py-25),(px+90,py+40),(px+30,py+65),(px-5,py+35)]
d.polygon(left, fill=(122,74,40), outline=(0,200,230), width=4)
d.polygon(right, fill=(105,62,32), outline=(255,0,180), width=4)
d.line([(px-5,py-30),(px-5,py+35)], fill=(255,255,0), width=5)  # dividing line
d.line([(px-5,py-30),(px-5,py+35)], fill=(20,20,20), width=2)
# (no annotation marks — outlines + dividing line carry it)
img.save(OUT/"02-segmentation-overlay.png")
print("mockups written", len(placed), "blobs + pair")
