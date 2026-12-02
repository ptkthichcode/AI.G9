<<<<<<< HEAD
"""Package TV2: RAG Tra cứu, Verbal Check & Guardrail."""
from .checkout_verifier import (generate_checkout_questions, grade_branch_a,
                                run_checkout)
from .guardrail import check_request, enforce_word_limit, is_cheating_request
from .rag_assistant import answer_lookup
from .verbal_check import generate_verbal_question, grade_verbal_answer

__all__ = [
    "answer_lookup", "run_checkout", "generate_checkout_questions", "grade_branch_a",
    "generate_verbal_question", "grade_verbal_answer",
    "check_request", "is_cheating_request", "enforce_word_limit",
=======
"""Package AI học tập: tra cứu tại chỗ (RAG + guardrail), chunking và check-out cuối ngày."""
from .checkout_verifier import generate_checkout_questions, public_questions, run_checkout
from .chunking import chunk_sections, chunk_text, clean_text
from .guardrail import check_request, validate_answer
from .rag_assistant import answer_lookup, clear_chunk_cache

__all__ = [
    "answer_lookup", "clear_chunk_cache",
    "run_checkout", "generate_checkout_questions", "public_questions",
    "chunk_text", "chunk_sections", "clean_text",
    "check_request", "validate_answer",
>>>>>>> 25a8a120a8cfda4297538aaf0aab9208d14cd51d
]
