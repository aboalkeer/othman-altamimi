"""Regenerates assets/og-image.jpg (1200x630 share image). Run: python _build/og_image.py"""
import pathlib
from PIL import Image, ImageDraw, ImageFont, ImageFilter

A = pathlib.Path(__file__).resolve().parent.parent / 'assets'
TEAL, RED, WHITE, INK = (35, 146, 152), (213, 34, 66), (255, 255, 255), (5, 41, 43)
F_BOLD, F_REG = r'C:\Windows\Fonts\arialbd.ttf', r'C:\Windows\Fonts\arial.ttf'

W, H = 1200, 630
og = Image.new('RGB', (W, H), TEAL)
glow = Image.new('L', (W, H), 0)
ImageDraw.Draw(glow).ellipse([700, 60, 1180, 700], fill=255)
og.paste(Image.new('RGB', (W, H), (51, 179, 185)), (0, 0), glow.filter(ImageFilter.GaussianBlur(120)))
d = ImageDraw.Draw(og)

photo = Image.open(A / 'othman.png').convert('RGBA')
ph = 600
photo = photo.resize((int(photo.width * ph / photo.height), ph), Image.LANCZOS)
og.paste(photo, (W - photo.width - 40, H - ph), photo)

sig = Image.open(A / 'signature-white.png').convert('RGBA')
sig = sig.resize((300, int(sig.height * 300 / sig.width)), Image.LANCZOS)
og.paste(sig, (70, 60), sig)

f_name, f_title, f_body = ImageFont.truetype(F_BOLD, 64), ImageFont.truetype(F_BOLD, 24), ImageFont.truetype(F_REG, 24)
d.text((70, 215), 'OTHMAN', font=f_name, fill=WHITE)
d.text((70, 285), 'ALTAMIMI', font=f_name, fill=WHITE)
label = 'BUSINESS DEVELOPMENT & FRANCHISE'
lb = d.textbbox((0, 0), label, font=f_title)
d.rectangle([70, 380, 70 + lb[2] + 24, 380 + lb[3] + 18], fill=RED)
d.text((82, 389), label, font=f_title, fill=WHITE)
d.text((70, 448), '350+ points of sale  \u00b7  22+ in GCC  \u00b7  25+ team', font=f_body, fill=WHITE)
d.text((70, 488), '10+ franchises in year one  \u00b7  MBA', font=f_body, fill=WHITE)
d.text((70, 528), 'Riyadh, Saudi Arabia', font=f_body, fill=INK)
og.save(A / 'og-image.jpg', quality=88, optimize=True)
print('og-image.jpg updated')
