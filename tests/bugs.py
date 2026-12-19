"""Bugs to plant: a file, what it has once, and what to put there."""

# The tests have to find these, and the proofs have to refuse them.
BUGS = [
    ("version.rt", "7, 10, 15, 20, 26, 18,", "7, 10, 16, 20, 26, 18,"),
    ("version.rt", "1, 1, 2, 4, 4, 4, 5, 6,", "1, 1, 2, 4, 4, 4, 5, 7,"),
    ("bits.rt", "push_bits(bits, count - 1, number / 2);", "push_bits(bits, count - 1, number / 4);"),
    ("bits.rt", "*c as u8 * 2 + *d as u8;", "*d as u8 * 2 + *c as u8;"),
    ("text.rt", "byte >= 58", "byte >= 59"),
    ("text.rt", "65..=90", "65..=89"),
    ("text.rt", "b'+' => Some(40)", "b'+' => Some(41)"),
    ("text.rt", "count % 2 * 6", "count % 2 * 5"),
    ("text.rt", "push_bits(bits, 7,", "push_bits(bits, 8,"),
    ("text.rt", "symbol(*a) * 45", "symbol(*a) * 46"),
    ("stream.rt", "if version < 27 { 12 }", "if version < 28 { 12 }"),
    ("stream.rt", "let mut version = 1;", "let mut version = 2;"),
    ("stream.rt", "if size <= capacity", "if size < capacity"),
    ("stream.rt", "let mut next = 17;", "let mut next = 18;"),
    ("stream.rt", "if room < 4 { room }", "if room < 4 { 0 }"),
    ("blocks.rt", "if i < count - long_count", "if i <= count - long_count"),
    ("blocks.rt", "weave(&mut all, short + 1, &blocks);", "weave(&mut all, short, &blocks);"),
    ("picture.rt", "distance(a, 3)", "distance(a, 4)"),
    ("picture.rt", "ring != 2 && ring != 4", "ring != 2 && ring != 5"),
    ("picture.rt", "alignments * 3 + 5", "alignments * 3 + 9"),
    ("picture.rt", "in_corner(10, 10,", "in_corner(5, 10,"),
    ("picture.rt", "Part::Format(14 - x)", "Part::Format(13 - x)"),
    ("picture.rt", "version > 6 &&", "version > 7 &&"),
    ("picture.rt", "checked(10, 9, 1335, said) ^ 21522", "checked(10, 9, 1335, said) ^ 21523"),
    ("picture.rt", "checked(12, 11, 7973,", "checked(12, 11, 7975,"),
    ("picture.rt", "(x / 3 + y / 2) % 2", "(x / 2 + y / 3) % 2"),
    ("picture.rt", "if count < 3 {", "if count < 4 {"),
    ("picture.rt", "right, count % 2 == 1);", "right, count % 2 == 0);"),
    ("picture.rt", "{ !bit } else { bit }", "{ bit } else { !bit }"),
    ("code.rt", "best = mask;", "best = 0;"),
    ("code.rt", "y * side + x", "x * side + y"),
]

# The choice of the mask has no contract, as a reader can read any. So only the tests find these.
TASTE = [
    ("penalty.rt", "if run == 5 { 3 }", "if run == 5 { 4 }"),
    ("penalty.rt", "wrapping_mul(40)", "wrapping_mul(39)"),
    ("penalty.rt", "let mut run: usize = line.len();", "let mut run: usize = 0;"),
    ("penalty.rt", "total = total.wrapping_add(3);", "total = total.wrapping_add(2);"),
    ("penalty.rt", "dark.wrapping_mul(20)", "dark.wrapping_mul(19)"),
    ("code.rt", "if score < least {", "if score <= least {"),
]
