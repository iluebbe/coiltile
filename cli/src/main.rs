//! With a level, `l`, `m`, `q` or `h`, it reads a text and writes its QR code as an SVG.
//!
//! With `--cases` it makes many codes in one process, for tests/differential.py. A case is a byte for the level, from 0
//! to 3, a length of four bytes, lowest first, and that many bytes of text. An answer is a byte for the version, or 0 if
//! the text doesn't fit, and then one for the mask, and one for each module, row by row.

use std::fmt::Write as _;
use std::io::{self, Read, Write};

use coiltile::{Code, Level, encode};

fn svg(code: &Code) -> String {
    let side = code.side();
    let mut path = String::new();
    for y in 0..side {
        for x in 0..side {
            if code.is_dark(x, y) {
                write!(path, "M{},{}h1v1h-1z", x + 4, y + 4).unwrap();
            }
        }
    }
    let wide = side + 8;
    format!(
        "<svg xmlns=\"http://www.w3.org/2000/svg\" viewBox=\"0 0 {wide} {wide}\" shape-rendering=\"crispEdges\">\
         <rect width=\"{wide}\" height=\"{wide}\" fill=\"#fff\"/><path d=\"{path}\"/></svg>\n"
    )
}

fn cases(input: &[u8]) -> Vec<u8> {
    let levels = [Level::Low, Level::Medium, Level::Quartile, Level::High];
    let mut output = Vec::new();
    let mut at = 0;
    while at < input.len() {
        let size = [input[at + 1], input[at + 2], input[at + 3], input[at + 4]];
        let start = at + 5;
        let end = start + u32::from_le_bytes(size) as usize;
        match encode(&input[start..end], levels[input[at] as usize]) {
            None => output.push(0),
            Some(code) => {
                output.push(code.version());
                output.push(code.mask());
                for y in 0..code.side() {
                    for x in 0..code.side() {
                        output.push(code.is_dark(x, y) as u8);
                    }
                }
            }
        }
        at = end;
    }
    output
}

fn main() {
    let option = std::env::args().nth(1);
    let mut input = Vec::new();
    io::stdin().read_to_end(&mut input).unwrap();
    let level = match option.as_deref() {
        Some("--cases") => {
            io::stdout().write_all(&cases(&input)).unwrap();
            return;
        }
        Some("l") => Level::Low,
        Some("m") => Level::Medium,
        Some("q") => Level::Quartile,
        Some("h") => Level::High,
        _ => {
            eprintln!("usage: coiltile_cli l|m|q|h < text > code.svg");
            std::process::exit(2);
        }
    };
    match encode(&input, level) {
        Some(code) => print!("{}", svg(&code)),
        None => {
            eprintln!("the text is too long for a QR code");
            std::process::exit(1);
        }
    }
}
