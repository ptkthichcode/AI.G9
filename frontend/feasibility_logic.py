"""Compatibility exports for the shared core feasibility implementation."""

from core.feasibility import (
    MATRIX_LABELS,
    TIER_PREFIXES,
    calculate_feasibility,
    normalize_selected_tier,
    tier_key_for_selection,
)

__all__ = [
    "MATRIX_LABELS",
    "TIER_PREFIXES",
    "calculate_feasibility",
    "normalize_selected_tier",
    "tier_key_for_selection",
]
