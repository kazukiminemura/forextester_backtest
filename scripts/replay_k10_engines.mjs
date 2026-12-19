// Narrow offline adapter for the two frozen K10 engines. Not a general Pine interpreter.
import { execFileSync } from "node:child_process";
import { readFileSync, writeFileSync, mkdirSync } from "node:fs";
import { createHash } from "node:crypto";
import assert from "node:assert/strict";
import { Script } from "node:vm";
const path = "scripts/tradingview/patrick_vp_jst_reverse_cost10_scanner.pine";
const out = "docs/quant_organization/experiments/refactor_parity_20261219";
const recent = process.argv.includes("--recent");
const runs = "agent_runs/refactor_parity_20261219" + (recent ? "/recent" : "");
mkdirSync(runs, { recursive: true });
const texts = [
  execFileSync("git", [
    "show",
    "af51e84a98b42533b46fc3b91ba84e1b3d30a9e0:" + path,
  ]),
  readFileSync(path),
].map((x) => x.toString().replaceAll("\r\n", "\n"));
const sha = (x) => createHash("sha256").update(x).digest("hex");
assert.deepEqual(texts.map(sha), [
  "84380cf7373dd095fe4efbfcdb43b3cd11b71e2c249bf07b839403c7f0f8f06a",
  "974d114615997ca98b46804071cd4fd033d37faff001c4fd584673cd682dbf3e",
]);

function statement(s) {
  s = s
    .replace(
      /\b(?:int|float|bool|Profile|H4Bar|Setup|array<float>) (\w+) = /,
      "let $1 = ",
    )
    .replaceAll(":=", "=")
    .replace(/\band\b/g, "&&")
    .replace(/\bor\b/g, "||")
    .replace(/\bnot /g, "!")
    .replaceAll("math.", "Math.")
    .replaceAll("na(", "missing(")
    .replace(/\bna\b/g, "NaN")
    .replace(/\be\.(\w+)\(\)/g, "$1(e)")
    .replace(/\be\.(\w+)\(/g, "$1(e, ")
    .replace(/(\w+)\.new\(/g, "$1(");
  if (s.startsWith("if ") || s.startsWith("else if ") || s.startsWith("while "))
    return s.replace(/^(.*?if|while) (.*)$/, "$1 ($2) {");
  if (s === "else") return "else {";
  if (s.startsWith("for "))
    return s
      .replace(/^for (\w+) = (.+) to (.+)$/, "for(let $1=$2;$1<=($3);$1++){")
      .replace(/^for (\w+) in (.+)$/, "for(const $1 of $2){");
  return s + ";";
}
function convert(source) {
  const result = [];
  for (const [, name, body] of source.matchAll(
    /^type (H4Bar|Setup|Profile|Engine)\n((?:    .+\n)+)/gm,
  )) {
    const fields = body
      .trim()
      .split("\n")
      .map((l) => l.trim().split(" ")[1]);
    const args = body
      .trim()
      .split("\n")
      .map((l) =>
        l
          .trim()
          .slice(l.trim().indexOf(" ") + 1)
          .replace("= na", "= NaN"),
      );
    result.push("function " + name + "(" + args + "){return {" + fields + "}}");
  }
  for (const line of source.match(/^const .+$/gm))
    result.push(line.replace(/const \w+ /, "const ") + ";");
  const section = source.slice(
    source.indexOf("f_jstDay(int"),
    source.indexOf("f_scan() =>"),
  );
  for (const [, name, args, single, block] of section.matchAll(
    /^(?:method )?(\w+)\((.*)\) =>(.*)\n((?:    .*\n)*)/gm,
  )) {
    const params = args ? args.split(", ").map((a) => a.split(" ")[1]) : [];
    result.push("function " + name + "(" + params + "){");
    if (name === "recordScan")
      result.push("events.push([e.lastT,state,side,entry,target,stop]);");
    if (name === "finishPosition")
      result.push(
        "exits.push([e.lastT,state,e.side,e.entry,e.target,e.stop]);",
      );
    if (name === "enterPosition")
      result.push(
        "entries.push([t,-e.pendingS.side,quote,e.pendingStop,e.pendingS.target]);",
      );
    const lines = single.trim()
      ? ["    " + single.trim()]
      : block.trimEnd().split("\n");
    let depth = 1;
    for (const [i, line] of lines.entries()) {
      const s = line.trim();
      if (!s || s.startsWith("//")) continue;
      const indent = (line.length - s.length) / 4;
      while (depth > indent) {
        result.push("}");
        depth--;
      }
      assert.equal(depth, indent, s);
      const code = statement(s);
      if (code.endsWith("{")) depth++;
      const returns = i === lines.length - 1 && name.startsWith("f_");
      result.push((returns ? "return " : "") + code);
    }
    result.push("}".repeat(depth));
  }
  return result.join("\n");
}
// Pine primitives and instrumentation. The scanner does not compute exit prices.
const runtime = `
const int=Math.trunc,float=Number,missing=Number.isNaN;
const dayofweek=Object.assign((t,z)=>Math.floor((t+(z==="UTC"?0:JST))/DAY+4)%7+1,{sunday:1,monday:2,friday:6,saturday:7});
const hour=t=>Math.floor(t/3600000)%24;
const array={size:a=>a.length,get:(a,i)=>a[i],set:(a,i,v)=>a[i]=v,sum:a=>a.reduce((x,y)=>x+y,0),new_float:(n,v)=>Array(n).fill(v),push:(a,v)=>a.push(v),shift:a=>a.shift(),clear:a=>a.length=0};
const beginTime=Date.UTC(2017,0,1),endTime=Date.UTC(2099,0,1);
const goldCostUnit=0.20,goldSpreadUsd=0.376;
const entries=[],exits=[],events=[];
const engine=Object.assign(Engine(),{bars:[],setups:[],prices:[],volumes:[],scanState:SCAN_UNDECIDED});
const [spreadValue,costValue,decision]=f_symbolTerms();
return {entries,exits,events,engine,step:(t,o,h,l,c,v)=>process(engine,t,o,h,l,c,v,spreadValue,costValue,decision)};
`;
function build(text, index) {
  // Lift the old inline cost block without touching its expressions.
  const raw = text.includes("f_symbolTerms() =>")
    ? text
    : text
        .replace(
          "    bool isGoldUsd =",
          "f_symbolTerms() =>\n    bool isGoldUsd =",
        )
        .replace(
          "    // Evaluate",
          "    [spread, filterCost, decisionMinute]\n\nf_scan() =>\n    // Evaluate",
        )
        .replace("f_scan() =>", "oldInit() =>");
  const code = convert(raw).replace(
    /function oldInit[^]*?(?=function f_symbolTerms)/,
    "",
  );
  const file = runs + "/" + index + ".js";
  const src = "(function(syminfo,costMode){\n" + code + runtime + "})";
  writeFileSync(file, src);
  return new Script(src, { filename: file }).runInThisContext();
}
const models = texts.map(build);
const iso = (t) => new Date(t).toISOString();
const summary = [];
for (const symbol of "EURUSD GBPUSD USDJPY EURJPY GBPJPY NZDJPY CADJPY AUDJPY XAUUSD".split(
  " ",
)) {
  const data = readFileSync(
    (process.env.FT_HISTORY || "C:/ForexTester6/data/History") +
      "/" +
      symbol +
      "/Bars.dat",
  );
  const slots = (data.length - 4) / 48;
  let count = data.readUInt32LE(0);
  if (!count || count > slots) {
    count = slots;
    while (count && data.readDoubleLE(4 + (count - 1) * 48) === 0) count--;
  }
  const stamp = (i) =>
    Math.round((data.readDoubleLE(4 + i * 48) - 25569) * 86400) * 1000;
  assert.ok(count > 1 && Number.isInteger(slots));
  const info = {
    ticker: symbol,
    basecurrency: symbol.slice(0, 3),
    currency: symbol.slice(3),
    mintick: symbol.endsWith("JPY") || symbol === "XAUUSD" ? 0.001 : 0.00001,
    type: "forex",
  };
  const inputHash = sha(data);
  for (const cost of ["normal", "stress"]) {
    const pair = models.map((model) =>
      model(info, cost === "normal" ? "通常仮定" : "厳しめ仮定"),
    );
    let steps = 0,
      first,
      last;
    // A request for 32000 bars with [1] consumes the preceding closed minutes.
    for (
      let i = recent ? Math.max(0, count - 32000) : 0;
      i < count - Number(recent);
      i++
    ) {
      const t = stamp(i);
      if (t < Date.UTC(2009, 9, 1)) continue;
      if (last !== undefined) assert.ok(t > last, symbol + " " + iso(t));
      first ??= t;
      last = t;
      const p = 4 + i * 48;
      const o = data.readDoubleLE(p + 8),
        c = data.readDoubleLE(p + 16),
        h = data.readDoubleLE(p + 24),
        l = data.readDoubleLE(p + 32),
        v = data.readDoubleLE(p + 40);
      pair[0].step(t, o, h, l, c, v);
      pair[1].step(t, o, h, l, c, v);
      steps++;
    }
    const [old, current] = pair;
    for (const [i, m] of pair.entries())
      writeFileSync(
        runs + "/" + symbol + "_" + cost + "_" + i + ".json",
        JSON.stringify({
          entries: m.entries,
          exits: m.exits,
          events: m.events,
        }),
      );
    assert.deepEqual(current, { ...old, step: current.step });
    const row = {
      symbol,
      cost,
      first: iso(first),
      last: iso(last),
      steps,
      inputHash,
      entries: old.entries.length,
      exits: old.exits.length,
      open: old.engine.position,
      events: old.events.length,
      firstEntry: old.entries.length ? iso(old.entries[0][0]) : null,
      lastEntry: old.entries.length ? iso(old.entries.at(-1)[0]) : null,
      ledgerSHA: pair.map((m) =>
        sha(JSON.stringify([m.entries, m.exits, m.events])),
      ),
    };
    assert.equal(row.entries - row.exits, Number(row.open));
    console.log(symbol, cost, steps, row.entries, row.exits);
    summary.push(row);
  }
}
writeFileSync(
  out + (recent ? "/recent_results.json" : "/engine_results.json"),
  JSON.stringify({ sources: texts.map(sha), summary }, null, 2) + "\n",
);
