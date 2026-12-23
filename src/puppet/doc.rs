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

    pub fn camera_json(&self) -> Vec<Value> {
        match self.root.get("camera") {
            Some(Value::Array(a)) => a.clone(),
            _ => Vec::new(),
        }
    }

    /// No keys take the field away, as `bent scene camera delete` does.
    pub fn set_camera_json(&mut self, camera: Vec<Value>) {
        if camera.is_empty()
            && let Some(o) = self.root.as_object_mut()
        {
            o.shift_remove("camera");
        } else {
            self.root["camera"] = Value::Array(camera);
        }
    }

    pub fn camera(&self) -> Result<Vec<format::CameraKey>, String> {
        self.camera_json()
            .into_iter()
            .map(|v| serde_json::from_value(v).map_err(|e| format!("a camera key: {e}")))
            .collect()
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

    /// Writes the file with one line for each field, cast member and key,
    /// as the scene scripts do, so that an edit is a small diff. It writes
    /// a new file first, then renames it, so a crash cannot leave half a
    /// scene.
    pub fn save(&self, path: &Path) -> Result<(), String> {
        let out = scene_text(&self.root)?;
        let tmp = path.with_extension("json.tmp");
        std::fs::write(&tmp, &out).map_err(|e| format!("{}: {e}", tmp.display()))?;
        std::fs::rename(&tmp, path).map_err(|e| format!("{}: {e}", path.display()))
    }
}

/// The text of a scene file: one line for each field, and one line for
/// each item of a list of objects (`cast`, `camera`, `keys`).
pub fn scene_text(root: &Value) -> Result<String, String> {
    let line = |v: &Value| -> Result<String, String> {
        let mut out = Vec::new();
        let mut ser = serde_json::Serializer::with_formatter(&mut out, OneLine);
        serde::Serialize::serialize(v, &mut ser).map_err(|e| e.to_string())?;
        String::from_utf8(out).map_err(|e| e.to_string())
    };
    let fields = root.as_object().ok_or("the scene is not a JSON object")?;
    let mut rows = Vec::new();
    for (k, v) in fields {
        let name = line(&Value::String(k.clone()))?;
        let text = match v {
            Value::Array(a) if a.iter().any(Value::is_object) => {
                let items: Result<Vec<String>, String> = a.iter().map(line).collect();
                format!("[\n  {}\n ]", items?.join(",\n  "))
            }
            _ => line(v)?,
        };
        rows.push(format!(" {name}: {text}"));
    }
    Ok(format!("{{\n{}\n}}\n", rows.join(",\n")))
}

/// JSON on one line, with a space after each `,` and `:`.
struct OneLine;

impl serde_json::ser::Formatter for OneLine {
    fn begin_array_value<W: ?Sized + std::io::Write>(
        &mut self,
        w: &mut W,
        first: bool,
    ) -> std::io::Result<()> {
        if first { Ok(()) } else { w.write_all(b", ") }
    }

    fn begin_object_key<W: ?Sized + std::io::Write>(
        &mut self,
        w: &mut W,
        first: bool,
    ) -> std::io::Result<()> {
        if first { Ok(()) } else { w.write_all(b", ") }
    }

    fn begin_object_value<W: ?Sized + std::io::Write>(&mut self, w: &mut W) -> std::io::Result<()> {
        w.write_all(b": ")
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
