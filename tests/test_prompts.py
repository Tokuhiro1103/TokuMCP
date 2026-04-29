from src.prompts.summarize import register_prompts_summarize


def test_prompt_module_importable() -> None:
    assert callable(register_prompts_summarize)
