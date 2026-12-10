// rust-hl7 (rusthl7) runner. Documented API (https://docs.rs/rust-hl7/0.6.0): Message::try_from(text);
// message.segments_by_name(name); segment.fields (fields[0] is the segment name, so fields[n] is field n; for MSH
// the code treats the field separator as MSH-1, so MSH-n is fields[n-1]); field.subcomponents[rep][comp][sub]
// (0-based vectors); EscapeSequence::new(message.get_separators()).decode(raw) decodes escape sequences. There is no
// encoder (as_str() returns the input), so the round trip is reported as unsupported.
#[path = "../common.rs"]
mod common;
use common::{run, Outcome, PathQ};
use rusthl7::escape_sequence::EscapeSequence;
use rusthl7::message::Message;
use std::convert::TryFrom;

fn get(m: &Message, p: &PathQ) -> Option<String> {
    let segs = m.segments_by_name(&p.seg).ok()?;
    let s = segs.get(p.occ - 1)?;
    if p.seg == "MSH" && p.field == 1 {
        return Some(m.get_separators().field.to_string());
    }
    let idx = if p.seg == "MSH" { p.field - 1 } else { p.field };
    let Some(f) = s.fields.get(idx) else { return Some(String::new()) };
    if p.seg == "MSH" && p.field == 2 {
        return Some(f.source.to_string());
    }
    let raw = f
        .subcomponents
        .get(p.rep - 1)
        .and_then(|r| r.get(p.comp - 1))
        .and_then(|c| c.get(p.sub - 1))
        .copied()
        .unwrap_or("");
    let dec = EscapeSequence::new(m.get_separators());
    Some(dec.decode(raw).to_string())
}

fn main() {
    run("rust-hl7", |text, paths| match Message::try_from(text) {
        Err(e) => Outcome::Rejected(format!("{e:?}")),
        Ok(m) => {
            let values = paths
                .iter()
                .map(|p| {
                    let r = std::panic::catch_unwind(std::panic::AssertUnwindSafe(|| get(&m, p)));
                    (p.path.clone(), r.map_err(|_| "panic".to_string()))
                })
                .collect();
            Outcome::Parsed { values, roundtrip: None }
        }
    });
}
