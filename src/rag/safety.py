"""Find text that must not be published before it reaches the public index (stage 4).

The RAG documents are written from Toku's private notes, so the build stops if
anything below shows up in rag_documents/ or data/public/:

- contact details: email addresses, phone numbers (same patterns as the response filter)
- strings that look like API keys or tokens
- words for topics that are never published (visa status, money, health,
  relationships, plans to move back to Japan)
- extra words listed one per line in `safety_words.local.txt` (git-ignored), for
  names that must not be published but also must not be written into this
  public repository, such as client or product names

A finding means "a person must look at this", not "this is certainly a leak":
reword the sentence or, if it is fine, adjust the word list.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

from src.config import BASE_DIR
from src.security.filters import _EMAIL, _PHONE_CANDIDATE

LOCAL_WORDS_FILE = BASE_DIR / "safety_words.local.txt"

# Topics Toku decided never to publish (2026-12-05): life, health, relationships,
# money, plans to return to Japan. Hobbies are fine.
BLOCKED_WORDS = [
    # visa / residency
    "visa", "subclass 485", "485 visa", "permanent residency", "在留資格", "ビザ",
    # money
    "salary", "income", "hourly rate", "day rate", "savings", "年収", "月収", "時給", "単価", "貯金", "給料",
    # contact / location
    "home address", "street address", "phone number", "住所", "電話番号",
    # relationships / health
    "girlfriend", "boyfriend", "partner's", "恋人", "彼女", "彼氏",
    "mental health", "illness", "diagnosis", "病気", "体調",
    # return-to-Japan plan
    "return to japan", "move back to japan", "moving back to japan", "帰国",
]

_SECRET_LIKE = re.compile(
    r"sk-ant-[A-Za-z0-9_-]{8,}"  # Anthropic
    r"|sk-[A-Za-z0-9]{20,}"  # OpenAI style
    r"|AKIA[0-9A-Z]{16}"  # AWS access key ID
    r"|gh[pousr]_[A-Za-z0-9]{20,}"  # GitHub tokens
    r"|AIza[0-9A-Za-z_-]{30,}"  # Google API key
)
# Any long random-looking string. Checked with URLs removed, because a long
# repository path such as github.com/<user>/<long_repo_name> looks the same.
_LONG_TOKEN = re.compile(r"\b[A-Za-z0-9+/_-]{40,}\b")
_URL = re.compile(r"https?://\S+")


@dataclass(frozen=True)
class Finding:
    path: str
    line: int
    kind: str  # "email" | "phone" | "secret" | "word"
    text: str


def load_words() -> list[str]:
    words = list(BLOCKED_WORDS)
    if LOCAL_WORDS_FILE.exists():
        for raw in LOCAL_WORDS_FILE.read_text(encoding="utf-8").splitlines():
            word = raw.strip()
            if word and not word.startswith("#"):
                words.append(word)
    return words


def _word_pattern(word: str) -> re.Pattern[str]:
    # ASCII words must stand alone ("visa" is not in "visualise"); Japanese has no spaces.
    if word.isascii():
        return re.compile(r"(?<![A-Za-z0-9])" + re.escape(word) + r"(?![A-Za-z0-9])", re.IGNORECASE)
    return re.compile(re.escape(word))


def scan_text(text: str, path: str, words: list[str]) -> list[Finding]:
    patterns = [(w, _word_pattern(w)) for w in words]
    findings = []
    for number, line in enumerate(text.splitlines(), start=1):
        for m in _EMAIL.finditer(line):
            findings.append(Finding(path, number, "email", m.group(0)))
        for m in _PHONE_CANDIDATE.finditer(line):
            if 9 <= sum(ch.isdigit() for ch in m.group(0)) <= 13:
                findings.append(Finding(path, number, "phone", m.group(0)))
        for m in _SECRET_LIKE.finditer(line):
            findings.append(Finding(path, number, "secret", m.group(0)[:12] + "..."))
        for m in _LONG_TOKEN.finditer(_URL.sub(" ", line)):
            findings.append(Finding(path, number, "secret", m.group(0)[:12] + "..."))
        for word, pattern in patterns:
            if pattern.search(line):
                findings.append(Finding(path, number, "word", word))
    return findings


def published_files() -> list[Path]:
    """Everything that ends up in the public index or the tools' answers."""
    return sorted((BASE_DIR / "rag_documents").rglob("*.md")) + sorted((BASE_DIR / "data" / "public").glob("*.json"))


def scan_published_files() -> list[Finding]:
    words = load_words()
    findings = []
    for path in published_files():
        rel = path.relative_to(BASE_DIR).as_posix()
        findings += scan_text(path.read_text(encoding="utf-8"), rel, words)
    return findings
