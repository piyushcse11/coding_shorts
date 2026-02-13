import random
import re


TITLE_PREFIXES = [
    "Python Mistake That Breaks Code",
    "This Python Bug Wastes Hours",
    "Most Python Developers Miss This",
    "This Looks Correct But Its Wrong",
    "Python Didnt Warn You About This",
    "This Python Output Makes No Sense",
    "This Python Interview Trap Is Brutal",
    "This Python Line Will Fool You",
    "Python Beginners Always Do This Wrong",
    "This Python Bug Happens In Production"
]


def clean_text(text: str) -> str:
    text = str(text)

    # remove newlines/tabs
    text = text.replace("\n", " ").replace("\r", " ").replace("\t", " ")

    # remove backticks
    text = text.replace("`", "")

    # remove non-ascii chars (emoji etc.)
    text = re.sub(r"[^\x20-\x7E]", "", text)

    # remove multiple spaces
    text = re.sub(r"\s+", " ", text).strip()

    return text


def unique_preserve_order(items):
    seen = set()
    result = []
    for x in items:
        if x not in seen:
            result.append(x)
            seen.add(x)
    return result


def generate_title_variants(hook, n=5):
    hook = clean_text(hook)

    # keep hook short for title
    hook = hook[:60]

    prefixes = random.sample(TITLE_PREFIXES, k=min(n, len(TITLE_PREFIXES)))

    variants = []
    for i in range(min(n, len(prefixes))):
        title = f"{prefixes[i]} | {hook}"
        title = clean_text(title)

        # safe title length
        title = title[:95].strip()

        variants.append(title)

    return unique_preserve_order(variants)


def generate_seo(content):
    hook = clean_text(content.get("hook", "Python Bug Explained"))
    cta = clean_text(content.get("cta", "Follow for more Python tips!"))

    title_variants = generate_title_variants(hook, n=5)

    description = (
        f"{hook}\n\n"
        "In this short Python tutorial:\n"
        "- Common mistake\n"
        "- Why it happens\n"
        "- Correct fix\n\n"
        f"{cta}\n\n"
        "Subscribe to OopsPython for daily Python fixes.\n\n"
        "#python #pythonshorts #coding #programming"
    )

    tags = [
        "python",
        "python shorts",
        "python tutorial",
        "python mistakes",
        "python bug",
        "coding tips",
        "programming",
        "learn python",
        "oopspython"
    ]

    return title_variants, description, tags
