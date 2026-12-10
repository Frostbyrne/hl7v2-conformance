// Shared loop for the Rust runners: <bin> <cases.jsonl> <out.jsonl>. A panic in a case is caught and reported.
use serde_json::{json, Map, Value};
use std::io::{BufRead, BufReader, BufWriter, Write};

pub struct PathQ {
    pub path: String,
    pub seg: String,
    pub occ: usize,
    pub field: usize,
    pub rep: usize,
    pub comp: usize,
    pub sub: usize,
}

pub enum Outcome {
    Parsed { values: Vec<(String, Result<Option<String>, String>)>, roundtrip: Option<Result<String, String>> },
    Rejected(String),
}

pub fn run<F>(name: &str, f: F)
where
    F: Fn(&str, &[PathQ]) -> Outcome + std::panic::RefUnwindSafe,
{
    std::panic::set_hook(Box::new(|_| {}));
    let args: Vec<String> = std::env::args().collect();
    let input = BufReader::new(std::fs::File::open(&args[1]).expect("cases"));
    let mut out = BufWriter::new(std::fs::File::create(&args[2]).expect("out"));
    for line in input.lines() {
        let line = line.expect("line");
        if line.trim().is_empty() {
            continue;
        }
        let c: Value = serde_json::from_str(&line).expect("json");
        let id = c["id"].as_str().unwrap().to_string();
        let msg = c["message"].as_str().unwrap().to_string();
        let paths: Vec<PathQ> = c["paths"]
            .as_array()
            .unwrap()
            .iter()
            .map(|p| PathQ {
                path: p["path"].as_str().unwrap().to_string(),
                seg: p["seg"].as_str().unwrap().to_string(),
                occ: p["occ"].as_u64().unwrap() as usize,
                field: p["field"].as_u64().unwrap() as usize,
                rep: p["rep"].as_u64().unwrap() as usize,
                comp: p["comp"].as_u64().unwrap() as usize,
                sub: p["sub"].as_u64().unwrap() as usize,
            })
            .collect();
        let t0 = std::time::Instant::now();
        let res = std::panic::catch_unwind(|| f(&msg, &paths));
        let mut rec = Map::new();
        rec.insert("id".into(), json!(id));
        rec.insert("runner".into(), json!(name));
        match res {
            Ok(Outcome::Parsed { values, roundtrip }) => {
                rec.insert("ok".into(), json!(true));
                let mut vals = Map::new();
                let mut errs = Map::new();
                for (p, v) in values {
                    match v {
                        Ok(Some(s)) => { vals.insert(p, json!(s)); }
                        Ok(None) => { vals.insert(p, Value::Null); }
                        Err(e) => { vals.insert(p.clone(), Value::Null); errs.insert(p, json!(e)); }
                    }
                }
                rec.insert("values".into(), Value::Object(vals));
                rec.insert("path_errors".into(), Value::Object(errs));
                match roundtrip {
                    None => { rec.insert("roundtrip_unsupported".into(), json!(true)); }
                    Some(Ok(s)) => { rec.insert("roundtrip".into(), json!(s)); }
                    Some(Err(e)) => { rec.insert("phase".into(), json!("encode")); rec.insert("error".into(), json!(e)); }
                }
            }
            Ok(Outcome::Rejected(e)) => {
                rec.insert("ok".into(), json!(false));
                rec.insert("phase".into(), json!("parse"));
                rec.insert("error".into(), json!(e));
            }
            Err(p) => {
                let msg = p.downcast_ref::<String>().cloned().or_else(|| p.downcast_ref::<&str>().map(|s| s.to_string())).unwrap_or_default();
                rec.insert("ok".into(), json!(false));
                rec.insert("phase".into(), json!("panic"));
                rec.insert("error".into(), json!(format!("panic: {msg}")));
            }
        }
        rec.insert("ms".into(), json!(t0.elapsed().as_secs_f64() * 1000.0));
        writeln!(out, "{}", Value::Object(rec)).unwrap();
    }
    out.flush().unwrap();
}
