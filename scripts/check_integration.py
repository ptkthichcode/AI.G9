"""Offline integration checks for the AI1/AI2/backend/frontend boundaries."""

import ast
import datetime
import importlib
import json
import pathlib
import py_compile
import re
import sys
from unittest.mock import patch


ROOT = pathlib.Path(__file__).resolve().parents[1]
EXCLUDED_DIRS = {".git", ".venv", "__pycache__", ".pytest_cache"}
LOCAL_ROOTS = {"ai", "backend", "core", "frontend", "scripts"}
IMPORT_TO_PACKAGE = {
    "bson": "pymongo",
    "docx": "python-docx",
    "dotenv": "python-dotenv",
    "google": "google-genai",
    "multipart": "python-multipart",
    "streamlit_cookies_controller": "streamlit-cookies-controller",
}


def _python_files():
    return [
        path for path in ROOT.rglob("*.py")
        if not any(part in EXCLUDED_DIRS for part in path.parts)
    ]


def _import_name(path):
    relative = path.relative_to(ROOT).with_suffix("")
    parts = list(relative.parts)
    if parts[-1] == "__init__":
        parts.pop()
    return ".".join(parts)


def _check_compile():
    failures = []
    files = _python_files()
    for path in files:
        try:
            py_compile.compile(str(path), doraise=True)
        except Exception as error:
            failures.append(f"{path.relative_to(ROOT)}: {error}")
    return not failures, f"{len(files)} files compiled" if not failures else "; ".join(failures)


def _check_imports():
    modules = []
    for path in _python_files():
        name = _import_name(path)
        if "scripts" in path.relative_to(ROOT).parts:
            continue
        if not name or name.endswith(".tests") or ".tests." in name:
            continue
        if name == "frontend.app":
            continue
        if name not in modules:
            modules.append(name)

    failures = []
    for name in modules:
        try:
            importlib.import_module(name)
        except Exception as error:
            failures.append(f"{name}: {type(error).__name__}: {error}")
    return not failures, (
        f"{len(modules)} modules imported; frontend.app skipped (Streamlit script runtime)"
        if not failures
        else "; ".join(failures)
    )


def _requirements(path, visited=None):
    visited = visited or set()
    path = path.resolve()
    if path in visited or not path.is_file():
        return set()
    visited.add(path)
    packages = set()
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.split("#", 1)[0].strip()
        if not line:
            continue
        if line.startswith(("-r ", "--requirement ")):
            include = line.split(maxsplit=1)[1]
            packages.update(_requirements(path.parent / include, visited))
            continue
        match = re.match(r"^([A-Za-z0-9][A-Za-z0-9_.-]*)", line)
        if match:
            packages.add(re.sub(r"[-_.]+", "-", match.group(1)).lower())
    return packages


def _check_declared_imports():
    declared = _requirements(ROOT / "requirements.txt")
    declared.update(_requirements(ROOT / "frontend/requirements.txt"))
    external = set()
    stdlib = set(getattr(sys, "stdlib_module_names", ()))
    for path in _python_files():
        if "scripts" in path.relative_to(ROOT).parts:
            continue
        try:
            tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        except SyntaxError:
            continue
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                names = [alias.name.split(".", 1)[0] for alias in node.names]
            elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
                names = [node.module.split(".", 1)[0]]
            else:
                continue
            for name in names:
                if name in LOCAL_ROOTS or name in stdlib:
                    continue
                external.add(IMPORT_TO_PACKAGE.get(name, name))
    missing = sorted(external - declared)
    if missing:
        return False, "requirements missing: " + ", ".join(missing)
    return True, f"{len(external)} third-party imports covered"


def _check_pipeline():
    from ai.tv1_parsing_quiz import knowledge_map, quiz_generator
    from ai.tv2_rag_checkout import checkout_verifier, rag_assistant
    from core import pipeline
    from core.feasibility import calculate_feasibility
    from core.schedule_logic import build_schedule, current_study_datetime, current_study_date
    from frontend.checkout_logic import build_system_state

    document_map = {
        "sections": [{
            "id": "SEC_01",
            "title": "Mô hình học máy",
            "pages": "1",
            "difficulty": "EASY",
            "minutes": 30,
            "key_points": ["Khái niệm", "Dữ liệu", "Dự đoán"],
        }]
    }
    quiz_result = {"quiz": []}
    grade_result = {"score": 8, "feedback": "Nêu đúng ý chính."}
    source_text = (
        "Mô hình học máy là một phương pháp cho phép máy tính học các mẫu từ dữ liệu "
        "và tạo dự đoán cho những trường hợp mới."
    )

    with (
        patch.object(knowledge_map, "call_llm_json", return_value=json.dumps(document_map)),
        patch.object(quiz_generator, "call_llm_json", return_value=json.dumps(quiz_result)),
        patch.object(rag_assistant, "ask_llm", return_value="Mô hình học máy học các mẫu từ dữ liệu."),
        patch.object(checkout_verifier, "ask_json", return_value=grade_result),
    ):
        parsed = pipeline.parse_text("Mẫu", source_text)
        if parsed.get("error") or not parsed.get("sections"):
            raise AssertionError(f"parse_text failed: {parsed}")
        source_section = parsed["sections"][0]
        frontend_sections = [{
            **source_section,
            "duration": source_section["minutes"],
            "deducted": source_section["passed"],
        }]
        plan_now = current_study_datetime()
        deadline = plan_now + datetime.timedelta(hours=23)
        feasibility = calculate_feasibility(frontend_sections, deadline, daily_minutes=90)
        schedule = build_schedule(
            frontend_sections,
            feasibility["default_selected_tier"],
            daily_budget_minutes=90,
        )
        if not schedule or schedule[0]["section_id"] != source_section["id"]:
            raise AssertionError("schedule section_id did not match the parsed section")

        assistant = pipeline.ask_assistant("Mô hình học máy là gì?", parsed["sections"])
        if assistant.get("error") or assistant.get("source_pages") != "1":
            raise AssertionError(f"assistant source mapping failed: {assistant}")
        checkout = pipeline.checkout_grade(
            "A",
            question="Mô hình học máy là gì?",
            reference_answer=source_text,
            student_answer="Đó là phương pháp học mẫu từ dữ liệu để dự đoán.",
        )
        if checkout.get("error") or checkout.get("passed") is not True:
            raise AssertionError(f"checkout failed: {checkout}")

        schedule[0]["verification_question"] = "Mô hình học máy là gì?"
        session = {
            "sections": frontend_sections,
            "schedule": schedule,
            "checkout_task_id": schedule[0]["id"],
            "target_tier": feasibility["default_selected_tier"],
            "deadline_date": deadline.date(),
            "deadline_time": deadline.time().replace(microsecond=0),
            "daily_time_budget_minutes": 90,
            "document_title": "Mẫu",
            "study_branch": "theory",
            "study_status": "continue",
            "start_date": current_study_date(plan_now),
        }
        state = build_system_state(session)
        expected = {
            "plan_status", "start_date", "days_until_start",
            "document_title", "branch", "input_state", "sections",
            "feasibility_gate", "daily_schedule_and_checkout",
        }
        if set(state) != expected or state["sections"][0]["id"] != "SEC_01":
            raise AssertionError(f"system state schema mismatch: {state}")
        if state["feasibility_gate"]["remaining_required_minutes"] != 30:
            raise AssertionError("feasibility minutes did not match AI1 minutes")
        if state["daily_schedule_and_checkout"]["verification_question"] != "Mô hình học máy là gì?":
            raise AssertionError("checkout question did not reach system state")

    return True, "parse_text -> feasibility -> schedule -> assistant -> checkout -> system state"


def main():
    sys.path.insert(0, str(ROOT))
    checks = [
        ("py_compile", _check_compile),
        ("module imports", _check_imports),
        ("AST requirements", _check_declared_imports),
        ("offline end-to-end", _check_pipeline),
    ]
    results = []
    for name, check in checks:
        try:
            passed, detail = check()
        except Exception as error:
            passed, detail = False, f"{type(error).__name__}: {error}"
        results.append((name, passed, detail))

    widths = (max(5, max(len(row[0]) for row in results)), 6)
    print(f"{'check'.ljust(widths[0])} | {'result'.ljust(widths[1])} | detail")
    print(f"{'-' * widths[0]}-+-{'-' * widths[1]}-+-{'-' * 60}")
    for name, passed, detail in results:
        print(f"{name.ljust(widths[0])} | {('PASS' if passed else 'FAIL').ljust(widths[1])} | {detail}")
    raise SystemExit(0 if all(row[1] for row in results) else 1)


if __name__ == "__main__":
    main()
