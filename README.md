# NetUSBee ENEC3 transmit padding fix

This preliminary source release contains the exact source patch for the ENEC3.XIF TX candidate. It pads short frames with actual zero bytes in NIC RAM, validates lengths, and handles one- and two-byte segments. It does not change RX. The baseline is EtherNEC source revision `afb8bf40ba3034d00073166e9a0757b72ad589f6` (source version 1.15). The original deployed driver was version 1.14, so observed before/after differences cannot be attributed solely to the patch.

## Build

Only the source subset required by the vasm ENEC3 recipe is shipped. The legacy upstream build system and STinG sources are not included. No XIF binary is shipped; build and validate locally before deploying.

Requires Python 3, patch, and vasm 1.9d `vasmm68k_mot` with TOS output (m68k backend 2.6a, Motorola syntax 3.17a). Work in a disposable copy of this directory:

```sh
patch -p1 < enec3-tx-zero-padding.patch
cp SRC/BUSENEC3.I SRC/BUS.I
python3 tools/prepare_source.py SRC enec3.s
vasmm68k_mot -devpac -m68030 -Ftos -tos-flags=1 -quiet -o enec3.xif -L enec3.lst enec3.s
sha256sum enec3.xif
```

The conversion script flattens ENEMNET, NEMNET, NE and UTI, resolves private symbols and checks structure offsets from `tools/abi.json`; this differs from the original Devpac/Turbo C build. The previously built candidate was 3823 bytes, SHA-256 `1b673d60d735bc31f98a50a28bbe2a1cd0d42fee345258c169c204828ef49742`. Matching output depends on the exact assembler and environment; the recipe was not executed in this staging task. The source patch is authoritative; do not combine it with the older length-only patch. RX still uses MOVEP, requiring emulation on 68060.

## Recorded validation

See [results/RESULTS.md](results/RESULTS.md) for historical measurements, conditions and limitations. The candidate previously passed 164 modeled TX cases on each of Hatari 68030 and 68060; model tests do not establish physical ROM-port behavior. A later real Falcon 060 run exercised the candidate, but the original and new measurement peers differed and no external capture of the actual padding was made. These are historical observations, not newly executed tests.

## License

EtherNEC source identifies copyright 2001–2002 Dr. Thomas Redelberger and GPL; the included COPYING is GPL version 2. See [LICENSING.md](LICENSING.md) for the local additions and source provenance.
