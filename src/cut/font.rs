//! A small 5 × 7 pixel font for the labels of preview.png and sheet.png.
//! Only digits, lower-case letters, `_` and `-`; other characters draw a box.

use super::pil::Img;

const DIGITS: [[u8; 7]; 10] = [
    [14, 17, 19, 21, 25, 17, 14],
    [4, 12, 4, 4, 4, 4, 14],
    [14, 17, 1, 2, 4, 8, 31],
    [31, 2, 4, 2, 1, 17, 14],
    [2, 6, 10, 18, 31, 2, 2],
    [31, 16, 30, 1, 1, 17, 14],
    [6, 8, 16, 30, 17, 17, 14],
    [31, 1, 2, 4, 8, 8, 8],
    [14, 17, 17, 14, 17, 17, 14],
    [14, 17, 17, 15, 1, 2, 12],
];

const LETTERS: [[u8; 7]; 26] = [
    [0, 0, 14, 1, 15, 17, 15],
    [16, 16, 22, 25, 17, 17, 30],
    [0, 0, 14, 16, 16, 17, 14],
    [1, 1, 13, 19, 17, 17, 15],
    [0, 0, 14, 17, 31, 16, 14],
    [6, 9, 8, 28, 8, 8, 8],
    [0, 15, 17, 17, 15, 1, 14],
    [16, 16, 22, 25, 17, 17, 17],
    [4, 0, 12, 4, 4, 4, 14],
    [2, 0, 6, 2, 2, 18, 12],
    [16, 16, 18, 20, 24, 20, 18],
    [12, 4, 4, 4, 4, 4, 14],
    [0, 0, 26, 21, 21, 17, 17],
    [0, 0, 22, 25, 17, 17, 17],
    [0, 0, 14, 17, 17, 17, 14],
    [0, 0, 30, 17, 30, 16, 16],
    [0, 0, 13, 19, 15, 1, 1],
    [0, 0, 22, 25, 16, 16, 16],
    [0, 0, 14, 16, 14, 1, 30],
    [8, 8, 28, 8, 8, 9, 6],
    [0, 0, 17, 17, 17, 19, 13],
    [0, 0, 17, 17, 17, 10, 4],
    [0, 0, 17, 17, 21, 21, 10],
    [0, 0, 17, 10, 4, 10, 17],
    [0, 0, 17, 17, 15, 1, 14],
    [0, 0, 31, 2, 4, 8, 31],
];

fn glyph(c: char) -> [u8; 7] {
    match c.to_ascii_lowercase() {
        d @ '0'..='9' => DIGITS[d as usize - '0' as usize],
        l @ 'a'..='z' => LETTERS[l as usize - 'a' as usize],
        '_' => [0, 0, 0, 0, 0, 0, 31],
        '-' => [0, 0, 0, 31, 0, 0, 0],
        '.' => [0, 0, 0, 0, 0, 12, 12],
        '/' => [1, 1, 2, 4, 8, 16, 16],
        ' ' => [0; 7],
        _ => [31, 17, 17, 17, 17, 17, 31],
    }
}

/// Writes `text` with squares of `k` pixels, by calling `put` for each
/// pixel. The text is `6 * k` pixels wide for each character.
pub fn big(text: &str, k: u32, mut put: impl FnMut(u32, u32)) {
    for (i, c) in text.chars().enumerate() {
        for (row, bits) in glyph(c).iter().enumerate() {
            for col in (0..5u32).filter(|col| bits & (16 >> col) != 0) {
                for d in 0..k * k {
                    put((i as u32 * 6 + col) * k + d % k, row as u32 * k + d / k);
                }
            }
        }
    }
}

/// Writes `text` on an RGB picture with its top left corner at `(x, y)`.
pub fn text(img: &mut Img, x: i64, y: i64, text: &str, rgb: [u8; 3]) {
    for (i, c) in text.chars().enumerate() {
        let g = glyph(c);
        for (row, bits) in g.iter().enumerate() {
            for col in 0..5 {
                if bits & (16 >> col) == 0 {
                    continue;
                }
                let (px, py) = (x + i as i64 * 6 + col, y + row as i64);
                if px >= 0 && py >= 0 && (px as usize) < img.w && (py as usize) < img.h {
                    let o = (py as usize * img.w + px as usize) * 3;
                    img.data[o..o + 3].copy_from_slice(&rgb);
                }
            }
        }
    }
}
