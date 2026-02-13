import json
import os

TRACK_FILE = "title_stats.json"

def load_stats():
    if not os.path.exists(TRACK_FILE):
        return {}
    with open(TRACK_FILE, "r") as f:
        return json.load(f)

def save_stats(stats):
    with open(TRACK_FILE, "w") as f:
        json.dump(stats, f, indent=2)

def record_title_use(title):
    stats = load_stats()
    stats.setdefault(title, {"used": 0, "wins": 0})
    stats[title]["used"] += 1
    save_stats(stats)

def choose_title(title_variants):
    stats = load_stats()

    # Bias toward titles that performed well
    scored = []
    for t in title_variants:
        s = stats.get(t, {"used": 0, "wins": 0})
        score = (s["wins"] + 1) / (s["used"] + 1)
        scored.append((score, t))

    scored.sort(reverse=True)
    chosen = scored[0][1]
    record_title_use(chosen)
    return chosen
