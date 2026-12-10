// @redox-opensource/redox-hl7-v2 (formerly @redoxengine/redox-hl7-v2). Documented API: new Parser().parse(text) ->
// schema-shaped JSON (groups by name, segments by ID, fields/components keyed by position, repeating fields as
// arrays); new Generator().write(json). Segments not in the message structure need a custom schema (README), so
// Z-segments are not kept by default. The runner walks the JSON in key order to number segment occurrences.
// https://github.com/redox/redox-hl7-v2
import pkg from '@redox-opensource/redox-hl7-v2';
const { Parser, Generator } = pkg;

const isSeg = (k, v) => /^[A-Z][A-Z0-9]{2}$/.test(k) && v && typeof v === 'object' && !Array.isArray(v);
function collect(node, out) {
  for (const [k, v] of Object.entries(node)) {
    if (Array.isArray(v)) {
      for (const x of v) { if (/^[A-Z][A-Z0-9]{2}$/.test(k)) out.push([k, x]); else collect(x, out); }
    } else if (isSeg(k, v)) out.push([k, v]);
    else if (v && typeof v === 'object') collect(v, out);
  }
  return out;
}

export default {
  name: 'redox-hl7-v2',
  parse: (text) => { const j = new Parser().parse(text); return { j, segs: collect(j, []) }; },
  get(o, p) {
    const s = o.segs.filter(([k]) => k === p.seg)[p.occ - 1];
    if (!s) return null;
    let v = s[1][String(p.field)];
    if (v === undefined || v === null) return '';
    if (Array.isArray(v)) { v = v[p.rep - 1]; if (v === undefined || v === null) return ''; }
    else if (p.rep > 1) return '';
    if (typeof v !== 'object') return (p.comp === 1 && p.sub === 1) ? v : '';
    let c = v[String(p.comp)];
    if (c === undefined || c === null) return '';
    if (typeof c !== 'object') return p.sub === 1 ? c : '';
    const sv = c[String(p.sub)];
    return sv === undefined || sv === null ? '' : sv;
  },
  encode: (o) => new Generator().write(o.j),
};
