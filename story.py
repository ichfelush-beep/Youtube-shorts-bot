
import os
import subprocess
import asyncio
from PIL import Image, ImageDraw, ImageFont

W, H = 480, 854

story = [
    ("MY TOWN HAD ONE RULE...", "Never wave at the midnight train."),
    ("I THOUGHT IT WAS A JOKE.", "Until my neighbour vanished."),
    ("THEN THE TRAIN STOPPED.", "Every passenger stared at me."),
    ("I SAW MY OWN FACE.", "But I was standing outside."),
    ("THE NOTE EXPLAINED EVERYTHING.", "You already got on yesterday.")
]

narration = (
    "My town had one rule. Never wave at the midnight train. "
    "I thought it was a stupid joke, until my neighbour disappeared "
    "the next morning. That night, the train stopped outside my house. "
    "Every passenger was staring straight at me. Then I saw my own face "
    "in the window. Same jacket. Same haircut. But I was standing outside. "
    "I ran home and found the note I'd ignored. It only said one thing: "
    "You already got on yesterday. And suddenly, I remembered the missing day."
)

def run(command):
    subprocess.run(command, check=True)

async def create_voice():
    import edge_tts
    voice = edge_tts.Communicate(
        narration,
        "en-US-GuyNeural",
        rate="+18%"
    )
    await voice.save("voice.mp3")

# Create the 3D scenes
run(["blender", "-b", "--python-exit-code", "1",
     "--python", "make_scenes.py"])

# Create narration
asyncio.run(create_voice())

font = ImageFont.truetype(
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 25
)

os.makedirs("scenes", exist_ok=True)

for i, (headline, caption) in enumerate(story):
    path = f"scenes/scene_{i}.png"
    img = Image.open(path).convert("RGB")
    draw = ImageDraw.Draw(img)

    draw.rounded_rectangle(
        (12, 35, 468, 135), radius=14, fill=(5, 8, 22)
    )
    draw.text(
        (W//2, 85), headline, font=font,
        fill="white", anchor="mm"
    )

    draw.rounded_rectangle(
        (12, 690, 468, 815), radius=14, fill=(5, 8, 22)
    )

    words = caption.split()
    lines = []
    line = ""

    for word in words:
        test = (line + " " + word).strip()
        if draw.textbbox((0, 0), test, font=font)[2] > 420:
            lines.append(line)
            line = word
        else:
            line = test

    if line:
        lines.append(line)

    y = 750 - (len(lines)-1)*18
    for text in lines:
        draw.text(
            (W//2, y), text, font=font,
            fill=(255, 225, 80), anchor="mm"
        )
        y += 38

    img.save(path)

# Turn each scene into a moving video clip
clips = []

for i in range(5):
    output = f"clip_{i}.mp4"
    clips.append(output)

    run([
        "ffmpeg", "-y",
        "-loop", "1",
        "-i", f"scenes/scene_{i}.png",
        "-t", "9",
        "-vf",
        "scale=600:1068,"
        "zoompan=z='min(zoom+0.0007,1.10)':"
        "d=135:s=480x854:fps=15,"
        "format=yuv420p",
        "-an",
        "-c:v", "libx264",
        "-preset", "ultrafast",
        output
    ])

with open("clips.txt", "w") as file:
    for clip in clips:
        file.write(f"file '{clip}'\n")

# Combine clips and narration
run([
    "ffmpeg", "-y",
    "-f", "concat", "-safe", "0",
    "-i", "clips.txt",
    "-i", "voice.mp3",
    "-map", "0:v:0",
    "-map", "1:a:0",
    "-c:v", "copy",
    "-c:a", "aac",
    "-b:a", "128k",
    "-af", "apad",
    "-t", "45",
    "-movflags", "+faststart",
    "vyrox_short.mp4"
])

print("VYROX SHORT CREATED!")

