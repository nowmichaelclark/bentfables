//! `bent scene show` and `bent scene check`: read a scene.

use super::*;

/// A number as the scene file has it, without a long tail.
pub(super) fn n(v: &Value) -> String {
    match v {
        Value::Number(x) => {
            let f = x.as_f64().unwrap_or(0.0);
            let s = format!("{:.3}", f);
            let s = s.trim_end_matches('0').trim_end_matches('.');
            if s == "-0" { "0".into() } else { s.into() }
        }
        Value::Array(a) => format!("[{}]", a.iter().map(n).collect::<Vec<_>>().join(", ")),
        other => other.to_string(),
    }
}

/// The drawing of time `t`: `d58`, or `d~58` if `t` is between drawings.
fn drawing(t: f64, fps: f64) -> String {
    let d = t * fps;
    if (d - d.round()).abs() < 0.02 {
        format!("d{}", d.round() as i64)
    } else {
        format!("d~{}", d.round() as i64)
    }
}

/// A plain text view of the scene: the cast in draw order with the parts
/// of each rig, then the keys by member, part and channel, in time order.
pub fn show(path: &Path) -> Result<String, String> {
    show_only(path, None)
}

/// `show`, but only for one member (`kurd-man`) or one part
/// (`kurd-man/larm`) when `only` names one.
pub fn show_only(path: &Path, only: Option<&str>) -> Result<String, String> {
    let (only_who, only_part) = match only {
        Some(t) => {
            let (w, p) = split_target(t);
            (Some(w), p)
        }
        None => (None, None),
    };
    let e = Edit::load(path)?;
    let fps = e.drawn_fps();
    let length = e.length();
    let mut out = String::new();
    let file = path
        .file_name()
        .map_or(path.display().to_string(), |f| f.to_string_lossy().into());
    out += &format!(
        "scene {file}: {} s, {} drawings each second ({} drawings, d0 to d{}), seed {}\n",
        n(&json!(length)),
        fps,
        (length * fps).round() as i64,
        (length * fps).round() as i64 - 1,
        e.root["seed"].as_u64().unwrap_or(0)
    );
    let mut cast = e.root["cast"].as_array().cloned().unwrap_or_default();
    let mut keys = e.root["keys"].as_array().cloned().unwrap_or_default();
    if let Some(w) = only_who {
        let named = |v: &Value, f: &str| v[f].as_str() == Some(w);
        if !cast.iter().any(|m| named(m, "name")) && !keys.iter().any(|k| named(k, "who")) {
            return Err(format!("no cast member or key named {w:?}"));
        }
        cast.retain(|m| named(m, "name"));
        keys.retain(|k| {
            named(k, "who") && (only_part.is_none() || k["part"].as_str() == only_part)
        });
    }
    if only_who.is_none() {
        out += &super::camera::show_camera(&e.root);
    }
    let mut order: Vec<usize> = (0..cast.len()).collect();
    order.sort_by_key(|&i| cast[i]["z"].as_i64().unwrap_or(0));
    out += match only_who {
        Some(_) => "\ncast, only this member:\n",
        None => "\ncast, from the back to the front:\n",
    };
    let mut rigs: HashMap<String, Option<format::Rig>> = HashMap::new();
    for &i in &order {
        let m = &cast[i];
        let name = m["name"].as_str().unwrap_or("?").to_string();
        let mut line = format!("  {name}: rig {}", m["rig"].as_str().unwrap_or("?"));
        for f in ["at", "turn", "scale", "z", "pin", "depth", "run"] {
            if let Some(v) = m.get(f) {
                line += &format!(", {f} {}", n(v));
            }
        }
        out += &line;
        out += "\n";
        let rig = m["rig"]
            .as_str()
            .map(|r| format::load_rig(&format::beside(path, r)));
        match &rig {
            Some(Ok(r)) => {
                let parts: Vec<String> = r
                    .parts
                    .iter()
                    .map(|p| match p.limit {
                        Some([lo, hi]) => format!(
                            "{} [{}, {}{}]",
                            p.name,
                            n(&json!(lo)),
                            n(&json!(hi)),
                            if p.limit_unlocked { ", unlocked" } else { "" }
                        ),
                        None => p.name.clone(),
                    })
                    .collect();
                out += &format!("    parts: {}\n", parts.join(", "));
            }
            Some(Err(err)) => out += &format!("    the rig does not load: {err}\n"),
            None => {}
        }
        rigs.insert(name, rig.and_then(Result::ok));
    }

    match only {
        Some(t) => out += &format!("\nkeys of {t} ({}), by part and channel:\n", keys.len()),
        None => out += &format!("\nkeys ({}), by member, part and channel:\n", keys.len()),
    }
    if keys.is_empty() {
        out += "  none\n";
    }
    // The members in draw order, then any name that is not in the cast.
    let mut whos: Vec<String> = order
        .iter()
        .filter_map(|&i| cast[i]["name"].as_str().map(str::to_string))
        .collect();
    for k in &keys {
        let w = k["who"].as_str().unwrap_or("?").to_string();
        if !whos.contains(&w) {
            whos.push(w);
        }
    }
    for who in &whos {
        let mine: Vec<&Value> = keys
            .iter()
            .filter(|k| k["who"].as_str() == Some(who))
            .collect();
        if mine.is_empty() {
            continue;
        }
        out += &format!("  {who}\n");
        // The whole member first, then the parts in rig order, then any
        // part that is not in the rig.
        let mut parts: Vec<Option<String>> = vec![None];
        if let Some(Some(r)) = rigs.get(who) {
            parts.extend(r.parts.iter().map(|p| Some(p.name.clone())));
        }
        for k in &mine {
            let p = k["part"].as_str().map(str::to_string);
            if !parts.contains(&p) {
                parts.push(p);
            }
        }
        for part in &parts {
            let of_part: Vec<&Value> = mine
                .iter()
                .copied()
                .filter(|k| k["part"].as_str() == part.as_deref())
                .collect();
            if of_part.is_empty() {
                continue;
            }
            out += &format!("    {}\n", part.as_deref().unwrap_or("(whole member)"));
            for ch in CHANNELS {
                let mut rows: Vec<&Value> = of_part
                    .iter()
                    .copied()
                    .filter(|k| k.get(ch).is_some())
                    .collect();
                rows.sort_by(|a, b| {
                    a["t"]
                        .as_f64()
                        .unwrap_or(0.0)
                        .total_cmp(&b["t"].as_f64().unwrap_or(0.0))
                });
                for k in rows {
                    let t = k["t"].as_f64().unwrap_or(f64::NAN);
                    let mut line = format!(
                        "      {ch:<5} {:>7} s  {:<6} {}",
                        format!("{t:.3}"),
                        drawing(t, fps),
                        n(&k[ch])
                    );
                    if ch != "show" {
                        line += &format!("  {}", k["ease"].as_str().unwrap_or("step"));
                    }
                    if let Some(take) = k["take"].as_str() {
                        line += &format!("  ({take})");
                    }
                    out += line.trim_end();
                    out += "\n";
                }
            }
        }
    }
    Ok(out)
}

/// The problems of a scene: each part name exists, each key is inside
/// the length and inside a locked limit, and no two keys set the same
/// channel of the same part at the same time. An error: the scene does
/// not load at all.
pub fn check(path: &Path) -> Result<Vec<String>, String> {
    let e = Edit::load(path)?;
    let length = e.length();
    let mut problems = super::camera::check_camera(&e.root, length);
    let cast = e.root["cast"].as_array().cloned().unwrap_or_default();
    let mut rigs: HashMap<String, Option<format::Rig>> = HashMap::new();
    for (i, m) in cast.iter().enumerate() {
        let member: format::Member = match serde_json::from_value(m.clone()) {
            Ok(x) => x,
            Err(err) => {
                problems.push(format!("cast member {}: {err}", i + 1));
                continue;
            }
        };
        if rigs.contains_key(&member.name) {
            problems.push(format!(
                "cast member {:?} is in the cast twice",
                member.name
            ));
            continue;
        }
        let rig = match format::load_rig(&format::beside(path, &member.rig)) {
            Ok(r) => Some(r),
            Err(err) => {
                problems.push(format!("cast member {:?}: {err}", member.name));
                None
            }
        };
        rigs.insert(member.name, rig);
    }
    let keys = e.root["keys"].as_array().cloned().unwrap_or_default();
    let mut seen: HashMap<(String, Option<String>, &str, i64), usize> = HashMap::new();
    for (i, kv) in keys.iter().enumerate() {
        let here = format!("key {} (t {})", i + 1, n(&kv["t"]));
        let k: format::Key = match serde_json::from_value(kv.clone()) {
            Ok(k) => k,
            Err(err) => {
                problems.push(format!("{here}: {err}"));
                continue;
            }
        };
        let target = match &k.part {
            Some(p) => format!("{}/{p}", k.who),
            None => k.who.clone(),
        };
        let here = format!("{here}, {target}");
        if !(k.t.is_finite() && k.t >= 0.0 && k.t as f64 <= length + 1e-6) {
            problems.push(format!(
                "{here}: the time is outside the scene (0 to {length} s)"
            ));
        }
        let chans: Vec<&str> = CHANNELS
            .iter()
            .copied()
            .filter(|c| kv.get(*c).is_some())
            .collect();
        if chans.is_empty() {
            problems.push(format!("{here}: the key sets no channel"));
        }
        for c in &chans {
            let slot = (
                k.who.clone(),
                k.part.clone(),
                *c,
                (k.t as f64 * 1000.0).round() as i64,
            );
            if let Some(j) = seen.insert(slot, i) {
                problems.push(format!(
                    "{here}: key {} sets the same {c} at the same time",
                    j + 1
                ));
            }
        }
        if let Some(f) = k.fade {
            if k.part.is_some() {
                problems.push(format!("{here}: only a whole figure can fade"));
            }
            if !(0.0..=1.0).contains(&f) {
                problems.push(format!("{here}: fade {f} is not 0 to 1"));
            }
        }
        let Some(rig) = rigs.get(&k.who) else {
            problems.push(format!("{here}: {:?} is not in the cast", k.who));
            continue;
        };
        let (Some(rig), Some(p)) = (rig, &k.part) else {
            continue;
        };
        let Some(part) = rig.parts.iter().find(|rp| &rp.name == p) else {
            problems.push(format!("{here}: {:?} has no part {p:?}", k.who));
            continue;
        };
        if let (Some(v), Some(l)) = (k.turn, locked_limit(part))
            && let Some(msg) = past_limit(v as f64, l)
        {
            problems.push(format!("{here}: {msg}"));
        }
    }
    Ok(problems)
}
