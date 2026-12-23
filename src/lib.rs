//! The scene player of Bent Fables: what a game needs to play a scene
//! from its files (`plan/format.md`). It reads a scene and its rigs and
//! pictures (`stage::Stage::load`), draws the frame of any time
//! (`Stage::draw`, `grain::Grain`), and makes the scene's music with Ballad
//! Falls' core (`music`). Broken Friends links it with
//! `default-features = false`. The `bent` app is the binary.

pub mod anim;
pub mod camera;
pub mod format;
pub mod grain;
pub mod music;
pub mod stage;
