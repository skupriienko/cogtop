#![forbid(unsafe_code)]

use std::collections::BTreeMap;

use crate::json::JsonValue;

pub mod json {
    use std::collections::BTreeMap;

    #[derive(Debug, Clone, PartialEq)]
    pub enum JsonValue {
        Null,
        Bool(bool),
        Int(i64),
        Float(f64),
        Str(String),
        Array(Vec<JsonValue>),
        Object(BTreeMap<String, JsonValue>),
    }

    impl JsonValue {
        pub fn as_str(&self) -> Option<&str> {
            match self {
                JsonValue::Str(s) => Some(s.as_str()),
                _ => None,
            }
        }

        pub fn as_bool(&self) -> Option<bool> {
            match self {
                JsonValue::Bool(b) => Some(*b),
                _ => None,
            }
        }

        pub fn as_f64(&self) -> Option<f64> {
            match self {
                JsonValue::Float(f) => Some(*f),
                JsonValue::Int(i) => Some(*i as f64),
                _ => None,
            }
        }

        pub fn as_i64(&self) -> Option<i64> {
            match self {
                JsonValue::Int(i) => Some(*i),
                JsonValue::Float(f) if f.is_finite() && f.fract() == 0.0 => Some(*f as i64),
                _ => None,
            }
        }

        pub fn as_array(&self) -> Option<&[JsonValue]> {
            match self {
                JsonValue::Array(a) => Some(a.as_slice()),
                _ => None,
            }
        }

        pub fn as_object(&self) -> Option<&BTreeMap<String, JsonValue>> {
            match self {
                JsonValue::Object(m) => Some(m),
                _ => None,
            }
        }

        pub fn to_json_string(&self) -> String {
            let mut out = String::new();
            self.write_json(&mut out);
            out
        }

        fn write_json(&self, out: &mut String) {
            match self {
                JsonValue::Null => out.push_str("null"),
                JsonValue::Bool(b) => out.push_str(if *b { "true" } else { "false" }),
                JsonValue::Int(i) => out.push_str(&format!("{i}")),
                JsonValue::Float(n) => {
                    if !n.is_finite() {
                        out.push_str("null");
                    } else if *n == 0.0 {
                        out.push_str("0.0");
                    } else {
                        let s = format!("{n}");
                        out.push_str(&s);
                        if !s.contains('.') && !s.contains('e') && !s.contains('E') {
                            out.push_str(".0");
                        }
                    }
                }
                JsonValue::Str(s) => write_escaped_str(s, out),
                JsonValue::Array(arr) => {
                    out.push('[');
                    for (i, item) in arr.iter().enumerate() {
                        if i > 0 {
                            out.push(',');
                        }
                        item.write_json(out);
                    }
                    out.push(']');
                }
                JsonValue::Object(map) => {
                    out.push('{');
                    for (i, (k, v)) in map.iter().enumerate() {
                        if i > 0 {
                            out.push(',');
                        }
                        write_escaped_str(k, out);
                        out.push(':');
                        v.write_json(out);
                    }
                    out.push('}');
                }
            }
        }
    }

    fn write_escaped_str(s: &str, out: &mut String) {
        out.push('"');
        for ch in s.chars() {
            match ch {
                '"' => out.push_str("\\\""),
                '\\' => out.push_str("\\\\"),
                '\x08' => out.push_str("\\b"),
                '\x0c' => out.push_str("\\f"),
                '\n' => out.push_str("\\n"),
                '\r' => out.push_str("\\r"),
                '\t' => out.push_str("\\t"),
                c if (c as u32) < 0x20 => {
                    out.push_str(&format!("\\u{:04x}", c as u32));
                }
                c => out.push(c),
            }
        }
        out.push('"');
    }

    pub fn parse_json(input: &str) -> Result<JsonValue, String> {
        let mut parser = Parser {
            bytes: input.as_bytes(),
            pos: 0,
        };
        let val = parser.parse_value()?;
        parser.skip_ws();
        if parser.pos != parser.bytes.len() {
            return Err("Trailing characters after JSON value".to_string());
        }
        Ok(val)
    }

    struct Parser<'a> {
        bytes: &'a [u8],
        pos: usize,
    }

    impl<'a> Parser<'a> {
        fn skip_ws(&mut self) {
            while self.pos < self.bytes.len() && self.bytes[self.pos].is_ascii_whitespace() {
                self.pos += 1;
            }
        }

        fn peek(&self) -> Option<u8> {
            self.bytes.get(self.pos).copied()
        }

        fn parse_value(&mut self) -> Result<JsonValue, String> {
            self.skip_ws();
            match self.peek() {
                Some(b'n') => self.parse_null(),
                Some(b't') | Some(b'f') => self.parse_bool(),
                Some(b'"') => self.parse_string().map(JsonValue::Str),
                Some(b'[') => self.parse_array(),
                Some(b'{') => self.parse_object(),
                Some(b'-') | Some(b'0'..=b'9') => self.parse_number(),
                _ => Err("Unexpected token in JSON".to_string()),
            }
        }

        fn parse_null(&mut self) -> Result<JsonValue, String> {
            if self.bytes[self.pos..].starts_with(b"null") {
                self.pos += 4;
                Ok(JsonValue::Null)
            } else {
                Err("Invalid null".to_string())
            }
        }

        fn parse_bool(&mut self) -> Result<JsonValue, String> {
            if self.bytes[self.pos..].starts_with(b"true") {
                self.pos += 4;
                Ok(JsonValue::Bool(true))
            } else if self.bytes[self.pos..].starts_with(b"false") {
                self.pos += 5;
                Ok(JsonValue::Bool(false))
            } else {
                Err("Invalid bool".to_string())
            }
        }

        fn parse_number(&mut self) -> Result<JsonValue, String> {
            let start = self.pos;
            if self.peek() == Some(b'-') {
                self.pos += 1;
            }
            let mut is_float = false;
            while let Some(b) = self.peek() {
                if b.is_ascii_digit() {
                    self.pos += 1;
                } else if matches!(b, b'.' | b'e' | b'E') {
                    is_float = true;
                    self.pos += 1;
                } else if matches!(b, b'+' | b'-') && self.pos > start {
                    let prev = self.bytes[self.pos - 1];
                    if matches!(prev, b'e' | b'E') {
                        self.pos += 1;
                    } else {
                        break;
                    }
                } else {
                    break;
                }
            }
            let s = std::str::from_utf8(&self.bytes[start..self.pos]).map_err(|e| e.to_string())?;
            if !is_float {
                if let Ok(i) = s.parse::<i64>() {
                    return Ok(JsonValue::Int(i));
                }
            }
            let n: f64 = s.parse().map_err(|_| format!("Invalid number: {s}"))?;
            if !n.is_finite() {
                return Err(format!("Non-finite number: {s}"));
            }
            Ok(JsonValue::Float(n))
        }

        fn read_hex4(&mut self) -> Result<u16, String> {
            if self.pos + 4 > self.bytes.len() {
                return Err("Invalid \\u escape".to_string());
            }
            let hex = std::str::from_utf8(&self.bytes[self.pos..self.pos + 4])
                .map_err(|e| e.to_string())?;
            let code = u16::from_str_radix(hex, 16).map_err(|e| e.to_string())?;
            self.pos += 4;
            Ok(code)
        }

        fn parse_string(&mut self) -> Result<String, String> {
            if self.peek() != Some(b'"') {
                return Err("Expected '\"'".to_string());
            }
            self.pos += 1;
            let mut out = String::new();
            while self.pos < self.bytes.len() {
                let b = self.bytes[self.pos];
                self.pos += 1;
                if b == b'"' {
                    return Ok(out);
                }
                if b == b'\\' {
                    if self.pos >= self.bytes.len() {
                        return Err("Unterminated escape".to_string());
                    }
                    let esc = self.bytes[self.pos];
                    self.pos += 1;
                    match esc {
                        b'"' => out.push('"'),
                        b'\\' => out.push('\\'),
                        b'/' => out.push('/'),
                        b'b' => out.push('\x08'),
                        b'f' => out.push('\x0c'),
                        b'n' => out.push('\n'),
                        b'r' => out.push('\r'),
                        b't' => out.push('\t'),
                        b'u' => {
                            let code = self.read_hex4()?;
                            if (0xD800..=0xDBFF).contains(&code) {
                                if self.bytes[self.pos..].starts_with(b"\\u") {
                                    self.pos += 2;
                                    let low = self.read_hex4()?;
                                    if !(0xDC00..=0xDFFF).contains(&low) {
                                        return Err("Invalid UTF-16 surrogate pair".to_string());
                                    }
                                    let combined = 0x10000
                                        + (((code as u32 - 0xD800) << 10)
                                            | (low as u32 - 0xDC00));
                                    let ch = char::from_u32(combined)
                                        .ok_or_else(|| "Invalid Unicode scalar".to_string())?;
                                    out.push(ch);
                                } else {
                                    return Err("Unpaired high surrogate".to_string());
                                }
                            } else {
                                let ch = char::from_u32(code as u32)
                                    .ok_or_else(|| "Invalid Unicode scalar".to_string())?;
                                out.push(ch);
                            }
                        }
                        _ => return Err("Unsupported escape".to_string()),
                    }
                } else {
                    let start = self.pos - 1;
                    while self.pos < self.bytes.len() && self.bytes[self.pos] >= 0x80 {
                        self.pos += 1;
                    }
                    let slice = std::str::from_utf8(&self.bytes[start..self.pos])
                        .map_err(|e| e.to_string())?;
                    out.push_str(slice);
                }
            }
            Err("Unterminated string".to_string())
        }

        fn parse_array(&mut self) -> Result<JsonValue, String> {
            self.pos += 1;
            let mut items = Vec::new();
            self.skip_ws();
            if self.peek() == Some(b']') {
                self.pos += 1;
                return Ok(JsonValue::Array(items));
            }
            loop {
                items.push(self.parse_value()?);
                self.skip_ws();
                match self.peek() {
                    Some(b',') => self.pos += 1,
                    Some(b']') => {
                        self.pos += 1;
                        return Ok(JsonValue::Array(items));
                    }
                    _ => return Err("Expected ',' or ']' in array".to_string()),
                }
            }
        }

        fn parse_object(&mut self) -> Result<JsonValue, String> {
            self.pos += 1;
            let mut map = BTreeMap::new();
            self.skip_ws();
            if self.peek() == Some(b'}') {
                self.pos += 1;
                return Ok(JsonValue::Object(map));
            }
            loop {
                self.skip_ws();
                let key = self.parse_string()?;
                self.skip_ws();
                if self.peek() != Some(b':') {
                    return Err("Expected ':' in object".to_string());
                }
                self.pos += 1;
                let val = self.parse_value()?;
                map.insert(key, val);
                self.skip_ws();
                match self.peek() {
                    Some(b',') => self.pos += 1,
                    Some(b'}') => {
                        self.pos += 1;
                        return Ok(JsonValue::Object(map));
                    }
                    _ => return Err("Expected ',' or '}' in object".to_string()),
                }
            }
        }
    }
}

pub fn ok_response(result: JsonValue) -> JsonValue {
    let mut map = BTreeMap::new();
    map.insert("ok".to_string(), JsonValue::Bool(true));
    map.insert("result".to_string(), result);
    JsonValue::Object(map)
}

pub fn err_response(msg: &str) -> JsonValue {
    let mut map = BTreeMap::new();
    map.insert("ok".to_string(), JsonValue::Bool(false));
    map.insert("error".to_string(), JsonValue::Str(msg.to_string()));
    JsonValue::Object(map)
}

fn round_scale(x: f64, scale: f64) -> f64 {
    if !x.is_finite() || x == 0.0 {
        return 0.0;
    }
    let sign = if x < 0.0 { -1.0 } else { 1.0 };
    let val = (x.abs() * scale + 0.5).floor() / scale;
    let out = sign * val;
    if out == 0.0 { 0.0 } else { out }
}

fn category_weight(cat: &str) -> f64 {
    match cat {
        "analytical" => 1.5,
        "creative" => 1.4,
        "recovery" => 0.0,
        _ => 0.8,
    }
}

pub fn profile_cognitive_load(payload: &BTreeMap<String, JsonValue>) -> JsonValue {
    let budget_limit = payload
        .get("budget_limit")
        .and_then(|v| v.as_f64())
        .unwrap_or(100.0)
        .max(0.0);
    let switch_penalty = payload
        .get("switch_penalty")
        .and_then(|v| v.as_f64())
        .unwrap_or(5.0)
        .max(0.0);

    let mut raw_load = 0.0_f64;
    let mut switch_count = 0_i64;
    let mut total_min = 0.0_f64;
    let mut recovery_min = 0.0_f64;
    let mut prev_active_cat: Option<String> = None;
    let mut breakdown: Vec<JsonValue> = Vec::new();
    let mut task_count = 0_i64;

    if let Some(arr) = payload.get("tasks").and_then(|v| v.as_array()) {
        for item in arr {
            if let Some(obj) = item.as_object() {
                task_count += 1;
                let id = obj
                    .get("id")
                    .and_then(|v| v.as_str())
                    .unwrap_or("")
                    .trim()
                    .to_string();
                let dur = obj
                    .get("duration_min")
                    .and_then(|v| v.as_f64())
                    .unwrap_or(30.0)
                    .max(0.0);
                let comp = obj
                    .get("complexity")
                    .and_then(|v| v.as_f64())
                    .unwrap_or(2.0)
                    .max(0.0);
                let cat_raw = obj
                    .get("category")
                    .and_then(|v| v.as_str())
                    .unwrap_or("routine")
                    .trim()
                    .to_ascii_lowercase();
                let cat = if matches!(
                    cat_raw.as_str(),
                    "analytical" | "creative" | "routine" | "recovery"
                ) {
                    cat_raw
                } else {
                    "routine".to_string()
                };

                total_min += dur;
                if cat == "recovery" {
                    recovery_min += dur;
                } else {
                    if let Some(prev) = &prev_active_cat {
                        if prev != &cat {
                            switch_count += 1;
                        }
                    }
                    prev_active_cat = Some(cat.clone());
                }

                let load = (dur / 60.0) * comp * category_weight(&cat) * 10.0;
                raw_load += load;

                let mut m = BTreeMap::new();
                m.insert("id".to_string(), JsonValue::Str(id));
                m.insert("category".to_string(), JsonValue::Str(cat));
                m.insert("load".to_string(), JsonValue::Float(round_scale(load, 10000.0)));
                breakdown.push(JsonValue::Object(m));
            }
        }
    }

    let switch_penalty_total = (switch_count as f64) * switch_penalty;
    let total_load = raw_load + switch_penalty_total;
    let utilization_pct = if budget_limit > 0.0 {
        round_scale((total_load / budget_limit) * 100.0, 100.0)
    } else {
        0.0
    };
    let overloaded = total_load > budget_limit;
    let recovery_ratio = if total_min > 0.0 {
        round_scale(recovery_min / total_min, 10000.0)
    } else {
        0.0
    };
    let recovery_bottleneck = overloaded || (total_min >= 90.0 && recovery_ratio < 0.15);
    let ok = !overloaded && !recovery_bottleneck;

    let mut out = BTreeMap::new();
    out.insert("ok".to_string(), JsonValue::Bool(ok));
    out.insert("task_count".to_string(), JsonValue::Int(task_count));
    out.insert("switch_count".to_string(), JsonValue::Int(switch_count));
    out.insert(
        "switch_penalty_total".to_string(),
        JsonValue::Float(round_scale(switch_penalty_total, 10000.0)),
    );
    out.insert(
        "raw_load".to_string(),
        JsonValue::Float(round_scale(raw_load, 10000.0)),
    );
    out.insert(
        "total_load".to_string(),
        JsonValue::Float(round_scale(total_load, 10000.0)),
    );
    out.insert(
        "budget_limit".to_string(),
        JsonValue::Float(round_scale(budget_limit, 10000.0)),
    );
    out.insert(
        "utilization_pct".to_string(),
        JsonValue::Float(utilization_pct),
    );
    out.insert("overloaded".to_string(), JsonValue::Bool(overloaded));
    out.insert(
        "recovery_minutes".to_string(),
        JsonValue::Float(round_scale(recovery_min, 10000.0)),
    );
    out.insert(
        "recovery_ratio".to_string(),
        JsonValue::Float(recovery_ratio),
    );
    out.insert(
        "recovery_bottleneck".to_string(),
        JsonValue::Bool(recovery_bottleneck),
    );
    out.insert("task_breakdown".to_string(), JsonValue::Array(breakdown));
    JsonValue::Object(out)
}

pub fn schedule_chronos_atp(payload: &BTreeMap<String, JsonValue>) -> JsonValue {
    let chrono_raw = payload
        .get("chronotype")
        .and_then(|v| v.as_str())
        .unwrap_or("intermediate")
        .trim()
        .to_ascii_lowercase();
    let chronotype = match chrono_raw.as_str() {
        "lark" | "owl" => chrono_raw,
        _ => "intermediate".to_string(),
    };
    let active_cap = payload
        .get("active_cap")
        .and_then(|v| v.as_i64())
        .unwrap_or(3)
        .max(1) as usize;

    let block_labels = [
        "09:00-10:30",
        "10:30-12:00",
        "14:00-15:30",
        "16:00-17:30",
    ];
    let (peak_blocks, rebound_blocks, trough_blocks): ([usize; 2], [usize; 1], [usize; 1]) =
        match chronotype.as_str() {
            "lark" => ([0, 1], [3], [2]),
            "owl" => ([2, 3], [0], [1]),
            _ => ([1, 2], [0], [3]),
        };

    let mut tasks: Vec<(i64, String, String)> = Vec::new();
    if let Some(arr) = payload.get("tasks").and_then(|v| v.as_array()) {
        for item in arr {
            if let Some(obj) = item.as_object() {
                let id = obj
                    .get("id")
                    .and_then(|v| v.as_str())
                    .unwrap_or("")
                    .trim()
                    .to_string();
                let cat_raw = obj
                    .get("category")
                    .and_then(|v| v.as_str())
                    .unwrap_or("routine")
                    .trim()
                    .to_ascii_lowercase();
                let cat = if matches!(cat_raw.as_str(), "analytical" | "creative" | "routine") {
                    cat_raw
                } else {
                    "routine".to_string()
                };
                let prio = obj.get("priority").and_then(|v| v.as_i64()).unwrap_or(1);
                tasks.push((prio, id, cat));
            }
        }
    }

    tasks.sort_by(|a, b| b.0.cmp(&a.0).then_with(|| a.1.cmp(&b.1)));

    let mut used_blocks = [false; 4];
    let mut scheduled: Vec<JsonValue> = Vec::new();
    let mut deferred: Vec<JsonValue> = Vec::new();

    for (idx, (_, id, cat)) in tasks.into_iter().enumerate() {
        if idx >= active_cap {
            deferred.push(JsonValue::Str(id));
            continue;
        }
        let prefs: [usize; 4] = match cat.as_str() {
            "analytical" => [peak_blocks[0], peak_blocks[1], rebound_blocks[0], trough_blocks[0]],
            "creative" => [rebound_blocks[0], peak_blocks[0], peak_blocks[1], trough_blocks[0]],
            _ => [trough_blocks[0], rebound_blocks[0], peak_blocks[1], peak_blocks[0]],
        };
        let mut chosen = prefs[0];
        for &b in &prefs {
            if !used_blocks[b] {
                chosen = b;
                used_blocks[b] = true;
                break;
            }
        }
        let phase = if peak_blocks.contains(&chosen) {
            "catabolic_peak"
        } else if rebound_blocks.contains(&chosen) {
            "anabolic_rebound"
        } else {
            "ultradian_trough"
        };
        let mut m = BTreeMap::new();
        m.insert("id".to_string(), JsonValue::Str(id));
        m.insert("category".to_string(), JsonValue::Str(cat));
        m.insert("block_index".to_string(), JsonValue::Int(chosen as i64));
        m.insert(
            "block_label".to_string(),
            JsonValue::Str(block_labels[chosen].to_string()),
        );
        m.insert("phase".to_string(), JsonValue::Str(phase.to_string()));
        scheduled.push(JsonValue::Object(m));
    }

    let ok = deferred.is_empty();
    let mut out = BTreeMap::new();
    out.insert("ok".to_string(), JsonValue::Bool(ok));
    out.insert("chronotype".to_string(), JsonValue::Str(chronotype));
    out.insert("active_cap".to_string(), JsonValue::Int(active_cap as i64));
    out.insert(
        "scheduled_count".to_string(),
        JsonValue::Int(scheduled.len() as i64),
    );
    out.insert(
        "deferred_count".to_string(),
        JsonValue::Int(deferred.len() as i64),
    );
    out.insert("scheduled".to_string(), JsonValue::Array(scheduled));
    out.insert("deferred".to_string(), JsonValue::Array(deferred));
    JsonValue::Object(out)
}

pub fn ignite_zeigarnik_microstep(payload: &BTreeMap<String, JsonValue>) -> JsonValue {
    let mut candidates: Vec<(f64, String, String, String)> = Vec::new();
    if let Some(arr) = payload.get("tasks").and_then(|v| v.as_array()) {
        for item in arr {
            if let Some(obj) = item.as_object() {
                let id = obj
                    .get("id")
                    .and_then(|v| v.as_str())
                    .unwrap_or("")
                    .trim()
                    .to_string();
                let title = obj
                    .get("title")
                    .and_then(|v| v.as_str())
                    .unwrap_or(&id)
                    .trim()
                    .to_string();
                let friction = obj.get("friction").and_then(|v| v.as_f64()).unwrap_or(5.0);
                let impact = obj.get("impact").and_then(|v| v.as_f64()).unwrap_or(5.0);
                let first_step = obj
                    .get("first_step")
                    .and_then(|v| v.as_str())
                    .unwrap_or("")
                    .trim()
                    .to_string();
                let score = impact - 0.5 * friction;
                candidates.push((score, id, title, first_step));
            }
        }
    }

    let total = candidates.len() as i64;
    candidates.sort_by(|a, b| {
        b.0.partial_cmp(&a.0)
            .unwrap_or(std::cmp::Ordering::Equal)
            .then_with(|| a.1.cmp(&b.1))
    });

    let mut out = BTreeMap::new();
    if let Some((_, id, title, first_step)) = candidates.into_iter().next() {
        let microstep = if first_step.is_empty() {
            format!("Open workspace and draft 2-minute skeleton for '{title}'")
        } else {
            first_step
        };
        out.insert("ok".to_string(), JsonValue::Bool(true));
        out.insert("selected_id".to_string(), JsonValue::Str(id));
        out.insert("microstep".to_string(), JsonValue::Str(microstep));
        out.insert("duration_minutes".to_string(), JsonValue::Int(2));
        out.insert("collapsed_from_count".to_string(), JsonValue::Int(total));
    } else {
        out.insert("ok".to_string(), JsonValue::Bool(false));
        out.insert("selected_id".to_string(), JsonValue::Null);
        out.insert("microstep".to_string(), JsonValue::Str(String::new()));
        out.insert("duration_minutes".to_string(), JsonValue::Int(2));
        out.insert("collapsed_from_count".to_string(), JsonValue::Int(0));
    }
    JsonValue::Object(out)
}

pub fn archive_peak_end(payload: &BTreeMap<String, JsonValue>) -> JsonValue {
    let mut events: Vec<(i64, usize, String, f64)> = Vec::new();
    if let Some(arr) = payload.get("events").and_then(|v| v.as_array()) {
        for (idx, item) in arr.iter().enumerate() {
            if let Some(obj) = item.as_object() {
                let label = obj
                    .get("label")
                    .and_then(|v| v.as_str())
                    .unwrap_or("")
                    .trim()
                    .to_string();
                let valence = obj.get("valence").and_then(|v| v.as_f64()).unwrap_or(0.0);
                let order = obj
                    .get("order")
                    .and_then(|v| v.as_i64())
                    .unwrap_or(idx as i64);
                events.push((order, idx, label, valence));
            }
        }
    }

    events.sort_by(|a, b| a.0.cmp(&b.0).then_with(|| a.1.cmp(&b.1)));

    let peak_opt = events.iter().max_by(|a, b| {
        a.3.abs()
            .partial_cmp(&b.3.abs())
            .unwrap_or(std::cmp::Ordering::Equal)
            .then_with(|| b.0.cmp(&a.0))
            .then_with(|| b.1.cmp(&a.1))
    });
    let end_opt = events.last();

    let peak_end_score = match (peak_opt, end_opt) {
        (Some(p), Some(e)) => round_scale((p.3 + e.3) / 2.0, 10000.0),
        _ => 0.0,
    };

    let make_ev = |ev: &(i64, usize, String, f64)| -> JsonValue {
        let mut m = BTreeMap::new();
        m.insert("label".to_string(), JsonValue::Str(ev.2.clone()));
        m.insert(
            "valence".to_string(),
            JsonValue::Float(round_scale(ev.3, 10000.0)),
        );
        m.insert("order".to_string(), JsonValue::Int(ev.0));
        JsonValue::Object(m)
    };

    let md = payload
        .get("markdown_text")
        .and_then(|v| v.as_str())
        .unwrap_or("");
    let mut sq3r: Vec<JsonValue> = Vec::new();
    for line in md.lines() {
        let trimmed = line.trim();
        if trimmed.starts_with('#') {
            let level = trimmed.chars().take_while(|&c| c == '#').count();
            if (1..=6).contains(&level) {
                let heading = trimmed[level..].trim();
                if !heading.is_empty() {
                    let mut m = BTreeMap::new();
                    m.insert("level".to_string(), JsonValue::Int(level as i64));
                    m.insert("heading".to_string(), JsonValue::Str(heading.to_string()));
                    m.insert(
                        "question".to_string(),
                        JsonValue::Str(format!("What is {heading}?")),
                    );
                    sq3r.push(JsonValue::Object(m));
                }
            }
        }
    }

    let mut out = BTreeMap::new();
    out.insert("ok".to_string(), JsonValue::Bool(true));
    out.insert(
        "event_count".to_string(),
        JsonValue::Int(events.len() as i64),
    );
    out.insert(
        "peak_event".to_string(),
        peak_opt.map(make_ev).unwrap_or(JsonValue::Null),
    );
    out.insert(
        "end_event".to_string(),
        end_opt.map(make_ev).unwrap_or(JsonValue::Null),
    );
    out.insert(
        "peak_end_score".to_string(),
        JsonValue::Float(peak_end_score),
    );
    out.insert("sq3r_skeleton".to_string(), JsonValue::Array(sq3r));
    JsonValue::Object(out)
}

pub fn dispatch_request(req: &JsonValue) -> JsonValue {
    let Some(obj) = req.as_object() else {
        return err_response("Request must be a JSON object");
    };
    let Some(op) = obj.get("op").and_then(|v| v.as_str()) else {
        return err_response("Missing 'op' field");
    };
    let empty = BTreeMap::new();
    let payload = obj
        .get("payload")
        .and_then(|v| v.as_object())
        .unwrap_or(&empty);

    match op {
        "ping" => {
            let mut m = BTreeMap::new();
            m.insert("pong".to_string(), JsonValue::Bool(true));
            m.insert("forbid_unsafe".to_string(), JsonValue::Bool(true));
            m.insert(
                "version".to_string(),
                JsonValue::Str(env!("CARGO_PKG_VERSION").to_string()),
            );
            ok_response(JsonValue::Object(m))
        }
        "profile_cognitive_load" => ok_response(profile_cognitive_load(payload)),
        "schedule_chronos_atp" => ok_response(schedule_chronos_atp(payload)),
        "ignite_zeigarnik_microstep" => ok_response(ignite_zeigarnik_microstep(payload)),
        "archive_peak_end" => ok_response(archive_peak_end(payload)),
        _ => err_response(&format!("Unknown op '{op}'")),
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_profile_and_schedule() {
        let raw = r#"{"op":"profile_cognitive_load","payload":{"budget_limit":50.0,"tasks":[{"id":"t1","duration_min":60,"complexity":3,"category":"analytical"},{"id":"t2","duration_min":30,"complexity":2,"category":"routine"}]}}"#;
        let req = json::parse_json(raw).expect("valid json");
        let resp = dispatch_request(&req);
        let res = resp.as_object().unwrap().get("result").unwrap().as_object().unwrap();
        assert_eq!(res.get("switch_count").unwrap().as_i64(), Some(1));
        assert_eq!(res.get("overloaded").unwrap().as_bool(), Some(true));
    }

    #[test]
    fn test_zeigarnik_and_peak_end() {
        let raw = r#"{"op":"ignite_zeigarnik_microstep","payload":{"tasks":[{"id":"a","title":"Write RFC","friction":2,"impact":9},{"id":"b","title":"Refactor","friction":8,"impact":5}]}}"#;
        let req = json::parse_json(raw).expect("valid json");
        let resp = dispatch_request(&req);
        let res = resp.as_object().unwrap().get("result").unwrap().as_object().unwrap();
        assert_eq!(res.get("selected_id").unwrap().as_str(), Some("a"));

        let raw_pe = r###"{"op":"archive_peak_end","payload":{"events":[{"label":"bug","valence":-4.0,"order":1},{"label":"ship","valence":8.0,"order":2}],"markdown_text":"## Architecture\n### Details"}}"###;
        let req_pe = json::parse_json(raw_pe).expect("valid json");
        let resp_pe = dispatch_request(&req_pe);
        let res_pe = resp_pe.as_object().unwrap().get("result").unwrap().as_object().unwrap();
        assert_eq!(res_pe.get("peak_end_score").unwrap().as_f64(), Some(8.0));
        assert_eq!(res_pe.get("sq3r_skeleton").unwrap().as_array().unwrap().len(), 2);
    }
}
