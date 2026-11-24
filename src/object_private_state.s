# Reconstructed 2026-11-24: retain the two retail function-local statics.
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
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
DimLights_word_96786:
    .word 0
DoFinale_dword_96788:
    .long 0
ps_module_end:
