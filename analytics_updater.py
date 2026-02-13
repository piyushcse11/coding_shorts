import json

def mark_title_win(title):
    with open("title_stats.json", "r") as f:
        stats = json.load(f)

    if title in stats:
        stats[title]["wins"] += 1

    with open("title_stats.json", "w") as f:
        json.dump(stats, f, indent=2)
