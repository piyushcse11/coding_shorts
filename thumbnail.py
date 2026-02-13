from PIL import Image, ImageDraw, ImageFont
import textwrap
import os

W, H = 1280, 720   # YouTube thumbnail size
BG = "#0d1117"
TEXT = "#ffffff"
ACCENT = "#ef4444"

def load_font(size):
    try:
        return ImageFont.truetype("arial.ttf", size)
    except:
        return ImageFont.load_default()

def generate_thumbnail(hook):
    os.makedirs("thumbnails", exist_ok=True)

    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)

    title = "PYTHON MISTAKE ❌"
    wrapped = textwrap.fill(hook.upper(), 18)

    # Title
    d.text(
        (W // 2, 140),
        title,
        fill=ACCENT,
        font=load_font(80),
        anchor="mm"
    )

    # Hook text
    d.multiline_text(
        (W // 2, 380),
        wrapped,
        fill=TEXT,
        font=load_font(64),
        anchor="mm",
        align="center",
        spacing=12
    )

    out = "thumbnails/thumb.png"
    img.save(out)
    return out
