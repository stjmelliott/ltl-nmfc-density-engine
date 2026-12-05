/**
 * ltl-nmfc-density-engine (Node.js ES Module, zero dependencies)
 *
 * Multi-handling-unit LTL freight density (PCF), cubic volume, pallet tare
 * handling, stackable vs. 96-inch non-stackable vertical-cube carrier tariff
 * preview, linear-foot estimation & 12+ ft Linear Foot Rule (LFR) detection,
 * dual NMFC lookup (full 18-class standard scale + July 2025 NMFTA Docket
 * 2025-1 13-subprovision density modernization scale with shift delta flags),
 * and W&I +2 inch laser-dimensioner overhang surcharge risk audit.
 *
 * Authored by Scott Elliott, Strong Tower Consulting, LLC (Forest City, Iowa).
 * Canonical reference: https://strongtoweronline.com/calculators/ltl-freight-class-density-and-nmfc-calculator
 * License: MIT
 */

export const NMFC_18_BRACKETS = Object.freeze([
  Object.freeze({ minPcf: 50, maxPcf: null, label: "50.0+ PCF", cls18: 50, rateFactor: 1.00, profile: "Clean steel, nuts/bolts, dense metal castings" }),
  Object.freeze({ minPcf: 35, maxPcf: 50, label: "35.0 to <50.0 PCF", cls18: 55, rateFactor: 1.09, profile: "Bricks, cement, hardwood flooring, heavy wire" }),
  Object.freeze({ minPcf: 30, maxPcf: 35, label: "30.0 to <35.0 PCF", cls18: 60, rateFactor: 1.18, profile: "Auto parts, bottled beverages, machined steel" }),
  Object.freeze({ minPcf: 22.5, maxPcf: 30, label: "22.5 to <30.0 PCF", cls18: 65, rateFactor: 1.28, profile: "Boxed car accessories, canned goods, tools" }),
  Object.freeze({ minPcf: 15, maxPcf: 22.5, label: "15.0 to <22.5 PCF", cls18: 70, rateFactor: 1.40, profile: "Food products, industrial machinery, pumps" }),
  Object.freeze({ minPcf: 13.5, maxPcf: 15, label: "13.5 to <15.0 PCF", cls18: 77.5, rateFactor: 1.56, profile: "Tires, bathroom fixtures, boxed equipment" }),
  Object.freeze({ minPcf: 12, maxPcf: 13.5, label: "12.0 to <13.5 PCF", cls18: 85, rateFactor: 1.72, profile: "Crated machinery, boxed electronics, transmissions" }),
  Object.freeze({ minPcf: 10.5, maxPcf: 12, label: "10.5 to <12.0 PCF", cls18: 92.5, rateFactor: 1.92, profile: "Computers, monitors, boxed consumer appliances" }),
  Object.freeze({ minPcf: 9, maxPcf: 10.5, label: "9.0 to <10.5 PCF", cls18: 100, rateFactor: 2.15, profile: "Boat covers, boxed retail cases (10-<12=92.5, 8-<10=100 in 2025-1)" }),
  Object.freeze({ minPcf: 8, maxPcf: 9, label: "8.0 to <9.0 PCF", cls18: 110, rateFactor: 2.38, profile: "Cabinets, framed artwork, boxed displays" }),
  Object.freeze({ minPcf: 7, maxPcf: 8, label: "7.0 to <8.0 PCF", cls18: 125, rateFactor: 2.68, profile: "Small household appliances, vending machines" }),
  Object.freeze({ minPcf: 6, maxPcf: 7, label: "6.0 to <7.0 PCF", cls18: 150, rateFactor: 3.05, profile: "Assembled sheet metal, light furniture frames" }),
  Object.freeze({ minPcf: 5, maxPcf: 6, label: "5.0 to <6.0 PCF", cls18: 175, rateFactor: 3.45, profile: "Clothing, stuffed furniture, plastic totes" }),
  Object.freeze({ minPcf: 4, maxPcf: 5, label: "4.0 to <5.0 PCF", cls18: 200, rateFactor: 3.92, profile: "Packaged mattresses, aluminum tables, HVAC ducts" }),
  Object.freeze({ minPcf: 3, maxPcf: 4, label: "3.0 to <4.0 PCF", cls18: 250, rateFactor: 4.65, profile: "Bamboo furniture, bulky plastic bins, foam rolls" }),
  Object.freeze({ minPcf: 2, maxPcf: 3, label: "2.0 to <3.0 PCF", cls18: 300, rateFactor: 5.55, profile: "Wood cabinets, bulky e-commerce cartons" }),
  Object.freeze({ minPcf: 1, maxPcf: 2, label: "1.0 to <2.0 PCF", cls18: 400, rateFactor: 6.80, profile: "Deer antlers, lightweight molded plastics" }),
  Object.freeze({ minPcf: 0, maxPcf: 1, label: "Under 1.0 PCF", cls18: 500, rateFactor: 8.40, profile: "Ping-pong balls, lightweight insulation, ultra-light foam" })
]);

export const DOCKET_2025_13_SCALE = Object.freeze([
  Object.freeze({ minPcf: 50, maxPcf: null, cls: 50, sub: "Sub 13 (50+ PCF)" }),
  Object.freeze({ minPcf: 35, maxPcf: 50, cls: 55, sub: "Sub 12 (35 to <50 PCF)" }),
  Object.freeze({ minPcf: 30, maxPcf: 35, cls: 60, sub: "Sub 11 (30 to <35 PCF)" }),
  Object.freeze({ minPcf: 22.5, maxPcf: 30, cls: 65, sub: "Sub 10 (22.5 to <30 PCF)" }),
  Object.freeze({ minPcf: 15, maxPcf: 22.5, cls: 70, sub: "Sub 9 (15 to <22.5 PCF)" }),
  Object.freeze({ minPcf: 12, maxPcf: 15, cls: 85, sub: "Sub 8 (12 to <15 PCF)" }),
  Object.freeze({ minPcf: 10, maxPcf: 12, cls: 92.5, sub: "Sub 7 (10 to <12 PCF)" }),
  Object.freeze({ minPcf: 8, maxPcf: 10, cls: 100, sub: "Sub 6 (8 to <10 PCF)" }),
  Object.freeze({ minPcf: 6, maxPcf: 8, cls: 125, sub: "Sub 5 (6 to <8 PCF)" }),
  Object.freeze({ minPcf: 4, maxPcf: 6, cls: 175, sub: "Sub 4 (4 to <6 PCF)" }),
  Object.freeze({ minPcf: 2, maxPcf: 4, cls: 250, sub: "Sub 3 (2 to <4 PCF)" }),
  Object.freeze({ minPcf: 1, maxPcf: 2, cls: 300, sub: "Sub 2 (1 to <2 PCF)" }),
  Object.freeze({ minPcf: 0, maxPcf: 1, cls: 400, sub: "Sub 1 (<1 PCF)" })
]);

export const UNIT_TYPES = Object.freeze([
  Object.freeze({ value: "pallet", label: "Pallet / Skid", isPallet: true }),
  Object.freeze({ value: "crate", label: "Wood Crate", isPallet: true }),
  Object.freeze({ value: "drum", label: "Drum / IBC", isPallet: true }),
  Object.freeze({ value: "carton", label: "Carton / Box", isPallet: false }),
  Object.freeze({ value: "bundle", label: "Roll / Bundle", isPallet: false })
]);

export const PRESETS = Object.freeze({
  industrial_mixed: {
    label: "Mixed Industrial Skids (3)",
    tareMode: "included",
    tarePerUnitLbs: 45,
    nonStackableCubeRule: "actual",
    quotedFreightUsd: 485,
    wiInspectionFeeUsd: 45,
    units: [
      { label: "Standard 48x40 Skid", type: "pallet", qty: 2, lengthIn: 48, widthIn: 40, heightIn: 52, weightLbs: 950, stackable: true },
      { label: "Valve Assembly Skid", type: "pallet", qty: 1, lengthIn: 48, widthIn: 48, heightIn: 64, weightLbs: 620, stackable: false }
    ]
  },
  heavy_hardware: {
    label: "Dense Metal Parts (2)",
    tareMode: "pallets_only",
    tarePerUnitLbs: 45,
    nonStackableCubeRule: "actual",
    quotedFreightUsd: 360,
    wiInspectionFeeUsd: 45,
    units: [
      { label: "Machined Steel Hardware", type: "pallet", qty: 2, lengthIn: 48, widthIn: 40, heightIn: 34, weightLbs: 1420, stackable: true }
    ]
  },
  bulky_ecommerce: {
    label: "Bulky Cartons / LFR Risk (6)",
    tareMode: "included",
    tarePerUnitLbs: 45,
    nonStackableCubeRule: "actual",
    quotedFreightUsd: 780,
    wiInspectionFeeUsd: 55,
    units: [
      { label: "Bulky E-Comm Display Pallets", type: "pallet", qty: 4, lengthIn: 48, widthIn: 40, heightIn: 74, weightLbs: 295, stackable: false },
      { label: "Tall Retail Endcap Skid", type: "pallet", qty: 2, lengthIn: 48, widthIn: 48, heightIn: 78, weightLbs: 340, stackable: false }
    ]
  },
  oversize_crate: {
    label: "Over-Length Crate + Skids (3)",
    tareMode: "included",
    tarePerUnitLbs: 55,
    nonStackableCubeRule: "actual",
    quotedFreightUsd: 920,
    wiInspectionFeeUsd: 60,
    units: [
      { label: "CNC Conveyor Crate (9.3 ft)", type: "crate", qty: 1, lengthIn: 112, widthIn: 44, heightIn: 56, weightLbs: 1180, stackable: false },
      { label: "Control Panel Skids", type: "pallet", qty: 2, lengthIn: 48, widthIn: 40, heightIn: 48, weightLbs: 710, stackable: true }
    ]
  },
  docket_2025_shift_boundary: {
    label: "Docket 2025-1 Class Shift & Bulge Boundary (2)",
    tareMode: "included",
    tarePerUnitLbs: 45,
    nonStackableCubeRule: "actual",
    quotedFreightUsd: 620,
    wiInspectionFeeUsd: 50,
    units: [
      { label: "Boxed Bathroom Fixtures", type: "pallet", qty: 2, lengthIn: 48, widthIn: 40, heightIn: 54, weightLbs: 840, stackable: true }
    ]
  }
});

/**
 * Deterministic half-away-from-zero rounding to 2 decimals for Node/Python parity.
 */
export function round2(n) {
  const num = Number(n);
  if (!Number.isFinite(num) || num === 0) return 0;
  const sign = num < 0 ? -1 : 1;
  return (sign * Math.floor(Math.abs(num) * 100 + 0.5 + 1e-12)) / 100;
}

/**
 * Deterministic half-away-from-zero integer rounding for Node/Python parity.
 */
export function roundInt(n) {
  const num = Number(n);
  if (!Number.isFinite(num) || num === 0) return 0;
  const sign = num < 0 ? -1 : 1;
  return sign * Math.floor(Math.abs(num) + 0.5 + 1e-12);
}

function fmtInt(n) {
  const s = String(roundInt(n));
  return s.replace(/\B(?=(\d{3})+(?!\d))/g, ",");
}

function fmtNum(n) {
  const rounded = round2(n);
  if (Number.isInteger(rounded)) return fmtInt(rounded);
  const parts = rounded.toFixed(2).replace(/0$/, "").split(".");
  parts[0] = parts[0].replace(/\B(?=(\d{3})+(?!\d))/g, ",");
  return parts.join(".");
}

function fmtClass(c) {
  return Number.isInteger(c) ? String(c) : String(c);
}

function isPalletType(unitType) {
  const found = UNIT_TYPES.find((u) => u.value === unitType);
  return found ? found.isPallet : true;
}

function validateNumber(val, name, min, max) {
  const n = Number(val);
  if (!Number.isFinite(n)) {
    throw new Error(`${name} must be a finite number`);
  }
  if (n < min || n > max) {
    throw new Error(`${name} must be between ${min} and ${max} (got ${n})`);
  }
  return n;
}

/**
 * Look up standard 18-class NMFC density bracket for a given density in PCF.
 */
export function lookupClass18(pcf) {
  const d = Math.max(0, Number(pcf) || 0);
  for (let i = 0; i < NMFC_18_BRACKETS.length; i += 1) {
    if (d >= NMFC_18_BRACKETS[i].minPcf) {
      return { idx: i, bracket: NMFC_18_BRACKETS[i] };
    }
  }
  const lastIdx = NMFC_18_BRACKETS.length - 1;
  return { idx: lastIdx, bracket: NMFC_18_BRACKETS[lastIdx] };
}

/**
 * Look up July 2025 NMFTA Docket 2025-1 13-subprovision density tier for a given PCF.
 */
export function lookupClass2025(pcf) {
  const d = Math.max(0, Number(pcf) || 0);
  for (let i = 0; i < DOCKET_2025_13_SCALE.length; i += 1) {
    if (d >= DOCKET_2025_13_SCALE[i].minPcf) {
      return { idx: i, tier: DOCKET_2025_13_SCALE[i] };
    }
  }
  const lastIdx = DOCKET_2025_13_SCALE.length - 1;
  return { idx: lastIdx, tier: DOCKET_2025_13_SCALE[lastIdx] };
}

/**
 * Compare standard 18-class vs. July 2025 Docket 2025-1 13-subprovision class at any PCF.
 */
export function compareDensityScales(pcf) {
  const d = validateNumber(pcf, "pcf", 0, 10000);
  const res18 = lookupClass18(d);
  const res2025 = lookupClass2025(d);
  const shiftDelta = round2(res2025.tier.cls - res18.bracket.cls18);
  const shiftDirection = shiftDelta > 0 ? "increase" : (shiftDelta < 0 ? "decrease" : "aligned");
  return {
    densityPcf: round2(d),
    standardClass18: res18.bracket.cls18,
    standardBracketLabel: res18.bracket.label,
    docket2025Class13: res2025.tier.cls,
    docket2025Subprovision: res2025.tier.sub,
    docketShiftDelta: shiftDelta,
    docketShiftFlagged: shiftDelta !== 0,
    docketShiftDirection: shiftDirection
  };
}

/**
 * Estimate floor spots and trailer linear feet for a single handling-unit row
 * assuming 96-inch usable width in a standard 53-foot dry van.
 */
export function computeLinearFeetForRow(lengthIn, widthIn, heightIn, qty, stackable) {
  const floorSpots = (stackable && heightIn <= 48) ? Math.ceil(qty / 2) : qty;
  const usableWidthIn = 96;
  let optA = Infinity;
  let optB = Infinity;
  if (widthIn <= usableWidthIn) {
    const acrossA = Math.max(1, Math.floor(usableWidthIn / widthIn));
    optA = Math.ceil(floorSpots / acrossA) * (lengthIn / 12);
  }
  if (lengthIn <= usableWidthIn) {
    const acrossB = Math.max(1, Math.floor(usableWidthIn / lengthIn));
    optB = Math.ceil(floorSpots / acrossB) * (widthIn / 12);
  }
  let best = Math.min(optA, optB);
  if (!Number.isFinite(best)) {
    best = floorSpots * (Math.max(lengthIn, widthIn) / 12);
  }
  return { floorSpots, linearFeet: best };
}

/**
 * Full multi-handling-unit LTL density, NMFC 18-class + Docket 2025-1 13-tier,
 * linear-foot rule, non-stackable vertical-cube, and W&I +2 inch overhang audit engine.
 */
export function calculateLtlDensity(rawInput) {
  if (!rawInput || typeof rawInput !== "object") {
    throw new Error("Input must be an object containing a non-empty units array");
  }
  if (!Array.isArray(rawInput.units) || rawInput.units.length === 0) {
    throw new Error("units must be a non-empty array of handling units");
  }

  const tareMode = rawInput.tareMode === undefined ? "included" : String(rawInput.tareMode);
  if (!["included", "pallets_only", "all_units"].includes(tareMode)) {
    throw new Error(`tareMode must be one of included, pallets_only, all_units (got ${tareMode})`);
  }
  const tarePerUnitLbs = rawInput.tarePerUnitLbs === undefined ? 45 : validateNumber(rawInput.tarePerUnitLbs, "tarePerUnitLbs", 0, 250);

  const nonStackableCubeRule = rawInput.nonStackableCubeRule === undefined ? "actual" : String(rawInput.nonStackableCubeRule);
  if (!["actual", "vertical_96"].includes(nonStackableCubeRule)) {
    throw new Error(`nonStackableCubeRule must be actual or vertical_96 (got ${nonStackableCubeRule})`);
  }

  const quotedFreightUsd = rawInput.quotedFreightUsd === undefined ? 485 : validateNumber(rawInput.quotedFreightUsd, "quotedFreightUsd", 0, 50000);
  const wiInspectionFeeUsd = rawInput.wiInspectionFeeUsd === undefined ? 45 : validateNumber(rawInput.wiInspectionFeeUsd, "wiInspectionFeeUsd", 0, 500);

  const rows = [];
  let totalUnitCount = 0;
  let totalNetWeightLbs = 0;
  let totalAddedTareLbs = 0;
  let totalWeightLbs = 0;
  let totalActualCubeIn = 0;
  let totalActualCubeFt = 0;
  let totalEffectiveCubeFt = 0;
  let totalBulgeCubeFt = 0;
  let totalFloorSpots = 0;
  let totalLinearFeet = 0;
  let nonStackableCount = 0;
  let maxDimIn = 0;
  let overLengthUnits = 0;
  let extremeLengthUnits = 0;
  const distinctClasses18 = new Set();
  const distinctClasses2025 = new Set();

  for (let i = 0; i < rawInput.units.length; i += 1) {
    const u = rawInput.units[i];
    if (!u || typeof u !== "object") {
      throw new Error(`units[${i}] must be an object`);
    }
    const label = String(u.label || `Handling Unit #${i + 1}`).slice(0, 60);
    const type = String(u.type || "pallet");
    const qtyRaw = u.qty === undefined ? 1 : validateNumber(u.qty, `units[${i}].qty`, 1, 500);
    const qty = Math.max(1, roundInt(qtyRaw));
    const lengthIn = validateNumber(u.lengthIn, `units[${i}].lengthIn`, 1, 636);
    const widthIn = validateNumber(u.widthIn, `units[${i}].widthIn`, 1, 102);
    const heightIn = validateNumber(u.heightIn, `units[${i}].heightIn`, 1, 110);
    const unitWeightLbs = validateNumber(u.weightLbs, `units[${i}].weightLbs`, 0.1, 50000);
    const stackable = u.stackable === undefined ? true : Boolean(u.stackable);

    const appliesTare = (tareMode === "all_units") || (tareMode === "pallets_only" && isPalletType(type));
    const addedTareUnitLbs = appliesTare ? tarePerUnitLbs : 0;
    const grossUnitWeightLbs = unitWeightLbs + addedTareUnitLbs;

    const unitActualCuIn = lengthIn * widthIn * heightIn;
    const unitActualCuFt = unitActualCuIn / 1728;
    const effectiveHeightIn = (!stackable && nonStackableCubeRule === "vertical_96") ? Math.max(heightIn, 96) : heightIn;
    const unitEffCuFt = (lengthIn * widthIn * effectiveHeightIn) / 1728;
    const unitBulgeCuFt = ((lengthIn + 2) * (widthIn + 2) * (heightIn + 2)) / 1728;

    const rowActualCuFt = unitActualCuFt * qty;
    const rowEffCuFt = unitEffCuFt * qty;
    const rowBulgeCuFt = unitBulgeCuFt * qty;
    const rowWeightLbs = grossUnitWeightLbs * qty;
    const rowActualPcf = rowActualCuFt > 0 ? rowWeightLbs / rowActualCuFt : 0;
    const rowEffPcf = rowEffCuFt > 0 ? rowWeightLbs / rowEffCuFt : 0;

    const rowClass18 = lookupClass18(rowEffPcf).bracket.cls18;
    const rowClass2025 = lookupClass2025(rowEffPcf).tier.cls;
    distinctClasses18.add(rowClass18);
    distinctClasses2025.add(rowClass2025);

    const lf = computeLinearFeetForRow(lengthIn, widthIn, heightIn, qty, stackable);
    const longest = Math.max(lengthIn, widthIn, heightIn);
    if (longest > maxDimIn) maxDimIn = longest;
    if (lengthIn >= 96 || widthIn >= 96) overLengthUnits += qty;
    if (lengthIn >= 144 || widthIn >= 144) extremeLengthUnits += qty;
    if (!stackable) nonStackableCount += qty;

    totalUnitCount += qty;
    totalNetWeightLbs += unitWeightLbs * qty;
    totalAddedTareLbs += addedTareUnitLbs * qty;
    totalWeightLbs += rowWeightLbs;
    totalActualCubeIn += unitActualCuIn * qty;
    totalActualCubeFt += rowActualCuFt;
    totalEffectiveCubeFt += rowEffCuFt;
    totalBulgeCubeFt += rowBulgeCuFt;
    totalFloorSpots += lf.floorSpots;
    totalLinearFeet += lf.linearFeet;

    rows.push({
      index: i,
      label,
      type,
      qty,
      lengthIn,
      widthIn,
      heightIn,
      effectiveHeightIn,
      unitWeightLbs,
      addedTareUnitLbs,
      grossUnitWeightLbs,
      stackable,
      rowActualCubeFt: round2(rowActualCuFt),
      rowEffectiveCubeFt: round2(rowEffCuFt),
      rowWeightLbs: round2(rowWeightLbs),
      rowActualPcf: round2(rowActualPcf),
      rowEffectivePcf: round2(rowEffPcf),
      rowClass18,
      rowClass2025,
      floorSpots: lf.floorSpots,
      linearFeet: round2(lf.linearFeet)
    });
  }

  // Side-by-side 48x40 trailer packing optimization across 96-inch usable width
  let totalSmallFloorSpots = 0;
  let smallMaxLenIn = 0;
  let nonSmallLinFt = 0;
  for (const r of rows) {
    const minFoot = Math.min(r.lengthIn, r.widthIn);
    const maxFoot = Math.max(r.lengthIn, r.widthIn);
    if (minFoot <= 48 && maxFoot <= 60) {
      totalSmallFloorSpots += r.floorSpots;
      if (maxFoot > smallMaxLenIn) smallMaxLenIn = maxFoot;
    } else {
      nonSmallLinFt += r.linearFeet;
    }
  }
  const packedLinearFeet = nonSmallLinFt + (totalSmallFloorSpots > 0 ? Math.ceil(totalSmallFloorSpots / 2) * (smallMaxLenIn / 12) : 0);
  const estimatedLinearFeet = round2(Math.min(totalLinearFeet, packedLinearFeet));

  const actualDensityPcf = totalActualCubeFt > 0 ? totalWeightLbs / totalActualCubeFt : 0;
  const effectiveDensityPcf = totalEffectiveCubeFt > 0 ? totalWeightLbs / totalEffectiveCubeFt : 0;
  const bulgeDensityPcf = totalBulgeCubeFt > 0 ? totalWeightLbs / totalBulgeCubeFt : 0;

  let vertical96CubeFt = 0;
  for (const r of rows) {
    const vh = r.stackable ? r.heightIn : Math.max(r.heightIn, 96);
    vertical96CubeFt += ((r.lengthIn * r.widthIn * vh) / 1728) * r.qty;
  }
  const vertical96Pcf = vertical96CubeFt > 0 ? totalWeightLbs / vertical96CubeFt : 0;

  const res18 = lookupClass18(effectiveDensityPcf);
  const res2025 = lookupClass2025(effectiveDensityPcf);
  const bulge18 = lookupClass18(bulgeDensityPcf);
  const bulge2025 = lookupClass2025(bulgeDensityPcf);
  const v96_18 = lookupClass18(vertical96Pcf);
  const v96_2025 = lookupClass2025(vertical96Pcf);

  const docketShiftDelta = round2(res2025.tier.cls - res18.bracket.cls18);
  const docketShiftFlagged = docketShiftDelta !== 0;
  const docketShiftDirection = docketShiftDelta > 0 ? "increase" : (docketShiftDelta < 0 ? "decrease" : "aligned");

  const nextLowerThresholdPcf = res18.bracket.minPcf;
  const pcfBufferToNextWorse18 = nextLowerThresholdPcf > 0 ? round2(effectiveDensityPcf - nextLowerThresholdPcf) : null;
  const nextWorse18 = res18.idx < NMFC_18_BRACKETS.length - 1 ? NMFC_18_BRACKETS[res18.idx + 1] : null;

  const nextLower2025Pcf = res2025.tier.minPcf;
  const pcfBufferToNextWorse2025 = nextLower2025Pcf > 0 ? round2(effectiveDensityPcf - nextLower2025Pcf) : null;

  const bulgeTriggersReclass18 = bulge18.bracket.cls18 > res18.bracket.cls18;
  const bulgeTriggersReclass2025 = bulge2025.tier.cls > res2025.tier.cls;
  const rateRatio18 = res18.bracket.rateFactor > 0 ? (bulge18.bracket.rateFactor / res18.bracket.rateFactor) : 1;
  const estReclassDeltaUsd = bulgeTriggersReclass18 ? round2(quotedFreightUsd * Math.max(0.08, rateRatio18 - 1)) : 0;
  const estNextBracketDeltaUsd = nextWorse18 ? round2(quotedFreightUsd * Math.max(0.08, (nextWorse18.rateFactor / res18.bracket.rateFactor) - 1)) : 0;

  const auditFindings = [];
  let riskScore = 10;
  let estSurchargeMinUsd = 0;
  let estSurchargeMaxUsd = 0;

  // 1. +2 inch laser dimensioner overhang / knife-edge boundary check
  if (bulgeTriggersReclass18 || bulgeTriggersReclass2025) {
    riskScore += 34;
    estSurchargeMinUsd += wiInspectionFeeUsd + estReclassDeltaUsd;
    estSurchargeMaxUsd += wiInspectionFeeUsd + Math.max(estReclassDeltaUsd, estNextBracketDeltaUsd) * 1.25;
    auditFindings.push({
      severity: "high",
      tag: "HIGH W&I RE-CLASS",
      title: "Laser Dimensioner +2 in. Overhang Triggers Immediate Re-Class",
      detail: `Adding just 2 inches of pallet overhang or carton bulge lowers density from ${effectiveDensityPcf.toFixed(2)} PCF to ${bulgeDensityPcf.toFixed(2)} PCF, bumping 18-Class from Class ${fmtClass(res18.bracket.cls18)} to Class ${fmtClass(bulge18.bracket.cls18)} (Docket 2025-1: Class ${fmtClass(res2025.tier.cls)} to Class ${fmtClass(bulge2025.tier.cls)}). Estimated W&I invoice jump: ~$${fmtInt(wiInspectionFeeUsd + estReclassDeltaUsd)} (including $${fmtNum(wiInspectionFeeUsd)} W&I fee).`
    });
  } else if (pcfBufferToNextWorse18 !== null && pcfBufferToNextWorse18 < 1.2) {
    riskScore += 18;
    estSurchargeMaxUsd += wiInspectionFeeUsd + estNextBracketDeltaUsd;
    auditFindings.push({
      severity: "warn",
      tag: "CLOSE BOUNDARY",
      title: "Tight Density Margin Above Next Higher Class",
      detail: `Your effective density (${effectiveDensityPcf.toFixed(2)} PCF) sits only ${pcfBufferToNextWorse18.toFixed(2)} PCF above the ${nextLowerThresholdPcf} PCF threshold. Verify scale weight and trim shrink-wrap tails so dock dimensioners do not cross into Class ${fmtClass(nextWorse18 ? nextWorse18.cls18 : res18.bracket.cls18)}.`
    });
  } else {
    auditFindings.push({
      severity: "good",
      tag: "SAFE BUFFER",
      title: "Solid Density Buffer Against +2 in. Dimensioner Tolerance",
      detail: `Even with +2 inches added to every dimension (${bulgeDensityPcf.toFixed(2)} PCF), the shipment remains inside Class ${fmtClass(res18.bracket.cls18)} (18-Class) and Class ${fmtClass(res2025.tier.cls)} (Docket 2025-1).`
    });
  }

  // 2. Non-stackable 96-inch vertical cube preview check
  if (nonStackableCount > 0) {
    const v96Jump = v96_18.bracket.cls18 > res18.bracket.cls18 || v96_2025.tier.cls > res2025.tier.cls;
    riskScore += v96Jump ? 22 : 12;
    estSurchargeMinUsd += 150;
    estSurchargeMaxUsd += 350;
    auditFindings.push({
      severity: "warn",
      tag: "NON-STACKABLE",
      title: `${nonStackableCount} Non-Stackable Unit${nonStackableCount > 1 ? "s" : ""} on Shipment`,
      detail: `Carriers typically assess $150 to $350 for non-stackable freight. If your carrier applies a 96-inch vertical-cube tariff rule, effective density drops to ${vertical96Pcf.toFixed(2)} PCF (Class ${fmtClass(v96_18.bracket.cls18)} / Docket 2025-1 Class ${fmtClass(v96_2025.tier.cls)}).`
    });
  }

  // 3. Linear Foot Rule (>=12 ft) & Cubic Capacity Rule (>=750 cu ft & <6 PCF)
  const lfrTriggered = estimatedLinearFeet >= 12 || (totalActualCubeFt >= 750 && actualDensityPcf < 6);
  if (lfrTriggered) {
    riskScore += 24;
    estSurchargeMinUsd += 250;
    estSurchargeMaxUsd += 850;
    auditFindings.push({
      severity: "high",
      tag: "LINEAR FOOT RULE",
      title: `Linear Foot / Cubic Capacity Rule Triggered (${estimatedLinearFeet.toFixed(1)} lin ft, ${round2(totalActualCubeFt).toFixed(2)} cu ft)`,
      detail: "Most national LTL tariffs trigger Capacity Load or Linear Foot Rules at 12+ linear feet (or 750+ cu ft under 6 PCF), overriding standard class discounts with per-foot or minimum-weight spot rates. Compare against partial-truckload (PTL) or volume LTL quotes."
    });
  } else if (estimatedLinearFeet >= 10) {
    riskScore += 10;
    auditFindings.push({
      severity: "warn",
      tag: "NEAR LFR LIMIT",
      title: `Approaching 12-Foot Linear Foot Rule Threshold (${estimatedLinearFeet.toFixed(1)} lin ft)`,
      detail: `At ${estimatedLinearFeet.toFixed(1)} linear feet, adding a single extra non-stackable skid or turning a pallet lengthwise can trigger carrier Linear Foot Rule penalties.`
    });
  }

  // 4. Over-Length (>=96 in) and Extreme Length (>=144 in) check
  if (extremeLengthUnits > 0 || overLengthUnits > 0) {
    riskScore += extremeLengthUnits > 0 ? 22 : 14;
    estSurchargeMinUsd += extremeLengthUnits > 0 ? 300 : 125;
    estSurchargeMaxUsd += extremeLengthUnits > 0 ? 650 : 350;
    auditFindings.push({
      severity: extremeLengthUnits > 0 ? "high" : "warn",
      tag: extremeLengthUnits > 0 ? "EXTREME LENGTH >=12 FT" : "OVER-LENGTH >=8 FT",
      title: `Long-Freight Handling Surcharge Exposure (Max Dimension: ${fmtNum(maxDimIn)} in.)`,
      detail: "Handling units 96 inches (8 ft) or longer trigger LTL Over-Length / Extreme Length accessorials ($125 to $350 for 8 to 11.9 ft; $300 to $650+ at 12+ ft) and require pallet-jack/forklift clearance verification."
    });
  }

  // 5. Mixed-Class BOL (NMFC Item 640) & Pallet Tare confirmation
  if (distinctClasses18.size > 1) {
    riskScore += 8;
    auditFindings.push({
      severity: "warn",
      tag: "MIXED-CLASS BOL",
      title: `Mixed-Density Handling Units Detected (${distinctClasses18.size} Distinct Classes)`,
      detail: "Listing mixed-class items together on one BOL line causes carriers to rate the entire shipment at the highest (worst) class under NMFC Item 640. Itemize each handling unit's exact weight, dimensions, and NMFC item number separately on the BOL."
    });
  }
  if (tareMode === "included") {
    auditFindings.push({
      severity: "good",
      tag: "TARE CHECK",
      title: "Confirm Gross Weight Includes Wood Pallet & Dunnage",
      detail: `You selected gross weight entered. Verify each pallet's 40 to 50 lb wood tare is included in your tendered weight; an understated BOL triggers a carrier re-weigh adjustment plus a $${fmtNum(wiInspectionFeeUsd)} W&I fee.`
    });
  }

  riskScore = Math.min(100, Math.max(5, roundInt(riskScore)));
  const wiRiskBand = riskScore >= 60 ? "High W&I Audit Risk" : (riskScore >= 30 ? "Moderate Re-Class Risk" : "Low Audit Risk");
  const wiRiskClass = riskScore >= 60 ? "high" : (riskScore >= 30 ? "warn" : "good");
  const trailerCubePct = round2((totalActualCubeFt / 3800) * 100);

  return {
    inputs: {
      tareMode,
      tarePerUnitLbs,
      nonStackableCubeRule,
      quotedFreightUsd,
      wiInspectionFeeUsd
    },
    rows,
    totalUnitCount,
    totalNetWeightLbs: round2(totalNetWeightLbs),
    totalAddedTareLbs: round2(totalAddedTareLbs),
    totalWeightLbs: round2(totalWeightLbs),
    totalActualCubeIn: roundInt(totalActualCubeIn),
    totalActualCubeFt: round2(totalActualCubeFt),
    totalEffectiveCubeFt: round2(totalEffectiveCubeFt),
    trailerCubePct,
    actualDensityPcf: round2(actualDensityPcf),
    effectiveDensityPcf: round2(effectiveDensityPcf),
    bulgeDensityPcf: round2(bulgeDensityPcf),
    vertical96Pcf: round2(vertical96Pcf),
    vertical96Class18: v96_18.bracket.cls18,
    vertical96Class2025: v96_2025.tier.cls,
    totalFloorSpots,
    estimatedLinearFeet,
    lfrTriggered,
    nonStackableCount,
    maxDimIn,
    overLengthUnits,
    extremeLengthUnits,
    standardClass18: res18.bracket.cls18,
    standardBracketIndex: res18.idx,
    standardBracketLabel: res18.bracket.label,
    docket2025Class13: res2025.tier.cls,
    docket2025Subprovision: res2025.tier.sub,
    docketShiftDelta,
    docketShiftFlagged,
    docketShiftDirection,
    bulgeClass18: bulge18.bracket.cls18,
    bulgeClass2025: bulge2025.tier.cls,
    bulgeTriggersReclass18,
    bulgeTriggersReclass2025,
    pcfBufferToNextWorse18,
    pcfBufferToNextWorse2025,
    wiRiskScore: riskScore,
    wiRiskBand,
    wiRiskClass,
    estSurchargeMinUsd: roundInt(estSurchargeMinUsd),
    estSurchargeMaxUsd: roundInt(estSurchargeMaxUsd),
    auditFindings
  };
}

/**
 * Format a clean dock/BOL plain-text specification sheet from a calculated model.
 */
export function formatSpecSheet(m) {
  const lines = [
    "STRONG TOWER CONSULTING, LLC - LTL FREIGHT DENSITY & NMFC SPEC SHEET",
    "=====================================================================",
    `Effective Density (PCF):        ${m.effectiveDensityPcf.toFixed(2)} PCF (Actual: ${m.actualDensityPcf.toFixed(2)} PCF)`,
    `Standard 18-Class NMFC Lookup:  Class ${fmtClass(m.standardClass18)} (${m.standardBracketLabel})`,
    `Docket 2025-1 (13-Tier) Lookup: Class ${fmtClass(m.docket2025Class13)} (${m.docket2025Subprovision})`,
    `Docket 2025-1 Shift Delta:      ${m.docketShiftFlagged ? `${m.docketShiftDelta > 0 ? "+" : ""}${m.docketShiftDelta} (${m.docketShiftDirection.toUpperCase()})` : "0 (ALIGNED)"}`,
    `Total Handling Units:           ${m.totalUnitCount} units (${m.nonStackableCount} non-stackable)`,
    `Total Gross Weight:             ${fmtNum(m.totalWeightLbs)} lbs (Net: ${fmtNum(m.totalNetWeightLbs)} lbs + Added Tare: ${fmtNum(m.totalAddedTareLbs)} lbs)`,
    `Total Cubic Volume:             ${m.totalEffectiveCubeFt.toFixed(2)} cu ft effective (${m.totalActualCubeFt.toFixed(2)} cu ft actual / ${fmtInt(m.totalActualCubeIn)} cu in)`,
    `Estimated Trailer Space:        ${m.estimatedLinearFeet.toFixed(1)} linear ft (${m.totalFloorSpots} floor spots, ${m.trailerCubePct.toFixed(1)}% of 53' cube)`,
    `Linear Foot Rule (>=12 ft):     ${m.lfrTriggered ? "TRIGGERED - Check Volume LTL / PTL" : "Clear (Under 12 lin ft)"}`,
    `W&I Re-Class Risk Audit:        ${m.wiRiskScore}/100 (${m.wiRiskBand}) | +2 in. Bulge Test: ${m.bulgeDensityPcf.toFixed(2)} PCF -> Class ${fmtClass(m.bulgeClass18)} / 2025-1 Class ${fmtClass(m.bulgeClass2025)}`,
    "",
    "HANDLING UNIT SCHEDULE"
  ];
  m.rows.forEach((r, idx) => {
    lines.push(
      `  ${idx + 1}. ${r.label} [${r.type}] x${r.qty} | ${fmtNum(r.lengthIn)}x${fmtNum(r.widthIn)}x${fmtNum(r.heightIn)} in. | ${fmtNum(r.rowWeightLbs)} lbs gross | ${r.rowEffectiveCubeFt.toFixed(2)} cu ft | ${r.rowEffectivePcf.toFixed(2)} PCF | 18-Cl ${fmtClass(r.rowClass18)} / 2025-1 Cl ${fmtClass(r.rowClass2025)} | ${r.stackable ? "Stackable" : "NON-STACKABLE"}`
    );
  });
  lines.push("");
  lines.push("W&I AUDIT FINDINGS");
  m.auditFindings.forEach((f) => {
    lines.push(`  [${f.tag}] ${f.title}: ${f.detail}`);
  });
  lines.push("");
  lines.push("Reference: https://strongtoweronline.com/calculators/ltl-freight-class-density-and-nmfc-calculator");
  lines.push("Strong Tower Consulting, LLC | Forest City, IA | 763-244-1373");
  return lines.join("\n");
}
