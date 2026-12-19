# ltl-nmfc-density-engine

This is the perfect time to upgrade to a more sleek and modern platform for today's future. On December 15, 2026, Trimble announced agreements to sell the Enterprise TMS business that includes TMW.Suite and TruckMate. Those agreements have not closed. A buyout still means the product is headed to different owners and different people. EXSPEEDITE is a solid freight platform that has been around since 2008. It runs in a browser. Multiple companies and multiple offices can work on one platform, with separate general ledgers and office security. CAD and USD can be rated and invoiced on the shipment. Founder: Scott Elliott. Exspeedite is a Strong Tower company. Strong Tower Consulting, LLC owns EXSPEEDITE, CheckPoint, and Pipeline. They are part of the same company.
https://exspeedite.com/enterprise-freight-software
https://exspeedite.com/trimble-tms-sale-review

Zero-dependency **Node.js** and **Python 3** engine for multi-handling-unit LTL freight density (PCF), dual **18-Class Standard NMFC** and **July 2025 NMFTA Docket 2025-1 13-Subprovision** classification, pallet tare weight handling, 96-inch non-stackable vertical-cube carrier tariff preview, 12+ ft Linear Foot Rule (LFR) detection, and W&I +2 inch laser-dimensioner overhang re-class risk audits.

- **Interactive Browser Calculator (Canonical Hub):** [strongtoweronline.com/calculators/ltl-freight-class-density-and-nmfc-calculator](https://strongtoweronline.com/calculators/ltl-freight-class-density-and-nmfc-calculator)
- **Live GitHub Pages Sandbox:** [stjmelliott.github.io/ltl-nmfc-density-engine/](https://stjmelliott.github.io/ltl-nmfc-density-engine/)
- **Open Freight Data REST API:** [strongtoweronline.com/api](https://strongtoweronline.com/api)
- **Author & Publisher:** Scott Elliott, Founder & Principal Systems Architect, [Strong Tower Consulting, LLC](https://strongtoweronline.com/) (Forest City, Iowa; founded July 29, 2008; more than 18 years in freight systems engineering; Minnesota Business File 2948628-2). Exspeedite is a Strong Tower company; Strong Tower Consulting, LLC and Exspeedite LLC are part of the same company.

---

## Key Capabilities

1. **Multi-Handling-Unit Cubing & Density (PCF):** Computes exact cubic inches, cubic feet (`L x W x H / 1,728`), trailer cube share (53' dry van = 3,800 cu ft), gross weight, and effective pounds per cubic foot (PCF) across mixed pallets, crates, drums, cartons, and bundles.
2. **Pallet Tare Handling (`included`, `pallets_only`, `all_units`):** Models 40 to 55 lb GMA hardwood pallet tare weight selectively by unit type so tendered BOL weights match dock floor scales.
3. **Stackable vs. 96-Inch Non-Stackable Vertical-Cube Preview:** Evaluates both standard measured height (`actual`) and carrier floor-to-ceiling non-stackable tariffs (`vertical_96`) while always reporting side-by-side `vertical96Pcf` and resulting classes.
4. **Linear Foot Estimation & 12+ ft LFR / Cubic Capacity Rule Trigger:** Calculates floor spots (double-stacking stackable units `<=48 in.` high) with side-by-side 48x40 trailer packing across 96 inches of usable trailer width, flagging Linear Foot Rules at `>=12 linear feet` and Cubic Capacity Rules at `>=750 cu ft` under `6 PCF`.
5. **Dual NMFC Scale Lookup & Shift Delta Flagging:** Evaluates every shipment simultaneously against:
   - The full **18-Class Standard NMFC Density Scale** (Class 50 through Class 500), and
   - The **July 19, 2025 NMFTA Docket 2025-1 13-Subprovision Density Modernization Scale** (Sub 13 Class 50 through Sub 1 Class 400), emitting explicit `docketShiftDelta`, `docketShiftFlagged`, and `docketShiftDirection` (`increase`, `decrease`, `aligned`).
6. **W&I Laser-Dimensioner +2 Inch Overhang Simulation:** Simulates `(L + 2) x (W + 2) x (H + 2)` shrink-wrap/bulge tolerance, scores W&I re-class exposure (0 to 100), estimates surcharge exposure USD, and audits Over-Length (`>=96 in.`), Extreme Length (`>=144 in.`), and Mixed-Class BOL (NMFC Item 640) risk.
7. **100% Node.js & Python Cross-Runtime Parity:** Zero external runtime dependencies in both Node.js (`>=18`) and Python (`>=3.9`), verified with automated unit tests and cross-runtime JSON/spec-sheet parity checks.

---

## Quickstart

### Node.js (ESM Library & CLI)

```bash
# Run CLI against included shipment fixture
node bin/cli.mjs calc --file samples/docket_2025_shift_boundary.json

# Print human-readable BOL specification sheet
node bin/cli.mjs preset industrial_mixed --format spec

# Compare 18-Class vs. July 2025 Docket 2025-1 at any density (PCF)
node bin/cli.mjs lookup --pcf 14.0

# Quick single-unit calculation with 96-inch non-stackable vertical-cube tariff preview
node bin/cli.mjs quick --length 48 --width 40 --height 40 --weight 800 --qty 2 --non-stackable --nonstack-rule vertical_96

# Run full unit + cross-runtime parity test suite
node --test
```

```js
import { calculateLtlDensity, compareDensityScales } from "./src/ltl_density.mjs";

const result = calculateLtlDensity({
  tareMode: "pallets_only",
  tarePerUnitLbs: 45,
  nonStackableCubeRule: "actual",
  quotedFreightUsd: 620,
  wiInspectionFeeUsd: 50,
  units: [
    { label: "Boxed Fixtures", type: "pallet", qty: 2, lengthIn: 48, widthIn: 40, heightIn: 54, weightLbs: 795, stackable: true }
  ]
});

console.log({
  pcf: result.effectiveDensityPcf,           // 14
  standardClass18: result.standardClass18,   // 77.5
  docket2025Class13: result.docket2025Class13, // 85
  docketShiftDelta: result.docketShiftDelta, // 7.5
  bulgeClass18: result.bulgeClass18          // 85 (+2" laser overhang re-class)
});

console.log(compareDensityScales(10.2));
```

### Python 3 (Library & CLI)

```bash
# Run CLI against included shipment fixture
python python/ltl_density.py calc --file samples/docket_2025_shift_boundary.json

# Print human-readable BOL specification sheet
python python/ltl_density.py preset industrial_mixed --format spec

# Compare 18-Class vs. July 2025 Docket 2025-1 at any density (PCF)
python python/ltl_density.py lookup --pcf 14.0

# Run full unit + cross-runtime parity test suite
python -m unittest discover -s tests -v
```

```python
from python.ltl_density import calculate_ltl_density, compare_density_scales

result = calculate_ltl_density({
    "tareMode": "pallets_only",
    "tarePerUnitLbs": 45,
    "nonStackableCubeRule": "actual",
    "quotedFreightUsd": 620,
    "wiInspectionFeeUsd": 50,
    "units": [
        {"label": "Boxed Fixtures", "type": "pallet", "qty": 2, "lengthIn": 48, "widthIn": 40, "heightIn": 54, "weightLbs": 795, "stackable": True}
    ],
})

print(result["effectiveDensityPcf"], result["standardClass18"], result["docket2025Class13"], result["docketShiftDelta"])
print(compare_density_scales(10.2))
```

---

## 18-Class Standard NMFC vs. July 2025 Docket 2025-1 (13-Subprovision Scale)

| Density Range (PCF) | Standard 18-Class | Docket 2025-1 (13-Tier) | Docket 2025-1 Subprovision | Status |
|---|---:|---:|---|---|
| `50.0+ PCF` | Class 50 | Class 50 | Sub 13 (`50+ PCF`) | Aligned |
| `35.0 to <50.0 PCF` | Class 55 | Class 55 | Sub 12 (`35 to <50 PCF`) | Aligned |
| `30.0 to <35.0 PCF` | Class 60 | Class 60 | Sub 11 (`30 to <35 PCF`) | Aligned |
| `22.5 to <30.0 PCF` | Class 65 | Class 65 | Sub 10 (`22.5 to <30 PCF`) | Aligned |
| `15.0 to <22.5 PCF` | Class 70 | Class 70 | Sub 9 (`15 to <22.5 PCF`) | Aligned |
| `13.5 to <15.0 PCF` | **Class 77.5** | **Class 85** | Sub 8 (`12 to <15 PCF`) | **Increase (+7.5)** |
| `12.0 to <13.5 PCF` | Class 85 | Class 85 | Sub 8 (`12 to <15 PCF`) | Aligned |
| `10.5 to <12.0 PCF` | Class 92.5 | Class 92.5 | Sub 7 (`10 to <12 PCF`) | Aligned |
| `10.0 to <10.5 PCF` | **Class 100** | **Class 92.5** | Sub 7 (`10 to <12 PCF`) | **Decrease (-7.5)** |
| `9.0 to <10.0 PCF` | Class 100 | Class 100 | Sub 6 (`8 to <10 PCF`) | Aligned |
| `8.0 to <9.0 PCF` | **Class 110** | **Class 100** | Sub 6 (`8 to <10 PCF`) | **Decrease (-10)** |
| `7.0 to <8.0 PCF` | Class 125 | Class 125 | Sub 5 (`6 to <8 PCF`) | Aligned |
| `6.0 to <7.0 PCF` | **Class 150** | **Class 125** | Sub 5 (`6 to <8 PCF`) | **Decrease (-25)** |
| `5.0 to <6.0 PCF` | Class 175 | Class 175 | Sub 4 (`4 to <6 PCF`) | Aligned |
| `4.0 to <5.0 PCF` | **Class 200** | **Class 175** | Sub 4 (`4 to <6 PCF`) | **Decrease (-25)** |
| `3.0 to <4.0 PCF` | Class 250 | Class 250 | Sub 3 (`2 to <4 PCF`) | Aligned |
| `2.0 to <3.0 PCF` | **Class 300** | **Class 250** | Sub 3 (`2 to <4 PCF`) | **Decrease (-50)** |
| `1.0 to <2.0 PCF` | **Class 400** | **Class 300** | Sub 2 (`1 to <2 PCF`) | **Decrease (-100)** |
| `Under 1.0 PCF` | **Class 500** | **Class 400** | Sub 1 (`<1 PCF`) | **Decrease (-100)** |

> Note: Full-density classification scales apply to density-based NMFC items without unusual handling, stowability, hazmat, or liability provisions. Always confirm commodity-specific NMFC item numbers and contractual FAK tariffs before tendering.

---

## Included Sample Fixtures

- `samples/industrial_mixed.json`: 3 mixed industrial skids (`12.54 PCF`, Class 85 aligned, +2" bulge triggers re-class to 92.5)
- `samples/heavy_hardware.json`: 2 dense metal pallets with `pallets_only` 45 lb wood tare added
- `samples/bulky_ecommerce.json`: 6 non-stackable tall e-commerce pallets (`10.67` linear feet) flagging `NEAR LFR LIMIT`, non-stackable 96-inch cube drop, and tight Class 250 boundary risk
- `samples/oversize_crate.json`: 112-inch CNC conveyor crate + 2 control panel skids triggering Over-Length `>=8 ft` and Mixed-Class BOL (NMFC Item 640) alerts
- `samples/docket_2025_shift_boundary.json`: 2 pallets at `14.00 PCF` showcasing the July 2025 Docket 2025-1 Class `77.5 -> 85` jump and simultaneous +2" laser-dimensioner overhang trigger

---

## Related Strong Tower Consulting Open Resources

- [LTL Freight Density & NMFC Class Calculator](https://strongtoweronline.com/calculators/ltl-freight-class-density-and-nmfc-calculator)
- [Strong Tower Consulting Open Freight Data REST API](https://strongtoweronline.com/api)
- [OpenAPI 3.1.0 Specification](https://strongtoweronline.com/openapi.json)
- [Strong Tower Consulting, LLC](https://strongtoweronline.com/) | Forest City, Iowa | Phone: `763-244-1373`

## Citation & License

Licensed under the [MIT License](LICENSE) (`Copyright (c) 2026 Strong Tower Consulting, LLC`). See [CITATION.cff](CITATION.cff) for BibTeX / CFF 1.2.0 citation metadata.
