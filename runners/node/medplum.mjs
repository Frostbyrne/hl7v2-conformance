// @medplum/core Hl7Message. Documented API: Hl7Message.parse(text); message.getAllSegments(name);
// segment.getField(n) (1-based, "aligns with HL7 field names such as PID.1"); field.getComponent(component,
// subcomponent?, repetition?) — component is 1-based; in the implementation the subcomponent and repetition
// arguments are array indexes (0-based), so the runner passes sub-1 and rep-1. message.toString() re-encodes.
// MSH-1/MSH-2 are read with getField(n).toString(). No unescape function: values are the raw text. https://www.medplum.com/docs/api/hl7
import { Hl7Message } from '@medplum/core';

export default {
  name: 'medplum',
  parse: (text) => Hl7Message.parse(text),
  get(m, p) {
    const s = m.getAllSegments(p.seg)[p.occ - 1];
    if (!s) return null;
    const f = s.getField(p.field);
    if (!f) return '';
    if (p.seg === 'MSH' && (p.field === 1 || p.field === 2)) return f.toString();
    if (p.rep - 1 >= f.components.length) return '';
    return f.getComponent(p.comp, p.sub - 1, p.rep - 1);
  },
  encode: (m) => m.toString(),
};
