from src.rag.chunking import chunk_markdown


def test_each_h2_section_becomes_a_chunk_with_its_heading_path():
    md = "# Career\n\nIntro line.\n\n## Why\n\nBecause.\n\n## Now\n\nAI engineer.\n"
    chunks = chunk_markdown(md)
    assert [c.heading for c in chunks] == ["Career", "Career > Why", "Career > Now"]
    assert chunks[1].text == "Career > Why\n\nBecause."


def test_empty_sections_are_skipped():
    md = "# Title\n\n## Empty\n\n## Filled\n\nText.\n"
    assert [c.heading for c in chunk_markdown(md)] == ["Title > Filled"]


def test_h3_stays_inside_its_h2_section():
    md = "# T\n\n## Skills\n\n### Frontend\n\nReact.\n"
    (chunk,) = chunk_markdown(md)
    assert chunk.heading == "T > Skills"
    assert "### Frontend" in chunk.text and "React." in chunk.text


def test_long_section_is_split_at_blank_lines_and_keeps_heading():
    paragraphs = ["A" * 50, "B" * 50, "C" * 50]
    md = "# T\n\n## Long\n\n" + "\n\n".join(paragraphs)
    chunks = chunk_markdown(md, max_chars=110)
    assert len(chunks) == 2
    assert all(c.text.startswith("T > Long\n\n") for c in chunks)
    assert "C" * 50 in chunks[1].text


def test_document_without_headings_is_one_chunk():
    (chunk,) = chunk_markdown("Just text.")
    assert chunk.heading == "" and chunk.text == "Just text."
