import ast
import re
from pathlib import Path


APP_PATH = Path(__file__).parents[1] / "app.py"


def _palettes():
    tree = ast.parse(APP_PATH.read_text(encoding="utf-8"))
    assignment = next(
        node for node in tree.body
        if isinstance(node, ast.Assign)
        and any(isinstance(target, ast.Name) and target.id == "THEME_PALETTES"
                for target in node.targets)
    )
    return ast.literal_eval(assignment.value)


def _rgb(value):
    value = value.lstrip("#")
    return tuple(int(value[index:index + 2], 16) / 255 for index in (0, 2, 4))


def _luminance(rgb):
    channels = []
    for channel in rgb:
        channels.append(
            channel / 12.92 if channel <= 0.03928
            else ((channel + 0.055) / 1.055) ** 2.4
        )
    return 0.2126 * channels[0] + 0.7152 * channels[1] + 0.0722 * channels[2]


def _contrast(foreground, background):
    first = _luminance(_rgb(foreground))
    second = _luminance(_rgb(background))
    return (max(first, second) + 0.05) / (min(first, second) + 0.05)


def test_all_css_theme_variables_exist_in_both_palettes():
    css = APP_PATH.read_text(encoding="utf-8")
    variables = set(re.findall(r"var\(--([a-z0-9-]+)\)", css))
    variables -= {"font-sans", "font-mono"}
    palettes = _palettes()
    for variable in variables:
        assert variable in palettes["light"], variable
        assert variable in palettes["dark"], variable


def test_theme_text_pairs_meet_contrast_requirements():
    pairs = (
        ("text", "surface"),
        ("text-muted", "surface"),
        ("on-accent", "accent"),
        ("success", "success-soft"),
        ("info", "info-soft"),
        ("warning", "warning-soft"),
        ("danger", "danger-soft"),
        ("accent-strong", "accent-soft"),
        ("disabled-text", "disabled-bg"),
    )
    for mode, palette in _palettes().items():
        for foreground, background in pairs:
            ratio = _contrast(palette[foreground], palette[background])
            assert ratio >= 4.5, f"{mode}: {foreground} on {background} = {ratio:.2f}"


def test_provider_switcher_exposes_gemini_and_chatgpt():
    source = APP_PATH.read_text(encoding="utf-8")
    assert '"gemini": "Gemini Free"' in source
    assert '"openai": "ChatGPT"' in source
    assert 'key="llm_provider"' in source


def test_date_input_calendar_popup_uses_theme_surface_and_text_tokens():
    source = APP_PATH.read_text(encoding="utf-8")
    assert '[data-testid="stDateInputCalendar"]' in source
    assert '[data-testid="stDateInputHeaderPickerPopover"]' in source
    assert '.react-aria-CalendarCell' in source
    assert 'background-color: var(--surface) !important;' in source
    assert 'color: var(--text) !important;' in source
