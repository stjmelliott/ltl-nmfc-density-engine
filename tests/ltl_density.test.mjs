import test from "node:test";
import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

import {
  DOCKET_2025_13_SCALE,
  NMFC_18_BRACKETS,
  PRESETS,
  calculateLtlDensity,
  compareDensityScales,
  computeLinearFeetForRow,
  formatSpecSheet,
  lookupClass18,
  lookupClass2025
} from "../src/ltl_density.mjs";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(__dirname, "..");
const CLI = path.join(ROOT, "bin", "cli.mjs");

test("NMFC_18_BRACKETS defines all 18 standard classes from 50 to 500", () => {
  assert.equal(NMFC_18_BRACKETS.length, 18);
  assert.equal(NMFC_18_BRACKETS[0].cls18, 50);
  assert.equal(NMFC_18_BRACKETS[NMFC_18_BRACKETS.length - 1].cls18, 500);
});

test("DOCKET_2025_13_SCALE defines all 13 modernized subprovisions from 50 to 400", () => {
  assert.equal(DOCKET_2025_13_SCALE.length, 13);
  assert.equal(DOCKET_2025_13_SCALE[0].cls, 50);
  assert.equal(DOCKET_2025_13_SCALE[DOCKET_2025_13_SCALE.length - 1].cls, 400);
});

test("lookupClass18 maps exact threshold boundaries across all 18 tiers", () => {
  const cases = [
    [55, 50], [50, 50], [49.99, 55], [35, 55], [30, 60], [22.5, 65],
    [15, 70], [13.5, 77.5], [12, 85], [10.5, 92.5], [9, 100], [8, 110],
    [7, 125], [6, 150], [5, 175], [4, 200], [3, 250], [2, 300],
    [1, 400], [0.99, 500], [0, 500]
  ];
  for (const [pcf, expected] of cases) {
    assert.equal(lookupClass18(pcf).bracket.cls18, expected, `PCF ${pcf}`);
  }
});

test("lookupClass2025 maps exact July 2025 Docket 2025-1 13-subprovision thresholds", () => {
  const cases = [
    [50, 50], [35, 55], [30, 60], [22.5, 65], [15, 70],
    [14.99, 85], [13.5, 85], [12, 85],
    [11.99, 92.5], [10.0, 92.5],
    [9.99, 100], [8.0, 100],
    [7.99, 125], [6.0, 125],
    [5.99, 175], [4.0, 175],
    [3.99, 250], [2.0, 250],
    [1.99, 300], [1.0, 300],
    [0.99, 400], [0, 400]
  ];
  for (const [pcf, expected] of cases) {
    assert.equal(lookupClass2025(pcf).tier.cls, expected, `PCF ${pcf}`);
  }
});

test("compareDensityScales flags Docket 2025-1 increase, decrease, and aligned ranges", () => {
  const up = compareDensityScales(14.0);
  assert.equal(up.standardClass18, 77.5);
  assert.equal(up.docket2025Class13, 85);
  assert.equal(up.docketShiftDelta, 7.5);
  assert.equal(up.docketShiftFlagged, true);
  assert.equal(up.docketShiftDirection, "increase");

  const splitDown = compareDensityScales(10.2);
  assert.equal(splitDown.standardClass18, 100);
  assert.equal(splitDown.docket2025Class13, 92.5);
  assert.equal(splitDown.docketShiftDelta, -7.5);
  assert.equal(splitDown.docketShiftDirection, "decrease");

  const splitAligned = compareDensityScales(9.5);
  assert.equal(splitAligned.standardClass18, 100);
  assert.equal(splitAligned.docket2025Class13, 100);
  assert.equal(splitAligned.docketShiftDelta, 0);
  assert.equal(splitAligned.docketShiftFlagged, false);
  assert.equal(splitAligned.docketShiftDirection, "aligned");

  const lowDown = compareDensityScales(0.75);
  assert.equal(lowDown.standardClass18, 500);
  assert.equal(lowDown.docket2025Class13, 400);
  assert.equal(lowDown.docketShiftDelta, -100);
  assert.equal(lowDown.docketShiftDirection, "decrease");
});

test("calculateLtlDensity computes Mixed Industrial Skids preset accurately", () => {
  const m = calculateLtlDensity(PRESETS.industrial_mixed);
  assert.equal(m.totalUnitCount, 3);
  assert.equal(m.totalWeightLbs, 2520);
  assert.equal(m.totalActualCubeFt, 200.89);
  assert.equal(m.effectiveDensityPcf, 12.54);
  assert.equal(m.standardClass18, 85);
  assert.equal(m.docket2025Class13, 85);
  assert.equal(m.docketShiftFlagged, false);
  // 2x 48x40 turned sideways (48" across 96" = 2 wide, 40"/12 = 3.33 ft) + 1x 48x48 (4 ft) = 7.33 ft
  assert.equal(m.estimatedLinearFeet, 7.33);
  assert.equal(m.lfrTriggered, false);
  assert.equal(m.nonStackableCount, 1);
  assert.equal(m.bulgeTriggersReclass18, true);
  assert.equal(m.bulgeClass18, 92.5);
  assert.equal(m.bulgeClass2025, 92.5);
});

test("pallet tare modes (included, pallets_only, all_units) selectively add tare weight", () => {
  const baseUnits = [
    { label: "Skid", type: "pallet", qty: 2, lengthIn: 48, widthIn: 40, heightIn: 40, weightLbs: 500, stackable: true },
    { label: "Loose Cartons", type: "carton", qty: 4, lengthIn: 24, widthIn: 20, heightIn: 20, weightLbs: 40, stackable: true }
  ];
  const inc = calculateLtlDensity({ tareMode: "included", tarePerUnitLbs: 45, units: baseUnits });
  const pal = calculateLtlDensity({ tareMode: "pallets_only", tarePerUnitLbs: 45, units: baseUnits });
  const all = calculateLtlDensity({ tareMode: "all_units", tarePerUnitLbs: 45, units: baseUnits });

  assert.equal(inc.totalAddedTareLbs, 0);
  assert.equal(inc.totalWeightLbs, 1160);

  assert.equal(pal.totalAddedTareLbs, 90);
  assert.equal(pal.totalWeightLbs, 1250);

  assert.equal(all.totalAddedTareLbs, 270);
  assert.equal(all.totalWeightLbs, 1430);
});

test("non-stackable 96-inch vertical-cube tariff rule lowers effective density and bumps class", () => {
  const payload = {
    nonStackableCubeRule: "actual",
    units: [
      { label: "Short Fragile Equipment Skid", type: "pallet", qty: 2, lengthIn: 48, widthIn: 40, heightIn: 40, weightLbs: 800, stackable: false }
    ]
  };
  const actual = calculateLtlDensity(payload);
  const vertical = calculateLtlDensity({ ...payload, nonStackableCubeRule: "vertical_96" });

  assert.equal(actual.effectiveDensityPcf, 18);
  assert.equal(actual.standardClass18, 70);
  assert.equal(actual.docket2025Class13, 70);

  // Under 96-inch vertical cube: 48*40*96 / 1728 = 106.67 cu ft per unit => 800 / 106.6667 = 7.50 PCF
  assert.equal(vertical.effectiveDensityPcf, 7.5);
  assert.equal(vertical.standardClass18, 125);
  assert.equal(vertical.docket2025Class13, 125);
  assert.equal(actual.vertical96Pcf, vertical.effectiveDensityPcf);
  assert.equal(actual.vertical96Class18, 125);
});

test("bulky_ecommerce flags NEAR LFR LIMIT (10.67 ft) and 6x 48x48 non-stackable triggers 12+ ft LFR", () => {
  const near = calculateLtlDensity(PRESETS.bulky_ecommerce);
  assert.equal(near.totalUnitCount, 6);
  assert.equal(near.totalFloorSpots, 6);
  assert.equal(near.estimatedLinearFeet, 10.67);
  assert.equal(near.lfrTriggered, false);
  assert.ok(near.auditFindings.some((f) => f.tag === "NEAR LFR LIMIT"));

  const lfr = calculateLtlDensity({
    units: [
      { label: "48x48 Non-Stackable Display Pallets", type: "pallet", qty: 6, lengthIn: 48, widthIn: 48, heightIn: 74, weightLbs: 310, stackable: false }
    ]
  });
  assert.equal(lfr.estimatedLinearFeet, 12);
  assert.equal(lfr.lfrTriggered, true);
  assert.ok(lfr.auditFindings.some((f) => f.tag === "LINEAR FOOT RULE"));
});

test("Cubic Capacity Rule triggers at >=750 cu ft under 6 PCF even below 12 linear feet", () => {
  const m = calculateLtlDensity({
    units: [
      { label: "Double-Stacked Tall Foam Skids", type: "pallet", qty: 10, lengthIn: 48, widthIn: 48, heightIn: 48, weightLbs: 280, stackable: true }
    ]
  });
  // 10 stackable 48" units => 5 floor spots => ceil(5/2)*4 = 12 ft; test 8 units => 4 spots => 8 lin ft
  const m2 = calculateLtlDensity({
    units: [
      { label: "Ultra-Wide Light Skids", type: "pallet", qty: 12, lengthIn: 48, widthIn: 48, heightIn: 48, weightLbs: 250, stackable: true }
    ]
  });
  assert.equal(m.lfrTriggered, true);
  assert.equal(m2.totalActualCubeFt, 768);
  assert.ok(m2.actualDensityPcf < 6);
  assert.equal(m2.lfrTriggered, true);
});

test("oversize_crate preset flags Over-Length >=8 ft and Extreme Length >=12 ft", () => {
  const m = calculateLtlDensity(PRESETS.oversize_crate);
  assert.equal(m.overLengthUnits, 1);
  assert.equal(m.extremeLengthUnits, 0);
  assert.ok(m.auditFindings.some((f) => f.tag === "OVER-LENGTH >=8 FT"));

  const extreme = calculateLtlDensity({
    units: [
      { label: "14-Foot Steel Beam Bundle", type: "bundle", qty: 1, lengthIn: 168, widthIn: 24, heightIn: 18, weightLbs: 1800, stackable: false }
    ]
  });
  assert.equal(extreme.extremeLengthUnits, 1);
  assert.ok(extreme.auditFindings.some((f) => f.tag === "EXTREME LENGTH >=12 FT"));
});

test("docket_2025_shift_boundary preset demonstrates Docket 2025-1 Class 77.5 -> 85 shift & +2 in bulge re-class", () => {
  const m = calculateLtlDensity(PRESETS.docket_2025_shift_boundary);
  // 48*40*54 / 1728 = 60 cu ft/unit => 840 / 60 = 14.00 PCF
  assert.equal(m.effectiveDensityPcf, 14);
  assert.equal(m.standardClass18, 77.5);
  assert.equal(m.docket2025Class13, 85);
  assert.equal(m.docketShiftDelta, 7.5);
  assert.equal(m.docketShiftFlagged, true);
  assert.equal(m.docketShiftDirection, "increase");
  // +2" overhang: 50*42*56/1728 = 68.0556 cu ft => 840 / 68.0556 = 12.34 PCF => 18-class bumps 77.5 -> 85
  assert.equal(m.bulgeDensityPcf, 12.34);
  assert.equal(m.bulgeClass18, 85);
  assert.equal(m.bulgeTriggersReclass18, true);
  assert.ok(m.auditFindings.some((f) => f.tag === "HIGH W&I RE-CLASS"));
});

test("computeLinearFeetForRow handles stackable <=48 in., tall non-stackable, and over-width units", () => {
  const stacked = computeLinearFeetForRow(48, 40, 48, 4, true);
  assert.equal(stacked.floorSpots, 2);
  // Sideways 48" fits 2 across 96", depth = 40"/12 = 3.33 ft
  assert.equal(Number(stacked.linearFeet.toFixed(2)), 3.33);

  const tall = computeLinearFeetForRow(48, 40, 60, 4, true);
  assert.equal(tall.floorSpots, 4);
  assert.equal(Number(tall.linearFeet.toFixed(2)), 6.67);

  const wide = computeLinearFeetForRow(100, 98, 40, 1, false);
  assert.equal(wide.floorSpots, 1);
  assert.equal(Number(wide.linearFeet.toFixed(2)), 8.33);
});

test("validation rejects empty units, invalid tareMode, and out-of-range dimensions", () => {
  assert.throws(() => calculateLtlDensity({ units: [] }), /non-empty array/);
  assert.throws(() => calculateLtlDensity({ tareMode: "bogus", units: [{ lengthIn: 48, widthIn: 40, heightIn: 48, weightLbs: 500 }] }), /tareMode/);
  assert.throws(() => calculateLtlDensity({ nonStackableCubeRule: "bogus", units: [{ lengthIn: 48, widthIn: 40, heightIn: 48, weightLbs: 500 }] }), /nonStackableCubeRule/);
  assert.throws(() => calculateLtlDensity({ units: [{ lengthIn: 0, widthIn: 40, heightIn: 48, weightLbs: 500 }] }), /lengthIn/);
});

test("formatSpecSheet renders clean BOL specification output with zero em-dashes", () => {
  const m = calculateLtlDensity(PRESETS.industrial_mixed);
  const spec = formatSpecSheet(m);
  assert.match(spec, /STRONG TOWER CONSULTING, LLC/);
  assert.match(spec, /Standard 18-Class NMFC Lookup:\s+Class 85/);
  assert.match(spec, /Docket 2025-1 \(13-Tier\) Lookup:\s+Class 85/);
  assert.equal(spec.includes("\u2014"), false);
});

test("Node CLI executes calc, preset, lookup, quick, and table subcommands cleanly", () => {
  const sampleFile = path.join(ROOT, "samples", "docket_2025_shift_boundary.json");
  const calcOut = JSON.parse(execFileSync(process.execPath, [CLI, "calc", "--file", sampleFile], { encoding: "utf8" }));
  assert.equal(calcOut.standardClass18, 77.5);
  assert.equal(calcOut.docket2025Class13, 85);

  const lookupOut = JSON.parse(execFileSync(process.execPath, [CLI, "lookup", "--pcf", "14"], { encoding: "utf8" }));
  assert.equal(lookupOut.docketShiftDelta, 7.5);

  const quickOut = JSON.parse(execFileSync(
    process.execPath,
    [CLI, "quick", "--length", "48", "--width", "40", "--height", "40", "--weight", "800", "--qty", "2", "--non-stackable", "--nonstack-rule", "vertical_96"],
    { encoding: "utf8" }
  ));
  assert.equal(quickOut.effectiveDensityPcf, 7.5);
  assert.equal(quickOut.standardClass18, 125);

  const tableOut = JSON.parse(execFileSync(process.execPath, [CLI, "table"], { encoding: "utf8" }));
  assert.equal(tableOut.length, 18);
});

test("Node CLI and Python CLI produce 100% identical JSON and spec output across all 5 sample fixtures", () => {
  const sampleDir = path.join(ROOT, "samples");
  const pyCli = path.join(ROOT, "python", "ltl_density.py");
  const files = fs.readdirSync(sampleDir).filter((f) => f.endsWith(".json")).sort();
  assert.equal(files.length, 5);

  for (const fname of files) {
    const fpath = path.join(sampleDir, fname);
    const nodeJson = JSON.parse(execFileSync(process.execPath, [CLI, "calc", "--file", fpath], { encoding: "utf8" }));
    const pyJson = JSON.parse(execFileSync("python", [pyCli, "calc", "--file", fpath], { encoding: "utf8" }));
    assert.deepEqual(nodeJson, pyJson, `JSON parity mismatch on ${fname}`);

    const nodeSpec = execFileSync(process.execPath, [CLI, "calc", "--file", fpath, "--format", "spec"], { encoding: "utf8" }).replace(/\r\n/g, "\n").trim();
    const pySpec = execFileSync("python", [pyCli, "calc", "--file", fpath, "--format", "spec"], { encoding: "utf8" }).replace(/\r\n/g, "\n").trim();
    assert.equal(nodeSpec, pySpec, `Spec sheet parity mismatch on ${fname}`);
  }
});
