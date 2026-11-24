# PowerSlave-RE modifications (2026-11-24): typed DOS layout and GNU syntax.
#*****************************************************************************
#*
#*                            Open Watcom Project
#*
#*    Portions Copyright (c) 1983-2002 Sybase, Inc. All Rights Reserved.
#*    Copyright (c) 2025 The Open Watcom Contributors. All Rights Reserved.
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
# See licenses/SYBASE-OPEN-WATCOM.txt and the DOS runtime state provenance.
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
.if WATCOM_DOS_RUNTIME_GROUP == 0
# crwd386.
# linear top of dynamic data area.
__dynend:
    .long 0
# linear top of usable memory.
__curbrk:
    .long 0
# near raw command line pointer.
__LpCmdLine:
    .long 0
# near argv[0] program name pointer.
__LpPgmName:
    .long 0
# PSP selector and paired zero word.
__psp:
    .word 0, 0
# stack bottom linear address.
__x386_stacklow:
__STACKLOW:
    .long 0
# stack top linear address.
__STACKTOP:
    .long 0
# alternate Fortran stack byte size.
__ASTACKSIZ:
    .long 0
# alternate Fortran stack pointer.
__ASTACKPTR:
    .long 0
# first console input character state.
__cbyte:
    .long 0
# second console input character state.
__cbyte2:
    .long 0
# spawned-child-active state.
__child:
    .long 0
# NO87 environment flag word in the original DOS build.
__no87:
    .word 0
# DOS extender number.
__Extender:
    .byte 0
# DOS extender subtype.
__ExtenderSubtype:
    .byte 0
# X-32VM active flag.
__X32VM:
    .byte 0
# offset of far environment pointer.
__Envptr:
    .long 0
# selector of far environment pointer.
__Envseg:
    .word 0
# major DOS version.
__osmajor:
    .byte 0
# minor DOS version.
__osminor:
    .byte 0
# near floating-point exception callback.
___FPE_handler:
__FPE_handler:
    .long __null_FPE_rtn
.elseif WATCOM_DOS_RUNTIME_GROUP == 1
# dosinite.
# Phar Lap system-register block (12 declared needed, 2 extra).
sysregs:
    .rept 14
        .long 0
    .endr
# saved interrupt descriptor.
oldidt:
    .long 0, 0
# saved interrupt 7 handler offset.
old7off:
    .long 0
# saved interrupt 7 handler selector.
old7seg:
    .word 0
# saved machine status word.
msw:
    .word 0
# emulator interrupt-hook active flag.
hooked:
    .byte 0
.else
    .error "Unknown DOS runtime state group"
.endif
    .zero (-(CODE_ORG + (. - ps_module_start))) & 3
ps_module_end:
