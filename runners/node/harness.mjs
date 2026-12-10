// Shared loop for the Node runners: node run.mjs <runner> <cases.jsonl> <out.jsonl>
// A runner module exports { name, parse(text), get(obj, p), encode(obj), unsupported?(p) }.
// Output per case: {id, runner, ok, phase, values: {path: string|null}, path_errors, unsupported: [path], roundtrip, error, ms}
import fs from 'node:fs';
import readline from 'node:readline';

export async function run(r, casesPath, outPath) {
  const out = fs.createWriteStream(outPath, { encoding: 'utf8' });
  const rl = readline.createInterface({ input: fs.createReadStream(casesPath, { encoding: 'utf8' }), crlfDelay: Infinity });
  for await (const line of rl) {
    if (!line.trim()) continue;
    const c = JSON.parse(line);
    const rec = { id: c.id, runner: r.name, ok: false, phase: 'parse', values: {}, path_errors: {}, unsupported: [], roundtrip: null, error: null };
    const t0 = performance.now();
    try {
      const obj = await r.parse(c.message);
      rec.ok = true; rec.phase = null;
      for (const p of c.paths) {
        if (r.unsupported && r.unsupported(p)) { rec.unsupported.push(p.path); continue; }
        try {
          const v = r.get(obj, p);
          rec.values[p.path] = (v === null || v === undefined) ? null : String(v);
        } catch (e) {
          rec.values[p.path] = null;
          rec.path_errors[p.path] = `${e && e.name}: ${e && e.message}`.slice(0, 300);
        }
      }
      try { rec.roundtrip = await r.encode(obj); } catch (e) { rec.phase = 'encode'; rec.error = `${e && e.name}: ${e && e.message}`.slice(0, 500); }
    } catch (e) {
      rec.ok = false; rec.error = `${e && e.name}: ${e && e.message}`.slice(0, 500);
    }
    rec.ms = Math.round((performance.now() - t0) * 10) / 10;
    if (!out.write(JSON.stringify(rec) + '\n')) await new Promise(res => out.once('drain', res));
  }
  await new Promise(res => out.end(res));
}
