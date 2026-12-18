# coiltile

A generator for QR codes, to be written in [Rattle](https://github.com/anthropics/rattle), with a proof that a reader gets the text back.

> [!WARNING]
> **There is no code yet, only a specification.** What is proved is about that, and was checked by AnTT alone. Rattle itself is an unaudited research preview with known holes.

It says how a text becomes the data codewords of a QR code, for versions 1 to 40 and all four levels of error correction:

| File | What it has |
|---|---|
| [`Text`](coiltile/specs/Text.antt) | The three ways to write text: digits, the 45 symbols, and bytes |
| [`Stream`](coiltile/specs/Stream.antt) | Writing the codewords, choosing the smallest version, and what a reader does |
| [`Version`](coiltile/specs/Version.antt) | How much each version holds |
| [`Bits`](coiltile/specs/Bits.antt) | Numbers and bytes as bits |

A text gets one segment, in the shortest way that can write all of it. A code that switches between them could be smaller. Bytes are written as they are, and most readers take them for UTF-8.

## To do

- [x] Prove that reading the codewords gives back the text, in every version that it fits in ([`read-write`](coiltile/proofs/StreamLaws.antt)), and so in the one that is chosen ([`read-smallest`](coiltile/proofs/StreamLaws.antt))
- [ ] Split the codewords into blocks, and add the parity with [coilmend](https://github.com/iluebbe/coilmend)
- [ ] Place them in the code, with its patterns, masks and what says the format and version
- [ ] Prove that a reader gets the text back from the modules
- [ ] Write it in Rattle, and prove that it does what the specification says
- [ ] Compare it with other libraries, and read its codes with other readers

## License

[Apache License 2.0](LICENSE), the same as Rattle.

QR Code is a registered trademark of DENSO WAVE INCORPORATED. This project has nothing to do with them.
