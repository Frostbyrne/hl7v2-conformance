// node-hl7-client. Documented API: new Message({ text }); message.get('PID') returns the segment (a SegmentList when the
// segment repeats); node.get(n) with a number returns child n (0-based); leaf.toString() returns the value with escape
// sequences decoded by the message's unescape() (toRaw() keeps them); message.toString() re-encodes.
// Segment children: [0] is the segment name, [n] is field n; for MSH, [n] is MSH-(n+1) and get('MSH.1') is the
// field separator. https://github.com/Bugs5382/node-hl7-client
import { Message } from 'node-hl7-client';

function segment(m, p) {
  const all = m.get(p.seg);
  if (!all || all.length === 0) return null;
  // a SegmentList's children are the segments; a single segment is returned as itself
  const list = all.constructor && all.children && all.children.length && all.children[0] && all.children[0].children !== undefined && all.name === p.seg && all._segments ? all._segments : null;
  if (list) return list[p.occ - 1] || null;
  return p.occ === 1 ? all : null;
}

export default {
  name: 'node-hl7-client',
  parse: (text) => new Message({ text }),
  get(m, p) {
    if (p.seg === 'MSH' && (p.field === 1 || p.field === 2)) return m.get(`MSH.${p.field}`).toString();
    const s = segment(m, p);
    if (!s) return null;
    const f = s.get(p.seg === 'MSH' ? p.field - 1 : p.field);
    const rep = f.get(p.rep - 1);
    const comp = rep.get(p.comp - 1);
    const sub = comp.get(p.sub - 1);
    return sub.toString();
  },
  encode: (m) => m.toString(),
};
