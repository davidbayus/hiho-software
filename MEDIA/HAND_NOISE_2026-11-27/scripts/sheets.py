from PIL import Image, ImageDraw, ImageFont
import os
C = "closeups/"; F = "frames/"; O = "sheets/"
font = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf", 34)
small = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial.ttf", 26)

def panel(img, title, sub=None, w=None):
    if w: img = img.resize((w, int(img.height * w / img.width)), Image.LANCZOS)
    bar = 100 if sub else 60
    out = Image.new("RGB", (img.width, img.height + bar), (24, 24, 24))
    out.paste(img, (0, bar))
    d = ImageDraw.Draw(out)
    d.text((16, 10), title, fill=(255, 255, 255), font=font)
    if sub: d.text((16, 56), sub, fill=(200, 200, 200), font=small)
    return out

def row(panels, gap=12):
    W = sum(p.width for p in panels) + gap * (len(panels) - 1); H = max(p.height for p in panels)
    out = Image.new("RGB", (W, H), (0, 0, 0)); x = 0
    for p in panels: out.paste(p, (x, 0)); x += p.width + gap
    return out

def titled(sheet, text):
    hdr = Image.new("RGB", (sheet.width, 70), (40, 40, 40))
    ImageDraw.Draw(hdr).text((16, 16), text, fill=(255, 210, 120), font=font)
    full = Image.new("RGB", (sheet.width, sheet.height + 70)); full.paste(hdr, (0, 0)); full.paste(sheet, (0, 70))
    return full

for side, name in (("R", "RIGHT"), ("L", "LEFT")):
    ps = []
    for fr, t, s in ((126, "Frame 126", "tracked cleanly"), (1266, "Frame 1266", "a sixth of a second earlier"), (1276, "Frame 1276", "your frame")):
        im = Image.open(f"{C}f{fr}_{side}_back.png").convert("RGB").crop((250, 330, 1250, 1330))
        ps.append(panel(im, t, s, w=760))
    titled(row(ps), f"{name} hand, back of the hand toward you, same framing in all three (1.5.12 rig, baked)").save(f"{O}HAND_{name}_126_1266_1276.png")

crops = [
    ("raw_cam0.png", (150, 0, 510, 300), "Camera facing you", "right hand: a closed fist, blurred"),
    ("raw_cam1.png", (300, 330, 560, 520), "Camera front-left", "right fist, smeared double by motion"),
    ("raw_cam2.png", (380, 270, 640, 520), "Camera behind-right", "right fist, one big blur"),
    ("raw_cam4.png", (200, 0, 560, 200), "Camera at your side", "both hands blurred, cut by the top edge"),
    ("ann_cam5.png", (330, 300, 720, 760), "Camera front-right", "right fist points at camera; tracker put it at the hip"),
]
ps = []
for f, box, t, s in crops:
    im = Image.open(F + f).convert("RGB").crop(box)
    scale = 520 / im.height
    ps.append(panel(im.resize((int(im.width * scale), 520), Image.LANCZOS), t, s))
top = row(ps[:3]); bot = row(ps[3:])
W = max(top.width, bot.width)
body = Image.new("RGB", (W, top.height + bot.height + 12), (0, 0, 0))
body.paste(top, (0, 0)); body.paste(bot, (0, top.height + 12))
titled(body, "What the cameras saw at Blender frame 1276 (crops, enlarged)").save(O + "CAMERAS_AT_1276.png")
print(os.listdir(O))
