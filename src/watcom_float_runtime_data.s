# PowerSlave-RE modifications (2026-11-24): DOS-specific typed layout and GNU syntax.
#*****************************************************************************
#*
#*                            Open Watcom Project
#*
#*    Portions Copyright (c) 1983-2002 Sybase, Inc. All Rights Reserved.
#*
#*  ========================================================================
#*
#*    This file contains Original Code and/or Modifications of Original
#*    Code as defined in and that are subject to the Sybase Open Watcom
#*    Public License version 1.0 (the 'License'). You may not use this file
#*    except in compliance with the License. BY USING THIS FILE YOU AGREE TO
#*    ALL TERMS AND CONDITIONS OF THE LICENSE. A copy of the License is
#*    provided with the Original Code and Modifications, and is also
#*    available at www.sybase.com/developer/opensource.
#*
#*    The Original Code and all software distributed under the License are
#*    distributed on an 'AS IS' basis, WITHOUT WARRANTY OF ANY KIND, EITHER
#*    EXPRESS OR IMPLIED, AND SYBASE AND ALL CONTRIBUTORS HEREBY DISCLAIM
#*    ALL SUCH WARRANTIES, INCLUDING WITHOUT LIMITATION, ANY WARRANTIES OF
#*    MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE, QUIET ENJOYMENT OR
#*    NON-INFRINGEMENT. Please see the License for the specific language
#*    governing rights and limitations under the License.
#*
#*  ========================================================================
# See licenses/SYBASE-OPEN-WATCOM.txt and the pinned floating-runtime evidence.
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
.set BINARY64_FRACTION_BITS, 52
.set BINARY64_EXPONENT_BITS, 11
.set BINARY64_INF, ((1 << BINARY64_EXPONENT_BITS) - 1) << BINARY64_FRACTION_BITS
.set BINARY64_SIGN, 1 << (BINARY64_FRACTION_BITS + BINARY64_EXPONENT_BITS)
.set BINARY64_MAX_FINITE, BINARY64_INF - 1
.set CW_AFFINE, 0x1000
.set CW_NEAREST, 0x0
.set CW_PRECISION_53, 0x200
.set CW_MASKS_AND_FIXED_BIT, 0x7f
.if WATCOM_FLOAT_GROUP == 0
# emu387: 386fpemu.inc.
my87:
# The DOS continuation follows fptemp at +118. TOP is in the status word.
control:
    .word 0, 0
status:
    .word 0, 0
tags:
    .word 0, 0
iptr:
    .long 0, 0
dataptr:
    .long 0, 0
fpstack:
    .rept 8
    .tfloat 0.0
    .endr
fptemp:
    .tfloat 0.0
precrtn:
    .long 0
.elseif WATCOM_FLOAT_GROUP == 1
# hook387: hook387.c.
_hooked:
    .byte 0
_has_wgod_emu:
    .byte 0
.elseif WATCOM_FLOAT_GROUP == 2
# 8087cw: 8087cw.c.
__8087cw:
    .word CW_AFFINE | CW_NEAREST | CW_PRECISION_53 | CW_MASKS_AND_FIXED_BIT
.elseif WATCOM_FLOAT_GROUP == 3
# hugeval: hugeval.c.
__HugeValue:
    .quad BINARY64_INF
.elseif WATCOM_FLOAT_GROUP == 4
# scale: scale.c.
PlusInf:
    .quad BINARY64_INF
NegInf:
    .quad BINARY64_SIGN | BINARY64_INF
PlusInf1:
    .quad BINARY64_MAX_FINITE
NegInf1:
    .quad BINARY64_SIGN | BINARY64_MAX_FINITE
.elseif WATCOM_FLOAT_GROUP == 5
# noefgfmt: noefgfmt.c.
___EFG_printf:
    .long _no_support_loaded_
___EFG_scanf:
    .long _no_support_loaded_
.elseif WATCOM_FLOAT_GROUP == 6
# save8087: save8087.c.
___Save8087:
    .long _do_nothing_
___Rest8087:
    .long _do_nothing_
.elseif WATCOM_FLOAT_GROUP == 7
# ftos: ftos.c.
_MaxPrec:
    .long 17
.elseif WATCOM_FLOAT_GROUP == 8
# chipvar: chipvar.asm.
___chipbug:
__chipbug:
    .long 0
.else
    .error "Unknown Watcom floating-runtime data group"
.endif
ps_module_end:
