# Reconstructed 2026-11-24: preserve original DOS widths and release differences.
# //-------------------------------------------------------------------------
# /*
# Copyright (C) 2010-2019 EDuke32 developers and contributors
# Copyright (C) 2019 sirlemonhead, Nuke.YKT
#
# This file is part of PCExhumed.
#
# PCExhumed is free software; you can redistribute it and/or
# modify it under the terms of the GNU General Public License version 2
# as published by the Free Software Foundation.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.
#
# See the GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program; if not, write to the Free Software
# Foundation, Inc., 51 Franklin Street, Fifth Floor, Boston, MA  02110-1301, USA.
# */
# //-------------------------------------------------------------------------
# GPL version2; see the accompanying original notice and licenses/GPL-2.0.txt.
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
_ElevCount:
    .word -1
_ObjectSeq:
    .word 46, -1, 72
.if OBJECT_EARLY == 0
    .word -1
.endif
_ObjectStatnum:
    .word 141, 152, 98
.if OBJECT_EARLY == 0
    .word 97
.endif
_nBobs:
    .word 0
.if OBJECT_EARLY == 0
_nDronePitch:
    .word 0
_nSmokeSparks:
    .word 0
.endif
_WallFaceCount:
    .word -1
_SlideCount:
    .long 0
ps_module_end:
