from ai.tv1_parsing_quiz import draft_scanner
from core.constants import VIETNAMESE_CASE_RULE


def test_draft_scanner_interpolates_sentence_case_rule(monkeypatch):
    captured = {}

    def fake_call_llm_json(**kwargs):
        captured.update(kwargs)
        return '{"draft_analysis":[]}'

    monkeypatch.setattr(draft_scanner, "call_llm_json", fake_call_llm_json)

    draft_scanner.scan_draft_progress("Yêu cầu", "Bản nháp", provider="mock")

    assert VIETNAMESE_CASE_RULE in captured["system_prompt"]
    assert "{VIETNAMESE_CASE_RULE}" not in captured["system_prompt"]
