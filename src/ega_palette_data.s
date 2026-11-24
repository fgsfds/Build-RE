# PowerSlave-RE modifications (2026-11-24): symbolic EGA RGBI generator and DOS state.
#
# Copyright (C) 1994-1995 Apogee Software, Ltd.
#
# This program is free software; you can redistribute it and/or
# modify it under the terms of the GNU General Public License
# as published by the Free Software Foundation; either version 2
# of the License, or (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.
#
# See the GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program; if not, write to the Free Software
# Foundation, Inc., 59 Temple Place - Suite 330, Boston, MA  02111-1307, USA.
#
# See licenses/GPL-2.0.txt and the pinned Apogee rt_util.c initializer.
.code32
.text

.set EGA_RED, 4
.set EGA_GREEN, 2
.set EGA_BLUE, 1
.set EGA_BROWN, EGA_RED | EGA_GREEN
.set EGA_INTENSITY_OFFSET, 21
.set EGA_PRIMARY_LEVEL, 42
.set EGA_COLOR_COUNT, 16
.set WEIGHT_TABLE_UNBUILT, 0

# The inferred component rule matches the publisher's 16 RGB triples.
.macro ega_component color, channel
    .set ega_dac, ((\color >> 3) & 1) * EGA_INTENSITY_OFFSET
    .if (\color & \channel)
        .set ega_dac, ega_dac + EGA_PRIMARY_LEVEL
    .endif
    .if (\color == EGA_BROWN) && (\channel == EGA_GREEN)
        .set ega_dac, EGA_INTENSITY_OFFSET
    .endif
    .if ega_dac
        .byte (ega_dac << 2) | 3
    .else
        .byte 0
    .endif
.endm

.globl ps_module_start, ps_module_end
ps_module_start:
_WeightTable:
    .long WEIGHT_TABLE_UNBUILT
_egargb:
    .set ega_color, 0
    .rept EGA_COLOR_COUNT
        ega_component ega_color, EGA_RED
        ega_component ega_color, EGA_GREEN
        ega_component ega_color, EGA_BLUE
        .set ega_color, ega_color + 1
    .endr
ps_module_end:
