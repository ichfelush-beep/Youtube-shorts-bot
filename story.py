
import os
import subprocess
from PIL import Image, ImageDraw, ImageFont

W, H = 720, 1280
FPS = 24
OUT = "vyrox_short.mp4"

story = [
    ("I JOINED A NEW TOWN...", "But everyone was acting strange."),
    ("NOBODY COULD LEAVE.", "The town had one mysterious rule."),
    ("THEN I FOUND THE SECRET.", "I was the reason nobody could escape.")
]

font_path = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
font = ImageFont.truetype(font_path, 42)
small = ImageFont.truetype(font_path, 30)

def draw_frame(scene, frame):
    img = Image.new("RGB", (W, H), (22, 27, 55))
    d = ImageDraw.Draw(img)

    # Town background
    d.rectangle((0, 700, W, H), fill=(42, 48, 73))
    for x in range(20, W, 150):
        d.rectangle((x, 430, x+110, 700), fill=(55, 65, 100))
        d.rectangle((x+25, 470, x+55, 520), fill=(255, 220, 100))

    # Block-style character
    x = 300 + int(35 * (frame % 48) / 48)
    d.rectangle((x, 570, x+120, 720), fill=(35, 145, 235))
    d.rectangle((x+10, 460, x+110, 560), fill=(235, 185, 140))
    d.rectangle((x+25, 490, x+40, 510), fill=(20, 20, 20))
    d.rectangle((x+80, 490, x+95, 510), fill=(20, 20, 20))
    d.rectangle((x+20, 720, x+55, 850), fill=(35, 35, 45))
    d.rectangle((x+70, 720, x+105, 850), fill=(35, 35, 45))

    headline, caption = story[scene]

    d.rectangle((25, 80, 695, 220), fill=(5, 5, 15))
    d.text((W//2, 125), headline, font=font, fill="white", anchor="mm")

    d.rectangle((25, 1010, 695, 1170), fill=(5, 5, 15))
    d.text((W//2, 1080), caption, font=small,
           fill=(255, 230, 80), anchor="mm")

    return img

raw = subprocess.Popen([
    "ffmpeg", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
    "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
    "-an", "-c:v", "libx264", "-pix_fmt", "yuv420p",
    "silent.mp4"
], stdin=subprocess.PIPE)

for scene in range(3):
    for frame in range(FPS * 5):
        raw.stdin.write(draw_frame(scene, frame).tobytes())

raw.stdin.close()
if raw.wait() != 0:
    raise RuntimeError("Video creation failed")

narration = "I joined a new town. But everyone was acting strange. Nobody could leave. The town had one mysterious rule. Then I found the secret. I was the reason nobody could escape."

subprocess.run(["espeak", "-w", "voice.wav", narration], check=True)

subprocess.run([
    "ffmpeg", "-y", "-i", "silent.mp4", "-i", "voice.wav",
    "-shortest", "-c:v", "copy", "-c:a", "aac", OUT
], check=True)

print("VYROX video created:", OUT)
