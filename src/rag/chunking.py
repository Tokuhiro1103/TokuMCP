"""Split Markdown documents into retrieval chunks along their headings.

Each `##` section becomes one chunk, so a chunk is one self-contained topic
instead of an arbitrary 700-character window. The text of every chunk starts
with its heading path ("Career History > Why He Changed Careers") so that a
chunk read on its own still says what it is about; this also gives the
embedding model the topic words.

Text before the first `##` (under the `#` title) is a chunk of its own.
A section longer than MAX_CHARS is split further at blank lines.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

MAX_CHARS = 1200

_HEADING = re.compile(r"^(#{1,3})\s+(.+?)\s*$")


@dataclass(frozen=True)
class Chunk:
    heading: str  # e.g. "Career History > Why He Changed Careers"
    text: str  # heading line + body, as stored in the index


def _split_long(body: str, max_chars: int) -> list[str]:
    if len(body) <= max_chars:
        return [body]
    parts: list[str] = []
    current = ""
    for paragraph in re.split(r"\n\s*\n", body):
        candidate = f"{current}\n\n{paragraph}" if current else paragraph
        if current and len(candidate) > max_chars:
            parts.append(current)
            current = paragraph
        else:
            current = candidate
    if current:
        parts.append(current)
    return parts


def chunk_markdown(text: str, max_chars: int = MAX_CHARS) -> list[Chunk]:
    title = ""
    sections: list[tuple[str, list[str]]] = [("", [])]  # (section heading, lines)
    for line in text.splitlines():
        match = _HEADING.match(line)
        if match and len(match.group(1)) == 1 and not title:
            title = match.group(2)
            continue
        if match and len(match.group(1)) == 2:
            sections.append((match.group(2), []))
            continue
        sections[-1][1].append(line)  # body text and ### sub-headings stay in the section

    chunks: list[Chunk] = []
    for section, lines in sections:
        body = "\n".join(lines).strip()
        if not body:
            continue
        heading = " > ".join(h for h in (title, section) if h)
        for part in _split_long(body, max_chars):
            chunks.append(Chunk(heading=heading, text=f"{heading}\n\n{part}" if heading else part))
    return chunks
