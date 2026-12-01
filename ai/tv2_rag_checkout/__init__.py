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
]
