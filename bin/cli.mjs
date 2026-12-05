#!/usr/bin/env node
import fs from "node:fs";
import process from "node:process";
import {
  NMFC_18_BRACKETS,
  PRESETS,
  calculateLtlDensity,
  compareDensityScales,
  formatSpecSheet,
  lookupClass2025
} from "../src/ltl_density.mjs";

function printHelp() {
  console.log(`ltl-nmfc-density - Strong Tower Consulting LTL Density & NMFC Class CLI

Usage:
  ltl-nmfc-density calc --file <shipment.json> [--format json|spec]
  ltl-nmfc-density calc --json '<json>' [--format json|spec]
  ltl-nmfc-density preset <name> [--format json|spec]
  ltl-nmfc-density preset --list
  ltl-nmfc-density lookup --pcf <density>
  ltl-nmfc-density quick --length <in> --width <in> --height <in> --weight <lbs> [options]
  ltl-nmfc-density table

Quick options:
  --qty <n>                    Unit count (default: 1)
  --type <type>                pallet|crate|drum|carton|bundle (default: pallet)
  --non-stackable              Mark handling unit non-stackable
  --tare-mode <mode>           included|pallets_only|all_units (default: included)
  --tare-lbs <lbs>             Tare weight per unit (default: 45)
  --nonstack-rule <rule>       actual|vertical_96 (default: actual)
  --quoted-usd <usd>           Quoted base freight USD (default: 485)
  --wi-fee <usd>               Carrier W&I fee USD (default: 45)
  --format <json|spec>         Output format (default: json)

Canonical web calculator:
  https://strongtoweronline.com/calculators/ltl-freight-class-density-and-nmfc-calculator`);
}

function parseFlags(args) {
  const flags = {};
  const positional = [];
  for (let i = 0; i < args.length; i += 1) {
    const a = args[i];
    if (a.startsWith("--")) {
      const key = a.slice(2);
      const next = args[i + 1];
      if (next === undefined || next.startsWith("--")) {
        flags[key] = true;
      } else {
        flags[key] = next;
        i += 1;
      }
    } else {
      positional.push(a);
    }
  }
  return { flags, positional };
}

function emitModel(model, format) {
  if (format === "spec") {
    console.log(formatSpecSheet(model));
  } else {
    console.log(JSON.stringify(model, null, 2));
  }
}

function main() {
  const argv = process.argv.slice(2);
  if (argv.length === 0 || argv.includes("--help") || argv.includes("-h")) {
    printHelp();
    process.exit(0);
  }

  const cmd = argv[0];
  const { flags, positional } = parseFlags(argv.slice(1));
  const format = flags.format === "spec" ? "spec" : "json";

  try {
    if (cmd === "calc") {
      let rawText = "";
      if (flags.file) {
        rawText = fs.readFileSync(String(flags.file), "utf8");
      } else if (flags.json) {
        rawText = String(flags.json);
      } else {
        rawText = fs.readFileSync(0, "utf8");
      }
      const payload = JSON.parse(rawText);
      const model = calculateLtlDensity(payload);
      emitModel(model, format);
      return;
    }

    if (cmd === "preset") {
      if (flags.list || positional.length === 0) {
        console.log(JSON.stringify(Object.keys(PRESETS), null, 2));
        return;
      }
      const name = positional[0];
      if (!PRESETS[name]) {
        throw new Error(`Unknown preset "${name}". Available: ${Object.keys(PRESETS).join(", ")}`);
      }
      const model = calculateLtlDensity(PRESETS[name]);
      emitModel(model, format);
      return;
    }

    if (cmd === "lookup") {
      const pcfRaw = flags.pcf !== undefined ? flags.pcf : positional[0];
      if (pcfRaw === undefined) {
        throw new Error("Provide --pcf <density>");
      }
      const result = compareDensityScales(Number(pcfRaw));
      console.log(JSON.stringify(result, null, 2));
      return;
    }

    if (cmd === "quick") {
      const payload = {
        tareMode: flags["tare-mode"] || "included",
        tarePerUnitLbs: flags["tare-lbs"] !== undefined ? Number(flags["tare-lbs"]) : 45,
        nonStackableCubeRule: flags["nonstack-rule"] || "actual",
        quotedFreightUsd: flags["quoted-usd"] !== undefined ? Number(flags["quoted-usd"]) : 485,
        wiInspectionFeeUsd: flags["wi-fee"] !== undefined ? Number(flags["wi-fee"]) : 45,
        units: [
          {
            label: flags.label || "Handling Unit #1",
            type: flags.type || "pallet",
            qty: flags.qty !== undefined ? Number(flags.qty) : 1,
            lengthIn: Number(flags.length),
            widthIn: Number(flags.width),
            heightIn: Number(flags.height),
            weightLbs: Number(flags.weight),
            stackable: !Boolean(flags["non-stackable"])
          }
        ]
      };
      const model = calculateLtlDensity(payload);
      emitModel(model, format);
      return;
    }

    if (cmd === "table") {
      const rows = NMFC_18_BRACKETS.map((b) => {
        const testPcf = b.minPcf === 0 ? 0.5 : b.minPcf + 0.05;
        const d25 = lookupClass2025(testPcf).tier;
        return {
          pcfRange: b.label,
          standardClass18: b.cls18,
          docket2025Class13: b.minPcf === 9 ? "92.5 (10-<10.5) / 100 (9-<10)" : d25.cls,
          docket2025Subprovision: b.minPcf === 9 ? "Sub 7 / Sub 6 split at 10 PCF" : d25.sub,
          shiftedIn2025: b.minPcf === 9 ? true : d25.cls !== b.cls18,
          profile: b.profile
        };
      });
      console.log(JSON.stringify(rows, null, 2));
      return;
    }

    throw new Error(`Unknown command "${cmd}". Run with --help for usage.`);
  } catch (err) {
    console.error(`Error: ${err instanceof Error ? err.message : String(err)}`);
    process.exit(1);
  }
}

main();
