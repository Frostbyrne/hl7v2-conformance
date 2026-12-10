// hl7v2 (panates/node-hl7v2). Documented API: HL7Message.parse(text); message.segments (each with segmentType);
// segment.field(n).repetition(i) (0-based index, as in the README's 'PID-3(0)-4'); repetition.getValue(component,
// subComponent) (1-based positions) returns the value with escape sequences decoded ("escape sequences read and
// written as the standard defines them"); message.toHL7String(). https://github.com/panates/node-hl7v2
import { HL7Message } from 'hl7v2';

export default {
  name: 'hl7v2',
  parse: (text) => HL7Message.parse(text),
  get(m, p) {
    const s = m.segments.filter((x) => x.segmentType === p.seg)[p.occ - 1];
    if (!s) return null;
    const f = s.field(p.field);
    if (p.rep - 1 >= f.repetitions.length) return '';
    const v = f.repetition(p.rep - 1).getValue(p.comp, p.sub);
    if (v === null) return '""'; // hl7v2 reads the HL7 null value "" as JS null (an absent value is undefined)
    if (v instanceof Date) return f.repetition(p.rep - 1).subComponent(p.comp, p.sub).toHL7String?.() ?? String(v);
    return v;
  },
  encode: (m) => m.toHL7String(),
};
