//! The scene file as JSON (load and save), and the joints that Mikey
//! can move.

use super::*;

/// The scene file as JSON. A save changes only `keys`, so each other
/// field stays as it was.
pub struct SceneDoc {
    root: Value,
}

impl SceneDoc {
    pub fn load(path: &Path) -> Result<SceneDoc, String> {
        let text = std::fs::read_to_string(path).map_err(|e| format!("{}: {e}", path.display()))?;
        let root: Value =
            serde_json::from_str(&text).map_err(|e| format!("{}: {e}", path.display()))?;
        if !root.is_object() {
            return Err(format!("{}: not a JSON object", path.display()));
        }
        Ok(SceneDoc { root })
    }

    /// A scene that is not in a file yet (Scene > New, B-027).
    pub fn from_value(root: Value) -> SceneDoc {
        SceneDoc { root }
    }

    /// The whole scene as JSON.
    pub fn root(&self) -> &Value {
        &self.root
    }

    pub fn keys_json(&self) -> Vec<Value> {
        match self.root.get("keys") {
            Some(Value::Array(a)) => a.clone(),
            _ => Vec::new(),
        }
    }

    pub fn set_keys_json(&mut self, keys: Vec<Value>) {
        self.root["keys"] = Value::Array(keys);
    }

    pub fn cast_json(&self) -> Vec<Value> {
        match self.root.get("cast") {
            Some(Value::Array(a)) => a.clone(),
            _ => Vec::new(),
        }
    }

    pub fn set_cast_json(&mut self, cast: Vec<Value>) {
        self.root["cast"] = Value::Array(cast);
    }

    /// The cast members, read as the renderer reads them.
    pub fn cast(&self) -> Result<Vec<format::Member>, String> {
        self.cast_json()
            .into_iter()
            .map(|v| serde_json::from_value(v).map_err(|e| format!("a cast member: {e}")))
            .collect()
    }

    pub fn keys(&self) -> Result<Vec<Key>, String> {
        self.keys_json()
            .into_iter()
            .map(|v| serde_json::from_value(v).map_err(|e| format!("a key: {e}")))
            .collect()
    }

    /// Writes the file with one space of indent, as the scene scripts do.
    /// It writes a new file first, then renames it, so a crash cannot
    /// leave half a scene.
    pub fn save(&self, path: &Path) -> Result<(), String> {
        let mut out = Vec::new();
        let fmt = serde_json::ser::PrettyFormatter::with_indent(b" ");
        let mut ser = serde_json::Serializer::with_formatter(&mut out, fmt);
        serde::Serialize::serialize(&self.root, &mut ser).map_err(|e| e.to_string())?;
        out.push(b'\n');
        let tmp = path.with_extension("json.tmp");
        std::fs::write(&tmp, &out).map_err(|e| format!("{}: {e}", tmp.display()))?;
        std::fs::rename(&tmp, path).map_err(|e| format!("{}: {e}", path.display()))
    }
}

/// A part that Mikey can move: a part with a parent, in a figure with
/// more than one part, or the one part of a prop (D26).
#[derive(Debug, Clone)]
pub struct Joint {
    pub member: usize,
    pub part: usize,
    pub who: String,
    pub name: String,
    /// The one part of a one-part figure, such as a leaf. Tab skips it,
    /// P picks it (D26).
    pub prop: bool,
}

#[cfg(test)]
pub fn joints(stage: &Stage) -> Vec<Joint> {
    let mut out = Vec::new();
    for (mi, m) in stage.cast.iter().enumerate() {
        if m.parts.len() < 2 {
            continue;
        }
        for (pi, p) in m.parts.iter().enumerate() {
            if p.parent.is_some() {
                out.push(Joint {
                    member: mi,
                    part: pi,
                    who: m.name.clone(),
                    name: p.name.clone(),
                    prop: false,
                });
            }
        }
    }
    out
}

/// The parts that the puppet tools pick (B-025): each part of a figure
/// with more than one part, in rig order. A joint is one of them. A part
/// without a parent (a body) can turn, scale and move too, but it has no
/// limit. After them come the props (D26): the one part of each one-part
/// figure in front of the background, such as a leaf, in scene order.
pub fn movable(stage: &Stage) -> Vec<Joint> {
    let mut out = Vec::new();
    for prop in [false, true] {
        for (mi, m) in stage.cast.iter().enumerate() {
            if is_prop(m) != prop || (m.parts.len() < 2 && !prop) {
                continue;
            }
            for (pi, p) in m.parts.iter().enumerate() {
                out.push(Joint {
                    member: mi,
                    part: pi,
                    who: m.name.clone(),
                    name: p.name.clone(),
                    prop,
                });
            }
        }
    }
    out
}

/// A prop (D26): a figure with one part, in front of the background. A
/// background (one part, `z` below 0) is not a prop and is not posed.
pub fn is_prop(m: &crate::stage::StageMember) -> bool {
    m.parts.len() < 2 && m.z >= 0
}

/// The next (or the last) of `pick` after `now`, round and round (D26).
/// Without `now` in `pick`, it is the first (or the last) of `pick`.
pub fn cycle(pick: &[usize], now: Option<usize>, forward: bool) -> Option<usize> {
    let n = pick.len();
    if n == 0 {
        return None;
    }
    let at = now.and_then(|i| pick.iter().position(|&p| p == i));
    Some(match (at, forward) {
        (Some(k), true) => pick[(k + 1) % n],
        (Some(k), false) => pick[(k + n - 1) % n],
        (None, true) => pick[0],
        (None, false) => pick[n - 1],
    })
}
