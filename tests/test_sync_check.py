from scripts.check_portfolio_sync import _expand, _norm, _org_key, compare


def test_tech_names_are_normalised():
    assert _norm("NEXT_JS") == _norm("Next.js") == "nextjs"
    assert _norm("TAILWIND") == _norm("Tailwind CSS")
    assert _norm("NODE") == _norm("Node.js")
    assert _norm("C#") == "c#"


def test_grouped_tech_is_expanded():
    assert _expand("AWS (ECS, ALB, SQS)") == ["AWS", "ECS", "ALB", "SQS"]
    assert _expand("Python") == ["Python"]


def test_org_names_match_across_spellings():
    assert _org_key("QUEENSLAND UNIVERSITY OF TECHNOLOGY(QUT)") == _org_key("Queensland University of Technology (QUT)")


def test_missing_project_is_an_error_and_tech_gap_is_a_note():
    portfolio = {"a": {"title": "A", "tech": ["REACT"]}, "b": {"title": "B", "tech": []}}
    mcp = {"a": {"title": "A (longer name)", "tech": ["React", "Docker"]}}
    errors, notes = compare(portfolio, mcp)
    assert errors == ["b: only in the portfolio"]
    assert len(notes) == 1 and "Docker" in notes[0]
