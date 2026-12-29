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
#*
#* Description:  WHEN YOU FIGURE OUT WHAT THIS FILE DOES, PLEASE
#*               DESCRIBE IT HERE!
#*
#*****************************************************************************


# static char sccs_id[] = "@(#)patch32.asm      1.12  12/21/94  14:53:51";
#
# This code is being published by Intel to users of the Pentium(tm)
# processor.  Recipients are authorized to copy, modify, compile, use and
# distribute the code.
#
# Intel makes no warranty of any kind with regard to this code, including
# but not limited to, implied warranties or merchantability and fitness for
# a particular purpose. Intel assumes no responsibility for any errors that
# may appear in this code.
#
# No patent licenses are granted, express or implied.
#
#
# PowerSlave-RE modifications (2026-11-24): GNU syntax and retail bindings.
# 64 external object-3 dispatch pointers select instruction entries in this bank.
# Reconstructed chipd32 module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
fdiv_main_routine:
    fld tbyte ptr [esp + 0x10]
    fld tbyte ptr [esp + 4]
chipd32_at_0008:
    mov eax, dword ptr [esp + 8]
    add eax, eax
    {disp32} jae chipd32_at_009a
    {noimm8s} xor eax, 0xe000000
    {noimm8s} test eax, 0xe000000
    je chipd32_at_0023
    fdivp st(1)
    ret
chipd32_at_0023:
    shr eax, 0x1c
    cmp byte ptr [eax + fdiv_risc_table], 0
    jne chipd32_at_0032
    fdivp st(1)
    ret
chipd32_at_0032:
    mov eax, dword ptr [esp + 0xc]
    {noimm8s} and eax, 0x7fff
    je chipd32_at_00a4
    {noimm8s} cmp eax, 0x7fff
    je chipd32_at_00a4
    fnstcw word ptr [esp + 0x1c]
    mov eax, dword ptr [esp + 0x1c]
    {noimm8s} or eax, 0x33f
    {noimm8s} and eax, 0xf3ff
    mov dword ptr [esp + 0x20], eax
    fldcw word ptr [esp + 0x20]
    mov eax, dword ptr [esp + 0x18]
    {noimm8s} and eax, 0x7fff
    cmp eax, 1
    je chipd32_at_0083
    fmul dword ptr [fdiv_scale_1]
    fxch st(1)
    fmul dword ptr [fdiv_scale_1]
    fxch st(1)
    fldcw word ptr [esp + 0x1c]
    fdivp st(1)
    ret
chipd32_at_0083:
    fmul dword ptr [fdiv_scale_2]
    fxch st(1)
    fmul dword ptr [fdiv_scale_2]
    fxch st(1)
    fldcw word ptr [esp + 0x1c]
    fdivp st(1)
    ret
chipd32_at_009a:
    mov eax, dword ptr [esp + 4]
    or eax, dword ptr [esp + 8]
    jne chipd32_at_00a7
chipd32_at_00a4:
    fdivp st(1)
    ret
chipd32_at_00a7:
    mov eax, dword ptr [esp + 0xc]
    {noimm8s} and eax, 0x7fff
    jne chipd32_at_00a4
    fnstcw word ptr [esp + 0x1c]
    mov eax, dword ptr [esp + 0x1c]
    {noimm8s} or eax, 0x33f
    {noimm8s} and eax, 0xf3ff
    mov dword ptr [esp + 0x20], eax
    fldcw word ptr [esp + 0x20]
    mov eax, dword ptr [esp + 0x18]
    {noimm8s} and eax, 0x7fff
    je chipd32_at_00e8
    {noimm8s} cmp eax, 0x7fff
    je chipd32_at_0110
    mov eax, dword ptr [esp + 0x14]
    add eax, eax
    jae chipd32_at_0110
    jmp chipd32_at_00f0
chipd32_at_00e8:
    mov eax, dword ptr [esp + 0x14]
    add eax, eax
    jb chipd32_at_0110
chipd32_at_00f0:
    fxch st(1)
    fstp st(0)
    fld st(0)
    fmul dword ptr [one_shl_63]
    fstp tbyte ptr [esp + 4]
    fld tbyte ptr [esp + 0x10]
    fxch st(1)
    wait
    fldcw word ptr [esp + 0x1c]
    {disp32} jmp chipd32_at_0008
chipd32_at_0110:
    fldcw word ptr [esp + 0x1c]
    fdivp st(1)
    ret
__fdiv_fpr:
    sub esp, 0x2c
    jmp dword ptr [eax*4 + dispatch_table]
    fdiv st(0)
    add esp, 0x2c
    ret
    add esp, 0x2c
    int 6
    fdivr st(0)
    add esp, 0x2c
    ret
    add esp, 0x2c
    int 6
    fdiv st(0)
    add esp, 0x2c
    ret
    fdivp st(0)
    add esp, 0x2c
    ret
    fdivr st(0)
    add esp, 0x2c
    ret
    fdivrp st(0)
    add esp, 0x2c
    ret
    fstp tbyte ptr [esp + 0xc]
    fld st(0)
    fstp tbyte ptr [esp]
    fstp tbyte ptr [esp + 0x20]
    call fdiv_main_routine
    fld tbyte ptr [esp + 0x20]
    fxch st(1)
    add esp, 0x2c
    ret
    add esp, 0x2c
    int 6
    fstp tbyte ptr [esp]
    fstp tbyte ptr [esp + 0xc]
    call fdiv_main_routine
    fld tbyte ptr [esp + 0xc]
    fxch st(1)
    add esp, 0x2c
    ret
    add esp, 0x2c
    int 6
    fxch st(1)
    fstp tbyte ptr [esp + 0xc]
    fld st(0)
    fstp tbyte ptr [esp]
    fstp tbyte ptr [esp + 0x20]
    call fdiv_main_routine
    fld tbyte ptr [esp + 0x20]
    add esp, 0x2c
    ret
    fstp tbyte ptr [esp]
    fstp tbyte ptr [esp + 0xc]
    call fdiv_main_routine
    add esp, 0x2c
    ret
    fstp tbyte ptr [esp + 0xc]
    fstp tbyte ptr [esp]
    call fdiv_main_routine
    fld tbyte ptr [esp + 0xc]
    add esp, 0x2c
    ret
    fstp tbyte ptr [esp + 0xc]
    fstp tbyte ptr [esp]
    call fdiv_main_routine
    add esp, 0x2c
    ret
    fstp tbyte ptr [esp + 0xc]
    fxch st(1)
    fld st(0)
    fstp tbyte ptr [esp]
    fstp tbyte ptr [esp + 0x20]
    call fdiv_main_routine
    fxch st(1)
    fld tbyte ptr [esp + 0x20]
    fxch st(2)
    add esp, 0x2c
    ret
    add esp, 0x2c
    int 6
    fstp tbyte ptr [esp]
    fxch st(1)
    fstp tbyte ptr [esp + 0xc]
    call fdiv_main_routine
    fxch st(1)
    fld tbyte ptr [esp + 0xc]
    fxch st(2)
    add esp, 0x2c
    ret
    add esp, 0x2c
    int 6
    fxch st(2)
    fstp tbyte ptr [esp + 0xc]
    fxch st(1)
    fld st(0)
    fstp tbyte ptr [esp]
    fstp tbyte ptr [esp + 0x20]
    call fdiv_main_routine
    fxch st(1)
    fld tbyte ptr [esp + 0x20]
    add esp, 0x2c
    ret
    fstp tbyte ptr [esp]
    fxch st(1)
    fstp tbyte ptr [esp + 0xc]
    call fdiv_main_routine
    fxch st(1)
    add esp, 0x2c
    ret
    fstp tbyte ptr [esp + 0xc]
    fxch st(1)
    fstp tbyte ptr [esp]
    call fdiv_main_routine
    fxch st(1)
    fld tbyte ptr [esp + 0xc]
    add esp, 0x2c
    ret
    fstp tbyte ptr [esp + 0xc]
    fxch st(1)
    fstp tbyte ptr [esp]
    call fdiv_main_routine
    fxch st(1)
    add esp, 0x2c
    ret
    fstp tbyte ptr [esp + 0xc]
    fxch st(2)
    fld st(0)
    fstp tbyte ptr [esp]
    fstp tbyte ptr [esp + 0x20]
    call fdiv_main_routine
    fxch st(2)
    fld tbyte ptr [esp + 0x20]
    fxch st(3)
    add esp, 0x2c
    ret
    add esp, 0x2c
    int 6
    fstp tbyte ptr [esp]
    fxch st(2)
    fstp tbyte ptr [esp + 0xc]
    call fdiv_main_routine
    fxch st(2)
    fld tbyte ptr [esp + 0xc]
    fxch st(3)
    add esp, 0x2c
    ret
    add esp, 0x2c
    int 6
    fxch st(3)
    fstp tbyte ptr [esp + 0xc]
    fxch st(2)
    fld st(0)
    fstp tbyte ptr [esp]
    fstp tbyte ptr [esp + 0x20]
    call fdiv_main_routine
    fxch st(2)
    fld tbyte ptr [esp + 0x20]
    add esp, 0x2c
    ret
    fstp tbyte ptr [esp]
    fxch st(2)
    fstp tbyte ptr [esp + 0xc]
    call fdiv_main_routine
    fxch st(2)
    add esp, 0x2c
    ret
    fstp tbyte ptr [esp + 0xc]
    fxch st(2)
    fstp tbyte ptr [esp]
    call fdiv_main_routine
    fxch st(2)
    fld tbyte ptr [esp + 0xc]
    add esp, 0x2c
    ret
    fstp tbyte ptr [esp + 0xc]
    fxch st(2)
    fstp tbyte ptr [esp]
    call fdiv_main_routine
    fxch st(2)
    add esp, 0x2c
    ret
    fstp tbyte ptr [esp + 0xc]
    fxch st(3)
    fld st(0)
    fstp tbyte ptr [esp]
    fstp tbyte ptr [esp + 0x20]
    call fdiv_main_routine
    fxch st(3)
    fld tbyte ptr [esp + 0x20]
    fxch st(4)
    add esp, 0x2c
    ret
    add esp, 0x2c
    int 6
    fstp tbyte ptr [esp]
    fxch st(3)
    fstp tbyte ptr [esp + 0xc]
    call fdiv_main_routine
    fxch st(3)
    fld tbyte ptr [esp + 0xc]
    fxch st(4)
    add esp, 0x2c
    ret
    add esp, 0x2c
    int 6
    fxch st(4)
    fstp tbyte ptr [esp + 0xc]
    fxch st(3)
    fld st(0)
    fstp tbyte ptr [esp]
    fstp tbyte ptr [esp + 0x20]
    call fdiv_main_routine
    fxch st(3)
    fld tbyte ptr [esp + 0x20]
    add esp, 0x2c
    ret
    fstp tbyte ptr [esp]
    fxch st(3)
    fstp tbyte ptr [esp + 0xc]
    call fdiv_main_routine
    fxch st(3)
    add esp, 0x2c
    ret
    fstp tbyte ptr [esp + 0xc]
    fxch st(3)
    fstp tbyte ptr [esp]
    call fdiv_main_routine
    fxch st(3)
    fld tbyte ptr [esp + 0xc]
    add esp, 0x2c
    ret
    fstp tbyte ptr [esp + 0xc]
    fxch st(3)
    fstp tbyte ptr [esp]
    call fdiv_main_routine
    fxch st(3)
    add esp, 0x2c
    ret
    fstp tbyte ptr [esp + 0xc]
    fxch st(4)
    fld st(0)
    fstp tbyte ptr [esp]
    fstp tbyte ptr [esp + 0x20]
    call fdiv_main_routine
    fxch st(4)
    fld tbyte ptr [esp + 0x20]
    fxch st(5)
    add esp, 0x2c
    ret
    add esp, 0x2c
    int 6
    fstp tbyte ptr [esp]
    fxch st(4)
    fstp tbyte ptr [esp + 0xc]
    call fdiv_main_routine
    fxch st(4)
    fld tbyte ptr [esp + 0xc]
    fxch st(5)
    add esp, 0x2c
    ret
    add esp, 0x2c
    int 6
    fxch st(5)
    fstp tbyte ptr [esp + 0xc]
    fxch st(4)
    fld st(0)
    fstp tbyte ptr [esp]
    fstp tbyte ptr [esp + 0x20]
    call fdiv_main_routine
    fxch st(4)
    fld tbyte ptr [esp + 0x20]
    add esp, 0x2c
    ret
    fstp tbyte ptr [esp]
    fxch st(4)
    fstp tbyte ptr [esp + 0xc]
    call fdiv_main_routine
    fxch st(4)
    add esp, 0x2c
    ret
    fstp tbyte ptr [esp + 0xc]
    fxch st(4)
    fstp tbyte ptr [esp]
    call fdiv_main_routine
    fxch st(4)
    fld tbyte ptr [esp + 0xc]
    add esp, 0x2c
    ret
    fstp tbyte ptr [esp + 0xc]
    fxch st(4)
    fstp tbyte ptr [esp]
    call fdiv_main_routine
    fxch st(4)
    add esp, 0x2c
    ret
    fstp tbyte ptr [esp + 0xc]
    fxch st(5)
    fld st(0)
    fstp tbyte ptr [esp]
    fstp tbyte ptr [esp + 0x20]
    call fdiv_main_routine
    fxch st(5)
    fld tbyte ptr [esp + 0x20]
    fxch st(6)
    add esp, 0x2c
    ret
    add esp, 0x2c
    int 6
    fstp tbyte ptr [esp]
    fxch st(5)
    fstp tbyte ptr [esp + 0xc]
    call fdiv_main_routine
    fxch st(5)
    fld tbyte ptr [esp + 0xc]
    fxch st(6)
    add esp, 0x2c
    ret
    add esp, 0x2c
    int 6
    fxch st(6)
    fstp tbyte ptr [esp + 0xc]
    fxch st(5)
    fld st(0)
    fstp tbyte ptr [esp]
    fstp tbyte ptr [esp + 0x20]
    call fdiv_main_routine
    fxch st(5)
    fld tbyte ptr [esp + 0x20]
    add esp, 0x2c
    ret
    fstp tbyte ptr [esp]
    fxch st(5)
    fstp tbyte ptr [esp + 0xc]
    call fdiv_main_routine
    fxch st(5)
    add esp, 0x2c
    ret
    fstp tbyte ptr [esp + 0xc]
    fxch st(5)
    fstp tbyte ptr [esp]
    call fdiv_main_routine
    fxch st(5)
    fld tbyte ptr [esp + 0xc]
    add esp, 0x2c
    ret
    fstp tbyte ptr [esp + 0xc]
    fxch st(5)
    fstp tbyte ptr [esp]
    call fdiv_main_routine
    fxch st(5)
    add esp, 0x2c
    ret
    fstp tbyte ptr [esp + 0xc]
    fxch st(6)
    fld st(0)
    fstp tbyte ptr [esp]
    fstp tbyte ptr [esp + 0x20]
    call fdiv_main_routine
    fxch st(6)
    fld tbyte ptr [esp + 0x20]
    fxch st(7)
    add esp, 0x2c
    ret
    add esp, 0x2c
    int 6
    fstp tbyte ptr [esp]
    fxch st(6)
    fstp tbyte ptr [esp + 0xc]
    call fdiv_main_routine
    fxch st(6)
    fld tbyte ptr [esp + 0xc]
    fxch st(7)
    add esp, 0x2c
    ret
    add esp, 0x2c
    int 6
    fxch st(7)
    fstp tbyte ptr [esp + 0xc]
    fxch st(6)
    fld st(0)
    fstp tbyte ptr [esp]
    fstp tbyte ptr [esp + 0x20]
    call fdiv_main_routine
    fxch st(6)
    fld tbyte ptr [esp + 0x20]
    add esp, 0x2c
    ret
    fstp tbyte ptr [esp]
    fxch st(6)
    fstp tbyte ptr [esp + 0xc]
    call fdiv_main_routine
    fxch st(6)
    add esp, 0x2c
    ret
    fstp tbyte ptr [esp + 0xc]
    fxch st(6)
    fstp tbyte ptr [esp]
    call fdiv_main_routine
    fxch st(6)
    fld tbyte ptr [esp + 0xc]
    add esp, 0x2c
    ret
    fstp tbyte ptr [esp + 0xc]
    fxch st(6)
    fstp tbyte ptr [esp]
    call fdiv_main_routine
    fxch st(6)
    add esp, 0x2c
    ret
__fdivp_sti_st:
    sub esp, 0x2c
    fstp tbyte ptr [esp]
    fstp tbyte ptr [esp + 0xc]
    call fdiv_main_routine
    add esp, 0x2c
    ret
__fdivrp_sti_st:
    sub esp, 0x2c
    fstp tbyte ptr [esp + 0xc]
    fstp tbyte ptr [esp]
    call fdiv_main_routine
    add esp, 0x2c
    ret
__fdiv_chk:
    sub esp, 0x2c
    fstp tbyte ptr [esp + 0xc]
    fstp tbyte ptr [esp]
    call fdiv_main_routine
    add esp, 0x2c
    ret
__fdiv_m32:
    push eax
    mov eax, dword ptr [esp + 8]
    {noimm8s} and eax, 0x7f800000
    {noimm8s} cmp eax, 0x7f800000
    je chipd32_at_0630
    fnstsw ax
    {noimm8s} and eax, 0x3800
    je chipd32_at_0613
    fld dword ptr [esp + 8]
    call __fdivp_sti_st
    pop eax
    {noimm8s} ret 4
chipd32_at_0613:
    fxch st(1)
    sub esp, 0xc
    fstp tbyte ptr [esp]
    fld dword ptr [esp + 0x14]
    call __fdivp_sti_st
    fld tbyte ptr [esp]
    fxch st(1)
    add esp, 0xc
    pop eax
    {noimm8s} ret 4
chipd32_at_0630:
    fdiv dword ptr [esp + 8]
    pop eax
    {noimm8s} ret 4
__fdiv_m64:
    push eax
    mov eax, dword ptr [esp + 0xc]
    {noimm8s} and eax, 0x7ff00000
    {noimm8s} cmp eax, 0x7ff00000
    je chipd32_at_067c
    fnstsw ax
    {noimm8s} and eax, 0x3800
    je chipd32_at_065f
    fld qword ptr [esp + 8]
    call __fdivp_sti_st
    pop eax
    {noimm8s} ret 8
chipd32_at_065f:
    fxch st(1)
    sub esp, 0xc
    fstp tbyte ptr [esp]
    fld qword ptr [esp + 0x14]
    call __fdivp_sti_st
    fld tbyte ptr [esp]
    fxch st(1)
    add esp, 0xc
    pop eax
    {noimm8s} ret 8
chipd32_at_067c:
    fdiv qword ptr [esp + 8]
    pop eax
    {noimm8s} ret 8
__fdiv_m32r:
    push eax
    mov eax, dword ptr [esp + 8]
    {noimm8s} and eax, 0x7f800000
    {noimm8s} cmp eax, 0x7f800000
    je chipd32_at_06c8
    fnstsw ax
    {noimm8s} and eax, 0x3800
    je chipd32_at_06ab
    fld dword ptr [esp + 8]
    call __fdivrp_sti_st
    pop eax
    {noimm8s} ret 4
chipd32_at_06ab:
    fxch st(1)
    sub esp, 0xc
    fstp tbyte ptr [esp]
    fld dword ptr [esp + 0x14]
    call __fdivrp_sti_st
    fld tbyte ptr [esp]
    fxch st(1)
    add esp, 0xc
    pop eax
    {noimm8s} ret 4
chipd32_at_06c8:
    fdivr dword ptr [esp + 8]
    pop eax
    {noimm8s} ret 4
__fdiv_m64r:
    push eax
    mov eax, dword ptr [esp + 0xc]
    {noimm8s} and eax, 0x7ff00000
    {noimm8s} cmp eax, 0x7ff00000
    je chipd32_at_0714
    fnstsw ax
    {noimm8s} and eax, 0x3800
    je chipd32_at_06f7
    fld qword ptr [esp + 8]
    call __fdivrp_sti_st
    pop eax
    {noimm8s} ret 8
chipd32_at_06f7:
    fxch st(1)
    sub esp, 0xc
    fstp tbyte ptr [esp]
    fld qword ptr [esp + 0x14]
    call __fdivrp_sti_st
    fld tbyte ptr [esp]
    fxch st(1)
    add esp, 0xc
    pop eax
    {noimm8s} ret 8
chipd32_at_0714:
    fdivr qword ptr [esp + 8]
    pop eax
    {noimm8s} ret 8
ps_module_end:
