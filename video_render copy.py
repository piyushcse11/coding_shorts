from moviepy import (
    ImageClip,
    concatenate_videoclips,
    AudioFileClip,
    concatenate_audioclips
)
from moviepy.audio.AudioClip import AudioClip
from PIL import Image, ImageDraw, ImageFont
import numpy as np
import os, textwrap, re
from pygments import lex
from pygments.lexers import PythonLexer
from pygments.token import Token
from voiceover import generate_voice

# ================= CONFIG =================
W, H = 1080, 1920
EDITOR_X, EDITOR_Y = 80, 240
EDITOR_W, EDITOR_H = W - 160, 1150
HEADER_H, GUTTER_W = 70, 90
PADDING, LINE_H = 26, 52

BG = "#0d1117"
TEXT = "#e6edf3"
MUTED = "#8b949e"
ACCENT = "#58a6ff"
HIGHLIGHT_BG = "#1f2937"

BASE_CHAR_DELAY = 0.055
LINE_PAUSE = 0.45

# ================= FONT =================
def load_font(size, mono=False):
    try:
        return ImageFont.truetype(
            "consola.ttf" if mono else "arial.ttf", size
        )
    except:
        return ImageFont.load_default()

FONT = load_font(38, mono=True)
TITLE_FONT = load_font(64)
SUB_FONT = load_font(36)

# ================= LIMITS =================
CHAR_W = FONT.getlength("M")
MAX_CHARS = int((EDITOR_W - GUTTER_W - 2 * PADDING) / CHAR_W) - 1
MAX_LINES = (EDITOR_H - HEADER_H - 2 * PADDING) // LINE_H - 1

# ================= SYNTAX COLORS =================
TOKEN_COLORS = {
    Token.Keyword: "#ff7b72",
    Token.String: "#a5d6ff",
    Token.Comment: MUTED,
    Token.Number: "#d2a8ff",
    Token.Name.Function: ACCENT,
    Token.Name: TEXT,
    Token.Text: TEXT,
}

# ================= BASE =================
BASE_BG = Image.new("RGB", (W, H), BG)

def editor_base():
    img = BASE_BG.copy()
    d = ImageDraw.Draw(img)

    d.rounded_rectangle(
        [(EDITOR_X, EDITOR_Y),
         (EDITOR_X + EDITOR_W, EDITOR_Y + HEADER_H)],
        radius=18,
        fill="#161b22"
    )

    for i, c in enumerate(["#f85149", "#facc15", "#3fb950"]):
        d.ellipse(
            (EDITOR_X + 18 + i * 26, EDITOR_Y + 22,
             EDITOR_X + 34 + i * 26, EDITOR_Y + 38),
            fill=c
        )

    d.rounded_rectangle(
        [(EDITOR_X, EDITOR_Y + HEADER_H),
         (EDITOR_X + EDITOR_W, EDITOR_Y + EDITOR_H)],
        radius=18,
        fill="#0d1117"
    )
    return img

def clip(img, dur):
    return ImageClip(np.array(img)).with_duration(dur)

# ================= TITLE =================
def title_scene(title):
    img = BASE_BG.copy()
    d = ImageDraw.Draw(img)

    wrapped = textwrap.fill(title, 28)

    bbox = d.multiline_textbbox(
        (0, 0),
        wrapped,
        font=TITLE_FONT,
        spacing=12,
        align="center"
    )
    title_h = bbox[3] - bbox[1]

    title_y = H // 2 - title_h // 2 - 40
    subtitle_y = title_y + title_h + 24

    d.multiline_text(
        (W // 2, title_y),
        wrapped,
        fill=TEXT,
        font=TITLE_FONT,
        anchor="ma",
        align="center",
        spacing=12
    )

    d.text(
        (W // 2, subtitle_y),
        "Real Python mistakes explained",
        fill=MUTED,
        font=SUB_FONT,
        anchor="ma"
    )

    return clip(img, 2.5)

# ================= DRAW CODE =================
def draw_code(draw, x, y, text):
    cx = x
    for token, value in lex(text, PythonLexer()):
        draw.text(
            (cx, y),
            value,
            fill=TOKEN_COLORS.get(token, TEXT),
            font=FONT
        )
        cx += FONT.getlength(value)

# ================= NORMALIZE =================
def normalize_line(line):
    if line.strip().startswith("#"):
        clean = re.sub(r"\.+$", ".", line.strip()[1:].strip())
        wrapped = textwrap.wrap(clean, MAX_CHARS - 2)
        return [f"# {w}" for w in wrapped] or ["#"]

    indent = len(line) - len(line.lstrip())
    wrapped = textwrap.wrap(
        line.strip(), MAX_CHARS - indent, break_long_words=False
    )
    return [(" " * indent) + w for w in wrapped] or [" " * indent]

# ================= ADAPTIVE SPEED =================
def adaptive_char_delay(lines, target_duration):
    total_chars = sum(len(l) for l in lines)
    if total_chars == 0:
        return BASE_CHAR_DELAY
    return max(target_duration / total_chars, 0.025)

# ================= TYPING =================
def typing_scene(lines, char_delay):
    clips, buffer = [], []

    for raw in lines:
        for line in normalize_line(raw):
            current = ""
            last_img = None

            for ch in line:
                current += ch
                img = editor_base()
                d = ImageDraw.Draw(img)

                visible = (buffer + [current])[-MAX_LINES:]
                y = EDITOR_Y + HEADER_H + PADDING

                for i, l in enumerate(visible):
                    active = (i == len(visible) - 1)

                    if active:
                        d.rectangle(
                            [
                                (EDITOR_X + GUTTER_W - 10, y - 6),
                                (EDITOR_X + EDITOR_W - 20, y + LINE_H - 6)
                            ],
                            fill=HIGHLIGHT_BG
                        )

                    d.text(
                        (EDITOR_X + 22, y),
                        str(len(buffer) + i + 1).rjust(2),
                        fill=MUTED,
                        font=FONT
                    )

                    draw_code(
                        d,
                        EDITOR_X + GUTTER_W,
                        y,
                        l + ("|" if active else "")
                    )
                    y += LINE_H

                clips.append(clip(img, char_delay))
                last_img = img

            if last_img is None:
                last_img = editor_base()

            clips.append(clip(last_img, LINE_PAUSE))
            buffer.append(line)

    return clips

# ================= AUDIO PAD =================
def pad_audio(audio, target_dur):
    if audio.duration >= target_dur:
        return audio.subclipped(0, target_dur)

    silence = AudioClip(
        lambda t: np.zeros((1,)),
        duration=target_dur - audio.duration,
        fps=44100
    )
    return concatenate_audioclips([audio, silence])

# ================= FREEZE =================
def freeze_last_editor_frame(clips, duration):
    for c in reversed(clips):
        if isinstance(c, ImageClip):
            return c.with_duration(duration)
    return None

# ================= FINAL =================
def render_video(content):
    os.makedirs("videos", exist_ok=True)

    # 🎙 Voice
    voice_texts = [
        content["hook"],
        "Here is the bug.",
        content["explanation"],
        "Here is the correct fix."
    ]

    voice_clips = [AudioFileClip(generate_voice(t)) for t in voice_texts]
    voice = concatenate_audioclips(voice_clips)

    clips = [title_scene(content["hook"])]

    # QUESTION
    q_lines = ["# ❓ QUESTION", f"# {content['hook']}"]
    clips += typing_scene(q_lines, adaptive_char_delay(q_lines, voice_clips[0].duration))

    # BUG
    bug_lines = content["wrong_code"].split("\n")
    clips += typing_scene(bug_lines, adaptive_char_delay(bug_lines, voice_clips[1].duration))

    # EXPLANATION
    exp_lines = ["# ❌ WHY THIS FAILS"] + [
        f"# {s.strip()}." for s in content["explanation"].split(". ")
    ]
    clips += typing_scene(exp_lines, adaptive_char_delay(exp_lines, voice_clips[2].duration))

    # FIX
    fix_lines = ["# ✅ FIX"] + content["fixed_code"].split("\n")
    clips += typing_scene(fix_lines, adaptive_char_delay(fix_lines, voice_clips[3].duration))

    # CTA
    clips += typing_scene(["# 🔔 Subscribe for more Python tips"], BASE_CHAR_DELAY * 1.4)

    video = concatenate_videoclips(clips).with_fps(30)
    video = video.with_audio(pad_audio(voice, video.duration))

    if video.duration < 45:
        freeze = freeze_last_editor_frame(clips, 45 - video.duration)
        if freeze:
            video = concatenate_videoclips([video, freeze])

    if video.duration > 60:
        video = video.subclipped(0, 60)

    out = "videos/python_editor_FINAL_SYNCED.mp4"
    video.write_videofile(
        out,
        codec="libx264",
        audio=True,
        preset="ultrafast",
        threads=4
    )

    return out
