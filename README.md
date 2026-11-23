# PowerSlave-RE

Reference-assisted, byte-identical reconstruction of the three archived
PowerSlave / Exhumed DOS game executables.

| Release | Executable | CRC32 |
| --- | --- | --- |
| PowerSlave US retail | `PS.EXE` | `BEBF9963` |
| Exhumed EU retail | `EX.EXE` | `08B4E9A2` |
| PowerSlave September 24, 1996, archived modified build | `PS.EXE` | `D5E90245` |

- [Version changelog](CHANGELOG.md)
- [Exact build and verification](docs/EXACT-BUILD.md)
- [Executable layout and reconstruction](docs/RECONSTRUCTION.md)
- [Bundled NASM checksums](tools/inputs.sha256)
- [Bundled GNU toolchain and provenance](docs/GNU-TOOLCHAIN.md)

Each build takes the corresponding original executable as an input. The
current assembly, loader serializer, and optional Watcom library relink
cover the spans described in the reconstruction notes. Running the game
requires its original data.

License references include [BUILDLIC.TXT](BUILDLIC.TXT),
[GPL-2.0.TXT](GPL-2.0.TXT), and the bundled
[NASM license](tools/inputs/nasm/LICENSE).
