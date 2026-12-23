// Run the JavaScript libraries over the test set and save what they write.
//
//   cd compare && npm install && node run_js.mjs
//
// Writes compare/predictions/<library>.<task>.csv with the columns id, text, error.
import fs from "node:fs";
import path from "node:path";
import { createRequire } from "node:module";
import { fileURLToPath } from "node:url";

const HERE = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.dirname(HERE);
const OUT = path.join(HERE, "predictions");
const require = createRequire(import.meta.url);

function rows(name) {
  const lines = fs.readFileSync(path.join(ROOT, "data", name), "utf8").trim().split("\n");
  const header = lines[0].split(",");
  // only the first three columns are needed and none of them is quoted
  return lines.slice(1).map((line) => {
    const cells = line.split(",");
    return Object.fromEntries(header.slice(0, 3).map((h, i) => [h, cells[i]]));
  });
}

function quote(s) {
  return /[",\n]/.test(s) ? '"' + s.replace(/"/g, '""') + '"' : s;
}

function save(library, task, items) {
  fs.mkdirSync(OUT, { recursive: true });
  const body = items.map(([id, text, error]) => [id, quote(text), quote(error)].join(",")).join("\n");
  fs.writeFileSync(path.join(OUT, `${library}.${task}.csv`), "id,text,error\n" + body + "\n");
  const errors = items.filter((x) => x[2]).length;
  console.log(library.padEnd(28), task.padEnd(10), String(items.length).padStart(5), "rows,", errors, "errors");
}

function run(fn, items, key) {
  return items.map((r) => {
    try {
      return [r.id, String(fn(r[key])), ""];
    } catch (e) {
      return [r.id, "", (e.name || "Error") + ": " + String(e.message).slice(0, 120)];
    }
  });
}

const version = (name) =>
  JSON.parse(fs.readFileSync(path.join(HERE, "node_modules", name, "package.json"), "utf8")).version;
const numbers = rows("numbers.csv");
// amounts.csv: id, amount_aed (quoted when it has a comma), fils. Read the fils from the JSON lines instead.
const amounts = fs.readFileSync(path.join(ROOT, "data", "amounts.jsonl"), "utf8").trim().split("\n")
  .map((l) => JSON.parse(l)).map((r) => ({ id: r.id, fils: r.fils }));
const plain = (fils) => {
  const s = String(fils).padStart(3, "0");
  return s.slice(0, -2) + "." + s.slice(-2);
};

// to-words
{
  const { ToWords } = require("to-words");
  const tag = "to-words-" + version("to-words");
  const ar = new ToWords({ localeCode: "ar-AE" });
  const en = new ToWords({ localeCode: "en-AE" });
  save(tag, "number_ar", run((n) => ar.convert(Number(n)), numbers, "number"));
  save(tag, "amount_ar", run((f) => ar.convert(Number(plain(f)), { currency: true }), amounts, "fils"));
  save(tag, "amount_en", run((f) => en.convert(Number(plain(f)), { currency: true }), amounts, "fils"));
}

// n2words (whole numbers only in Arabic)
{
  const { toCardinal } = await import("n2words/ar-SA");
  save("n2words-" + version("n2words"), "number_ar", run((n) => toCardinal(BigInt(n)), numbers, "number"));
}

// written-number (whole numbers only)
{
  const writtenNumber = require("written-number");
  save("written-number-" + version("written-number"), "number_ar",
    run((n) => writtenNumber(Number(n), { lang: "ar" }), numbers, "number"));
}

// arqam
{
  const arqam = (await import("arqam")).default;
  await import("arqam/en");
  const tag = "arqam-" + version("arqam");
  save(tag, "number_ar", run((n) => arqam(String(n)), numbers, "number"));
  save(tag, "amount_ar", run((f) => arqam(plain(f), "AED", { ignoreCountry: "on" }), amounts, "fils"));
  save(tag + "-legal", "amount_ar",
    run((f) => arqam(plain(f), "AED", { ignoreCountry: "on", legal: "full" }), amounts, "fils"));
  save(tag + "-genitive", "amount_ar_genitive",
    run((f) => arqam(plain(f), "AED", { ignoreCountry: "on", ierab: "jarr" }), amounts, "fils"));
  save(tag, "amount_en",
    run((f) => arqam(plain(f), "en-GB", { style: "currency", currency: "AED" }), amounts, "fils"));
}
