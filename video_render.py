from moviepy import (
    ImageClip,
    concatenate_videoclips,
    AudioFileClip,
    concatenate_audioclips
)
from moviepy.audio.AudioClip import AudioClip
from PIL import Image, ImageDraw, ImageFont
import numpy as np
import os, textwrap, re, platform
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
LINE_PAUSE = 0.35

TARGET_SHORT_DURATION = 28  # 🔥 EXACT SHORTS LENGTH
MIN_CHAR_DELAY = 0.018     # fastest typing allowed
MAX_CHAR_DELAY = 0.08      # slowest typing allowed

# ================= FONT (MAC + WINDOWS SAFE) =================
def load_font(size, mono=False):
    font_paths = []

    system = platform.system()

    # ---------------- Mac ----------------
    if system == "Darwin":
        if mono:
            font_paths = [
                "/System/Library/Fonts/Menlo.ttc",
                "/System/Library/Fonts/Courier New.ttf",
            ]
        else:
            font_paths = [
                "/System/Library/Fonts/SFNS.ttf",
                "/Library/Fonts/Arial.ttf",
            ]

    # ---------------- Windows ----------------
    elif system == "Windows":
        if mono:
            font_paths = [
                "C:/Windows/Fonts/consola.ttf",
                "C:/Windows/Fonts/cour.ttf",
            ]
        else:
            font_paths = [
                "C:/Windows/Fonts/arial.ttf",
                "C:/Windows/Fonts/calibri.ttf",
            ]

    # ---------------- Linux ----------------
    else:
        if mono:
            font_paths = [
                "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
                "/usr/share/fonts/truetype/liberation/LiberationMono-Regular.ttf",
                "/usr/share/fonts/truetype/ubuntu/UbuntuMono-R.ttf",
            ]
        else:
            font_paths = [
                "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
                "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
                "/usr/share/fonts/truetype/ubuntu/Ubuntu-R.ttf",
            ]

    # ---------------- Load First Working ----------------
    for path in font_paths:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)

    # ---------------- Final fallback ----------------
    print("⚠️ WARNING: No system font found. Using PIL default font.")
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


# ================= CLIP (MOVIEPY SAFE) =================
def clip(img, dur):
    c = ImageClip(np.array(img))
    if hasattr(c, "with_duration"):
        return c.with_duration(dur)
    return c.set_duration(dur)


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

    return clip(img, 2.2)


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


# ================= COUNT CHARACTERS =================
def count_total_chars(lines):
    total = 0
    for raw in lines:
        for line in normalize_line(raw):
            total += len(line)
    return total


# ================= AUTO SPEED CALC =================
def calculate_typing_speed(all_lines, voice_duration, title_duration=2.2):
    available_time = TARGET_SHORT_DURATION - voice_duration - title_duration

    if available_time < 5:
        available_time = 5

    total_chars = count_total_chars(all_lines)

    if total_chars == 0:
        return BASE_CHAR_DELAY

    delay = available_time / total_chars
    delay = max(min(delay, MAX_CHAR_DELAY), MIN_CHAR_DELAY)

    return delay


# ================= TYPING =================
def typing_scene(lines, char_delay, doc_lines):
    clips = []

    for raw in lines:
        for line in normalize_line(raw):
            current = ""

            for ch in line:
                current += ch
                img = editor_base()
                d = ImageDraw.Draw(img)

                full_doc = doc_lines + [current]
                visible = full_doc[-MAX_LINES:]
                start_line_no = len(full_doc) - len(visible)

                y = EDITOR_Y + HEADER_H + PADDING

                for i, l in enumerate(visible):
                    is_active = (i == len(visible) - 1)

                    if is_active:
                        d.rectangle(
                            [
                                (EDITOR_X + GUTTER_W - 10, y - 6),
                                (EDITOR_X + EDITOR_W - 20, y + LINE_H - 6)
                            ],
                            fill=HIGHLIGHT_BG
                        )

                    d.text(
                        (EDITOR_X + 22, y),
                        str(start_line_no + i + 1).rjust(2),
                        fill=MUTED,
                        font=FONT
                    )

                    draw_code(
                        d,
                        EDITOR_X + GUTTER_W,
                        y,
                        l + ("|" if is_active else "")
                    )
                    y += LINE_H

                clips.append(clip(img, char_delay))

            doc_lines.append(line)
            clips.append(clip(img, LINE_PAUSE))

    return clips, doc_lines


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


# ================= FREEZE (MOVIEPY SAFE) =================
def freeze_last_editor_frame(clips, duration):
    for c in reversed(clips):
        if isinstance(c, ImageClip):
            if hasattr(c, "with_duration"):
                return c.with_duration(duration)
            return c.set_duration(duration)
    return None


# ================= FINAL =================
def render_video(content):
    os.makedirs("videos", exist_ok=True)

    # 🔥 Get voice from content
    voice_name = content.get("voice_name", None)

    voice_texts = [
        content["hook"],
        "Here is the bug.",
        content["explanation"],
        "Here is the correct fix."
    ]

    # 🔥 Generate voice with selected voice
    voice_clips = []
    for i, t in enumerate(voice_texts):
        audio_path = generate_voice(
            t,
            output=f"assets/voice_{i}.wav",
            voice_name=voice_name
        )
        voice_clips.append(AudioFileClip(audio_path))

    voice = concatenate_audioclips(voice_clips)

    clips = [title_scene(content["hook"])]

    doc_lines = []

    q_lines = ["# ❓ QUESTION", f"# {content['hook']}"]
    bug_lines = content["wrong_code"].split("\n")
    exp_lines = ["# ❌ WHY THIS FAILS"] + [
        f"# {s.strip()}." for s in content["explanation"].split(". ")
    ]
    fix_lines = ["# ✅ FIX"] + content["fixed_code"].split("\n")
    cta_lines = ["# 🔔 Subscribe for more Python tips"]

    all_lines = q_lines + bug_lines + exp_lines + fix_lines + cta_lines

    typing_delay = calculate_typing_speed(all_lines, voice.duration)

    c, doc_lines = typing_scene(q_lines, typing_delay, doc_lines)
    clips += c

    c, doc_lines = typing_scene(bug_lines, typing_delay, doc_lines)
    clips += c

    c, doc_lines = typing_scene(exp_lines, typing_delay, doc_lines)
    clips += c

    c, doc_lines = typing_scene(fix_lines, typing_delay, doc_lines)
    clips += c

    c, doc_lines = typing_scene(cta_lines, typing_delay * 1.2, doc_lines)
    clips += c

    video = concatenate_videoclips(clips)

    if hasattr(video, "with_fps"):
        video = video.with_fps(30)
    else:
        video = video.set_fps(30)

    video = video.with_audio(pad_audio(voice, video.duration))

    if video.duration < TARGET_SHORT_DURATION:
        freeze = freeze_last_editor_frame(clips, TARGET_SHORT_DURATION - video.duration)
        if freeze:
            video = concatenate_videoclips([video, freeze])

    if video.duration > TARGET_SHORT_DURATION:
        video = video.subclipped(0, TARGET_SHORT_DURATION)

    out = "videos/python_short_28sec.mp4"

    video.write_videofile(
        out,
        codec="libx264",
        audio=True,
        preset="ultrafast",
        threads=4
    )

    return out
