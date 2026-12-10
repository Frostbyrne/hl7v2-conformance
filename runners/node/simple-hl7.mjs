// simple-hl7 (an MLLP server/client package with its own parser). Documented API: new hl7.Parser().parse(text);
// message.header (MSH, fields from MSH-3), message.getSegments(name); segment.getComponent(field, component,
// subcomponent) and getField(field, repetition); message.toString(). Its parser uses fixed delimiters |^~\& and has
// no unescape function, so values are the raw text. Components of repetitions after the first have no accessor; the
// runner reads them from the parsed objects (field.value[rep-1]). https://github.com/hitgeek/simple-hl7
import hl7 from 'simple-hl7';

function segment(m, p) {
  if (p.seg === 'MSH') return p.occ === 1 ? m.header : null;
  const all = m.getSegments(p.seg);
  return all[p.occ - 1] || null;
}

export default {
  name: 'simple-hl7',
  parse: (text) => new hl7.Parser().parse(text),
  unsupported: (p) => p.seg === 'MSH' && (p.field === 1 || p.field === 2),
  get(m, p) {
    const s = segment(m, p);
    if (!s) return null;
    const fi = p.seg === 'MSH' ? p.field - 2 : p.field;
    if (p.rep === 1) {
      // getComponent(f, c, sub) indexes into the component's text when it has no subcomponents (returns its first
      // character), so the subcomponent argument is only passed when the component holds subcomponents.
      const f1 = s.fields[fi - 1];
      const c1 = f1 && Array.isArray(f1.value[0]) ? f1.value[0][p.comp - 1] : null;
      const hasSubs = c1 && Array.isArray(c1.value[0]);
      return hasSubs ? s.getComponent(fi, p.comp, p.sub) : (p.sub === 1 ? s.getComponent(fi, p.comp) : '');
    }
    const f = s.fields[fi - 1];
    if (!f || f.value.length < p.rep) return '';
    let r = f.value[p.rep - 1];
    const comps = Array.isArray(r) ? r : (r.value ? r.value[0] : []);
    const c = comps[p.comp - 1];
    if (!c) return '';
    const v = c.value[0];
    if (Array.isArray(v)) return v[p.sub - 1] ?? '';
    return p.sub === 1 ? v : '';
  },
  encode: (m) => m.toString(),
};
