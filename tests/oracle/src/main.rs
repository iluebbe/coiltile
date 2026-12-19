//! Makes the same codes by qrcodegen, with the protocol of `--cases` in cli/src/main.rs. It reads each by rqrr too, and
//! stops if that gives another text.

use std::io::{self, Read, Write};

use qrcodegen::{Mask, QrCode, QrCodeEcc, QrSegment, Version};

const LEVELS: [QrCodeEcc; 4] = [QrCodeEcc::Low, QrCodeEcc::Medium, QrCodeEcc::Quartile, QrCodeEcc::High];

fn encode(text: &[u8], level: QrCodeEcc) -> Option<QrCode> {
    let segments = match std::str::from_utf8(text) {
        Ok(text) => QrSegment::make_segments(text),
        Err(_) => vec![QrSegment::make_bytes(text)],
    };
    let (least, most): (Version, Version) = (Version::MIN, Version::MAX);
    let mask: Option<Mask> = None;
    QrCode::encode_segments_advanced(&segments, level, least, most, mask, false).ok()
}

/// What rqrr reads, with three pixels for each module and the light area around it.
fn read(code: &QrCode) -> Vec<u8> {
    let wide = (code.size() as usize + 8) * 3;
    let mut image = rqrr::PreparedImage::prepare_from_greyscale(wide, wide, |x, y| {
        if code.get_module(x as i32 / 3 - 4, y as i32 / 3 - 4) { 0 } else { 255 }
    });
    let grids = image.detect_grids();
    assert_eq!(grids.len(), 1);
    let mut text = Vec::new();
    grids[0].decode_to(&mut text).unwrap();
    text
}

fn main() {
    let mut input = Vec::new();
    io::stdin().read_to_end(&mut input).unwrap();

    let mut output = Vec::new();
    let mut left = input.as_slice();
    while let [level, a, b, c, d, rest @ ..] = left {
        let (text, rest) = rest.split_at(u32::from_le_bytes([*a, *b, *c, *d]) as usize);
        match encode(text, LEVELS[*level as usize]) {
            None => output.push(0),
            Some(code) => {
                // It finds no text in an empty code.
                if !text.is_empty() {
                    assert_eq!(read(&code), text);
                }
                output.push(code.version().value());
                output.push(code.mask().value());
                for y in 0..code.size() {
                    for x in 0..code.size() {
                        output.push(code.get_module(x, y) as u8);
                    }
                }
            }
        }
        left = rest;
    }
    io::stdout().write_all(&output).unwrap();
}
