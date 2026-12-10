// hl7-parser (hamaluik) runner. Documented API (https://docs.rs/hl7-parser/0.3.0): Message::parse(text);
// message.segment_n(name, n) (1-based); segment.field(n) (1-based, HL7 numbering: msh.field(3) is MSH-3);
// field.repeat(n), repeat.component(n), component.subcomponent(n) (1-based); x.display(&message.separators) decodes
// escape sequences ("{:#}" would keep them); MessageBuilder::from(&message).to_string() re-encodes with CR.
#[path = "../common.rs"]
mod common;
use common::{run, Outcome, PathQ};
use hl7_parser::builder::MessageBuilder;
use hl7_parser::Message;

fn get(m: &Message, p: &PathQ) -> Option<String> {
    let s = m.segment_n(&p.seg, p.occ)?;
    let Some(f) = s.field(p.field) else { return Some(String::new()) };
    let Some(r) = f.repeat(p.rep) else { return Some(String::new()) };
    let Some(c) = r.component(p.comp) else { return Some(String::new()) };
    let Some(sc) = c.subcomponent(p.sub) else { return Some(String::new()) };
    Some(sc.display(&m.separators).to_string())
}

fn main() {
    run("hl7-parser", |text, paths| match Message::parse(text) {
        Err(e) => Outcome::Rejected(format!("{e}")),
        Ok(m) => {
            let values = paths
                .iter()
                .map(|p| {
                    let r = std::panic::catch_unwind(std::panic::AssertUnwindSafe(|| get(&m, p)));
                    (p.path.clone(), r.map_err(|_| "panic".to_string()))
                })
                .collect();
            let rt = std::panic::catch_unwind(std::panic::AssertUnwindSafe(|| MessageBuilder::from(&m).to_string()))
                .map_err(|_| "panic in MessageBuilder".to_string());
            Outcome::Parsed { values, roundtrip: Some(rt) }
        }
    });
}
