import re
from functools import lru_cache
from pathlib import Path


@lru_cache
def documents():
    return {p.name: p.read_text() for p in Path(__file__).with_name("knowledge").glob("*.md")}


def retrieve(message):
    words = set(re.findall(r"[a-z]+", message.lower()))
    ranked = sorted(
        documents().items(),
        key=lambda item: (-len(words & set(re.findall(r"[a-z]+", item[1].lower()))), item[0]),
    )
    return ranked[:3]
