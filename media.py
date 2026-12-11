from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import textwrap

MEDIA_DIR = Path(__file__).parent / "media"
MEDIA_DIR.mkdir(exist_ok=True)

def create_cover_image(title, caption=""):
    """Creates a simple local cover graphic; it is not a photorealistic AI image."""
    path = MEDIA_DIR / "content_cover.png"
    image = Image.new("RGB", (1080, 1350), "#f5ead8")
    draw = ImageDraw.Draw(image)
    try:
        font_big = ImageFont.truetype("arial.ttf", 72)
        font_small = ImageFont.truetype("arial.ttf", 34)
    except OSError:
        font_big = ImageFont.load_default()
        font_small = ImageFont.load_default()
    draw.rounded_rectangle((55, 55, 1025, 1295), radius=45, outline="#5b3a29", width=8)
    draw.text((95, 140), "CONTENT IDEA", fill="#9b5d32", font=font_small)
    y = 300
    for line in textwrap.wrap(title, width=22):
        draw.text((95, y), line, fill="#2d241e", font=font_big)
        y += 95
    excerpt = " ".join((caption or "").split())
    y = min(y + 80, 950)
    for line in textwrap.wrap(excerpt[:180], width=45):
        draw.text((95, y), line, fill="#55463b", font=font_small)
        y += 52
    draw.text((95, 1170), "Created with Automated Content Agent", fill="#9b5d32", font=font_small)
    image.save(path)
    return path

def create_voiceover(script, content_id):
    try:
        from gtts import gTTS
    except ImportError as exc:
        raise RuntimeError("gTTS is not installed. Run: pip install gTTS") from exc
    path = MEDIA_DIR / f"voiceover_{content_id}.mp3"
    gTTS(text=script or "No voice-over script provided.", lang="en").save(str(path))
    return path
