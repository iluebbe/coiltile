# coiltile

QR codes from ISO/IEC 18004, written in [Rattle](https://github.com/anthropics/rattle), with a proof that a reader gets the text back.

```rust
let code = coiltile::encode(b"https://example.com/", coiltile::Level::Medium).unwrap();
code.side();        // 25 modules on a side
code.is_dark(0, 0); // true, in the upper left corner
```

On the command line it writes an SVG:

```sh
echo -n "https://example.com/" | coiltile_cli m > code.svg
```

> [!WARNING]
> **Rattle proves every contract here, but Rattle itself is an unaudited research preview with known holes.** Its front end is trusted and not verified, and these specifications have had no independent review.

`encode` promises, for any text and all four levels of error correction:

- **A reader gets the text back.** [`scan`](coiltile/specs/Reader.antt) finds the level and the mask in the picture, takes the codewords from it, checks each block, and gives exactly the text.
- **The picture is that of the standard**, as [`picture`](coiltile/specs/Picture.antt) describes it, module by module, in versions 1 to 40.
- **It is the smallest version** that the text fits in, and `None` only if it fits in none.
- **It has the mask that is easiest to read**, with the fewest points by the rules of the standard ([`Penalty`](coiltile/specs/Penalty.antt)), and the first of them if there are several. The standard can be read in more than one way about what looks like a finder pattern. This counts as [`qrcodegen`](https://crates.io/crates/qrcodegen) does, and other encoders may take another mask. Readers take all of them.

It always ends and doesn't panic, which Rattle proves too. `is_dark` gives the modules of that picture, and light outside of it.

What it doesn't promise:

- **What a camera sees.** The proof starts from the modules, and its reader mends no damage. Real ones do.
- **The smallest code of all.** A text gets one segment, in the shortest way that can write all of it: digits, the 45 symbols, or bytes. Switching between them could save space.

Bytes are written as they are, and most readers take them for UTF-8. Leave four light modules on each side, as the SVG does.

## How it fits together

| Specification | What it has |
|---|---|
| [`Text`](coiltile/specs/Text.antt) | The three ways to write text, and how to read them |
| [`Stream`](coiltile/specs/Stream.antt) | The codewords of data, and the smallest version |
| [`Blocks`](coiltile/specs/Blocks.antt) | Data in blocks, each with its parity, in the order that a code has them |
| [`Picture`](coiltile/specs/Picture.antt) | Where everything is |
| [`Penalty`](coiltile/specs/Penalty.antt) | How hard a picture is to read, and so which mask it gets |
| [`Reader`](coiltile/specs/Reader.antt) | What a reader does with the modules |
| [`Version`](coiltile/specs/Version.antt), [`Bits`](coiltile/specs/Bits.antt) | How much each version holds, and numbers as bits |

The main theorem is [`scan-picture`](coiltile/proofs/ScanLaws.antt). The parity comes from [coilmend](https://github.com/iluebbe/coilmend). Rattle has no package registry, so `coilmend/` is an unchanged copy, and [`toolchain/pin.env`](toolchain/pin.env) has its hash.

## To do

- [x] Prove that a reader gets back the text from the codewords ([`decode-encode`](coiltile/proofs/BlocksLaws.antt)), and from the picture ([`scan-picture`](coiltile/proofs/ScanLaws.antt))
- [x] Write it in Rattle, and prove that it does what the specification says ([`Goals`](coiltile/proofs/Goals.antt))
- [x] Compare it with another library, and read its codes with another reader ([`differential.py`](tests/differential.py))
- [x] Plant the bugs of [`bugs.py`](tests/bugs.py), and require that the proofs refuse each ([`refused.py`](tests/refused.py))
- [x] Specify the penalty, and prove that the mask has the least ([`PenaltyLaws`](coiltile/proofs/PenaltyLaws.antt))
- [ ] Prove that a reader who mends blocks gets the text from a damaged code

## Checks

`ci/verify.sh` runs the first four. GitHub [runs all five](.github/workflows/ci.yml) where its machine has enough memory for Rattle, and [`prove_locally.sh`](ci/prove_locally.sh) does on your own, and can show the result at the commit. [`logic.py`](tests/logic.py) needs no Rattle: it takes the contracts out, tests what is left as ordinary Rust, and plants bugs that the tests have to find.

1. [`check_policy.py`](ci/check_policy.py) refuses build files that skip proofs, assume axioms or call foreign code, proofs that nothing checks, and a changed copy of coilmend.
2. `bazel build //...` checks the proofs.
3. `bazel test //...` compares a whole code with a known one, and the capacities with the standard's.
4. [`differential.py`](tests/differential.py) compares the executable with [`qrcodegen`](https://crates.io/crates/qrcodegen), module by module and with the same mask, and has [`rqrr`](https://crates.io/crates/rqrr) read the modules of each code. The proofs don't replace this, since Rattle's front end is trusted and not verified, and a specification can be wrong too.
5. [`refused.py`](tests/refused.py) plants bugs in the source, and fails unless the proofs refuse each. `prove_locally.sh` and GitHub run it after the others, in their own copy, since it changes files.

## Using it

Rattle itself has no package registry. Copy the folders `coiltile/` and `coilmend/` to your own Bazel workspace, and add `//coiltile` to the `deps` of your crate. The build then checks the proofs on your side too.

## Building

You need x86-64 Linux with AVX2 and 16 GiB of memory, and Cargo for the comparison.

```sh
ci/install_toolchain.sh ~/rattle   # gets Rattle, its compiler and Bazel, and writes user.bazelrc
ci/verify.sh
```

Rattle has no releases yet, so the compiler is [our build](https://github.com/iluebbe/coilback/releases/tag/toolchain-3237c14) of the commit in [`toolchain/pin.env`](toolchain/pin.env), which also has its hash. To trust nobody, [bootstrap it](https://github.com/anthropics/rattle/blob/main/rattle/README.md#building-from-source) yourself, in hours and with 32 GiB of memory, put it in `~/rattle/rattle/build/rattle`, and write its hash there.

## License

[Apache License 2.0](LICENSE), the same as Rattle. [`NOTICE`](NOTICE) says whose work this is. This project isn't by Anthropic.

QR Code is a registered trademark of DENSO WAVE INCORPORATED. This project has nothing to do with them.
