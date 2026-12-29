#*****************************************************************************
#*
#*                            Open Watcom Project
#*
#* Copyright (c) 2002-2025 The Open Watcom Contributors. All Rights Reserved.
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
#*
#* Description:  DOS 32-bit startup code.
#*
#*****************************************************************************

# Layout reference: Open Watcom bld/clib/startup/a/cstrt386.asm at
# ea9d6d3f47b163555dc12174dd367316c18a168b (binaries retain an older DOS startup).
# PowerSlave-RE modifications (2026-11-24): GNU syntax and retail DOS layout,
# explicit historical prefix ordering, named data and release-year binding.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
# Keep offset zero out of the ordinary function-pointer address space.
null_function_trap:
    int3
    jmp null_function_trap
___begtext:
    .rept 13
    nop
    .endr
ps_module_end:
