#!/usr/bin/env python3
"""
ltl-nmfc-density-engine (Python 3, zero dependencies)

Multi-handling-unit LTL freight density (PCF), cubic volume, pallet tare
handling, stackable vs. 96-inch non-stackable vertical-cube carrier tariff
preview, linear-foot estimation & 12+ ft Linear Foot Rule (LFR) detection,
dual NMFC lookup (full 18-class standard scale + July 2025 NMFTA Docket
2025-1 13-subprovision density modernization scale with shift delta flags),
and W&I +2 inch laser-dimensioner overhang surcharge risk audit.

Authored by Scott Elliott, Strong Tower Consulting, LLC (Forest City, Iowa).
Canonical reference: https://strongtoweronline.com/calculators/ltl-freight-class-density-and-nmfc-calculator
License: MIT
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path
from typing import Any

NMFC_18_BRACKETS: tuple[dict[str, Any], ...] = (
    {"minPcf": 50, "maxPcf": None, "label": "50.0+ PCF", "cls18": 50, "rateFactor": 1.00, "profile": "Clean steel, nuts/bolts, dense metal castings"},
    {"minPcf": 35, "maxPcf": 50, "label": "35.0 to <50.0 PCF", "cls18": 55, "rateFactor": 1.09, "profile": "Bricks, cement, hardwood flooring, heavy wire"},
    {"minPcf": 30, "maxPcf": 35, "label": "30.0 to <35.0 PCF", "cls18": 60, "rateFactor": 1.18, "profile": "Auto parts, bottled beverages, machined steel"},
    {"minPcf": 22.5, "maxPcf": 30, "label": "22.5 to <30.0 PCF", "cls18": 65, "rateFactor": 1.28, "profile": "Boxed car accessories, canned goods, tools"},
    {"minPcf": 15, "maxPcf": 22.5, "label": "15.0 to <22.5 PCF", "cls18": 70, "rateFactor": 1.40, "profile": "Food products, industrial machinery, pumps"},
    {"minPcf": 13.5, "maxPcf": 15, "label": "13.5 to <15.0 PCF", "cls18": 77.5, "rateFactor": 1.56, "profile": "Tires, bathroom fixtures, boxed equipment"},
    {"minPcf": 12, "maxPcf": 13.5, "label": "12.0 to <13.5 PCF", "cls18": 85, "rateFactor": 1.72, "profile": "Crated machinery, boxed electronics, transmissions"},
    {"minPcf": 10.5, "maxPcf": 12, "label": "10.5 to <12.0 PCF", "cls18": 92.5, "rateFactor": 1.92, "profile": "Computers, monitors, boxed consumer appliances"},
    {"minPcf": 9, "maxPcf": 10.5, "label": "9.0 to <10.5 PCF", "cls18": 100, "rateFactor": 2.15, "profile": "Boat covers, boxed retail cases (10-<12=92.5, 8-<10=100 in 2025-1)"},
    {"minPcf": 8, "maxPcf": 9, "label": "8.0 to <9.0 PCF", "cls18": 110, "rateFactor": 2.38, "profile": "Cabinets, framed artwork, boxed displays"},
    {"minPcf": 7, "maxPcf": 8, "label": "7.0 to <8.0 PCF", "cls18": 125, "rateFactor": 2.68, "profile": "Small household appliances, vending machines"},
    {"minPcf": 6, "maxPcf": 7, "label": "6.0 to <7.0 PCF", "cls18": 150, "rateFactor": 3.05, "profile": "Assembled sheet metal, light furniture frames"},
    {"minPcf": 5, "maxPcf": 6, "label": "5.0 to <6.0 PCF", "cls18": 175, "rateFactor": 3.45, "profile": "Clothing, stuffed furniture, plastic totes"},
    {"minPcf": 4, "maxPcf": 5, "label": "4.0 to <5.0 PCF", "cls18": 200, "rateFactor": 3.92, "profile": "Packaged mattresses, aluminum tables, HVAC ducts"},
    {"minPcf": 3, "maxPcf": 4, "label": "3.0 to <4.0 PCF", "cls18": 250, "rateFactor": 4.65, "profile": "Bamboo furniture, bulky plastic bins, foam rolls"},
    {"minPcf": 2, "maxPcf": 3, "label": "2.0 to <3.0 PCF", "cls18": 300, "rateFactor": 5.55, "profile": "Wood cabinets, bulky e-commerce cartons"},
    {"minPcf": 1, "maxPcf": 2, "label": "1.0 to <2.0 PCF", "cls18": 400, "rateFactor": 6.80, "profile": "Deer antlers, lightweight molded plastics"},
    {"minPcf": 0, "maxPcf": 1, "label": "Under 1.0 PCF", "cls18": 500, "rateFactor": 8.40, "profile": "Ping-pong balls, lightweight insulation, ultra-light foam"},
)

DOCKET_2025_13_SCALE: tuple[dict[str, Any], ...] = (
    {"minPcf": 50, "maxPcf": None, "cls": 50, "sub": "Sub 13 (50+ PCF)"},
    {"minPcf": 35, "maxPcf": 50, "cls": 55, "sub": "Sub 12 (35 to <50 PCF)"},
    {"minPcf": 30, "maxPcf": 35, "cls": 60, "sub": "Sub 11 (30 to <35 PCF)"},
    {"minPcf": 22.5, "maxPcf": 30, "cls": 65, "sub": "Sub 10 (22.5 to <30 PCF)"},
    {"minPcf": 15, "maxPcf": 22.5, "cls": 70, "sub": "Sub 9 (15 to <22.5 PCF)"},
    {"minPcf": 12, "maxPcf": 15, "cls": 85, "sub": "Sub 8 (12 to <15 PCF)"},
    {"minPcf": 10, "maxPcf": 12, "cls": 92.5, "sub": "Sub 7 (10 to <12 PCF)"},
    {"minPcf": 8, "maxPcf": 10, "cls": 100, "sub": "Sub 6 (8 to <10 PCF)"},
    {"minPcf": 6, "maxPcf": 8, "cls": 125, "sub": "Sub 5 (6 to <8 PCF)"},
    {"minPcf": 4, "maxPcf": 6, "cls": 175, "sub": "Sub 4 (4 to <6 PCF)"},
    {"minPcf": 2, "maxPcf": 4, "cls": 250, "sub": "Sub 3 (2 to <4 PCF)"},
    {"minPcf": 1, "maxPcf": 2, "cls": 300, "sub": "Sub 2 (1 to <2 PCF)"},
    {"minPcf": 0, "maxPcf": 1, "cls": 400, "sub": "Sub 1 (<1 PCF)"},
)

UNIT_TYPES: tuple[dict[str, Any], ...] = (
    {"value": "pallet", "label": "Pallet / Skid", "isPallet": True},
    {"value": "crate", "label": "Wood Crate", "isPallet": True},
    {"value": "drum", "label": "Drum / IBC", "isPallet": True},
    {"value": "carton", "label": "Carton / Box", "isPallet": False},
    {"value": "bundle", "label": "Roll / Bundle", "isPallet": False},
)

PRESETS: dict[str, dict[str, Any]] = {
    "industrial_mixed": {
        "label": "Mixed Industrial Skids (3)",
        "tareMode": "included",
        "tarePerUnitLbs": 45,
        "nonStackableCubeRule": "actual",
        "quotedFreightUsd": 485,
        "wiInspectionFeeUsd": 45,
        "units": [
            {"label": "Standard 48x40 Skid", "type": "pallet", "qty": 2, "lengthIn": 48, "widthIn": 40, "heightIn": 52, "weightLbs": 950, "stackable": True},
            {"label": "Valve Assembly Skid", "type": "pallet", "qty": 1, "lengthIn": 48, "widthIn": 48, "heightIn": 64, "weightLbs": 620, "stackable": False},
        ],
    },
    "heavy_hardware": {
        "label": "Dense Metal Parts (2)",
        "tareMode": "pallets_only",
        "tarePerUnitLbs": 45,
        "nonStackableCubeRule": "actual",
        "quotedFreightUsd": 360,
        "wiInspectionFeeUsd": 45,
        "units": [
            {"label": "Machined Steel Hardware", "type": "pallet", "qty": 2, "lengthIn": 48, "widthIn": 40, "heightIn": 34, "weightLbs": 1420, "stackable": True},
        ],
    },
    "bulky_ecommerce": {
        "label": "Bulky Cartons / LFR Risk (6)",
        "tareMode": "included",
        "tarePerUnitLbs": 45,
        "nonStackableCubeRule": "actual",
        "quotedFreightUsd": 780,
        "wiInspectionFeeUsd": 55,
        "units": [
            {"label": "Bulky E-Comm Display Pallets", "type": "pallet", "qty": 4, "lengthIn": 48, "widthIn": 40, "heightIn": 74, "weightLbs": 295, "stackable": False},
            {"label": "Tall Retail Endcap Skid", "type": "pallet", "qty": 2, "lengthIn": 48, "widthIn": 48, "heightIn": 78, "weightLbs": 340, "stackable": False},
        ],
    },
    "oversize_crate": {
        "label": "Over-Length Crate + Skids (3)",
        "tareMode": "included",
        "tarePerUnitLbs": 55,
        "nonStackableCubeRule": "actual",
        "quotedFreightUsd": 920,
        "wiInspectionFeeUsd": 60,
        "units": [
            {"label": "CNC Conveyor Crate (9.3 ft)", "type": "crate", "qty": 1, "lengthIn": 112, "widthIn": 44, "heightIn": 56, "weightLbs": 1180, "stackable": False},
            {"label": "Control Panel Skids", "type": "pallet", "qty": 2, "lengthIn": 48, "widthIn": 40, "heightIn": 48, "weightLbs": 710, "stackable": True},
        ],
    },
    "docket_2025_shift_boundary": {
        "label": "Docket 2025-1 Class Shift & Bulge Boundary (2)",
        "tareMode": "included",
        "tarePerUnitLbs": 45,
        "nonStackableCubeRule": "actual",
        "quotedFreightUsd": 620,
        "wiInspectionFeeUsd": 50,
        "units": [
            {"label": "Boxed Bathroom Fixtures", "type": "pallet", "qty": 2, "lengthIn": 48, "widthIn": 40, "heightIn": 54, "weightLbs": 840, "stackable": True},
        ],
    },
}


def _clean_num(val: float) -> int | float:
    if isinstance(val, float) and val.is_integer():
        return int(val)
    return val


def round2(n: float | int) -> int | float:
    """Deterministic half-away-from-zero rounding to 2 decimals matching Node.js."""
    num = float(n)
    if not math.isfinite(num) or num == 0.0:
        return 0
    sign = -1 if num < 0 else 1
    out = (sign * math.floor(abs(num) * 100.0 + 0.5 + 1e-12)) / 100.0
    return _clean_num(out)


def round_int(n: float | int) -> int:
    """Deterministic half-away-from-zero integer rounding matching Node.js."""
    num = float(n)
    if not math.isfinite(num) or num == 0.0:
        return 0
    sign = -1 if num < 0 else 1
    return int(sign * math.floor(abs(num) + 0.5 + 1e-12))


def _fmt_int(n: float | int) -> str:
    return f"{round_int(n):,}"


def _fmt_num(n: float | int) -> str:
    rounded = round2(n)
    if isinstance(rounded, int) or float(rounded).is_integer():
        return _fmt_int(rounded)
    s = f"{float(rounded):.2f}".rstrip("0")
    whole, frac = s.split(".")
    return f"{int(whole):,}.{frac}"


def _fmt_class(c: int | float) -> str:
    if isinstance(c, float) and c.is_integer():
        return str(int(c))
    return str(c)


def _is_pallet_type(unit_type: str) -> bool:
    for item in UNIT_TYPES:
        if item["value"] == unit_type:
            return bool(item["isPallet"])
    return True


def _validate_number(val: Any, name: str, min_val: float, max_val: float) -> int | float:
    if isinstance(val, bool) or val is None:
        raise ValueError(f"{name} must be a finite number")
    try:
        n = float(val)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{name} must be a finite number") from exc
    if not math.isfinite(n):
        raise ValueError(f"{name} must be a finite number")
    if n < min_val or n > max_val:
        raise ValueError(f"{name} must be between {min_val} and {max_val} (got {n})")
    return _clean_num(n)


def lookup_class_18(pcf: float | int) -> dict[str, Any]:
    """Look up standard 18-class NMFC density bracket for a given PCF."""
    d = max(0.0, float(pcf or 0))
    for i, bracket in enumerate(NMFC_18_BRACKETS):
        if d >= bracket["minPcf"]:
            return {"idx": i, "bracket": bracket}
    last_idx = len(NMFC_18_BRACKETS) - 1
    return {"idx": last_idx, "bracket": NMFC_18_BRACKETS[last_idx]}


def lookup_class_2025(pcf: float | int) -> dict[str, Any]:
    """Look up July 2025 NMFTA Docket 2025-1 13-subprovision density tier for a given PCF."""
    d = max(0.0, float(pcf or 0))
    for i, tier in enumerate(DOCKET_2025_13_SCALE):
        if d >= tier["minPcf"]:
            return {"idx": i, "tier": tier}
    last_idx = len(DOCKET_2025_13_SCALE) - 1
    return {"idx": last_idx, "tier": DOCKET_2025_13_SCALE[last_idx]}


def compare_density_scales(pcf: float | int) -> dict[str, Any]:
    """Compare standard 18-class vs. July 2025 Docket 2025-1 13-subprovision class at any PCF."""
    d = _validate_number(pcf, "pcf", 0, 10000)
    res18 = lookup_class_18(d)
    res2025 = lookup_class_2025(d)
    shift_delta = round2(res2025["tier"]["cls"] - res18["bracket"]["cls18"])
    shift_direction = "increase" if shift_delta > 0 else ("decrease" if shift_delta < 0 else "aligned")
    return {
        "densityPcf": round2(d),
        "standardClass18": res18["bracket"]["cls18"],
        "standardBracketLabel": res18["bracket"]["label"],
        "docket2025Class13": res2025["tier"]["cls"],
        "docket2025Subprovision": res2025["tier"]["sub"],
        "docketShiftDelta": shift_delta,
        "docketShiftFlagged": shift_delta != 0,
        "docketShiftDirection": shift_direction,
    }


def compute_linear_feet_for_row(
    length_in: float | int,
    width_in: float | int,
    height_in: float | int,
    qty: int,
    stackable: bool,
) -> dict[str, Any]:
    """Estimate floor spots and trailer linear feet assuming 96-inch usable width."""
    floor_spots = math.ceil(qty / 2) if (stackable and height_in <= 48) else qty
    usable_width_in = 96.0
    opt_a = math.inf
    opt_b = math.inf
    if width_in <= usable_width_in:
        across_a = max(1, math.floor(usable_width_in / width_in))
        opt_a = math.ceil(floor_spots / across_a) * (length_in / 12.0)
    if length_in <= usable_width_in:
        across_b = max(1, math.floor(usable_width_in / length_in))
        opt_b = math.ceil(floor_spots / across_b) * (width_in / 12.0)
    best = min(opt_a, opt_b)
    if not math.isfinite(best):
        best = floor_spots * (max(length_in, width_in) / 12.0)
    return {"floorSpots": floor_spots, "linearFeet": best}


def calculate_ltl_density(raw_input: dict[str, Any]) -> dict[str, Any]:
    """Full multi-handling-unit LTL density, NMFC 18-class + Docket 2025-1 13-tier,
    linear-foot rule, non-stackable vertical-cube, and W&I +2 inch overhang audit engine.
    """
    if not isinstance(raw_input, dict):
        raise ValueError("Input must be an object containing a non-empty units array")
    units = raw_input.get("units")
    if not isinstance(units, list) or len(units) == 0:
        raise ValueError("units must be a non-empty array of handling units")

    tare_mode = str(raw_input.get("tareMode", "included"))
    if tare_mode not in ("included", "pallets_only", "all_units"):
        raise ValueError(f"tareMode must be one of included, pallets_only, all_units (got {tare_mode})")
    tare_per_unit_lbs = (
        45
        if raw_input.get("tarePerUnitLbs") is None
        else _validate_number(raw_input["tarePerUnitLbs"], "tarePerUnitLbs", 0, 250)
    )

    non_stackable_cube_rule = str(raw_input.get("nonStackableCubeRule", "actual"))
    if non_stackable_cube_rule not in ("actual", "vertical_96"):
        raise ValueError(f"nonStackableCubeRule must be actual or vertical_96 (got {non_stackable_cube_rule})")

    quoted_freight_usd = (
        485
        if raw_input.get("quotedFreightUsd") is None
        else _validate_number(raw_input["quotedFreightUsd"], "quotedFreightUsd", 0, 50000)
    )
    wi_inspection_fee_usd = (
        45
        if raw_input.get("wiInspectionFeeUsd") is None
        else _validate_number(raw_input["wiInspectionFeeUsd"], "wiInspectionFeeUsd", 0, 500)
    )

    rows: list[dict[str, Any]] = []
    total_unit_count = 0
    total_net_weight_lbs = 0.0
    total_added_tare_lbs = 0.0
    total_weight_lbs = 0.0
    total_actual_cube_in = 0.0
    total_actual_cube_ft = 0.0
    total_effective_cube_ft = 0.0
    total_bulge_cube_ft = 0.0
    total_floor_spots = 0
    total_linear_feet = 0.0
    non_stackable_count = 0
    max_dim_in: int | float = 0
    over_length_units = 0
    extreme_length_units = 0
    distinct_classes_18: set[int | float] = set()
    distinct_classes_2025: set[int | float] = set()

    for i, u in enumerate(units):
        if not isinstance(u, dict):
            raise ValueError(f"units[{i}] must be an object")
        label = str(u.get("label") or f"Handling Unit #{i + 1}")[:60]
        unit_type = str(u.get("type") or "pallet")
        qty_raw = 1 if u.get("qty") is None else _validate_number(u["qty"], f"units[{i}].qty", 1, 500)
        qty = max(1, round_int(qty_raw))
        length_in = _validate_number(u.get("lengthIn"), f"units[{i}].lengthIn", 1, 636)
        width_in = _validate_number(u.get("widthIn"), f"units[{i}].widthIn", 1, 102)
        height_in = _validate_number(u.get("heightIn"), f"units[{i}].heightIn", 1, 110)
        unit_weight_lbs = _validate_number(u.get("weightLbs"), f"units[{i}].weightLbs", 0.1, 50000)
        stackable = True if "stackable" not in u or u["stackable"] is None else bool(u["stackable"])

        applies_tare = (tare_mode == "all_units") or (tare_mode == "pallets_only" and _is_pallet_type(unit_type))
        added_tare_unit_lbs = tare_per_unit_lbs if applies_tare else 0
        gross_unit_weight_lbs = _clean_num(float(unit_weight_lbs) + float(added_tare_unit_lbs))

        unit_actual_cu_in = float(length_in) * float(width_in) * float(height_in)
        unit_actual_cu_ft = unit_actual_cu_in / 1728.0
        effective_height_in = (
            _clean_num(max(float(height_in), 96.0))
            if (not stackable and non_stackable_cube_rule == "vertical_96")
            else height_in
        )
        unit_eff_cu_ft = (float(length_in) * float(width_in) * float(effective_height_in)) / 1728.0
        unit_bulge_cu_ft = ((float(length_in) + 2.0) * (float(width_in) + 2.0) * (float(height_in) + 2.0)) / 1728.0

        row_actual_cu_ft = unit_actual_cu_ft * qty
        row_eff_cu_ft = unit_eff_cu_ft * qty
        row_bulge_cu_ft = unit_bulge_cu_ft * qty
        row_weight_lbs = float(gross_unit_weight_lbs) * qty
        row_actual_pcf = row_weight_lbs / row_actual_cu_ft if row_actual_cu_ft > 0 else 0.0
        row_eff_pcf = row_weight_lbs / row_eff_cu_ft if row_eff_cu_ft > 0 else 0.0

        row_class_18 = lookup_class_18(row_eff_pcf)["bracket"]["cls18"]
        row_class_2025 = lookup_class_2025(row_eff_pcf)["tier"]["cls"]
        distinct_classes_18.add(row_class_18)
        distinct_classes_2025.add(row_class_2025)

        lf = compute_linear_feet_for_row(length_in, width_in, height_in, qty, stackable)
        longest = max(length_in, width_in, height_in)
        if longest > max_dim_in:
            max_dim_in = longest
        if length_in >= 96 or width_in >= 96:
            over_length_units += qty
        if length_in >= 144 or width_in >= 144:
            extreme_length_units += qty
        if not stackable:
            non_stackable_count += qty

        total_unit_count += qty
        total_net_weight_lbs += float(unit_weight_lbs) * qty
        total_added_tare_lbs += float(added_tare_unit_lbs) * qty
        total_weight_lbs += row_weight_lbs
        total_actual_cube_in += unit_actual_cu_in * qty
        total_actual_cube_ft += row_actual_cu_ft
        total_effective_cube_ft += row_eff_cu_ft
        total_bulge_cube_ft += row_bulge_cu_ft
        total_floor_spots += lf["floorSpots"]
        total_linear_feet += lf["linearFeet"]

        rows.append(
            {
                "index": i,
                "label": label,
                "type": unit_type,
                "qty": qty,
                "lengthIn": length_in,
                "widthIn": width_in,
                "heightIn": height_in,
                "effectiveHeightIn": effective_height_in,
                "unitWeightLbs": unit_weight_lbs,
                "addedTareUnitLbs": added_tare_unit_lbs,
                "grossUnitWeightLbs": gross_unit_weight_lbs,
                "stackable": stackable,
                "rowActualCubeFt": round2(row_actual_cu_ft),
                "rowEffectiveCubeFt": round2(row_eff_cu_ft),
                "rowWeightLbs": round2(row_weight_lbs),
                "rowActualPcf": round2(row_actual_pcf),
                "rowEffectivePcf": round2(row_eff_pcf),
                "rowClass18": row_class_18,
                "rowClass2025": row_class_2025,
                "floorSpots": lf["floorSpots"],
                "linearFeet": round2(lf["linearFeet"]),
            }
        )

    total_small_floor_spots = 0
    small_max_len_in = 0.0
    non_small_lin_ft = 0.0
    for r in rows:
        min_foot = min(r["lengthIn"], r["widthIn"])
        max_foot = max(r["lengthIn"], r["widthIn"])
        if min_foot <= 48 and max_foot <= 60:
            total_small_floor_spots += r["floorSpots"]
            if max_foot > small_max_len_in:
                small_max_len_in = float(max_foot)
        else:
            non_small_lin_ft += float(r["linearFeet"])
    packed_linear_feet = non_small_lin_ft + (
        math.ceil(total_small_floor_spots / 2) * (small_max_len_in / 12.0)
        if total_small_floor_spots > 0
        else 0.0
    )
    estimated_linear_feet = round2(min(total_linear_feet, packed_linear_feet))

    actual_density_pcf = total_weight_lbs / total_actual_cube_ft if total_actual_cube_ft > 0 else 0.0
    effective_density_pcf = total_weight_lbs / total_effective_cube_ft if total_effective_cube_ft > 0 else 0.0
    bulge_density_pcf = total_weight_lbs / total_bulge_cube_ft if total_bulge_cube_ft > 0 else 0.0

    vertical_96_cube_ft = 0.0
    for r in rows:
        vh = float(r["heightIn"]) if r["stackable"] else max(float(r["heightIn"]), 96.0)
        vertical_96_cube_ft += ((float(r["lengthIn"]) * float(r["widthIn"]) * vh) / 1728.0) * r["qty"]
    vertical_96_pcf = total_weight_lbs / vertical_96_cube_ft if vertical_96_cube_ft > 0 else 0.0

    res18 = lookup_class_18(effective_density_pcf)
    res2025 = lookup_class_2025(effective_density_pcf)
    bulge18 = lookup_class_18(bulge_density_pcf)
    bulge2025 = lookup_class_2025(bulge_density_pcf)
    v96_18 = lookup_class_18(vertical_96_pcf)
    v96_2025 = lookup_class_2025(vertical_96_pcf)

    docket_shift_delta = round2(res2025["tier"]["cls"] - res18["bracket"]["cls18"])
    docket_shift_flagged = docket_shift_delta != 0
    docket_shift_direction = "increase" if docket_shift_delta > 0 else ("decrease" if docket_shift_delta < 0 else "aligned")

    next_lower_threshold_pcf = res18["bracket"]["minPcf"]
    pcf_buffer_18 = round2(effective_density_pcf - next_lower_threshold_pcf) if next_lower_threshold_pcf > 0 else None
    next_worse_18 = NMFC_18_BRACKETS[res18["idx"] + 1] if res18["idx"] < len(NMFC_18_BRACKETS) - 1 else None

    next_lower_2025_pcf = res2025["tier"]["minPcf"]
    pcf_buffer_2025 = round2(effective_density_pcf - next_lower_2025_pcf) if next_lower_2025_pcf > 0 else None

    bulge_triggers_reclass_18 = bulge18["bracket"]["cls18"] > res18["bracket"]["cls18"]
    bulge_triggers_reclass_2025 = bulge2025["tier"]["cls"] > res2025["tier"]["cls"]
    rate_ratio_18 = (
        bulge18["bracket"]["rateFactor"] / res18["bracket"]["rateFactor"]
        if res18["bracket"]["rateFactor"] > 0
        else 1.0
    )
    est_reclass_delta_usd = (
        round2(float(quoted_freight_usd) * max(0.08, rate_ratio_18 - 1.0))
        if bulge_triggers_reclass_18
        else 0
    )
    est_next_bracket_delta_usd = (
        round2(float(quoted_freight_usd) * max(0.08, (next_worse_18["rateFactor"] / res18["bracket"]["rateFactor"]) - 1.0))
        if next_worse_18
        else 0
    )

    audit_findings: list[dict[str, str]] = []
    risk_score = 10.0
    est_surcharge_min_usd = 0.0
    est_surcharge_max_usd = 0.0

    # 1. +2 inch laser dimensioner overhang / knife-edge boundary check
    if bulge_triggers_reclass_18 or bulge_triggers_reclass_2025:
        risk_score += 34
        est_surcharge_min_usd += float(wi_inspection_fee_usd) + float(est_reclass_delta_usd)
        est_surcharge_max_usd += float(wi_inspection_fee_usd) + max(float(est_reclass_delta_usd), float(est_next_bracket_delta_usd)) * 1.25
        audit_findings.append(
            {
                "severity": "high",
                "tag": "HIGH W&I RE-CLASS",
                "title": "Laser Dimensioner +2 in. Overhang Triggers Immediate Re-Class",
                "detail": (
                    f"Adding just 2 inches of pallet overhang or carton bulge lowers density from "
                    f"{effective_density_pcf:.2f} PCF to {bulge_density_pcf:.2f} PCF, bumping 18-Class from "
                    f"Class {_fmt_class(res18['bracket']['cls18'])} to Class {_fmt_class(bulge18['bracket']['cls18'])} "
                    f"(Docket 2025-1: Class {_fmt_class(res2025['tier']['cls'])} to Class {_fmt_class(bulge2025['tier']['cls'])}). "
                    f"Estimated W&I invoice jump: ~${_fmt_int(float(wi_inspection_fee_usd) + float(est_reclass_delta_usd))} "
                    f"(including ${_fmt_num(wi_inspection_fee_usd)} W&I fee)."
                ),
            }
        )
    elif pcf_buffer_18 is not None and pcf_buffer_18 < 1.2:
        risk_score += 18
        est_surcharge_max_usd += float(wi_inspection_fee_usd) + float(est_next_bracket_delta_usd)
        next_cls = next_worse_18["cls18"] if next_worse_18 else res18["bracket"]["cls18"]
        audit_findings.append(
            {
                "severity": "warn",
                "tag": "CLOSE BOUNDARY",
                "title": "Tight Density Margin Above Next Higher Class",
                "detail": (
                    f"Your effective density ({effective_density_pcf:.2f} PCF) sits only "
                    f"{float(pcf_buffer_18):.2f} PCF above the {next_lower_threshold_pcf} PCF threshold. "
                    f"Verify scale weight and trim shrink-wrap tails so dock dimensioners do not cross into "
                    f"Class {_fmt_class(next_cls)}."
                ),
            }
        )
    else:
        audit_findings.append(
            {
                "severity": "good",
                "tag": "SAFE BUFFER",
                "title": "Solid Density Buffer Against +2 in. Dimensioner Tolerance",
                "detail": (
                    f"Even with +2 inches added to every dimension ({bulge_density_pcf:.2f} PCF), "
                    f"the shipment remains inside Class {_fmt_class(res18['bracket']['cls18'])} (18-Class) "
                    f"and Class {_fmt_class(res2025['tier']['cls'])} (Docket 2025-1)."
                ),
            }
        )

    # 2. Non-stackable 96-inch vertical cube preview check
    if non_stackable_count > 0:
        v96_jump = (
            v96_18["bracket"]["cls18"] > res18["bracket"]["cls18"]
            or v96_2025["tier"]["cls"] > res2025["tier"]["cls"]
        )
        risk_score += 22 if v96_jump else 12
        est_surcharge_min_usd += 150
        est_surcharge_max_usd += 350
        plural = "s" if non_stackable_count > 1 else ""
        audit_findings.append(
            {
                "severity": "warn",
                "tag": "NON-STACKABLE",
                "title": f"{non_stackable_count} Non-Stackable Unit{plural} on Shipment",
                "detail": (
                    f"Carriers typically assess $150 to $350 for non-stackable freight. "
                    f"If your carrier applies a 96-inch vertical-cube tariff rule, effective density drops to "
                    f"{vertical_96_pcf:.2f} PCF (Class {_fmt_class(v96_18['bracket']['cls18'])} / "
                    f"Docket 2025-1 Class {_fmt_class(v96_2025['tier']['cls'])})."
                ),
            }
        )

    # 3. Linear Foot Rule (>=12 ft) & Cubic Capacity Rule (>=750 cu ft & <6 PCF)
    lfr_triggered = float(estimated_linear_feet) >= 12.0 or (total_actual_cube_ft >= 750.0 and actual_density_pcf < 6.0)
    if lfr_triggered:
        risk_score += 24
        est_surcharge_min_usd += 250
        est_surcharge_max_usd += 850
        audit_findings.append(
            {
                "severity": "high",
                "tag": "LINEAR FOOT RULE",
                "title": f"Linear Foot / Cubic Capacity Rule Triggered ({float(estimated_linear_feet):.1f} lin ft, {float(round2(total_actual_cube_ft)):.2f} cu ft)",
                "detail": (
                    "Most national LTL tariffs trigger Capacity Load or Linear Foot Rules at 12+ linear feet "
                    "(or 750+ cu ft under 6 PCF), overriding standard class discounts with per-foot or minimum-weight "
                    "spot rates. Compare against partial-truckload (PTL) or volume LTL quotes."
                ),
            }
        )
    elif float(estimated_linear_feet) >= 10.0:
        risk_score += 10
        audit_findings.append(
            {
                "severity": "warn",
                "tag": "NEAR LFR LIMIT",
                "title": f"Approaching 12-Foot Linear Foot Rule Threshold ({float(estimated_linear_feet):.1f} lin ft)",
                "detail": (
                    f"At {float(estimated_linear_feet):.1f} linear feet, adding a single extra non-stackable skid "
                    f"or turning a pallet lengthwise can trigger carrier Linear Foot Rule penalties."
                ),
            }
        )

    # 4. Over-Length (>=96 in) and Extreme Length (>=144 in) check
    if extreme_length_units > 0 or over_length_units > 0:
        risk_score += 22 if extreme_length_units > 0 else 14
        est_surcharge_min_usd += 300 if extreme_length_units > 0 else 125
        est_surcharge_max_usd += 650 if extreme_length_units > 0 else 350
        audit_findings.append(
            {
                "severity": "high" if extreme_length_units > 0 else "warn",
                "tag": "EXTREME LENGTH >=12 FT" if extreme_length_units > 0 else "OVER-LENGTH >=8 FT",
                "title": f"Long-Freight Handling Surcharge Exposure (Max Dimension: {_fmt_num(max_dim_in)} in.)",
                "detail": (
                    "Handling units 96 inches (8 ft) or longer trigger LTL Over-Length / Extreme Length accessorials "
                    "($125 to $350 for 8 to 11.9 ft; $300 to $650+ at 12+ ft) and require pallet-jack/forklift "
                    "clearance verification."
                ),
            }
        )

    # 5. Mixed-Class BOL (NMFC Item 640) & Pallet Tare confirmation
    if len(distinct_classes_18) > 1:
        risk_score += 8
        audit_findings.append(
            {
                "severity": "warn",
                "tag": "MIXED-CLASS BOL",
                "title": f"Mixed-Density Handling Units Detected ({len(distinct_classes_18)} Distinct Classes)",
                "detail": (
                    "Listing mixed-class items together on one BOL line causes carriers to rate the entire shipment "
                    "at the highest (worst) class under NMFC Item 640. Itemize each handling unit's exact weight, "
                    "dimensions, and NMFC item number separately on the BOL."
                ),
            }
        )
    if tare_mode == "included":
        audit_findings.append(
            {
                "severity": "good",
                "tag": "TARE CHECK",
                "title": "Confirm Gross Weight Includes Wood Pallet & Dunnage",
                "detail": (
                    f"You selected gross weight entered. Verify each pallet's 40 to 50 lb wood tare is included "
                    f"in your tendered weight; an understated BOL triggers a carrier re-weigh adjustment plus a "
                    f"${_fmt_num(wi_inspection_fee_usd)} W&I fee."
                ),
            }
        )

    final_risk_score = min(100, max(5, round_int(risk_score)))
    wi_risk_band = (
        "High W&I Audit Risk"
        if final_risk_score >= 60
        else ("Moderate Re-Class Risk" if final_risk_score >= 30 else "Low Audit Risk")
    )
    wi_risk_class = "high" if final_risk_score >= 60 else ("warn" if final_risk_score >= 30 else "good")
    trailer_cube_pct = round2((total_actual_cube_ft / 3800.0) * 100.0)

    return {
        "inputs": {
            "tareMode": tare_mode,
            "tarePerUnitLbs": tare_per_unit_lbs,
            "nonStackableCubeRule": non_stackable_cube_rule,
            "quotedFreightUsd": quoted_freight_usd,
            "wiInspectionFeeUsd": wi_inspection_fee_usd,
        },
        "rows": rows,
        "totalUnitCount": total_unit_count,
        "totalNetWeightLbs": round2(total_net_weight_lbs),
        "totalAddedTareLbs": round2(total_added_tare_lbs),
        "totalWeightLbs": round2(total_weight_lbs),
        "totalActualCubeIn": round_int(total_actual_cube_in),
        "totalActualCubeFt": round2(total_actual_cube_ft),
        "totalEffectiveCubeFt": round2(total_effective_cube_ft),
        "trailerCubePct": trailer_cube_pct,
        "actualDensityPcf": round2(actual_density_pcf),
        "effectiveDensityPcf": round2(effective_density_pcf),
        "bulgeDensityPcf": round2(bulge_density_pcf),
        "vertical96Pcf": round2(vertical_96_pcf),
        "vertical96Class18": v96_18["bracket"]["cls18"],
        "vertical96Class2025": v96_2025["tier"]["cls"],
        "totalFloorSpots": total_floor_spots,
        "estimatedLinearFeet": estimated_linear_feet,
        "lfrTriggered": lfr_triggered,
        "nonStackableCount": non_stackable_count,
        "maxDimIn": max_dim_in,
        "overLengthUnits": over_length_units,
        "extremeLengthUnits": extreme_length_units,
        "standardClass18": res18["bracket"]["cls18"],
        "standardBracketIndex": res18["idx"],
        "standardBracketLabel": res18["bracket"]["label"],
        "docket2025Class13": res2025["tier"]["cls"],
        "docket2025Subprovision": res2025["tier"]["sub"],
        "docketShiftDelta": docket_shift_delta,
        "docketShiftFlagged": docket_shift_flagged,
        "docketShiftDirection": docket_shift_direction,
        "bulgeClass18": bulge18["bracket"]["cls18"],
        "bulgeClass2025": bulge2025["tier"]["cls"],
        "bulgeTriggersReclass18": bulge_triggers_reclass_18,
        "bulgeTriggersReclass2025": bulge_triggers_reclass_2025,
        "pcfBufferToNextWorse18": pcf_buffer_18,
        "pcfBufferToNextWorse2025": pcf_buffer_2025,
        "wiRiskScore": final_risk_score,
        "wiRiskBand": wi_risk_band,
        "wiRiskClass": wi_risk_class,
        "estSurchargeMinUsd": round_int(est_surcharge_min_usd),
        "estSurchargeMaxUsd": round_int(est_surcharge_max_usd),
        "auditFindings": audit_findings,
    }


def format_spec_sheet(m: dict[str, Any]) -> str:
    """Format a clean dock/BOL plain-text specification sheet from a calculated model."""
    delta_str = (
        f"{'+' if m['docketShiftDelta'] > 0 else ''}{m['docketShiftDelta']} ({m['docketShiftDirection'].upper()})"
        if m["docketShiftFlagged"]
        else "0 (ALIGNED)"
    )
    lines = [
        "STRONG TOWER CONSULTING, LLC - LTL FREIGHT DENSITY & NMFC SPEC SHEET",
        "=====================================================================",
        f"Effective Density (PCF):        {float(m['effectiveDensityPcf']):.2f} PCF (Actual: {float(m['actualDensityPcf']):.2f} PCF)",
        f"Standard 18-Class NMFC Lookup:  Class {_fmt_class(m['standardClass18'])} ({m['standardBracketLabel']})",
        f"Docket 2025-1 (13-Tier) Lookup: Class {_fmt_class(m['docket2025Class13'])} ({m['docket2025Subprovision']})",
        f"Docket 2025-1 Shift Delta:      {delta_str}",
        f"Total Handling Units:           {m['totalUnitCount']} units ({m['nonStackableCount']} non-stackable)",
        f"Total Gross Weight:             {_fmt_num(m['totalWeightLbs'])} lbs (Net: {_fmt_num(m['totalNetWeightLbs'])} lbs + Added Tare: {_fmt_num(m['totalAddedTareLbs'])} lbs)",
        f"Total Cubic Volume:             {float(m['totalEffectiveCubeFt']):.2f} cu ft effective ({float(m['totalActualCubeFt']):.2f} cu ft actual / {_fmt_int(m['totalActualCubeIn'])} cu in)",
        f"Estimated Trailer Space:        {float(m['estimatedLinearFeet']):.1f} linear ft ({m['totalFloorSpots']} floor spots, {float(m['trailerCubePct']):.1f}% of 53' cube)",
        f"Linear Foot Rule (>=12 ft):     {'TRIGGERED - Check Volume LTL / PTL' if m['lfrTriggered'] else 'Clear (Under 12 lin ft)'}",
        f"W&I Re-Class Risk Audit:        {m['wiRiskScore']}/100 ({m['wiRiskBand']}) | +2 in. Bulge Test: {float(m['bulgeDensityPcf']):.2f} PCF -> Class {_fmt_class(m['bulgeClass18'])} / 2025-1 Class {_fmt_class(m['bulgeClass2025'])}",
        "",
        "HANDLING UNIT SCHEDULE",
    ]
    for idx, r in enumerate(m["rows"]):
        lines.append(
            f"  {idx + 1}. {r['label']} [{r['type']}] x{r['qty']} | "
            f"{_fmt_num(r['lengthIn'])}x{_fmt_num(r['widthIn'])}x{_fmt_num(r['heightIn'])} in. | "
            f"{_fmt_num(r['rowWeightLbs'])} lbs gross | {float(r['rowEffectiveCubeFt']):.2f} cu ft | "
            f"{float(r['rowEffectivePcf']):.2f} PCF | 18-Cl {_fmt_class(r['rowClass18'])} / "
            f"2025-1 Cl {_fmt_class(r['rowClass2025'])} | {'Stackable' if r['stackable'] else 'NON-STACKABLE'}"
        )
    lines.append("")
    lines.append("W&I AUDIT FINDINGS")
    for f in m["auditFindings"]:
        lines.append(f"  [{f['tag']}] {f['title']}: {f['detail']}")
    lines.append("")
    lines.append("Reference: https://strongtoweronline.com/calculators/ltl-freight-class-density-and-nmfc-calculator")
    lines.append("Strong Tower Consulting, LLC | Forest City, IA | 763-244-1373")
    return "\n".join(lines)


def _emit(model: dict[str, Any], fmt: str) -> None:
    if fmt == "spec":
        print(format_spec_sheet(model))
    else:
        print(json.dumps(model, indent=2))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="ltl-nmfc-density",
        description="Strong Tower Consulting LTL Density & NMFC Freight Class CLI (18-Class + July 2025 Docket 2025-1)",
    )
    sub = parser.add_subparsers(dest="command")

    p_calc = sub.add_parser("calc", help="Calculate density & NMFC class from JSON file, string, or stdin")
    p_calc.add_argument("--file", help="Path to shipment JSON file")
    p_calc.add_argument("--json", dest="json_str", help="Inline shipment JSON string")
    p_calc.add_argument("--format", choices=["json", "spec"], default="json")

    p_preset = sub.add_parser("preset", help="Run a built-in realistic LTL shipment preset")
    p_preset.add_argument("name", nargs="?", help="Preset name")
    p_preset.add_argument("--list", action="store_true", help="List available presets")
    p_preset.add_argument("--format", choices=["json", "spec"], default="json")

    p_lookup = sub.add_parser("lookup", help="Compare 18-Class and Docket 2025-1 class at a given PCF")
    p_lookup.add_argument("--pcf", type=float, required=True, help="Density in pounds per cubic foot")

    p_quick = sub.add_parser("quick", help="Quick single-unit LTL density calculation")
    p_quick.add_argument("--length", type=float, required=True)
    p_quick.add_argument("--width", type=float, required=True)
    p_quick.add_argument("--height", type=float, required=True)
    p_quick.add_argument("--weight", type=float, required=True)
    p_quick.add_argument("--qty", type=int, default=1)
    p_quick.add_argument("--type", dest="unit_type", default="pallet")
    p_quick.add_argument("--label", default="Handling Unit #1")
    p_quick.add_argument("--non-stackable", action="store_true")
    p_quick.add_argument("--tare-mode", default="included", choices=["included", "pallets_only", "all_units"])
    p_quick.add_argument("--tare-lbs", type=float, default=45)
    p_quick.add_argument("--nonstack-rule", default="actual", choices=["actual", "vertical_96"])
    p_quick.add_argument("--quoted-usd", type=float, default=485)
    p_quick.add_argument("--wi-fee", type=float, default=45)
    p_quick.add_argument("--format", choices=["json", "spec"], default="json")

    sub.add_parser("table", help="Print full 18-Class vs. July 2025 Docket 2025-1 reference table")

    args = parser.parse_args(argv)
    if not args.command:
        parser.print_help()
        return 0

    try:
        if args.command == "calc":
            if args.file:
                raw = Path(args.file).read_text(encoding="utf-8")
            elif args.json_str:
                raw = args.json_str
            else:
                raw = sys.stdin.read()
            model = calculate_ltl_density(json.loads(raw))
            _emit(model, args.format)
            return 0

        if args.command == "preset":
            if args.list or not args.name:
                print(json.dumps(list(PRESETS.keys()), indent=2))
                return 0
            if args.name not in PRESETS:
                raise ValueError(f'Unknown preset "{args.name}". Available: {", ".join(PRESETS.keys())}')
            model = calculate_ltl_density(PRESETS[args.name])
            _emit(model, args.format)
            return 0

        if args.command == "lookup":
            print(json.dumps(compare_density_scales(args.pcf), indent=2))
            return 0

        if args.command == "quick":
            payload = {
                "tareMode": args.tare_mode,
                "tarePerUnitLbs": args.tare_lbs,
                "nonStackableCubeRule": args.nonstack_rule,
                "quotedFreightUsd": args.quoted_usd,
                "wiInspectionFeeUsd": args.wi_fee,
                "units": [
                    {
                        "label": args.label,
                        "type": args.unit_type,
                        "qty": args.qty,
                        "lengthIn": args.length,
                        "widthIn": args.width,
                        "heightIn": args.height,
                        "weightLbs": args.weight,
                        "stackable": not args.non_stackable,
                    }
                ],
            }
            model = calculate_ltl_density(payload)
            _emit(model, args.format)
            return 0

        if args.command == "table":
            rows = []
            for b in NMFC_18_BRACKETS:
                test_pcf = 0.5 if b["minPcf"] == 0 else b["minPcf"] + 0.05
                d25 = lookup_class_2025(test_pcf)["tier"]
                rows.append(
                    {
                        "pcfRange": b["label"],
                        "standardClass18": b["cls18"],
                        "docket2025Class13": "92.5 (10-<10.5) / 100 (9-<10)" if b["minPcf"] == 9 else d25["cls"],
                        "docket2025Subprovision": "Sub 7 / Sub 6 split at 10 PCF" if b["minPcf"] == 9 else d25["sub"],
                        "shiftedIn2025": True if b["minPcf"] == 9 else d25["cls"] != b["cls18"],
                        "profile": b["profile"],
                    }
                )
            print(json.dumps(rows, indent=2))
            return 0
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
