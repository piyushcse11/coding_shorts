import json
import os
import re
import random

from content_generator import generate_content
from video_render import render_video
from seo import generate_seo
from title_tracker import choose_title
from uploader import upload_short
from thumbnail import generate_thumbnail


CALENDAR_FILE = "content_calendar_90_days.json"
USED_FILE = "used.json"


# -----------------------------
# Available Voices
# -----------------------------
VOICES = [
    "male_india",
    "female_india",
    "male_us",
    "female_us",
    "male_uk",
    "female_uk"
]


# -----------------------------
# Title Cleaner (Fix YouTube API Error)
# -----------------------------
def clean_title(title: str) -> str:
    title = str(title)

    title = title.replace("\n", " ").replace("\r", " ").replace("\t", " ")
    title = title.replace("`", "")

    title = re.sub(r"[^\x20-\x7E]", "", title)
    title = re.sub(r"\s+", " ", title).strip()
    title = title.strip(" -|:;")

    if len(title) > 95:
        title = title[:95].strip()

    return title


def run_daily():
    # ---------- Load calendar ----------
    with open(CALENDAR_FILE, "r", encoding="utf-8") as f:
        calendar = json.load(f)

    # ---------- Create used.json if missing ----------
    if not os.path.exists(USED_FILE):
        with open(USED_FILE, "w", encoding="utf-8") as f:
            json.dump([], f)

    # ---------- Load used days ----------
    with open(USED_FILE, "r", encoding="utf-8") as f:
        used_days = set(json.load(f))

    # ---------- Pick next calendar day ----------
    selected = None
    for entry in calendar:
        if entry["day"] not in used_days:
            selected = entry
            break

    if not selected:
        raise Exception("✅ All 90 calendar days have been posted!")

    print("✅ Selected Calendar Entry:")
    print(f"📅 Day: {selected['day']}")
    print(f"🎯 Topic: {selected['topic']}")
    print(f"🧠 Difficulty: {selected['difficulty']}")
    print(f"🎬 Hook: {selected['hook']}")

    # ---------- Pick random voice ----------
    voice_name = random.choice(VOICES)
    print(f"\n🎙 Random Voice Selected: {voice_name}")

    # ---------- Generate AI content ----------
    content = generate_content(
        selected["topic"],
        selected["hook"]
    )

    # attach voice info inside content
    content["voice_name"] = voice_name

    print("\n✅ Content Generated Successfully")
    print("HOOK:", content.get("hook"))

    # ---------- Render video ----------
    video_path = render_video(content)

    print("\n✅ Video Rendered Successfully")
    print("🎥 Video Path:", video_path)

    # ---------- SEO ----------
    title_variants, description, tags = generate_seo(content)

    # ---------- Choose title ----------
    title = choose_title(title_variants)

    # ---------- Fallback title ----------
    if not title or not str(title).strip():
        title = content.get("hook", "Python Tip")

    # ---------- Clean title ----------
    title = clean_title(title)

    if len(title) < 5:
        title = "Python Mistake Explained"

    print("\n✅ Final Title Selected:", title)

    # ---------- Thumbnail ----------
    thumb_path = generate_thumbnail(content["hook"])

    # ---------- Upload ----------
    upload_short(
        video_path,
        title,
        description,
        tags,
        thumbnail_path=thumb_path
    )

    # ---------- Mark day as used ----------
    used_days.add(selected["day"])
    with open(USED_FILE, "w", encoding="utf-8") as f:
        json.dump(sorted(list(used_days)), f, indent=2)

    print("\n✅ Uploaded successfully")
    print(f"📅 Day: {selected['day']}")
    print(f"🎯 Topic: {selected['topic']}")
    print(f"🧠 Difficulty: {selected['difficulty']}")
    print(f"📝 Title: {title}")
    print(f"🎙 Voice Used: {voice_name}")


if __name__ == "__main__":
    run_daily()



# import json
# import os

# from content_generator import generate_content
# from video_render import render_video

# # from seo import generate_seo
# # from title_tracker import choose_title
# # from uploader import upload_short
# # from thumbnail import generate_thumbnail


# CALENDAR_FILE = "content_calendar_90_days.json"
# USED_FILE = "used.json"


# def run_daily():
#     # ---------- Load calendar ----------
#     with open(CALENDAR_FILE, "r", encoding="utf-8") as f:
#         calendar = json.load(f)

#     # ---------- Create used.json if missing ----------
#     if not os.path.exists(USED_FILE):
#         with open(USED_FILE, "w", encoding="utf-8") as f:
#             json.dump([], f)

#     # ---------- Load used days ----------
#     with open(USED_FILE, "r", encoding="utf-8") as f:
#         used_days = set(json.load(f))

#     # ---------- Pick next calendar day ----------
#     selected = None
#     for entry in calendar:
#         if entry["day"] not in used_days:
#             selected = entry
#             break

#     if not selected:
#         raise Exception("✅ All 90 calendar days have been posted!")

#     print("✅ Selected Calendar Entry:")
#     print(f"📅 Day: {selected['day']}")
#     print(f"🎯 Topic: {selected['topic']}")
#     print(f"🧠 Difficulty: {selected['difficulty']}")
#     print(f"🎬 Hook: {selected['hook']}")

#     # ---------- Generate AI content ----------
#     content = generate_content(
#         selected["topic"],
#         selected["hook"]
#     )

#     print("\n✅ Content Generated Successfully")
#     print("HOOK:", content.get("hook"))

#     # ---------- Render video ----------
#     video_path = render_video(content)

#     print("\n✅ Video Rendered Successfully")
#     print("🎥 Video Path:", video_path)

#     # ---------- SEO (DISABLED FOR LOCAL TEST) ----------
#     # title_variants, description, tags = generate_seo(content)
#     # title = choose_title(title_variants)

#     # ---------- Thumbnail (DISABLED FOR LOCAL TEST) ----------
#     # thumb_path = generate_thumbnail(content["hook"])

#     # ---------- Upload (DISABLED FOR LOCAL TEST) ----------
#     # upload_short(
#     #     video_path,
#     #     title,
#     #     description,
#     #     tags,
#     #     thumbnail_path=thumb_path
#     # )

#     # ---------- Mark day as used (DISABLED FOR LOCAL TEST) ----------
#     # used_days.add(selected["day"])
#     # with open(USED_FILE, "w", encoding="utf-8") as f:
#     #     json.dump(sorted(list(used_days)), f, indent=2)

#     print("\n✅ Local test completed successfully (NO upload done)")


# if __name__ == "__main__":
#     run_daily()

