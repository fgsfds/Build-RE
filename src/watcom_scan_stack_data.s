# PowerSlave-RE modifications (2026-11-24): algorithmic masks, exact DOS storage, GNU syntax.
#****************************************************************************
#
#                            Open Watcom Project
#
# Copyright (c) 2002-2025 The Open Watcom Contributors. All Rights Reserved.
#    Portions Copyright (c) 1983-2002 Sybase, Inc. All Rights Reserved.
#
#  ========================================================================
#
#    This file contains Original Code and/or Modifications of Original
#    Code as defined in and that are subject to the Sybase Open Watcom
#    Public License version 1.0 (the 'License'). You may not use this file
#    except in compliance with the License. BY USING THIS FILE YOU AGREE TO
#    ALL TERMS AND CONDITIONS OF THE LICENSE. A copy of the License is
#    provided with the Original Code and Modifications, and is also
#    available at www.sybase.com/developer/opensource.
#
#    The Original Code and all software distributed under the License are
#    distributed on an 'AS IS' basis, WITHOUT WARRANTY OF ANY KIND, EITHER
#    EXPRESS OR IMPLIED, AND SYBASE AND ALL CONTRIBUTORS HEREBY DISCLAIM
#    ALL SUCH WARRANTIES, INCLUDING WITHOUT LIMITATION, ANY WARRANTIES OF
#    MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE, QUIET ENJOYMENT OR
#    NON-INFRINGEMENT. Please see the License for the specific language
#    governing rights and limitations under the License.
#
#  ========================================================================
# stk386.asm: Copyright (c) 2023 The Open Watcom Contributors. All Rights Reserved.
# See licenses/SYBASE-OPEN-WATCOM.txt and the pinned file notices.
.code32
.text
.macro watcom_character_masks
    .set mask_bit, 0
    .rept 8
        .byte 1 << mask_bit
        .set mask_bit, mask_bit + 1
    .endr
.endm
.globl ps_module_start, ps_module_end
ps_module_start:
.if WATCOM_SCAN_STACK_GROUP == 0
__Bits:
    watcom_character_masks
.elseif WATCOM_SCAN_STACK_GROUP == 1
_lst_mask:
    watcom_character_masks
.elseif WATCOM_SCAN_STACK_GROUP == 2
SS_seg:
    .word 0
.else
    .error "Unknown Watcom scanner/stack data group"
.endif
ps_module_end:
