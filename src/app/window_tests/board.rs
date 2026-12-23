//! A window test of the Board page (B-046).

use super::*;

/// Pick a scene, give it a mark and a note, and open it. The mark and the
/// note are in the file at once, and Claude's mark stays.
#[test]
fn a_mark_and_a_note_on_the_board_are_saved() {
    let file = TestScene::new("board", &kurd_scene());
    let board = file.root().join("scenes/board.json");
    std::fs::write(
        &board,
        r#"{"format": "bentfables-board 1", "scenes": [{"scene": "window-board", "claude": 8.5}]}"#,
    )
    .unwrap();
    let row = || -> Value {
        let v: Value = serde_json::from_str(&std::fs::read_to_string(&board).unwrap()).unwrap();
        v["scenes"][0].clone()
    };
    let mut h = file.window();
    h.get_by_label("Board").click();
    frames(&mut h);
    shown(&h, "1 scenes");
    h.get_by_label("Scene window board").click();
    frames(&mut h);
    shown(&h, "Claude gave it 8.5.");
    h.get_by_label(" 6 ").click();
    frames(&mut h);
    let note = h
        .query_all_by_role(egui::accesskit::Role::MultilineTextInput)
        .next()
        .expect("the note");
    note.focus();
    frames(&mut h);
    h.event(egui::Event::Text("more wind".into()));
    frames(&mut h);
    let want = json!({"scene": "window-board", "claude": 8.5, "mikey": 6.0, "note": "more wind"});
    assert_eq!(row(), want);
    // A second click takes the mark away.
    h.get_by_label(" 6 ").click();
    frames(&mut h);
    assert!(row().get("mikey").is_none());

    h.get_by_label("Open and play it").click();
    frames(&mut h);
    shown(&h, "playing");
    assert!(h.query_by_label("Your mark").is_none());
}
