// hl7-standard. Documented API: new HL7(raw, { lineEndings }); hl7.transform(); hl7.get('PID.5.1', segmentIndex,
// sectionIndex, subIndex); hl7.build(). It names '~' "subComponents" and '&' "repeatingFields" and stores
// '~'-separated parts as the sectionIndex level and '&'-separated parts as the subIndex level, so the runner passes
// repetition-1 as sectionIndex and subcomponent-1 as subIndex. lineEndings is set to '\r' (the default is '\r\n').
// No unescape function. https://github.com/ironbridgecorp/hl7-standard
import HL7 from 'hl7-standard';

export default {
  name: 'hl7-standard',
  parse(text) { const h = new HL7(text, { lineEndings: '\r' }); h.transform(); return h; },
  // MSH-1 is not stored by transform() (MSH.2 is, and is reset to '^~\\&').
  unsupported: (p) => p.seg === 'MSH' && p.field === 1,
  get(h, p) {
    const segs = h.transformed[p.seg];
    if (!segs || (Array.isArray(segs) ? segs.length : 1) < p.occ) return null;
    const v = h.get(`${p.seg}.${p.field}.${p.comp}`, p.occ - 1, p.rep - 1, p.sub - 1);
    if (v !== null && v !== undefined && typeof v !== 'object') return v;
    if (p.comp === 1) {
      const w = h.get(`${p.seg}.${p.field}`, p.occ - 1, p.rep - 1, p.sub - 1);
      if (typeof w === 'string') return w;
      if (Array.isArray(w)) { const x = w[p.rep - 1]; return typeof x === 'string' ? x : ''; }
    }
    return v === undefined ? '' : v;
  },
  encode: (h) => h.build(),
};
