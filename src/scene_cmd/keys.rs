//! `bent scene key ...`: add, move and delete keys.

use super::*;

impl Edit {
    pub(super) fn key_add(
        &mut self,
        target: &str,
        ch: &str,
        t: &str,
        v: &str,
        a: &Args,
    ) -> Result<String, String> {
        let (who, part) = split_target(target);
        let t = self.time(t)?;
        let value = self.one_key((who, part), ch, t, v, a)?;
        Ok(format!("key: {target} {ch} {value} at {t} s"))
    }

    /// Sets channel `ch` of one target at time `t` (already checked), as
    /// a pose key of the app. Checks the part and a locked limit first.
    /// Returns the value as the file has it.
    fn one_key(
        &mut self,
        (who, part): (&str, Option<&str>),
        ch: &str,
        t: f64,
        v: &str,
        a: &Args,
    ) -> Result<Value, String> {
        let rig = self.rig_of(who, part)?;
        let value = channel_json(ch, v)?;
        if ch == "fade" && part.is_some() {
            return Err(format!(
                "fade: only a whole figure can fade: give {who} alone"
            ));
        }
        if ch == "turn"
            && let Some(p) = part
            && let Some(l) = rig
                .parts
                .iter()
                .find(|rp| rp.name == p)
                .and_then(locked_limit)
            && let Some(msg) = past_limit(value.as_f64().unwrap_or(0.0), l)
        {
            return Err(format!("{who}/{p}: {msg}"));
        }
        let ease = match a.opt("ease") {
            Some(e @ ("step" | "linear" | "inout")) => Some(json!(e)),
            Some(e) => return Err(format!("--ease: give step, linear or inout, not {e:?}")),
            // `show` is always a step, so it needs no ease.
            None if ch == "show" => None,
            None => Some(json!("inout")),
        };
        let take = json!(
            a.opt("take")
                .map(str::to_string)
                .unwrap_or(format!("{}-pose", part.unwrap_or(who)))
        );
        self.put_key((who, part), ch, t, value.clone(), ease, take);
        Ok(value)
    }

    /// A whole pose in one command: one key of channel `--channel`
    /// (`turn` if not given) for each `<part>=<value>`, all at time `t`.
    /// Each key is as `key add` makes it. If one part or value is wrong,
    /// nothing is written.
    pub(super) fn key_pose(
        &mut self,
        who: &str,
        t: &str,
        sets: &[&str],
        a: &Args,
    ) -> Result<String, String> {
        if who.contains('/') {
            return Err(format!(
                "key pose: give the cast member alone ({:?}), then <part>=<value>",
                split_target(who).0
            ));
        }
        let ch = a.opt("channel").unwrap_or("turn");
        let t = self.time(t)?;
        let mut parts: Vec<&str> = Vec::new();
        let mut done: Vec<String> = Vec::new();
        for set in sets {
            let (part, v) = set
                .split_once('=')
                .filter(|(p, v)| !p.is_empty() && !v.is_empty())
                .ok_or(format!("key pose: give <part>=<value>, not {set:?}"))?;
            if parts.contains(&part) {
                return Err(format!("key pose: {part} is in the pose twice"));
            }
            parts.push(part);
            let value = self.one_key((who, Some(part)), ch, t, v, a)?;
            done.push(format!("{part} {}", show::n(&value)));
        }
        Ok(format!(
            "key: pose of {who} at {t} s, {ch}: {}",
            done.join(", ")
        ))
    }

    pub(super) fn key_move(
        &mut self,
        target: &str,
        ch: &str,
        t: &str,
        to: &str,
    ) -> Result<String, String> {
        let (who, part) = split_target(target);
        if !CHANNELS.contains(&ch) {
            return Err(format!("unknown channel {ch:?}"));
        }
        let t = round_to(num_or_drawing(self, t)?, 1000.0);
        let to = self.time(to)?;
        let old = self
            .take_channel(who, part, ch, t)
            .ok_or(format!("no {ch} key of {target} at {t} s"))?;
        let take = old
            .get("take")
            .cloned()
            .unwrap_or(json!(format!("{}-pose", part.unwrap_or(who))));
        self.put_key(
            (who, part),
            ch,
            to,
            old[ch].clone(),
            old.get("ease").cloned(),
            take,
        );
        Ok(format!("key: {target} {ch} from {t} s to {to} s"))
    }

    pub(super) fn key_delete(&mut self, target: &str, ch: &str, t: &str) -> Result<String, String> {
        let (who, part) = split_target(target);
        if !CHANNELS.contains(&ch) {
            return Err(format!("unknown channel {ch:?}"));
        }
        let t = round_to(num_or_drawing(self, t)?, 1000.0);
        self.take_channel(who, part, ch, t)
            .ok_or(format!("no {ch} key of {target} at {t} s"))?;
        Ok(format!("key: deleted {target} {ch} at {t} s"))
    }
}
