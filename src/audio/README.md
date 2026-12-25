# Apogee Sound System 1.1

These 21 C modules and three assembler modules supply the Apogee driver,
sound manager, MIDI interface, software mixer and reverb used in Deer 1.06.
The two separate vendor libraries for the Gravis and Creative devices
remain precompiled. This directory contains no sound banks or game assets.

## Sources and notices

The [version reconstruction](https://github.com/gamesrc-ver-recreation/audiolib/tree/c363124d376d373441a21b3304eb44d32c0a69f7/SOURCE)
of the Apogee release supplies the driver code and public interfaces. Its
[build notes](https://github.com/gamesrc-ver-recreation/audiolib/blob/c363124d376d373441a21b3304eb44d32c0a69f7/README.md)
identify the matching library as AL_11. The selector `LIBVER_ASSREV=19960116`
chooses this branch of the reconstruction. It does not date every module.

Copyright 1994–1995 Apogee Software, Ltd. See the individual source files for
the original authors, including James R. Dose. The Apogee sources are
distributed under the [GNU GPL version 2 or later](../../GPL-2.0.TXT).
The [original release notes](https://github.com/gamesrc-ver-recreation/audiolib/blob/c363124d376d373441a21b3304eb44d32c0a69f7/readme.txt)
and [license](https://github.com/gamesrc-ver-recreation/audiolib/blob/c363124d376d373441a21b3304eb44d32c0a69f7/gpl.txt)
accompany the upstream sources.

Deer-RE changes on 2026-12-25 include attribution, whitespace, ASCII
comment borders and DOS header substitutions. The independent
[GF1](gf1abi.h) and [AWE32](aweabi.h) declarations describe the portions of
the hardware interfaces used by these callers. Neither vendor SDK header is
included. The packed GF1 patch descriptor has a 28-byte stride and the
MIDI driver passes a 16-bit DMA buffer size. The 42-byte AWE packet precedes
a four-byte aligned bank-size array. The vendor implementations own the
opaque fields.

## Verification

The [makefile](../conventional/audio.mak) follows the per-file options
in [AUDIO.MAK](https://github.com/gamesrc-ver-recreation/audiolib/blob/c363124d376d373441a21b3304eb44d32c0a69f7/AUDIO.MAK).
Watcom 10.0b builds the C modules and TASM 3.1 assembles the three mixers.
The [build guide](../../docs/CONVENTIONAL.md) describes the compiler inputs,
inline audit and independent WLINK trial. The original library remains the
reference for all 24 modules and the provider for its other linked members.
