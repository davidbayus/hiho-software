from PIL import Image, ImageDraw, ImageFont
S = "steady_shots/"
font = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf", 34)
small = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial.ttf", 26)
COLS = ((126, "Frame 126", "clean frame: should not change"), (1266, "Frame 1266", "a sixth of a second earlier"), (1276, "Frame 1276", "your frame (a fist on camera)"))
for side, name in (("R", "RIGHT"), ("L", "LEFT")):
    W, P, G, BAR, ROWL = 3 * 620 + 2 * 12, 620, 12, 100, 70
    rows = (("BEFORE", "Before: today's add-on"), ("AFTER", "After: Steady hands prototype"))
    H = 70 + len(rows) * (ROWL + BAR + P) + G
    sheet = Image.new("RGB", (W, H), (0, 0, 0))
    d = ImageDraw.Draw(sheet)
    d.rectangle((0, 0, W, 70), fill=(40, 40, 40))
    d.text((16, 16), f"{name} hand, back of the hand toward you, same view in each column (TANTRUM take, rig 1.5.12)", fill=(255, 210, 120), font=font)
    y = 70
    for key, label in rows:
        d.rectangle((0, y, W, y + ROWL), fill=(60, 60, 60) if key == "BEFORE" else (30, 70, 45))
        d.text((16, y + 16), label, fill=(255, 255, 255), font=font)
        y += ROWL
        x = 0
        for fr, t, s in COLS:
            im = Image.open(f"{S}f{fr}_{side}_{key}.png").convert("RGB").crop((250, 330, 1250, 1330)).resize((P, P), Image.LANCZOS)
            d.rectangle((x, y, x + P, y + BAR), fill=(24, 24, 24))
            d.text((x + 14, y + 10), t, fill=(255, 255, 255), font=font)
            d.text((x + 14, y + 56), s, fill=(200, 200, 200), font=small)
            sheet.paste(im, (x, y + BAR))
            x += P + G
        y += BAR + P + G
    sheet.save(f"STEADY_HANDS_{name}_BEFORE_AFTER.png")
print("ok")
