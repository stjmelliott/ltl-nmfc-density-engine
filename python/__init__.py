"""Strong Tower Consulting LTL NMFC Density Engine (Python 3, zero dependencies)."""

from .ltl_density import (
    DOCKET_2025_13_SCALE,
    NMFC_18_BRACKETS,
    PRESETS,
    UNIT_TYPES,
    calculate_ltl_density,
    compare_density_scales,
    compute_linear_feet_for_row,
    format_spec_sheet,
    lookup_class_18,
    lookup_class_2025,
    round2,
    round_int,
)

__all__ = [
    "NMFC_18_BRACKETS",
    "DOCKET_2025_13_SCALE",
    "UNIT_TYPES",
    "PRESETS",
    "round2",
    "round_int",
    "lookup_class_18",
    "lookup_class_2025",
    "compare_density_scales",
    "compute_linear_feet_for_row",
    "calculate_ltl_density",
    "format_spec_sheet",
]
