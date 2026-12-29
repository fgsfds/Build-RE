# PowerSlave-RE modifications (2026-11-24): symbolic GNU syntax, typed tables, and release bindings.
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
# Restored symbolic emulator; see docs/EMU387-PROVENANCE.md.
# Watcom emu387 contribution. See the pinned source and license in the restoration notes.
.intel_syntax noprefix
.intel_mnemonic
.allow_index_reg
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
# 80-bit extended-real records contain a 64-bit significand and sign/exponent.
.macro extended_real significand, sign_exponent
    .quad \significand
    .word \sign_exponent
.endm

extended_zero:
    extended_real 0, 0

# Eight x87 stack records share the same five-word layout.
.macro stack_link slot
    .word 10 * ((\slot + 1) & 7), 10 * ((\slot - 1) & 7)
    .word \slot << 11, \slot, 0
.endm
tentab:
.set stack_next, tentab
.set stack_previous, tentab + 2
.set stack_top_status, tentab + 4
.set stack_register, tentab + 6
.set stack_reserved, tentab + 8
    .irp slot, 0, 1, 2, 3, 4, 5, 6, 7
    stack_link \slot
    .endr

.macro tag_masks shift
    .word 0xffff ^ (3 << \shift), 1 << \shift, 0
    .word 2 << \shift, 3 << \shift
.endm
tagtab:
.set tag_clear, tagtab
.set tag_zero, tagtab + 2
.set tag_valid, tagtab + 4
.set tag_nan, tagtab + 6
.set tag_empty, tagtab + 8
    .irp shift, 0, 2, 4, 6, 8, 10, 12, 14
    tag_masks \shift
    .endr

.equ condition_c0, 0x01
.equ condition_c1, 0x02
.equ condition_c2, 0x04
.equ condition_c3, 0x40
fpbits:
    .byte condition_c0, condition_c3, 0, condition_c0 | condition_c2 | condition_c3
ccbits:
    .irp quotient, 0, 1, 2, 3, 4, 5, 6, 7
    .byte ((\quotient >> 2) & 1) * condition_c0 | ((\quotient >> 1) & 1) * condition_c3 | (\quotient & 1) * condition_c1
    .endr
    xchg ebx, ebx
mrm:
    .long emu387_at_066a
    .long emu387_at_0670
    .long emu387_at_0676
    .long emu387_at_067c
    .long emu387_at_072c
    .long emu387_at_068a
    .long emu387_at_0690
    .long emu387_at_0696
    .long emu387_at_069c
    .long emu387_at_06a4
    .long emu387_at_06ac
    .long emu387_at_06b4
    .long emu387_at_072c
    .long emu387_at_06c6
    .long emu387_at_06d0
    .long emu387_at_06d8
    .long emu387_at_06e0
    .long emu387_at_06e9
    .long emu387_at_06f2
    .long emu387_at_06fb
    .long emu387_at_072c
    .long emu387_at_070f
    .long emu387_at_071a
    .long emu387_at_0723
emu387_dispatch_0118:
    .long emu387_at_066a
    .long emu387_at_0670
    .long emu387_at_0676
    .long emu387_at_067c
    .long emu387_at_0682
    .long emu387_at_068a
    .long emu387_at_0690
    .long emu387_at_0696
    .long emu387_at_069c
    .long emu387_at_06a4
    .long emu387_at_06ac
    .long emu387_at_06b4
    .long emu387_at_06bc
    .long emu387_at_06c6
    .long emu387_at_06d0
    .long emu387_at_06d8
    .long emu387_at_06e0
    .long emu387_at_06e9
    .long emu387_at_06f2
    .long emu387_at_06fb
    .long emu387_at_0704
    .long emu387_at_070f
    .long emu387_at_071a
    .long emu387_at_0723
memop:
    .long emu387_at_0769
    .long emu387_at_085b
    .long emu387_at_0937
    .long emu387_at_0a29
    .long emu387_at_0ac3
    .long emu387_at_0c1c
    .long emu387_at_0d22
    .long emu387_at_0e24
    .long emu387_at_0788
    .long emu387_at_0764
    .long emu387_at_0956
    .long emu387_at_0764
    .long emu387_at_0ae6
    .long emu387_at_0764
    .long emu387_at_0d43
    .long emu387_at_0764
    .long emu387_at_07a7
    .long emu387_at_0895
    .long emu387_at_0975
    .long emu387_at_0a63
    .long emu387_at_0b09
    .long emu387_at_0c5a
    .long emu387_at_0d64
    .long emu387_at_0e60
    .long emu387_at_07c3
    .long emu387_at_08a6
    .long emu387_at_0991
    .long emu387_at_0a9f
    .long emu387_at_0b29
    .long emu387_at_0c8d
    .long emu387_at_0d82
    .long emu387_at_0ea8
    .long emu387_at_07df
    .long emu387_at_08b7
    .long emu387_at_09ad
    .long emu387_at_0764
    .long emu387_at_0b49
    .long emu387_at_0ca2
    .long emu387_at_0da0
    .long emu387_at_0ed8
    .long emu387_at_07fe
    .long emu387_at_08d5
    .long emu387_at_09cc
    .long emu387_at_0bd5
    .long emu387_at_0b6c
    .long emu387_at_0764
    .long emu387_at_0dc1
    .long emu387_at_0edd
    .long emu387_at_081d
    .long emu387_at_0915
    .long emu387_at_09eb
    .long emu387_at_0764
    .long emu387_at_0b8f
    .long emu387_at_0ce9
    .long emu387_at_0de2
    .long emu387_at_0f17
    .long emu387_at_083c
    .long emu387_at_0929
    .long emu387_at_0a0a
    .long emu387_at_0c6f
    .long emu387_at_0bb2
    .long emu387_at_0d14
    .long emu387_at_0e03
    .long emu387_at_0f1c
stkop:
    .long emu387_at_0f72
    .long emu387_at_1014
    .long emu387_at_0f40
    .long emu387_at_0f40
    .long emu387_at_1625
    .long emu387_at_16a3
    .long emu387_at_173e
    .long emu387_at_16a3
    .long emu387_at_0f87
    .long emu387_at_105c
    .long emu387_at_0f40
    .long emu387_at_0f40
    .long emu387_at_163a
    .long emu387_at_105c
    .long emu387_at_1789
    .long emu387_at_105c
    .long emu387_at_0f9c
    .long emu387_at_0f45
    .long emu387_at_0f40
    .long emu387_at_0f40
    .long emu387_at_0f9c
    .long emu387_at_16c2
    .long emu387_at_0f40
    .long emu387_at_16c2
    .long emu387_at_0fae
    .long emu387_at_1712
    .long emu387_at_0f40
    .long emu387_at_0f40
    .long emu387_at_0fae
    .long emu387_at_1712
    .long emu387_at_17d4
    .long emu387_at_1712
    .long emu387_at_0fc0
    .long emu387_at_1084
    .long emu387_at_0f40
    .long emu387_at_15cb
    .long emu387_at_164f
    .long emu387_at_16ee
    .long emu387_at_185d
    .long emu387_at_1989
    .long emu387_at_0fd5
    .long emu387_at_1105
    .long emu387_at_1542
    .long emu387_at_0f40
    .long emu387_at_1664
    .long emu387_at_1700
    .long emu387_at_18a8
    .long emu387_at_0f40
    .long emu387_at_0fea
    .long emu387_at_1320
    .long emu387_at_0f40
    .long emu387_at_0f40
    .long emu387_at_1679
    .long emu387_at_0f40
    .long emu387_at_18f3
    .long emu387_at_0f40
    .long emu387_at_0fff
    .long emu387_at_142a
    .long emu387_at_0f40
    .long emu387_at_0f40
    .long emu387_at_168e
    .long emu387_at_0f40
    .long emu387_at_193e
    .long emu387_at_0f40
__int7_pl3:
    sti
    pushad
    {load} mov ebp, esp
    push dword ptr [ebp + 0x40]
    push dword ptr [ebp + 0x44]
    mov cx, word ptr [ebp + 0x3c]
    mov word ptr [ebp - 6], cx
    mov ecx, dword ptr [ebp + 0x38]
    mov dword ptr [ebp + 0xc], ecx
    call emu387_at_040c
    pop ds
    pop es
    popad
    iretd
    xchg ebx, ebx
    nop
__int7_X32VM:
    sti
    mov eax, dword ptr [esp + 0xc]
    push dword ptr ss:[eax + 0x14]
    push dword ptr ss:[eax + 0x10]
    push eax
    push eax
    push eax
    push dword ptr ss:[eax]
    push ecx
    push edx
    push ebx
    push dword ptr ss:[eax + 0x1c]
    {load} mov eax, ebp
    push eax
    push esi
    push edi
    push es
    push ds
    mov word ptr [esp + 2], ss
    call emu387_at_040c
    pop ds
    pop es
    pop edi
    pop esi
    pop eax
    {load} mov ebp, eax
    pop eax
    pop ebx
    pop edx
    pop ecx
    pop eax
    xchg dword ptr [esp], eax
    pop dword ptr ss:[eax]
    add esp, 8
    pop dword ptr ss:[eax + 0x10]
    add esp, 4
    mov eax, dword ptr ss:[eax]
    iretd
    xchg ebx, ebx
__int7:
    sti
    sub esp, 0xc
    push eax
    {load} mov eax, esp
    add eax, 0x1c
    push ecx
    push edx
    push ebx
    push eax
    push ebp
    push esi
    push edi
    push es
    push ds
    mov word ptr [esp + 2], ss
    call emu387_at_040c
    pop ds
    pop es
    popad
    add esp, 0xc
    iretd
    nop
emu387_at_040c:
    {load} mov ebp, esp
    mov esi, dword ptr [ebp + 0x38]
    mov ds, word ptr [ebp + 0x3c]
    mov cx, word ptr [ebp + 4]
    mov dx, word ptr [ebp + 6]
    mov al, byte ptr [esi]
    cmp al, 0x9b
    {disp32} jbe emu387_at_0498
emu387_at_0426:
    {load} mov bl, al
    and bl, 0xf8
    cmp bl, 0xd8
    {disp32} jne emu387_at_053f
    mov ah, byte ptr [esi + 1]
    add esi, 2
    and al, 7
    cmp ah, 0xc0
    {disp32} jae emu387_at_04f5
    {load} mov bl, ah
    {load} mov bh, ah
    shr bh, 3
    {noimm8s} and ebx, 0x1807
    {load} or bl, bh
    mov bh, 0
    call dword ptr cs:[ebx*4 + mrm]
    data16
    mov es, cx
    mov dword ptr [ebp + 0x38], esi
    {load} mov esi, ebx
    {load} mov bl, ah
    and ebx, 0x38
    {load} or bl, al
    call __GETDS
    lea ebp, [my87]
    mov edi, dword ptr ds:[ebp + 4]
    {noimm8s} and edi, 0x3800
    shr edi, 0xb
    lea edi, [edi + edi*4]
    {load} add edi, edi
    jmp dword ptr cs:[ebx*4 + memop]
emu387_at_0492:
    mov al, byte ptr [esi]
    cmp al, 0x9b
    ja emu387_at_0426
emu387_at_0498:
    je emu387_at_04be
    cmp al, 0x26
    je emu387_at_04dc
    cmp al, 0x2e
    je emu387_at_04c1
    cmp al, 0x36
    je emu387_at_04d3
    cmp al, 0x3e
    je emu387_at_04ca
    cmp al, 0x64
    je emu387_at_04e5
    cmp al, 0x65
    je emu387_at_04ed
    cmp al, 0x66
    je emu387_at_04be
    cmp al, 0x67
    {disp32} jne emu387_at_0426
emu387_at_04be:
    inc esi
    jmp emu387_at_0492
emu387_at_04c1:
    mov cx, word ptr [ebp + 0x3c]
    {load} mov edx, ecx
    inc esi
    jmp emu387_at_0492
emu387_at_04ca:
    mov cx, word ptr [ebp + 4]
    {load} mov edx, ecx
    inc esi
    jmp emu387_at_0492
emu387_at_04d3:
    mov cx, word ptr [ebp + 6]
    {load} mov edx, ecx
    inc esi
    jmp emu387_at_0492
emu387_at_04dc:
    mov cx, word ptr [ebp + 8]
    {load} mov edx, ecx
    inc esi
    jmp emu387_at_0492
emu387_at_04e5:
    mov cx, fs
    {load} mov edx, ecx
    inc esi
    jmp emu387_at_0492
emu387_at_04ed:
    mov cx, gs
    {load} mov edx, ecx
    inc esi
    jmp emu387_at_0492
emu387_at_04f5:
    mov dword ptr [ebp + 0x38], esi
    call __GETDS
    lea ebp, [my87]
    {load} mov dl, ah
    and edx, 0x38
    {load} or dl, al
    mov edi, dword ptr ds:[ebp + 4]
    {noimm8s} and edi, 0x3800
    shr edi, 0xb
    {load} mov bl, ah
    and ebx, 7
    {load} mov esi, ebx
    {noimm8s} cmp ax, 0xf801
    jne emu387_at_0528
    {noimm8s} mov si, 1
emu387_at_0528:
    {load} add esi, edi
    and esi, 7
    lea edi, [edi + edi*4]
    {load} add edi, edi
    lea esi, [esi + esi*4]
    {load} add esi, esi
    jmp dword ptr cs:[edx*4 + stkop]
emu387_at_053f:
    ret
emu387_at_0540:
    lea ebx, [edi + ebp + 0x1c]
    {noimm8s} mov edx, 0xffffff00
    mov eax, dword ptr [ebx + 4]
    shl eax, 0x19
    jae emu387_at_056e
    jne emu387_at_055a
    cmp dword ptr [ebx], 0
    jne emu387_at_055a
    {load} add edx, edx
emu387_at_055a:
    {noimm8s} add dword ptr [ebx + 4], 0x100
    jae emu387_at_056e
    {noimm8s} mov dword ptr [ebx + 4], 0x80000000
    inc word ptr [ebx + 8]
emu387_at_056e:
    and dword ptr [ebx + 4], edx
    {noimm8s} mov dword ptr [ebx], 0
    {disp32} jmp emu387_at_040c
emu387_at_057c:
    lea ebx, [edi + ebp + 0x1c]
    {noimm8s} mov edx, 0xfffff800
    mov eax, dword ptr [ebx]
    shl eax, 0x16
    jae emu387_at_05a7
    jne emu387_at_0590
    {load} add edx, edx
emu387_at_0590:
    {noimm8s} add dword ptr [ebx], 0x800
    adc dword ptr [ebx + 4], 0
    jae emu387_at_05a7
    {noimm8s} mov dword ptr [ebx + 4], 0x80000000
    inc word ptr [ebx + 8]
emu387_at_05a7:
    and dword ptr [ebx], edx
    {disp32} jmp emu387_at_040c
emu387_at_05ae:
    inc eax
    mov dx, word ptr ds:[ebp + 4]
    {noimm8s} and dx, 0xb8ff
    or dh, byte ptr cs:[eax + fpbits]
    mov word ptr ds:[ebp + 4], dx
emu387_at_05c5:
    mov bx, word ptr cs:[edi + tag_clear]
    and word ptr ds:[ebp + 8], bx
    mov bx, word ptr cs:[edi + tag_empty]
    or word ptr ds:[ebp + 8], bx
    movzx edi, word ptr cs:[edi + stack_next]
    mov bx, word ptr cs:[edi + stack_top_status]
    {noimm8s} and word ptr ds:[ebp + 4], 0xc7ff
    or word ptr ds:[ebp + 4], bx
    {disp32} jmp emu387_at_040c
emu387_at_0600:
    inc eax
    mov dx, word ptr ds:[ebp + 4]
    {noimm8s} and dx, 0xb8ff
    or dh, byte ptr cs:[eax + fpbits]
    mov word ptr ds:[ebp + 4], dx
    {disp32} jmp emu387_at_040c
emu387_at_061c:
    or byte ptr ds:[ebp + 4], al
    {disp8} test byte ptr ds:[ebp], al
    jne emu387_at_0669
    push esi
    push edi
    push ecx
    push es
    push ds
    sub esp, 0x6c
    mov cx, ss
    data16
    mov es, cx
    {load} mov esi, ebp
    {load} mov edi, esp
    {noimm8s} mov ecx, 0x1b
    cld
    rep movsd dword ptr es:[edi], dword ptr [esi]
    movzx eax, ah
    call dword ptr [__FPE_handler]
    mov cx, ds
    data16
    mov es, cx
    mov cx, ss
    data16
    mov ds, cx
    {load} mov edi, ebp
    {load} mov esi, esp
    {noimm8s} mov ecx, 0x1b
    cld
    rep movsd dword ptr es:[edi], dword ptr [esi]
    add esp, 0x6c
    pop ds
    pop es
    pop ecx
    pop edi
    pop esi
emu387_at_0669:
    ret
emu387_at_066a:
    {load} xor ebx, ebx
    add ebx, dword ptr [ebp + 0x28]
    ret
emu387_at_0670:
    {load} xor ebx, ebx
    add ebx, dword ptr [ebp + 0x24]
    ret
emu387_at_0676:
    {load} xor ebx, ebx
    add ebx, dword ptr [ebp + 0x20]
    ret
emu387_at_067c:
    {load} xor ebx, ebx
    add ebx, dword ptr [ebp + 0x1c]
    ret
emu387_at_0682:
    {load} xor ebx, ebx
    add ebx, dword ptr [ebp + 0x18]
    {load} mov ecx, edx
    ret
emu387_at_068a:
    mov ebx, dword ptr [esi]
    add esi, 4
    ret
emu387_at_0690:
    {load} xor ebx, ebx
    add ebx, dword ptr [ebp + 0x10]
    ret
emu387_at_0696:
    {load} xor ebx, ebx
    add ebx, dword ptr [ebp + 0xc]
    ret
emu387_at_069c:
    movsx ebx, byte ptr [esi]
    inc esi
    add ebx, dword ptr [ebp + 0x28]
    ret
emu387_at_06a4:
    movsx ebx, byte ptr [esi]
    inc esi
    add ebx, dword ptr [ebp + 0x24]
    ret
emu387_at_06ac:
    movsx ebx, byte ptr [esi]
    inc esi
    add ebx, dword ptr [ebp + 0x20]
    ret
emu387_at_06b4:
    movsx ebx, byte ptr [esi]
    inc esi
    add ebx, dword ptr [ebp + 0x1c]
    ret
emu387_at_06bc:
    movsx ebx, byte ptr [esi]
    inc esi
    add ebx, dword ptr [ebp + 0x18]
    {load} mov ecx, edx
    ret
emu387_at_06c6:
    movsx ebx, byte ptr [esi]
    inc esi
    add ebx, dword ptr [ebp + 0x14]
    {load} mov ecx, edx
    ret
emu387_at_06d0:
    movsx ebx, byte ptr [esi]
    inc esi
    add ebx, dword ptr [ebp + 0x10]
    ret
emu387_at_06d8:
    movsx ebx, byte ptr [esi]
    inc esi
    add ebx, dword ptr [ebp + 0xc]
    ret
emu387_at_06e0:
    mov ebx, dword ptr [esi]
    add esi, 4
    add ebx, dword ptr [ebp + 0x28]
    ret
emu387_at_06e9:
    mov ebx, dword ptr [esi]
    add esi, 4
    add ebx, dword ptr [ebp + 0x24]
    ret
emu387_at_06f2:
    mov ebx, dword ptr [esi]
    add esi, 4
    add ebx, dword ptr [ebp + 0x20]
    ret
emu387_at_06fb:
    mov ebx, dword ptr [esi]
    add esi, 4
    add ebx, dword ptr [ebp + 0x1c]
    ret
emu387_at_0704:
    mov ebx, dword ptr [esi]
    add esi, 4
    add ebx, dword ptr [ebp + 0x18]
    {load} mov ecx, edx
    ret
emu387_at_070f:
    mov ebx, dword ptr [esi]
    add esi, 4
    add ebx, dword ptr [ebp + 0x14]
    {load} mov ecx, edx
    ret
emu387_at_071a:
    mov ebx, dword ptr [esi]
    add esi, 4
    add ebx, dword ptr [ebp + 0x10]
    ret
emu387_at_0723:
    mov ebx, dword ptr [esi]
    add esi, 4
    add ebx, dword ptr [ebp + 0xc]
    ret
emu387_at_072c:
    mov bl, byte ptr [esi]
    inc esi
    push ebx
    and bl, 7
    {load} mov bh, ah
    shr bh, 3
    and bh, 0x18
    {load} or bl, bh
    mov bh, 0
    call dword ptr cs:[ebx*4 + emu387_dispatch_0118]
    pop edx
    push ecx
    {load} mov ecx, edx
    and dl, 0x38
    cmp dl, 0x20
    je emu387_at_0762
    shr edx, 1
    neg edx
    mov edx, dword ptr [ebp + edx + 0x28]
    shr cl, 6
    shl edx, cl
    {load} add ebx, edx
emu387_at_0762:
    pop ecx
    ret
emu387_at_0764:
    {disp32} jmp emu387_at_040c
emu387_at_0769:
    mov eax, dword ptr es:[esi]
    lea edx, [ebp + 0x6c]
    call emu387_at_235a
    lea eax, [edi + ebp + 0x1c]
    lea edx, [ebp + 0x6c]
    lea ebx, [edi + ebp + 0x1c]
    call emu387_at_1b30
    jmp dword ptr ds:[ebp + 0x76]
emu387_at_0788:
    mov eax, dword ptr es:[esi]
    lea edx, [ebp + 0x6c]
    call emu387_at_235a
    lea eax, [edi + ebp + 0x1c]
    lea edx, [ebp + 0x6c]
    lea ebx, [edi + ebp + 0x1c]
    call emu387_at_1f64
    jmp dword ptr ds:[ebp + 0x76]
emu387_at_07a7:
    mov eax, dword ptr es:[esi]
    lea edx, [ebp + 0x6c]
    call emu387_at_235a
    lea eax, [edi + ebp + 0x1c]
    lea edx, [ebp + 0x6c]
    call emu387_at_1cf6
    {disp32} jmp emu387_at_0600
emu387_at_07c3:
    mov eax, dword ptr es:[esi]
    lea edx, [ebp + 0x6c]
    call emu387_at_235a
    lea eax, [edi + ebp + 0x1c]
    lea edx, [ebp + 0x6c]
    call emu387_at_1cf6
    {disp32} jmp emu387_at_05ae
emu387_at_07df:
    mov eax, dword ptr es:[esi]
    lea edx, [ebp + 0x6c]
    call emu387_at_235a
    lea eax, [edi + ebp + 0x1c]
    lea edx, [ebp + 0x6c]
    lea ebx, [edi + ebp + 0x1c]
    call emu387_at_1b22
    jmp dword ptr ds:[ebp + 0x76]
emu387_at_07fe:
    mov eax, dword ptr es:[esi]
    lea edx, [ebp + 0x6c]
    call emu387_at_235a
    lea eax, [ebp + 0x6c]
    lea edx, [edi + ebp + 0x1c]
    lea ebx, [edi + ebp + 0x1c]
    call emu387_at_1b22
    jmp dword ptr ds:[ebp + 0x76]
emu387_at_081d:
    mov eax, dword ptr es:[esi]
    lea edx, [ebp + 0x6c]
    call emu387_at_235a
    lea eax, [edi + ebp + 0x1c]
    lea edx, [ebp + 0x6c]
    lea ebx, [edi + ebp + 0x1c]
    call emu387_at_1d8f
    jmp dword ptr ds:[ebp + 0x76]
emu387_at_083c:
    mov eax, dword ptr es:[esi]
    lea edx, [ebp + 0x6c]
    call emu387_at_235a
    lea eax, [ebp + 0x6c]
    lea edx, [edi + ebp + 0x1c]
    lea ebx, [edi + ebp + 0x1c]
    call emu387_at_1d8f
    jmp dword ptr ds:[ebp + 0x76]
emu387_at_085b:
    movzx edi, word ptr cs:[edi + stack_previous]
    mov bx, word ptr cs:[edi + stack_top_status]
    {noimm8s} and word ptr ds:[ebp + 4], 0xc7ff
    or word ptr ds:[ebp + 4], bx
    mov bx, word ptr cs:[edi + tag_clear]
    and word ptr ds:[ebp + 8], bx
    mov eax, dword ptr es:[esi]
    lea edx, [edi + ebp + 0x1c]
    call emu387_at_235a
    {disp32} jmp emu387_at_040c
emu387_at_0895:
    lea eax, [edi + ebp + 0x1c]
    call emu387_at_2214
    mov dword ptr es:[esi], eax
    {disp32} jmp emu387_at_040c
emu387_at_08a6:
    lea eax, [edi + ebp + 0x1c]
    call emu387_at_2214
    mov dword ptr es:[esi], eax
    {disp32} jmp emu387_at_05c5
emu387_at_08b7:
    {noimm8s} mov ecx, 7
    push ds
    push es
    mov ax, es
    mov dx, ds
    data16
    mov es, dx
    data16
    mov ds, ax
    {load} mov edi, ebp
    rep movsd dword ptr es:[edi], dword ptr [esi]
    pop es
    pop ds
    {disp32} jmp emu387_at_040c
emu387_at_08d5:
    mov ax, word ptr es:[esi]
    {disp8} mov word ptr ds:[ebp], ax
    {noimm8s} and ax, 0x300
    {noimm8s} cmp ax, 0x300
    jne emu387_at_08f4
    lea edx, [emu387_at_040c]
    mov dword ptr ds:[ebp + 0x76], edx
    jmp emu387_at_0910
emu387_at_08f4:
    {noimm8s} cmp ax, 0x200
    jne emu387_at_0906
    lea edx, [emu387_at_057c]
    mov dword ptr ds:[ebp + 0x76], edx
    jmp emu387_at_0910
emu387_at_0906:
    lea edx, [emu387_at_0540]
    mov dword ptr ds:[ebp + 0x76], edx
emu387_at_0910:
    {disp32} jmp emu387_at_040c
emu387_at_0915:
    {noimm8s} mov ecx, 7
    {load} mov ebx, edi
    {load} mov edi, esi
    {load} mov esi, ebp
    rep movsd dword ptr es:[edi], dword ptr [esi]
    {load} mov edi, ebx
    {disp32} jmp emu387_at_040c
emu387_at_0929:
    {disp8} mov ax, word ptr ds:[ebp]
    mov word ptr es:[esi], ax
    {disp32} jmp emu387_at_040c
emu387_at_0937:
    mov eax, dword ptr es:[esi]
    lea edx, [ebp + 0x6c]
    call emu387_at_214e
    lea eax, [edi + ebp + 0x1c]
    lea edx, [ebp + 0x6c]
    lea ebx, [edi + ebp + 0x1c]
    call emu387_at_1b30
    jmp dword ptr ds:[ebp + 0x76]
emu387_at_0956:
    mov eax, dword ptr es:[esi]
    lea edx, [ebp + 0x6c]
    call emu387_at_214e
    lea eax, [edi + ebp + 0x1c]
    lea edx, [ebp + 0x6c]
    lea ebx, [edi + ebp + 0x1c]
    call emu387_at_1f64
    jmp dword ptr ds:[ebp + 0x76]
emu387_at_0975:
    mov eax, dword ptr es:[esi]
    lea edx, [ebp + 0x6c]
    call emu387_at_214e
    lea eax, [edi + ebp + 0x1c]
    lea edx, [ebp + 0x6c]
    call emu387_at_1cf6
    {disp32} jmp emu387_at_0600
emu387_at_0991:
    mov eax, dword ptr es:[esi]
    lea edx, [ebp + 0x6c]
    call emu387_at_214e
    lea eax, [edi + ebp + 0x1c]
    lea edx, [ebp + 0x6c]
    call emu387_at_1cf6
    {disp32} jmp emu387_at_05ae
emu387_at_09ad:
    mov eax, dword ptr es:[esi]
    lea edx, [ebp + 0x6c]
    call emu387_at_214e
    lea eax, [edi + ebp + 0x1c]
    lea edx, [ebp + 0x6c]
    lea ebx, [edi + ebp + 0x1c]
    call emu387_at_1b22
    jmp dword ptr ds:[ebp + 0x76]
emu387_at_09cc:
    mov eax, dword ptr es:[esi]
    lea edx, [ebp + 0x6c]
    call emu387_at_214e
    lea eax, [ebp + 0x6c]
    lea edx, [edi + ebp + 0x1c]
    lea ebx, [edi + ebp + 0x1c]
    call emu387_at_1b22
    jmp dword ptr ds:[ebp + 0x76]
emu387_at_09eb:
    mov eax, dword ptr es:[esi]
    lea edx, [ebp + 0x6c]
    call emu387_at_214e
    lea eax, [edi + ebp + 0x1c]
    lea edx, [ebp + 0x6c]
    lea ebx, [edi + ebp + 0x1c]
    call emu387_at_1d8f
    jmp dword ptr ds:[ebp + 0x76]
emu387_at_0a0a:
    mov eax, dword ptr es:[esi]
    lea edx, [ebp + 0x6c]
    call emu387_at_214e
    lea eax, [ebp + 0x6c]
    lea edx, [edi + ebp + 0x1c]
    lea ebx, [edi + ebp + 0x1c]
    call emu387_at_1d8f
    jmp dword ptr ds:[ebp + 0x76]
emu387_at_0a29:
    movzx edi, word ptr cs:[edi + stack_previous]
    mov bx, word ptr cs:[edi + stack_top_status]
    {noimm8s} and word ptr ds:[ebp + 4], 0xc7ff
    or word ptr ds:[ebp + 4], bx
    mov bx, word ptr cs:[edi + tag_clear]
    and word ptr ds:[ebp + 8], bx
    mov eax, dword ptr es:[esi]
    lea edx, [edi + ebp + 0x1c]
    call emu387_at_214e
    {disp32} jmp emu387_at_040c
emu387_at_0a63:
    lea ebx, [edi + ebp + 0x1c]
    push dword ptr [ebx]
    push dword ptr [ebx + 4]
    push dword ptr [ebx + 6]
    lea eax, [edi + ebp + 0x1c]
    {disp8} mov dx, word ptr ds:[ebp]
    {noimm8s} and dx, 0xc00
    call emu387_at_241f
    lea eax, [edi + ebp + 0x1c]
    call emu387_at_20df
    mov dword ptr es:[esi], eax
    lea ebx, [edi + ebp + 0x1c]
    pop dword ptr [ebx + 6]
    pop dword ptr [ebx + 4]
    pop dword ptr [ebx]
    {disp32} jmp emu387_at_040c
emu387_at_0a9f:
    lea eax, [edi + ebp + 0x1c]
    {disp8} mov dx, word ptr ds:[ebp]
    {noimm8s} and dx, 0xc00
    call emu387_at_241f
    lea eax, [edi + ebp + 0x1c]
    call emu387_at_20df
    mov dword ptr es:[esi], eax
    {disp32} jmp emu387_at_05c5
emu387_at_0ac3:
    mov eax, dword ptr es:[esi]
    mov edx, dword ptr es:[esi + 4]
    lea ebx, [ebp + 0x6c]
    call emu387_at_2194
    lea eax, [edi + ebp + 0x1c]
    lea edx, [ebp + 0x6c]
    lea ebx, [edi + ebp + 0x1c]
    call emu387_at_1b30
    jmp dword ptr ds:[ebp + 0x76]
emu387_at_0ae6:
    mov eax, dword ptr es:[esi]
    mov edx, dword ptr es:[esi + 4]
    lea ebx, [ebp + 0x6c]
    call emu387_at_2194
    lea eax, [edi + ebp + 0x1c]
    lea edx, [ebp + 0x6c]
    lea ebx, [edi + ebp + 0x1c]
    call emu387_at_1f64
    jmp dword ptr ds:[ebp + 0x76]
emu387_at_0b09:
    mov eax, dword ptr es:[esi]
    mov edx, dword ptr es:[esi + 4]
    lea ebx, [ebp + 0x6c]
    call emu387_at_2194
    lea eax, [edi + ebp + 0x1c]
    lea edx, [ebp + 0x6c]
    call emu387_at_1cf6
    {disp32} jmp emu387_at_0600
emu387_at_0b29:
    mov eax, dword ptr es:[esi]
    mov edx, dword ptr es:[esi + 4]
    lea ebx, [ebp + 0x6c]
    call emu387_at_2194
    lea eax, [edi + ebp + 0x1c]
    lea edx, [ebp + 0x6c]
    call emu387_at_1cf6
    {disp32} jmp emu387_at_05ae
emu387_at_0b49:
    mov eax, dword ptr es:[esi]
    mov edx, dword ptr es:[esi + 4]
    lea ebx, [ebp + 0x6c]
    call emu387_at_2194
    lea eax, [edi + ebp + 0x1c]
    lea edx, [ebp + 0x6c]
    lea ebx, [edi + ebp + 0x1c]
    call emu387_at_1b22
    jmp dword ptr ds:[ebp + 0x76]
emu387_at_0b6c:
    mov eax, dword ptr es:[esi]
    mov edx, dword ptr es:[esi + 4]
    lea ebx, [ebp + 0x6c]
    call emu387_at_2194
    lea eax, [ebp + 0x6c]
    lea edx, [edi + ebp + 0x1c]
    lea ebx, [edi + ebp + 0x1c]
    call emu387_at_1b22
    jmp dword ptr ds:[ebp + 0x76]
emu387_at_0b8f:
    mov eax, dword ptr es:[esi]
    mov edx, dword ptr es:[esi + 4]
    lea ebx, [ebp + 0x6c]
    call emu387_at_2194
    lea eax, [edi + ebp + 0x1c]
    lea edx, [ebp + 0x6c]
    lea ebx, [edi + ebp + 0x1c]
    call emu387_at_1d8f
    jmp dword ptr ds:[ebp + 0x76]
emu387_at_0bb2:
    mov eax, dword ptr es:[esi]
    mov edx, dword ptr es:[esi + 4]
    lea ebx, [ebp + 0x6c]
    call emu387_at_2194
    lea eax, [ebp + 0x6c]
    lea edx, [edi + ebp + 0x1c]
    lea ebx, [edi + ebp + 0x1c]
    call emu387_at_1d8f
    jmp dword ptr ds:[ebp + 0x76]
emu387_at_0bd5:
    movzx edi, word ptr cs:[edi + stack_previous]
    mov bx, word ptr cs:[edi + stack_top_status]
    {noimm8s} and word ptr ds:[ebp + 4], 0xc7ff
    or word ptr ds:[ebp + 4], bx
    mov bx, word ptr cs:[edi + tag_clear]
    and word ptr ds:[ebp + 8], bx
    mov eax, dword ptr es:[esi]
    mov dword ptr [edi + ebp + 0x1c], eax
    mov eax, dword ptr es:[esi + 4]
    mov dword ptr [edi + ebp + 0x20], eax
    mov ax, word ptr es:[esi + 8]
    mov word ptr [edi + ebp + 0x24], ax
    {disp32} jmp emu387_at_040c
emu387_at_0c1c:
    movzx edi, word ptr cs:[edi + stack_previous]
    mov bx, word ptr cs:[edi + stack_top_status]
    {noimm8s} and word ptr ds:[ebp + 4], 0xc7ff
    or word ptr ds:[ebp + 4], bx
    mov bx, word ptr cs:[edi + tag_clear]
    and word ptr ds:[ebp + 8], bx
    mov eax, dword ptr es:[esi]
    mov edx, dword ptr es:[esi + 4]
    lea ebx, [edi + ebp + 0x1c]
    call emu387_at_2194
    {disp32} jmp emu387_at_040c
emu387_at_0c5a:
    lea eax, [edi + ebp + 0x1c]
    call emu387_at_2293
    mov dword ptr es:[esi], eax
    mov dword ptr es:[esi + 4], edx
    {disp32} jmp emu387_at_040c
emu387_at_0c6f:
    mov eax, dword ptr [edi + ebp + 0x1c]
    mov dword ptr es:[esi], eax
    mov eax, dword ptr [edi + ebp + 0x20]
    mov dword ptr es:[esi + 4], eax
    mov ax, word ptr [edi + ebp + 0x24]
    mov word ptr es:[esi + 8], ax
    {disp32} jmp emu387_at_05c5
emu387_at_0c8d:
    lea eax, [edi + ebp + 0x1c]
    call emu387_at_2293
    mov dword ptr es:[esi], eax
    mov dword ptr es:[esi + 4], edx
    {disp32} jmp emu387_at_05c5
emu387_at_0ca2:
    {noimm8s} mov ecx, 7
    push ds
    push es
    mov ax, es
    mov dx, ds
    data16
    mov es, dx
    data16
    mov ds, ax
    {load} mov edi, ebp
    rep movsd dword ptr es:[edi], dword ptr [esi]
    mov ebx, dword ptr es:[ebp + 4]
    {noimm8s} and ebx, 0x3800
    shr ebx, 0xb
    lea ebx, [ebx + ebx*4]
    {load} add ebx, ebx
    {noimm8s} mov ecx, 8
emu387_at_0cd0:
    lea edi, [ebp + ebx + 0x1c]
    movsd dword ptr es:[edi], dword ptr [esi]
    movsd dword ptr es:[edi], dword ptr [esi]
    movsw word ptr es:[edi], word ptr [esi]
    movzx ebx, word ptr cs:[ebx + stack_next]
    loop emu387_at_0cd0
    pop es
    pop ds
    {disp32} jmp emu387_at_040c
emu387_at_0ce9:
    {noimm8s} mov ecx, 7
    {load} mov ebx, edi
    {load} mov edi, esi
    {load} mov esi, ebp
    rep movsd dword ptr es:[edi], dword ptr [esi]
    {noimm8s} mov ecx, 8
emu387_at_0cfb:
    lea esi, [ebx + ebp + 0x1c]
    movsd dword ptr es:[edi], dword ptr [esi]
    movsd dword ptr es:[edi], dword ptr [esi]
    movsw word ptr es:[edi], word ptr [esi]
    movzx ebx, word ptr cs:[ebx + stack_next]
    loop emu387_at_0cfb
    {load} mov edi, ebx
    {disp32} jmp emu387_at_15ff
emu387_at_0d14:
    mov ax, word ptr ds:[ebp + 4]
    mov word ptr es:[esi], ax
    {disp32} jmp emu387_at_040c
emu387_at_0d22:
    mov ax, word ptr es:[esi]
    cwde
    lea edx, [ebp + 0x6c]
    call emu387_at_214e
    lea eax, [edi + ebp + 0x1c]
    lea edx, [ebp + 0x6c]
    lea ebx, [edi + ebp + 0x1c]
    call emu387_at_1b30
    jmp dword ptr ds:[ebp + 0x76]
emu387_at_0d43:
    mov ax, word ptr es:[esi]
    cwde
    lea edx, [ebp + 0x6c]
    call emu387_at_214e
    lea eax, [edi + ebp + 0x1c]
    lea edx, [ebp + 0x6c]
    lea ebx, [edi + ebp + 0x1c]
    call emu387_at_1f64
    jmp dword ptr ds:[ebp + 0x76]
emu387_at_0d64:
    mov ax, word ptr es:[esi]
    cwde
    lea edx, [ebp + 0x6c]
    call emu387_at_214e
    lea eax, [edi + ebp + 0x1c]
    lea edx, [ebp + 0x6c]
    call emu387_at_1cf6
    {disp32} jmp emu387_at_0600
emu387_at_0d82:
    mov ax, word ptr es:[esi]
    cwde
    lea edx, [ebp + 0x6c]
    call emu387_at_214e
    lea eax, [edi + ebp + 0x1c]
    lea edx, [ebp + 0x6c]
    call emu387_at_1cf6
    {disp32} jmp emu387_at_05ae
emu387_at_0da0:
    mov ax, word ptr es:[esi]
    cwde
    lea edx, [ebp + 0x6c]
    call emu387_at_214e
    lea eax, [edi + ebp + 0x1c]
    lea edx, [ebp + 0x6c]
    lea ebx, [edi + ebp + 0x1c]
    call emu387_at_1b22
    jmp dword ptr ds:[ebp + 0x76]
emu387_at_0dc1:
    mov ax, word ptr es:[esi]
    cwde
    lea edx, [ebp + 0x6c]
    call emu387_at_214e
    lea eax, [ebp + 0x6c]
    lea edx, [edi + ebp + 0x1c]
    lea ebx, [edi + ebp + 0x1c]
    call emu387_at_1b22
    jmp dword ptr ds:[ebp + 0x76]
emu387_at_0de2:
    mov ax, word ptr es:[esi]
    cwde
    lea edx, [ebp + 0x6c]
    call emu387_at_214e
    lea eax, [edi + ebp + 0x1c]
    lea edx, [ebp + 0x6c]
    lea ebx, [edi + ebp + 0x1c]
    call emu387_at_1d8f
    jmp dword ptr ds:[ebp + 0x76]
emu387_at_0e03:
    mov ax, word ptr es:[esi]
    cwde
    lea edx, [ebp + 0x6c]
    call emu387_at_214e
    lea eax, [ebp + 0x6c]
    lea edx, [edi + ebp + 0x1c]
    lea ebx, [edi + ebp + 0x1c]
    call emu387_at_1d8f
    jmp dword ptr ds:[ebp + 0x76]
emu387_at_0e24:
    movzx edi, word ptr cs:[edi + stack_previous]
    mov bx, word ptr cs:[edi + stack_top_status]
    {noimm8s} and word ptr ds:[ebp + 4], 0xc7ff
    or word ptr ds:[ebp + 4], bx
    mov bx, word ptr cs:[edi + tag_clear]
    and word ptr ds:[ebp + 8], bx
    mov ax, word ptr es:[esi]
    cwde
    lea edx, [edi + ebp + 0x1c]
    call emu387_at_214e
    {disp32} jmp emu387_at_040c
emu387_at_0e60:
    lea ebx, [edi + ebp + 0x1c]
    push dword ptr [ebx]
    push dword ptr [ebx + 4]
    push dword ptr [ebx + 6]
    lea eax, [edi + ebp + 0x1c]
    {disp8} mov dx, word ptr ds:[ebp]
    {noimm8s} and dx, 0xc00
    call emu387_at_241f
    lea eax, [edi + ebp + 0x1c]
    call emu387_at_20df
    {load} mov edx, eax
    cwde
    {load} cmp eax, edx
    je emu387_at_0e93
    {noimm8s} mov ax, 0x8000
emu387_at_0e93:
    mov word ptr es:[esi], ax
    lea ebx, [edi + ebp + 0x1c]
    pop dword ptr [ebx + 6]
    pop dword ptr [ebx + 4]
    pop dword ptr [ebx]
    {disp32} jmp emu387_at_040c
emu387_at_0ea8:
    lea eax, [edi + ebp + 0x1c]
    {disp8} mov dx, word ptr ds:[ebp]
    {noimm8s} and dx, 0xc00
    call emu387_at_241f
    lea eax, [edi + ebp + 0x1c]
    call emu387_at_20df
    {load} mov edx, eax
    cwde
    {load} cmp eax, edx
    je emu387_at_0ecf
    {noimm8s} mov ax, 0x8000
emu387_at_0ecf:
    mov word ptr es:[esi], ax
    {disp32} jmp emu387_at_05c5
emu387_at_0ed8:
    {disp32} jmp emu387_at_040c
emu387_at_0edd:
    movzx edi, word ptr cs:[edi + stack_previous]
    mov bx, word ptr cs:[edi + stack_top_status]
    {noimm8s} and word ptr ds:[ebp + 4], 0xc7ff
    or word ptr ds:[ebp + 4], bx
    mov bx, word ptr cs:[edi + tag_clear]
    and word ptr ds:[ebp + 8], bx
    mov eax, dword ptr es:[esi]
    lea edx, [edi + ebp + 0x1c]
    call emu387_at_215f
    {disp32} jmp emu387_at_040c
emu387_at_0f17:
    {disp32} jmp emu387_at_05c5
emu387_at_0f1c:
    lea eax, [edi + ebp + 0x1c]
    {disp8} mov dx, word ptr ds:[ebp]
    {noimm8s} and dx, 0xc00
    call emu387_at_241f
    lea eax, [edi + ebp + 0x1c]
    call emu387_at_20e4
    mov dword ptr es:[esi], eax
    {disp32} jmp emu387_at_05c5
emu387_at_0f40:
    {disp32} jmp emu387_at_040c
emu387_at_0f45:
    jmp dword ptr cs:[ebx*4 + emu387_dispatch_0f4d]
emu387_dispatch_0f4d:
    .long emu387_at_0f6d
    .long emu387_at_0f40
    .long emu387_at_0f40
    .long emu387_at_0f40
    .long emu387_at_0f40
    .long emu387_at_0f40
    .long emu387_at_0f40
    .long emu387_at_0f40
emu387_at_0f6d:
    {disp32} jmp emu387_at_040c
emu387_at_0f72:
    lea eax, [edi + ebp + 0x1c]
    lea edx, [esi + ebp + 0x1c]
    lea ebx, [edi + ebp + 0x1c]
    call emu387_at_1b30
    jmp dword ptr ds:[ebp + 0x76]
emu387_at_0f87:
    lea eax, [edi + ebp + 0x1c]
    lea edx, [esi + ebp + 0x1c]
    lea ebx, [edi + ebp + 0x1c]
    call emu387_at_1f64
    jmp dword ptr ds:[ebp + 0x76]
emu387_at_0f9c:
    lea eax, [edi + ebp + 0x1c]
    lea edx, [esi + ebp + 0x1c]
    call emu387_at_1cf6
    {disp32} jmp emu387_at_0600
emu387_at_0fae:
    lea eax, [edi + ebp + 0x1c]
    lea edx, [esi + ebp + 0x1c]
    call emu387_at_1cf6
    {disp32} jmp emu387_at_05ae
emu387_at_0fc0:
    lea eax, [edi + ebp + 0x1c]
    lea edx, [esi + ebp + 0x1c]
    lea ebx, [edi + ebp + 0x1c]
    call emu387_at_1b22
    jmp dword ptr ds:[ebp + 0x76]
emu387_at_0fd5:
    lea eax, [esi + ebp + 0x1c]
    lea edx, [edi + ebp + 0x1c]
    lea ebx, [edi + ebp + 0x1c]
    call emu387_at_1b22
    jmp dword ptr ds:[ebp + 0x76]
emu387_at_0fea:
    lea eax, [edi + ebp + 0x1c]
    lea edx, [esi + ebp + 0x1c]
    lea ebx, [edi + ebp + 0x1c]
    call emu387_at_1d8f
    jmp dword ptr ds:[ebp + 0x76]
emu387_at_0fff:
    lea eax, [esi + ebp + 0x1c]
    lea edx, [edi + ebp + 0x1c]
    lea ebx, [edi + ebp + 0x1c]
    call emu387_at_1d8f
    jmp dword ptr ds:[ebp + 0x76]
emu387_at_1014:
    movzx edi, word ptr cs:[edi + stack_previous]
    mov bx, word ptr cs:[edi + stack_top_status]
    {noimm8s} and word ptr ds:[ebp + 4], 0xc7ff
    or word ptr ds:[ebp + 4], bx
    mov bx, word ptr cs:[edi + tag_clear]
    and word ptr ds:[ebp + 8], bx
    mov eax, dword ptr [esi + ebp + 0x1c]
    mov dword ptr [edi + ebp + 0x1c], eax
    mov eax, dword ptr [esi + ebp + 0x20]
    mov dword ptr [edi + ebp + 0x20], eax
    mov ax, word ptr [esi + ebp + 0x24]
    mov word ptr [edi + ebp + 0x24], ax
    {disp32} jmp emu387_at_040c
emu387_at_105c:
    lea ebx, [edi + ebp + 0x1c]
    lea esi, [esi + ebp + 0x1c]
    mov eax, dword ptr [esi]
    xchg dword ptr [ebx], eax
    mov dword ptr [esi], eax
    mov eax, dword ptr [esi + 4]
    xchg dword ptr [ebx + 4], eax
    mov dword ptr [esi + 4], eax
    mov ax, word ptr [esi + 8]
    xchg word ptr [ebx + 8], ax
    mov word ptr [esi + 8], ax
    {disp32} jmp emu387_at_040c
emu387_at_1084:
    jmp dword ptr cs:[ebx*4 + emu387_dispatch_108c]
emu387_dispatch_108c:
    .long emu387_at_10ac
    .long emu387_at_10b9
    .long emu387_at_0f40
    .long emu387_at_0f40
    .long emu387_at_10c6
    .long emu387_at_10f7
    .long emu387_at_0f40
    .long emu387_at_0f40
emu387_at_10ac:
    lea eax, [edi + ebp + 0x1c]
    xor byte ptr [eax + 9], 0x80
    {disp32} jmp emu387_at_040c
emu387_at_10b9:
    lea eax, [edi + ebp + 0x1c]
    and byte ptr [eax + 9], 0x7f
    {disp32} jmp emu387_at_040c
emu387_at_10c6:
    mov eax, dword ptr cs:[extended_zero]
    mov dword ptr ds:[ebp + 0x6c], eax
    mov eax, dword ptr cs:[extended_zero + 4]
    mov dword ptr ds:[ebp + 0x70], eax
    mov ax, word ptr cs:[extended_zero + 8]
    mov word ptr ds:[ebp + 0x74], ax
    lea eax, [edi + ebp + 0x1c]
    lea edx, [ebp + 0x6c]
    call emu387_at_1cf6
    {disp32} jmp emu387_at_0600
emu387_at_10f7:
    lea eax, [edi + ebp + 0x1c]
    call emu387_at_28a6
    {disp32} jmp emu387_at_040c
emu387_at_1105:
    jmp dword ptr cs:[ebx*4 + emu387_dispatch_110d]
emu387_dispatch_110d:
    .long emu387_at_112d
    .long emu387_at_1170
    .long emu387_at_11b5
    .long emu387_at_11fa
    .long emu387_at_123f
    .long emu387_at_1284
    .long emu387_at_12c9
    .long emu387_at_0f40
emu387_at_112d:
    movzx edi, word ptr cs:[edi + stack_previous]
    mov bx, word ptr cs:[edi + stack_top_status]
    {noimm8s} and word ptr ds:[ebp + 4], 0xc7ff
    or word ptr ds:[ebp + 4], bx
    mov bx, word ptr cs:[edi + tag_clear]
    and word ptr ds:[ebp + 8], bx
    lea esi, [edi + ebp + 0x1c]
    {load} sub eax, eax
    mov dword ptr [esi], eax
    {noimm8s} mov dword ptr [esi + 4], 0x80000000
    {noimm8s} mov word ptr [esi + 8], 0x3fff
    {disp32} jmp emu387_at_040c
emu387_at_1170:
    movzx edi, word ptr cs:[edi + stack_previous]
    mov bx, word ptr cs:[edi + stack_top_status]
    {noimm8s} and word ptr ds:[ebp + 4], 0xc7ff
    or word ptr ds:[ebp + 4], bx
    mov bx, word ptr cs:[edi + tag_clear]
    and word ptr ds:[ebp + 8], bx
    lea esi, [edi + ebp + 0x1c]
    {noimm8s} mov dword ptr [esi], 0xcd1b8afe
    {noimm8s} mov dword ptr [esi + 4], 0xd49a784b
    {noimm8s} mov word ptr [esi + 8], 0x4000
    {disp32} jmp emu387_at_040c
emu387_at_11b5:
    movzx edi, word ptr cs:[edi + stack_previous]
    mov bx, word ptr cs:[edi + stack_top_status]
    {noimm8s} and word ptr ds:[ebp + 4], 0xc7ff
    or word ptr ds:[ebp + 4], bx
    mov bx, word ptr cs:[edi + tag_clear]
    and word ptr ds:[ebp + 8], bx
    lea esi, [edi + ebp + 0x1c]
    {noimm8s} mov dword ptr [esi], 0x5c17f0bc
    {noimm8s} mov dword ptr [esi + 4], 0xb8aa3b29
    {noimm8s} mov word ptr [esi + 8], 0x3fff
    {disp32} jmp emu387_at_040c
emu387_at_11fa:
    movzx edi, word ptr cs:[edi + stack_previous]
    mov bx, word ptr cs:[edi + stack_top_status]
    {noimm8s} and word ptr ds:[ebp + 4], 0xc7ff
    or word ptr ds:[ebp + 4], bx
    mov bx, word ptr cs:[edi + tag_clear]
    and word ptr ds:[ebp + 8], bx
    lea esi, [edi + ebp + 0x1c]
    {noimm8s} mov dword ptr [esi], 0x2168c235
    {noimm8s} mov dword ptr [esi + 4], 0xc900daa2
    {noimm8s} mov word ptr [esi + 8], 0x4000
    {disp32} jmp emu387_at_040c
emu387_at_123f:
    movzx edi, word ptr cs:[edi + stack_previous]
    mov bx, word ptr cs:[edi + stack_top_status]
    {noimm8s} and word ptr ds:[ebp + 4], 0xc7ff
    or word ptr ds:[ebp + 4], bx
    mov bx, word ptr cs:[edi + tag_clear]
    and word ptr ds:[ebp + 8], bx
    lea esi, [edi + ebp + 0x1c]
    {noimm8s} mov dword ptr [esi], 0xfbcff799
    {noimm8s} mov dword ptr [esi + 4], 0x9a209a84
    {noimm8s} mov word ptr [esi + 8], 0x3ffd
    {disp32} jmp emu387_at_040c
emu387_at_1284:
    movzx edi, word ptr cs:[edi + stack_previous]
    mov bx, word ptr cs:[edi + stack_top_status]
    {noimm8s} and word ptr ds:[ebp + 4], 0xc7ff
    or word ptr ds:[ebp + 4], bx
    mov bx, word ptr cs:[edi + tag_clear]
    and word ptr ds:[ebp + 8], bx
    lea esi, [edi + ebp + 0x1c]
    {noimm8s} mov dword ptr [esi], 0xd1cf79ac
    {noimm8s} mov dword ptr [esi + 4], 0xb17217f7
    {noimm8s} mov word ptr [esi + 8], 0x3ffe
    {disp32} jmp emu387_at_040c
emu387_at_12c9:
    movzx edi, word ptr cs:[edi + stack_previous]
    mov bx, word ptr cs:[edi + stack_top_status]
    {noimm8s} and word ptr ds:[ebp + 4], 0xc7ff
    or word ptr ds:[ebp + 4], bx
    mov bx, word ptr cs:[edi + tag_clear]
    and word ptr ds:[ebp + 8], bx
    lea esi, [edi + ebp + 0x1c]
    {load} sub eax, eax
    mov dword ptr [esi], eax
    mov dword ptr [esi + 4], eax
    mov word ptr [esi + 8], ax
    mov bx, word ptr cs:[edi + tag_clear]
    and word ptr ds:[ebp + 8], bx
    mov bx, word ptr cs:[edi + tag_zero]
    or word ptr ds:[ebp + 8], bx
    {disp32} jmp emu387_at_040c
emu387_at_1320:
    jmp dword ptr cs:[ebx*4 + emu387_dispatch_1328]
emu387_dispatch_1328:
    .long emu387_at_1348
    .long emu387_at_1355
    .long emu387_at_139c
    .long emu387_at_19b1
    .long emu387_at_19fa
    .long emu387_at_1a5f
    .long emu387_at_13e8
    .long emu387_at_1409
emu387_at_1348:
    lea eax, [edi + ebp + 0x1c]
    call emu387_at_2ecc
    jmp dword ptr ds:[ebp + 0x76]
emu387_at_1355:
    lea eax, [edi + ebp + 0x1c]
    mov bx, word ptr cs:[edi + tag_clear]
    and word ptr ds:[ebp + 8], bx
    mov bx, word ptr cs:[edi + tag_empty]
    or word ptr ds:[ebp + 8], bx
    movzx edi, word ptr cs:[edi + stack_next]
    mov bx, word ptr cs:[edi + stack_top_status]
    {noimm8s} and word ptr ds:[ebp + 4], 0xc7ff
    or word ptr ds:[ebp + 4], bx
    lea edx, [edi + ebp + 0x1c]
    call emu387_at_29ad
    jmp dword ptr ds:[ebp + 0x76]
emu387_at_139c:
    lea eax, [edi + ebp + 0x1c]
    call emu387_at_2e96
    movzx edi, word ptr cs:[edi + stack_previous]
    mov bx, word ptr cs:[edi + stack_top_status]
    {noimm8s} and word ptr ds:[ebp + 4], 0xc7ff
    or word ptr ds:[ebp + 4], bx
    mov bx, word ptr cs:[edi + tag_clear]
    and word ptr ds:[ebp + 8], bx
    lea esi, [edi + ebp + 0x1c]
    {load} sub eax, eax
    mov dword ptr [esi], eax
    {noimm8s} mov dword ptr [esi + 4], 0x80000000
    {noimm8s} mov word ptr [esi + 8], 0x3fff
    {disp32} jmp emu387_at_040c
emu387_at_13e8:
    movzx edi, word ptr cs:[edi + stack_previous]
    mov bx, word ptr cs:[edi + stack_top_status]
    {noimm8s} and word ptr ds:[ebp + 4], 0xc7ff
    or word ptr ds:[ebp + 4], bx
    {disp32} jmp emu387_at_040c
emu387_at_1409:
    movzx edi, word ptr cs:[edi + stack_next]
    mov bx, word ptr cs:[edi + stack_top_status]
    {noimm8s} and word ptr ds:[ebp + 4], 0xc7ff
    or word ptr ds:[ebp + 4], bx
    {disp32} jmp emu387_at_040c
emu387_at_142a:
    jmp dword ptr cs:[ebx*4 + emu387_dispatch_1432]
emu387_dispatch_1432:
    .long emu387_at_1452
    .long emu387_at_147c
    .long emu387_at_14c3
    .long emu387_at_14d0
    .long emu387_at_1a89
    .long emu387_at_1aa1
    .long emu387_at_1528
    .long emu387_at_1535
emu387_at_1452:
    lea eax, [edi + ebp + 0x1c]
    lea edx, [esi + ebp + 0x1c]
    call emu387_at_27c5
    and eax, 7
    mov dx, word ptr ds:[ebp + 4]
    {noimm8s} and dx, 0xb8ff
    or dh, byte ptr cs:[eax + ccbits]
    mov word ptr ds:[ebp + 4], dx
    jmp dword ptr ds:[ebp + 0x76]
emu387_at_147c:
    lea eax, [edi + ebp + 0x1c]
    mov bx, word ptr cs:[edi + tag_clear]
    and word ptr ds:[ebp + 8], bx
    mov bx, word ptr cs:[edi + tag_empty]
    or word ptr ds:[ebp + 8], bx
    movzx edi, word ptr cs:[edi + stack_next]
    mov bx, word ptr cs:[edi + stack_top_status]
    {noimm8s} and word ptr ds:[ebp + 4], 0xc7ff
    or word ptr ds:[ebp + 4], bx
    lea edx, [edi + ebp + 0x1c]
    call emu387_at_2994
    jmp dword ptr ds:[ebp + 0x76]
emu387_at_14c3:
    lea eax, [edi + ebp + 0x1c]
    call emu387_at_30a0
    jmp dword ptr ds:[ebp + 0x76]
emu387_at_14d0:
    lea ebx, [edi + ebp + 0x1c]
    push dword ptr [ebx]
    push dword ptr [ebx + 4]
    push dword ptr [ebx + 6]
    lea eax, [edi + ebp + 0x1c]
    call emu387_at_2e7f
    movzx edi, word ptr cs:[edi + stack_previous]
    mov bx, word ptr cs:[edi + stack_top_status]
    {noimm8s} and word ptr ds:[ebp + 4], 0xc7ff
    or word ptr ds:[ebp + 4], bx
    mov bx, word ptr cs:[edi + tag_clear]
    and word ptr ds:[ebp + 8], bx
    lea ebx, [edi + ebp + 0x1c]
    pop dword ptr [ebx + 6]
    pop dword ptr [ebx + 4]
    pop dword ptr [ebx]
    lea eax, [edi + ebp + 0x1c]
    call emu387_at_2e89
    {disp32} jmp emu387_at_040c
emu387_at_1528:
    lea eax, [edi + ebp + 0x1c]
    call emu387_at_2e7f
    jmp dword ptr ds:[ebp + 0x76]
emu387_at_1535:
    lea eax, [edi + ebp + 0x1c]
    call emu387_at_2e89
    jmp dword ptr ds:[ebp + 0x76]
emu387_at_1542:
    jmp dword ptr cs:[ebx*4 + emu387_dispatch_154a]
emu387_dispatch_154a:
    .long emu387_at_0f40
    .long emu387_at_156a
    .long emu387_at_0f40
    .long emu387_at_0f40
    .long emu387_at_0f40
    .long emu387_at_0f40
    .long emu387_at_0f40
    .long emu387_at_0f40
emu387_at_156a:
    mov eax, dword ptr [edi + ebp + 0x1c]
    mov dword ptr ds:[ebp + 0x6c], eax
    mov eax, dword ptr [edi + ebp + 0x20]
    mov dword ptr ds:[ebp + 0x70], eax
    mov ax, word ptr [edi + ebp + 0x24]
    mov word ptr ds:[ebp + 0x74], ax
    mov bx, word ptr cs:[edi + tag_clear]
    and word ptr ds:[ebp + 8], bx
    mov bx, word ptr cs:[edi + tag_empty]
    or word ptr ds:[ebp + 8], bx
    movzx edi, word ptr cs:[edi + stack_next]
    mov bx, word ptr cs:[edi + stack_top_status]
    {noimm8s} and word ptr ds:[ebp + 4], 0xc7ff
    or word ptr ds:[ebp + 4], bx
    lea eax, [ebp + 0x6c]
    lea edx, [edi + ebp + 0x1c]
    call emu387_at_1cf6
    {disp32} jmp emu387_at_05ae
emu387_at_15cb:
    jmp dword ptr cs:[ebx*4 + emu387_dispatch_15d3]
emu387_dispatch_15d3:
    .long emu387_at_0f40
    .long emu387_at_0f40
    .long emu387_at_15f3
    .long emu387_at_15ff
    .long emu387_at_0f40
    .long emu387_at_0f40
    .long emu387_at_0f40
    .long emu387_at_0f40
emu387_at_15f3:
    {noimm8s} and word ptr ds:[ebp + 4], 0x7f00
    {disp32} jmp emu387_at_040c
emu387_at_15ff:
    {noimm8s} {disp8} mov word ptr ds:[ebp], 0x33f
    {noimm8s} mov word ptr ds:[ebp + 4], 0
    {noimm8s} mov word ptr ds:[ebp + 8], 0xffff
    lea edx, [emu387_at_040c]
    mov dword ptr ds:[ebp + 0x76], edx
    {load} sub edi, edi
    {disp32} jmp emu387_at_040c
emu387_at_1625:
    lea eax, [esi + ebp + 0x1c]
    lea edx, [edi + ebp + 0x1c]
    lea ebx, [esi + ebp + 0x1c]
    call emu387_at_1b30
    jmp dword ptr ds:[ebp + 0x76]
emu387_at_163a:
    lea eax, [esi + ebp + 0x1c]
    lea edx, [edi + ebp + 0x1c]
    lea ebx, [esi + ebp + 0x1c]
    call emu387_at_1f64
    jmp dword ptr ds:[ebp + 0x76]
emu387_at_164f:
    lea eax, [edi + ebp + 0x1c]
    lea edx, [esi + ebp + 0x1c]
    lea ebx, [esi + ebp + 0x1c]
    call emu387_at_1b22
    jmp dword ptr ds:[ebp + 0x76]
emu387_at_1664:
    lea eax, [esi + ebp + 0x1c]
    lea edx, [edi + ebp + 0x1c]
    lea ebx, [esi + ebp + 0x1c]
    call emu387_at_1b22
    jmp dword ptr ds:[ebp + 0x76]
emu387_at_1679:
    lea eax, [edi + ebp + 0x1c]
    lea edx, [esi + ebp + 0x1c]
    lea ebx, [esi + ebp + 0x1c]
    call emu387_at_1d8f
    jmp dword ptr ds:[ebp + 0x76]
emu387_at_168e:
    lea eax, [esi + ebp + 0x1c]
    lea edx, [edi + ebp + 0x1c]
    lea ebx, [esi + ebp + 0x1c]
    call emu387_at_1d8f
    jmp dword ptr ds:[ebp + 0x76]
emu387_at_16a3:
    mov bx, word ptr cs:[esi + tag_clear]
    and word ptr ds:[ebp + 8], bx
    mov bx, word ptr cs:[esi + tag_empty]
    or word ptr ds:[ebp + 8], bx
    {disp32} jmp emu387_at_040c
emu387_at_16c2:
    mov eax, dword ptr [edi + ebp + 0x1c]
    mov dword ptr [esi + ebp + 0x1c], eax
    mov eax, dword ptr [edi + ebp + 0x20]
    mov dword ptr [esi + ebp + 0x20], eax
    mov ax, word ptr [edi + ebp + 0x24]
    mov word ptr [esi + ebp + 0x24], ax
    mov bx, word ptr cs:[esi + tag_clear]
    and word ptr ds:[ebp + 8], bx
    {disp32} jmp emu387_at_040c
emu387_at_16ee:
    lea eax, [edi + ebp + 0x1c]
    lea edx, [esi + ebp + 0x1c]
    call emu387_at_1cf6
    {disp32} jmp emu387_at_0600
emu387_at_1700:
    lea eax, [edi + ebp + 0x1c]
    lea edx, [esi + ebp + 0x1c]
    call emu387_at_1cf6
    {disp32} jmp emu387_at_05ae
emu387_at_1712:
    mov eax, dword ptr [edi + ebp + 0x1c]
    mov dword ptr [esi + ebp + 0x1c], eax
    mov eax, dword ptr [edi + ebp + 0x20]
    mov dword ptr [esi + ebp + 0x20], eax
    mov ax, word ptr [edi + ebp + 0x24]
    mov word ptr [esi + ebp + 0x24], ax
    mov bx, word ptr cs:[esi + tag_clear]
    and word ptr ds:[ebp + 8], bx
    {disp32} jmp emu387_at_05c5
emu387_at_173e:
    lea eax, [esi + ebp + 0x1c]
    lea edx, [edi + ebp + 0x1c]
    lea ebx, [esi + ebp + 0x1c]
    call emu387_at_1b30
    mov bx, word ptr cs:[edi + tag_clear]
    and word ptr ds:[ebp + 8], bx
    mov bx, word ptr cs:[edi + tag_empty]
    or word ptr ds:[ebp + 8], bx
    movzx edi, word ptr cs:[edi + stack_next]
    mov bx, word ptr cs:[edi + stack_top_status]
    {noimm8s} and word ptr ds:[ebp + 4], 0xc7ff
    or word ptr ds:[ebp + 4], bx
    jmp dword ptr ds:[ebp + 0x76]
emu387_at_1789:
    lea eax, [esi + ebp + 0x1c]
    lea edx, [edi + ebp + 0x1c]
    lea ebx, [esi + ebp + 0x1c]
    call emu387_at_1f64
    mov bx, word ptr cs:[edi + tag_clear]
    and word ptr ds:[ebp + 8], bx
    mov bx, word ptr cs:[edi + tag_empty]
    or word ptr ds:[ebp + 8], bx
    movzx edi, word ptr cs:[edi + stack_next]
    mov bx, word ptr cs:[edi + stack_top_status]
    {noimm8s} and word ptr ds:[ebp + 4], 0xc7ff
    or word ptr ds:[ebp + 4], bx
    jmp dword ptr ds:[ebp + 0x76]
emu387_at_17d4:
    jmp dword ptr cs:[ebx*4 + emu387_dispatch_17dc]
emu387_dispatch_17dc:
    .long emu387_at_0f40
    .long emu387_at_17fc
    .long emu387_at_0f40
    .long emu387_at_0f40
    .long emu387_at_0f40
    .long emu387_at_0f40
    .long emu387_at_0f40
    .long emu387_at_0f40
emu387_at_17fc:
    mov eax, dword ptr [edi + ebp + 0x1c]
    mov dword ptr ds:[ebp + 0x6c], eax
    mov eax, dword ptr [edi + ebp + 0x20]
    mov dword ptr ds:[ebp + 0x70], eax
    mov ax, word ptr [edi + ebp + 0x24]
    mov word ptr ds:[ebp + 0x74], ax
    mov bx, word ptr cs:[edi + tag_clear]
    and word ptr ds:[ebp + 8], bx
    mov bx, word ptr cs:[edi + tag_empty]
    or word ptr ds:[ebp + 8], bx
    movzx edi, word ptr cs:[edi + stack_next]
    mov bx, word ptr cs:[edi + stack_top_status]
    {noimm8s} and word ptr ds:[ebp + 4], 0xc7ff
    or word ptr ds:[ebp + 4], bx
    lea eax, [ebp + 0x6c]
    lea edx, [edi + ebp + 0x1c]
    call emu387_at_1cf6
    {disp32} jmp emu387_at_05ae
emu387_at_185d:
    lea eax, [edi + ebp + 0x1c]
    lea edx, [esi + ebp + 0x1c]
    lea ebx, [esi + ebp + 0x1c]
    call emu387_at_1b22
    mov bx, word ptr cs:[edi + tag_clear]
    and word ptr ds:[ebp + 8], bx
    mov bx, word ptr cs:[edi + tag_empty]
    or word ptr ds:[ebp + 8], bx
    movzx edi, word ptr cs:[edi + stack_next]
    mov bx, word ptr cs:[edi + stack_top_status]
    {noimm8s} and word ptr ds:[ebp + 4], 0xc7ff
    or word ptr ds:[ebp + 4], bx
    jmp dword ptr ds:[ebp + 0x76]
emu387_at_18a8:
    lea eax, [esi + ebp + 0x1c]
    lea edx, [edi + ebp + 0x1c]
    lea ebx, [esi + ebp + 0x1c]
    call emu387_at_1b22
    mov bx, word ptr cs:[edi + tag_clear]
    and word ptr ds:[ebp + 8], bx
    mov bx, word ptr cs:[edi + tag_empty]
    or word ptr ds:[ebp + 8], bx
    movzx edi, word ptr cs:[edi + stack_next]
    mov bx, word ptr cs:[edi + stack_top_status]
    {noimm8s} and word ptr ds:[ebp + 4], 0xc7ff
    or word ptr ds:[ebp + 4], bx
    jmp dword ptr ds:[ebp + 0x76]
emu387_at_18f3:
    lea eax, [edi + ebp + 0x1c]
    lea edx, [esi + ebp + 0x1c]
    lea ebx, [esi + ebp + 0x1c]
    call emu387_at_1d8f
    mov bx, word ptr cs:[edi + tag_clear]
    and word ptr ds:[ebp + 8], bx
    mov bx, word ptr cs:[edi + tag_empty]
    or word ptr ds:[ebp + 8], bx
    movzx edi, word ptr cs:[edi + stack_next]
    mov bx, word ptr cs:[edi + stack_top_status]
    {noimm8s} and word ptr ds:[ebp + 4], 0xc7ff
    or word ptr ds:[ebp + 4], bx
    jmp dword ptr ds:[ebp + 0x76]
emu387_at_193e:
    lea eax, [esi + ebp + 0x1c]
    lea edx, [edi + ebp + 0x1c]
    lea ebx, [esi + ebp + 0x1c]
    call emu387_at_1d8f
    mov bx, word ptr cs:[edi + tag_clear]
    and word ptr ds:[ebp + 8], bx
    mov bx, word ptr cs:[edi + tag_empty]
    or word ptr ds:[ebp + 8], bx
    movzx edi, word ptr cs:[edi + stack_next]
    mov bx, word ptr cs:[edi + stack_top_status]
    {noimm8s} and word ptr ds:[ebp + 4], 0xc7ff
    or word ptr ds:[ebp + 4], bx
    jmp dword ptr ds:[ebp + 0x76]
emu387_at_1989:
    jmp dword ptr cs:[ebx*4 + emu387_dispatch_1991]
emu387_dispatch_1991:
    .long emu387_at_1b12
    .long emu387_at_0f40
    .long emu387_at_0f40
    .long emu387_at_0f40
    .long emu387_at_0f40
    .long emu387_at_0f40
    .long emu387_at_0f40
    .long emu387_at_0f40
emu387_at_19b1:
    lea edx, [edi + ebp + 0x1c]
    mov bx, word ptr cs:[edi + tag_clear]
    and word ptr ds:[ebp + 8], bx
    mov bx, word ptr cs:[edi + tag_empty]
    or word ptr ds:[ebp + 8], bx
    movzx edi, word ptr cs:[edi + stack_next]
    mov bx, word ptr cs:[edi + stack_top_status]
    {noimm8s} and word ptr ds:[ebp + 4], 0xc7ff
    or word ptr ds:[ebp + 4], bx
    lea eax, [edi + ebp + 0x1c]
    {load} mov ebx, eax
    call emu387_at_25ac
    jmp dword ptr ds:[ebp + 0x76]
emu387_at_19fa:
    lea esi, [edi + ebp + 0x1c]
    movzx edi, word ptr cs:[edi + stack_previous]
    mov bx, word ptr cs:[edi + stack_top_status]
    {noimm8s} and word ptr ds:[ebp + 4], 0xc7ff
    or word ptr ds:[ebp + 4], bx
    mov bx, word ptr cs:[edi + tag_clear]
    and word ptr ds:[ebp + 8], bx
    lea ebx, [edi + ebp + 0x1c]
    mov eax, dword ptr [esi]
    mov dword ptr [ebx], eax
    mov eax, dword ptr [esi + 4]
    mov dword ptr [ebx + 4], eax
    mov ax, word ptr [esi + 8]
    {load} mov dx, ax
    {noimm8s} and dx, 0x8000
    {noimm8s} or dx, 0x3fff
    mov word ptr [ebx + 8], dx
    {noimm8s} and ax, 0x7fff
    {noimm8s} sub ax, 0x3fff
    cwde
    {load} mov edx, esi
    call emu387_at_20df
    {disp32} jmp emu387_at_040c
emu387_at_1a5f:
    lea eax, [edi + ebp + 0x1c]
    lea edx, [esi + ebp + 0x1c]
    call emu387_at_27c5
    and eax, 7
    mov dx, word ptr ds:[ebp + 4]
    {noimm8s} and dx, 0xb8ff
    or dh, byte ptr cs:[eax + ccbits]
    mov word ptr ds:[ebp + 4], dx
    jmp dword ptr ds:[ebp + 0x76]
emu387_at_1a89:
    lea eax, [edi + ebp + 0x1c]
    {disp8} mov dx, word ptr ds:[ebp]
    {noimm8s} and dx, 0xc00
    call emu387_at_241f
    {disp32} jmp emu387_at_040c
emu387_at_1aa1:
    {load} mov esi, edi
    movzx edi, word ptr cs:[edi + stack_next]
    lea eax, [edi + ebp + 0x1c]
    mov cx, word ptr [eax + 8]
    call emu387_at_20df
    {load} mov edi, esi
    lea ebx, [edi + ebp + 0x1c]
    {load} mov edx, eax
    cwde
    {load} cmp eax, edx
    je emu387_at_1ae0
    {load} or ch, ch
    jns emu387_at_1ad1
    {load} sub dx, dx
    {load} sub cx, cx
    jmp emu387_at_1ade
emu387_at_1ad1:
    {noimm8s} mov dx, 0x7fff
    mov cx, word ptr [ebx + 8]
    {noimm8s} and cx, 0x8000
emu387_at_1ade:
    jmp emu387_at_1b06
emu387_at_1ae0:
    mov dx, word ptr [ebx + 8]
    {load} mov cx, dx
    {noimm8s} and cx, 0x8000
    {noimm8s} and dx, 0x7fff
    {load} add dx, ax
    jns emu387_at_1b06
    {load} or ah, ah
    jns emu387_at_1b02
    {load} sub dx, dx
    {load} sub cx, cx
    jmp emu387_at_1b06
emu387_at_1b02:
    {noimm8s} mov dx, 0x7fff
emu387_at_1b06:
    {load} or dx, cx
    mov word ptr [ebx + 8], dx
    {disp32} jmp emu387_at_040c
emu387_at_1b12:
    mov ax, word ptr ds:[ebp + 4]
    {load} mov ebp, esp
    mov word ptr [ebp + 0x28], ax
    {disp32} jmp emu387_at_040c
emu387_at_1b22:
    push esi
    push ecx
    push ebx
    mov si, word ptr [edx + 8]
    {noimm8s} xor si, 0x8000
    jmp emu387_at_1b37
emu387_at_1b30:
    push esi
    push ecx
    push ebx
    mov si, word ptr [edx + 8]
emu387_at_1b37:
    mov ecx, dword ptr [edx + 4]
    mov ebx, dword ptr [edx]
    shl esi, 0x10
    mov si, word ptr [eax + 8]
    mov edx, dword ptr [eax + 4]
    mov eax, dword ptr [eax]
    call emu387_at_1b8a
    pop ebx
    mov dword ptr [ebx], eax
    mov dword ptr [ebx + 4], edx
    mov word ptr [ebx + 8], si
    pop ecx
    pop esi
    ret
emu387_at_1b5a:
    push esi
    push ecx
    push ebx
    mov si, word ptr [esp + 0x18]
    mov ecx, dword ptr [esp + 0x14]
    mov ebx, dword ptr [esp + 0x10]
    shl esi, 0x10
    mov si, word ptr [eax + 8]
    mov edx, dword ptr [eax + 4]
    mov eax, dword ptr [eax]
    call emu387_at_1b8a
    pop ebx
    mov dword ptr [ebx], eax
    mov dword ptr [ebx + 4], edx
    mov word ptr [ebx + 8], si
    pop ecx
    pop esi
    {noimm8s} ret 0xc
emu387_at_1b8a:
    {load} or eax, eax
    jne emu387_at_1bad
    {load} or edx, edx
    jne emu387_at_1bad
    {load} add si, si
    jne emu387_at_1baa
    shr esi, 0x10
    {load} mov eax, ebx
    {load} mov edx, ecx
    {load} add esi, esi
    {load} or bx, si
    {load} or ebx, edx
    je emu387_at_1ba9
    shr esi, 1
emu387_at_1ba9:
    ret
emu387_at_1baa:
    rcr si, 1
emu387_at_1bad:
    {load} or ecx, ecx
    jne emu387_at_1bbe
    {load} or ebx, ebx
    jne emu387_at_1bbe
    {noimm8s} test esi, 0x7fff0000
    jne emu387_at_1bbe
    ret
emu387_at_1bbe:
    push ebp
    push edi
    xchg esi, ecx
    {load} mov edi, ecx
    rol edi, 0x10
    sar edi, 0x10
    sar ecx, 0x10
    {noimm8s} and edi, 0x80007fff
    {noimm8s} and ecx, 0x80007fff
    {load} mov ebp, ecx
    rol edi, 0x10
    rol ecx, 0x10
    {load} add cx, di
    rol edi, 0x10
    rol ecx, 0x10
    {load} sub cx, di
    je emu387_at_1c0d
    jae emu387_at_1bf9
    {load} mov ebp, edi
    neg cx
    xchg ebx, eax
    xchg esi, edx
emu387_at_1bf9:
    cmp cx, 0x40
    jbe emu387_at_1c0d
    {load} add ebp, ebp
    rcr bp, 1
    {load} mov eax, ebx
    {load} mov edx, esi
    {load} mov esi, ebp
    pop edi
    pop ebp
    ret
emu387_at_1c0d:
    mov ch, 0
    {load} or ecx, ecx
    jns emu387_at_1c22
    mov ch, 0xff
    neg esi
    neg ebx
    sbb esi, 0
    {noimm8s} xor ebp, 0x80000000
emu387_at_1c22:
    {load} sub edi, edi
    cmp cl, 0
    je emu387_at_1c55
    push ebx
    {load} sub ebx, ebx
    cmp cl, 0x20
    jb emu387_at_1c47
    {load} or eax, eax
    setne bl
    {load} mov edi, ebx
    {load} sub ebx, ebx
    cmp cl, 0x40
    jne emu387_at_1c43
    {load} or edi, edx
    {load} sub edx, edx
emu387_at_1c43:
    {load} mov eax, edx
    {load} sub edx, edx
emu387_at_1c47:
    shrd ebx, eax, cl
    {load} or edi, ebx
    {load} sub ebx, ebx
    shrd eax, edx, cl
    shrd edx, ebx, cl
    pop ebx
emu387_at_1c55:
    {load} add eax, ebx
    {load} adc edx, esi
    adc ch, 0
    jns emu387_at_1c86
    cmp cl, 0x40
    jne emu387_at_1c77
    {noimm8s} test edi, 0x7fffffff
    setne bl
    shr ebx, 1
    adc eax, 0
    adc edx, 0
    adc ch, 0
emu387_at_1c77:
    neg edx
    neg eax
    sbb edx, 0
    mov ch, 0
    {noimm8s} xor ebp, 0x80000000
emu387_at_1c86:
    {load} mov ebx, eax
    {load} or bl, ch
    {load} or ebx, edx
    je emu387_at_1cdd
    {load} or bp, bp
    je emu387_at_1cdf
    cmp ch, 0
    jne emu387_at_1ca6
    rol edi, 1
    ror edi, 1
emu387_at_1c9c:
    dec bp
    je emu387_at_1cdf
    {load} adc eax, eax
    {load} adc edx, edx
    jae emu387_at_1c9c
emu387_at_1ca6:
    inc bp
    {noimm8s} cmp bp, 0x7fff
    {disp32} je emu387_at_1ce9
    stc
    rcr edx, 1
    rcr eax, 1
    jae emu387_at_1cdb
    {load} add edi, edi
    jne emu387_at_1cc2
    ror eax, 1
    rol eax, 1
emu387_at_1cc2:
    adc eax, 0
    adc edx, 0
    jae emu387_at_1cdb
    rcr edx, 1
    rcr eax, 1
    inc bp
    {noimm8s} cmp bp, 0x7fff
    {disp32} je emu387_at_1ce9
emu387_at_1cdb:
    jmp emu387_at_1cdf
emu387_at_1cdd:
    {load} mov ebp, ebx
emu387_at_1cdf:
    {load} add ebp, ebp
    rcr bp, 1
    {load} mov esi, ebp
    pop edi
    pop ebp
    ret
emu387_at_1ce9:
    {noimm8s} mov bp, 0x7fff
    {load} sub eax, eax
    {noimm8s} mov edx, 0x80000000
    jmp emu387_at_1cdf
emu387_at_1cf6:
    push edi
    push esi
    mov si, word ptr [eax + 8]
    {noimm8s} or si, 0x8000
    inc si
    jne emu387_at_1d0e
    mov esi, dword ptr [eax + 4]
    {load} add esi, esi
    or esi, dword ptr [eax]
    jne emu387_at_1d61
emu387_at_1d0e:
    mov si, word ptr [edx + 8]
    {noimm8s} or si, 0x8000
    inc si
    jne emu387_at_1d24
    mov esi, dword ptr [edx + 4]
    {load} add esi, esi
    or esi, dword ptr [edx]
    jne emu387_at_1d61
emu387_at_1d24:
    mov esi, dword ptr [eax + 6]
    mov edi, dword ptr [edx + 6]
    {load} xor edi, esi
    {noimm8s} mov edi, 0
    js emu387_at_1d69
    mov si, word ptr [eax + 8]
    cmp si, word ptr [edx + 8]
    jne emu387_at_1d49
    mov edi, dword ptr [eax + 4]
    cmp edi, dword ptr [edx + 4]
    jne emu387_at_1d49
    mov edi, dword ptr [eax]
    cmp edi, dword ptr [edx]
emu387_at_1d49:
    {noimm8s} mov edi, 0
    je emu387_at_1d5c
    rcr eax, 1
    {load} xor esi, eax
emu387_at_1d54:
    {load} add esi, esi
    sbb edi, 0
    {load} add edi, edi
    inc edi
emu387_at_1d5c:
    {load} mov eax, edi
    pop esi
    pop edi
    ret
emu387_at_1d61:
    {noimm8s} mov eax, 2
    pop esi
    pop edi
    ret
emu387_at_1d69:
    or edi, dword ptr [eax]
    or edi, dword ptr [edx]
    or edi, dword ptr [eax + 4]
    or edi, dword ptr [edx + 4]
    mov ax, word ptr [eax + 8]
    shl eax, 0x10
    mov ax, word ptr [edx + 8]
    {noimm8s} and eax, 0x7fff7fff
    {load} or eax, edi
    {noimm8s} mov edi, 0
    jne emu387_at_1d54
    pop esi
    pop edi
    ret
emu387_at_1d8f:
    push esi
    push ecx
    push ebx
    mov si, word ptr [edx + 8]
    mov ecx, dword ptr [edx + 4]
    mov ebx, dword ptr [edx]
    shl esi, 0x10
    mov si, word ptr [eax + 8]
    mov edx, dword ptr [eax + 4]
    mov eax, dword ptr [eax]
    call emu387_at_1db9
    pop ebx
    mov dword ptr [ebx], eax
    mov dword ptr [ebx + 4], edx
    mov word ptr [ebx + 8], si
    pop ecx
    pop esi
    ret
emu387_at_1db9:
    {load} or ecx, ecx
    jne emu387_at_1e04
    {load} or ebx, ebx
    jne emu387_at_1e04
    {noimm8s} test esi, 0x7fff0000
    jne emu387_at_1e04
    {load} or eax, eax
    jne emu387_at_1dee
    {load} or edx, edx
    jne emu387_at_1dee
    {load} mov eax, esi
    {load} add ax, ax
    jne emu387_at_1dee
    mov al, 1
    mov ah, 0x81
    call emu387_at_061c
    {noimm8s} mov edx, 0xc0000000
    {load} sub eax, eax
    {noimm8s} mov si, 0xffff
    jmp emu387_at_1e03
emu387_at_1dee:
    mov al, 4
    mov ah, 0x83
    call emu387_at_061c
    {noimm8s} mov edx, 0x80000000
    {load} sub eax, eax
    {noimm8s} or si, 0x7fff
emu387_at_1e03:
    ret
emu387_at_1e04:
    {load} or eax, eax
    jne emu387_at_1e15
    {load} or edx, edx
    jne emu387_at_1e15
    {load} add si, si
    jne emu387_at_1e12
    ret
emu387_at_1e12:
    rcr si, 1
emu387_at_1e15:
    push ebp
    {load} mov ebp, esp
    push edi
    xchg esi, ecx
    {load} mov edi, ecx
    rol edi, 0x10
    sar edi, 0x10
    sar ecx, 0x10
    {noimm8s} and edi, 0x80007fff
    {noimm8s} and ecx, 0x80007fff
    rol edi, 0x10
    rol ecx, 0x10
    {load} add di, cx
    rol edi, 0x10
    rol ecx, 0x10
    {load} or di, di
    jne emu387_at_1e50
emu387_at_1e46:
    {load} add eax, eax
    {load} adc edx, edx
    dec di
    {load} or edx, edx
    jns emu387_at_1e46
emu387_at_1e50:
    {load} or cx, cx
    jne emu387_at_1e5f
emu387_at_1e55:
    {load} add ebx, ebx
    {load} adc esi, esi
    dec cx
    {load} or esi, esi
    jns emu387_at_1e55
emu387_at_1e5f:
    {load} sub di, cx
    {noimm8s} add di, 0x3fff
    js emu387_at_1e82
    {noimm8s} cmp di, 0x7fff
    jb emu387_at_1e82
    {load} mov edi, ecx
    {noimm8s} mov di, 0x7fff
    {noimm8s} mov edx, 0x80000000
    {load} sub eax, eax
    {disp32} jmp emu387_at_1f5a
emu387_at_1e82:
    cmp di, -0x40
    jge emu387_at_1e93
    {load} sub eax, eax
    {load} sub edx, edx
    {load} sub edi, edi
    {disp32} jmp emu387_at_1f5a
emu387_at_1e93:
    push edi
    push esi
    push ebx
    {load} mov ecx, esi
    {load} mov edi, edx
    {load} mov esi, eax
    {load} sub eax, eax
    {load} cmp ecx, edi
    ja emu387_at_1ea5
    {load} sub edx, ecx
    inc eax
emu387_at_1ea5:
    push eax
    {load} mov eax, esi
    div ecx
    push eax
    xchg ebx, eax
    mul ebx
    xchg ecx, eax
    xchg edx, ebx
    mul edx
    {load} add eax, ebx
    adc edx, 0
    mov ebx, dword ptr [ebp - 0x10]
    test byte ptr [ebp - 0x14], 1
    je emu387_at_1ec6
    {load} add eax, ebx
    adc edx, dword ptr [ebp - 0xc]
emu387_at_1ec6:
    neg ecx
    {load} sbb esi, eax
    {load} sbb edi, edx
    je emu387_at_1ee0
emu387_at_1ece:
    sub dword ptr [ebp - 0x18], 1
    sbb dword ptr [ebp - 0x14], 0
    {load} add ecx, ebx
    adc esi, dword ptr [ebp - 0xc]
    adc edi, 0
    jne emu387_at_1ece
emu387_at_1ee0:
    {load} mov edi, esi
    {load} mov esi, ecx
    mov ecx, dword ptr [ebp - 0xc]
    {load} cmp ecx, edi
    ja emu387_at_1ef5
    {load} sub edi, ecx
    add dword ptr [ebp - 0x18], 1
    adc dword ptr [ebp - 0x14], 0
emu387_at_1ef5:
    {load} mov edx, edi
    {load} mov eax, esi
    div ecx
    push eax
    {load} or eax, eax
    je emu387_at_1f2c
    xchg ebx, eax
    mul ebx
    xchg ecx, eax
    xchg edx, ebx
    mul edx
    {load} add eax, ebx
    adc edx, 0
    neg ecx
    {load} sbb esi, eax
    {load} sbb edi, edx
    je emu387_at_1f2c
emu387_at_1f15:
    sub dword ptr [ebp - 0x1c], 1
    sbb dword ptr [ebp - 0x18], 0
    sbb dword ptr [ebp - 0x14], 0
    add ecx, dword ptr [ebp - 0x10]
    adc esi, dword ptr [ebp - 0xc]
    adc edi, 0
    jne emu387_at_1f15
emu387_at_1f2c:
    pop eax
    pop edx
    pop ebx
    add esp, 8
    pop edi
    dec di
    shr ebx, 1
    jae emu387_at_1f3e
    rcr edx, 1
    rcr eax, 1
    inc edi
emu387_at_1f3e:
    {load} or di, di
    jg emu387_at_1f5a
    jne emu387_at_1f49
    mov cl, 1
    jmp emu387_at_1f4f
emu387_at_1f49:
    neg di
    {load} mov cx, di
emu387_at_1f4f:
    {load} sub ebx, ebx
    shrd eax, edx, cl
    shrd edx, ebx, cl
    {load} sub di, di
emu387_at_1f5a:
    {load} add edi, edi
    rcr di, 1
    {load} mov esi, edi
    pop edi
    pop ebp
    ret
emu387_at_1f64:
    push esi
    push ecx
    push ebx
    mov si, word ptr [edx + 8]
    mov ecx, dword ptr [edx + 4]
    mov ebx, dword ptr [edx]
    shl esi, 0x10
    mov si, word ptr [eax + 8]
    mov edx, dword ptr [eax + 4]
    mov eax, dword ptr [eax]
    call emu387_at_1f8e
    pop ebx
    mov dword ptr [ebx], eax
    mov dword ptr [ebx + 4], edx
    mov word ptr [ebx + 8], si
    pop ecx
    pop esi
    ret
emu387_at_1f8e:
    {load} or eax, eax
    jne emu387_at_1f9f
    {load} or edx, edx
    jne emu387_at_1f9f
    {load} add si, si
    jne emu387_at_1f9c
    ret
emu387_at_1f9c:
    rcr si, 1
emu387_at_1f9f:
    {load} or ecx, ecx
    jne emu387_at_1fb6
    {load} or ebx, ebx
    jne emu387_at_1fb6
    {noimm8s} test esi, 0x7fff0000
    jne emu387_at_1fb6
    {load} sub eax, eax
    {load} sub edx, edx
    {load} sub esi, esi
    ret
emu387_at_1fb6:
    push ebp
    push edi
    xchg esi, ecx
    {load} mov edi, ecx
    rol edi, 0x10
    sar edi, 0x10
    sar ecx, 0x10
    {noimm8s} and edi, 0x80007fff
    {noimm8s} and ecx, 0x80007fff
    {load} add ecx, edi
    {noimm8s} sub cx, 0x3ffe
    jb emu387_at_1fe6
    {noimm8s} cmp cx, 0x7fff
    jb emu387_at_1fe6
    {disp32} jmp emu387_at_207d
emu387_at_1fe6:
    cmp cx, -0x40
    jge emu387_at_1ff7
    {load} sub eax, eax
    {load} sub edx, edx
    {load} sub ecx, ecx
    jmp emu387_at_2073
    nop
    nop
    nop
emu387_at_1ff7:
    push ecx
    {load} sub ebp, ebp
    push esi
    push edx
    push eax
    mul ebx
    xchg esi, eax
    {load} mov ecx, edx
    pop edx
    mul edx
    {load} mov edi, edx
    {load} add ecx, eax
    {load} adc edi, ebp
    {load} adc ebp, ebp
    pop eax
    xchg ebx, eax
    mul ebx
    {load} add ecx, eax
    {load} adc edi, edx
    adc ebp, 0
    {load} mov eax, ebx
    pop edx
    mul edx
    {load} add eax, edi
    {load} adc edx, ebp
    {load} mov ebx, ecx
    pop ecx
    js emu387_at_202e
    {load} add ebx, ebx
    {load} adc eax, eax
    {load} adc edx, edx
    dec cx
emu387_at_202e:
    {load} add ebx, ebx
    jae emu387_at_205a
    jne emu387_at_2041
    {load} or esi, esi
    setne bl
    shr ebx, 1
    jb emu387_at_2041
    {load} mov esi, eax
    shr esi, 1
emu387_at_2041:
    adc eax, 0
    adc edx, 0
    jae emu387_at_205a
    rcr edx, 1
    rcr eax, 1
    inc cx
    {noimm8s} cmp cx, 0x7fff
    {disp32} je emu387_at_207d
emu387_at_205a:
    {load} or cx, cx
    jg emu387_at_2073
    jne emu387_at_2065
    mov cl, 1
    jmp emu387_at_2068
emu387_at_2065:
    neg cx
emu387_at_2068:
    {load} sub ebx, ebx
    shrd eax, edx, cl
    shrd edx, ebx, cl
    {load} sub cx, cx
emu387_at_2073:
    {load} add ecx, ecx
    rcr cx, 1
    {load} mov esi, ecx
    pop edi
    pop ebp
    ret
emu387_at_207d:
    {noimm8s} mov cx, 0x7fff
    {noimm8s} mov edx, 0x80000000
    {load} sub eax, eax
    jmp emu387_at_2073
__RLDU4:
    push ebx
    mov bl, 0xa0
    jmp emu387_at_20e7
__RLDI4:
    push ebx
    mov bh, byte ptr [eax + 9]
    push ecx
    mov cx, word ptr [eax + 8]
    {noimm8s} and cx, 0x7fff
    jne emu387_at_20a3
    {load} sub eax, eax
    jmp emu387_at_20dc
emu387_at_20a3:
    {noimm8s} sub cx, 0x3ffe
    jg emu387_at_20b0
    {load} add bh, bh
    {load} sbb eax, eax
    jmp emu387_at_20dc
emu387_at_20b0:
    cmp cx, 0x1f
    jle emu387_at_20bd
    {noimm8s} mov eax, 0x80000000
    jmp emu387_at_20dc
emu387_at_20bd:
    {load} mov ch, bh
    mov ebx, dword ptr [eax]
    mov eax, dword ptr [eax + 4]
    push edx
    {load} sub edx, edx
    shld edx, eax, cl
    shl eax, cl
    {load} or ebx, eax
    {load} mov eax, edx
    pop edx
    {load} add ch, ch
    jae emu387_at_20dc
    {load} or ebx, ebx
    je emu387_at_20da
    inc eax
emu387_at_20da:
    neg eax
emu387_at_20dc:
    pop ecx
    pop ebx
    ret
emu387_at_20df:
    push ebx
    mov bl, 0x1f
    jmp emu387_at_20e7
emu387_at_20e4:
    push ebx
    mov bl, 0x20
emu387_at_20e7:
    mov bh, byte ptr [eax + 9]
    shr bh, 1
    {load} or bh, bl
    push ecx
    mov cx, word ptr [eax + 8]
    {noimm8s} and cx, 0x7fff
    {noimm8s} sub cx, 0x3ffe
    jl emu387_at_2149
    cmp cx, 0x20
    jg emu387_at_2141
    and bl, 0x3f
    {load} cmp cl, bl
    jg emu387_at_2141
    {load} mov ch, bh
    mov ebx, dword ptr [eax]
    mov eax, dword ptr [eax + 4]
    {load} add ebx, ebx
    rcr ch, 1
    cmp cl, 0x20
    jne emu387_at_2120
    {load} add ch, ch
    jmp emu387_at_212d
emu387_at_2120:
    {load} sub ebx, ebx
    shld ebx, eax, cl
    shl eax, cl
    {load} add ch, ch
    {load} add eax, eax
    {load} mov eax, ebx
emu387_at_212d:
    mov cl, 0xff
    rcr cl, 1
    {load} and ch, cl
    {load} add ch, ch
    adc eax, 0
    {load} add ch, ch
    jae emu387_at_213e
    neg eax
emu387_at_213e:
    pop ecx
    pop ebx
    ret
emu387_at_2141:
    {noimm8s} mov eax, 0x80000000
    pop ecx
    pop ebx
    ret
emu387_at_2149:
    {load} sub eax, eax
    pop ecx
    pop ebx
    ret
emu387_at_214e:
    push ebx
    {load} mov ebx, edx
    {load} or eax, eax
    jns emu387_at_215e
    neg eax
    {noimm8s} mov edx, 0xbfff
    jmp emu387_at_2167
emu387_at_215e:
    pop ebx
emu387_at_215f:
    push ebx
    {load} mov ebx, edx
    {noimm8s} mov edx, 0x3fff
emu387_at_2167:
    push ecx
    {load} or eax, eax
    je emu387_at_2182
    bsr ecx, eax
    {load} mov ch, cl
    mov cl, 0x1f
    {load} sub cl, ch
    shl eax, cl
    {load} mov cl, ch
    movzx ecx, ch
    {load} add ecx, edx
    {load} mov edx, eax
    jmp emu387_at_2186
emu387_at_2182:
    {load} sub edx, edx
    {load} sub ecx, ecx
emu387_at_2186:
    {load} sub eax, eax
    mov dword ptr [ebx], eax
    mov dword ptr [ebx + 4], edx
    mov word ptr [ebx + 8], cx
    pop ecx
    pop ebx
    ret
emu387_at_2194:
    push ecx
    {load} mov ecx, edx
    shld edx, eax, 0xb
    shl eax, 0xb
    sar ecx, 0x14
    {noimm8s} and cx, 0x7ff
    je emu387_at_21df
    {noimm8s} cmp cx, 0x7ff
    je emu387_at_21b6
    {noimm8s} add cx, 0x3c00
    jmp emu387_at_21d7
emu387_at_21b6:
    {noimm8s} mov cx, 0x7fff
    {noimm8s} test edx, 0x7fffffff
    jne emu387_at_21c4
    {load} or eax, eax
emu387_at_21c4:
    je emu387_at_21d7
    push eax
    mov al, 1
    mov ah, 0x81
    call emu387_at_061c
    pop eax
    {noimm8s} or edx, 0x40000000
emu387_at_21d7:
    {noimm8s} or edx, 0x80000000
    jmp emu387_at_2204
emu387_at_21df:
    {load} or edx, edx
    jne emu387_at_21eb
    {load} or eax, eax
    jne emu387_at_21eb
    {load} sub ecx, ecx
    jmp emu387_at_2204
emu387_at_21eb:
    {noimm8s} mov cx, 0x3c01
    {load} or edx, edx
    jne emu387_at_21f8
    xchg edx, eax
    sub cx, 0x20
emu387_at_21f8:
    {load} or edx, edx
    js emu387_at_2204
    {load} add eax, eax
    {load} adc edx, edx
    dec cx
    jmp emu387_at_21f8
emu387_at_2204:
    mov dword ptr [ebx], eax
    mov dword ptr [ebx + 4], edx
    {load} add ecx, ecx
    rcr cx, 1
    mov word ptr [ebx + 8], cx
    pop ecx
    ret
emu387_at_2214:
    push edx
    push ecx
    push ebx
    {load} mov ebx, eax
    {noimm8s} mov edx, 0xffffff00
    mov eax, dword ptr [ebx + 4]
    {load} mov ecx, eax
    shl ecx, 0x19
    mov cx, word ptr [ebx + 8]
    jae emu387_at_2243
    jne emu387_at_2235
    cmp dword ptr [ebx], 0
    jne emu387_at_2235
    {load} add edx, edx
emu387_at_2235:
    {noimm8s} add eax, 0x100
    jae emu387_at_2243
    {noimm8s} mov eax, 0x80000000
    inc cx
emu387_at_2243:
    {load} and eax, edx
    {load} mov ebx, ecx
    {noimm8s} and cx, 0x7fff
    je emu387_at_228f
    {noimm8s} cmp cx, 0x7fff
    jne emu387_at_2266
    {load} add eax, eax
    shr eax, 8
    {noimm8s} or eax, 0xff000000
    {load} add bx, bx
    rcr eax, 1
    jmp emu387_at_228f
emu387_at_2266:
    {noimm8s} add cx, 0xc080
    jns emu387_at_2271
    {load} sub eax, eax
    jmp emu387_at_228f
emu387_at_2271:
    {noimm8s} cmp cx, 0xff
    jl emu387_at_2284
    {noimm8s} mov eax, 0xff000000
    {load} add bx, bx
    rcr eax, 1
    jmp emu387_at_228f
emu387_at_2284:
    {load} add eax, eax
    shrd eax, ecx, 8
    {load} add bx, bx
    rcr eax, 1
emu387_at_228f:
    pop ebx
    pop ecx
    pop edx
    ret
emu387_at_2293:
    push ecx
    push ebx
    push esi
    mov cx, word ptr [eax + 8]
    mov edx, dword ptr [eax + 4]
    mov eax, dword ptr [eax]
    {noimm8s} mov esi, 0xfffff800
    {load} mov ebx, eax
    shl ebx, 0x16
    jae emu387_at_22c0
    jne emu387_at_22af
    {load} add esi, esi
emu387_at_22af:
    {noimm8s} add eax, 0x800
    adc edx, 0
    jae emu387_at_22c0
    {noimm8s} mov edx, 0x80000000
    inc cx
emu387_at_22c0:
    {load} and eax, esi
    {load} mov ebx, ecx
    {noimm8s} and cx, 0x7fff
    {noimm8s} add cx, 0xc400
    {noimm8s} cmp cx, 0x7ff
    jae emu387_at_22f6
    {load} or cx, cx
    jne emu387_at_22e5
    shrd eax, edx, 0xc
    {load} add edx, edx
    shr edx, 0xc
    jmp emu387_at_22ef
emu387_at_22e5:
    shrd eax, edx, 0xb
    {load} add edx, edx
    shrd edx, ecx, 0xb
emu387_at_22ef:
    {load} add bx, bx
    rcr edx, 1
    jmp emu387_at_2356
emu387_at_22f6:
    {noimm8s} cmp cx, 0xc400
    jb emu387_at_2330
    cmp cx, -0x34
    jl emu387_at_232a
    sub cx, 0xc
    neg cx
    cmp cl, 0x20
    jb emu387_at_2318
    sub cl, 0x20
    {load} mov esi, eax
    {load} mov eax, edx
    {load} sub edx, edx
emu387_at_2318:
    shrd esi, eax, cl
    shrd eax, edx, cl
    shr edx, cl
    {load} add esi, esi
    adc eax, 0
    adc edx, 0
    jmp emu387_at_232e
emu387_at_232a:
    {load} sub eax, eax
    {load} sub edx, edx
emu387_at_232e:
    jmp emu387_at_2356
emu387_at_2330:
    shrd eax, edx, 0xb
    {load} add edx, edx
    shr edx, 0xb
    {load} add bx, bx
    rcr edx, 1
    {noimm8s} or edx, 0x7ff00000
    {noimm8s} cmp cx, 0x43ff
    je emu387_at_2356
    push eax
    mov al, 8
    mov ah, 0x84
    call emu387_at_061c
    pop eax
emu387_at_2356:
    pop esi
    pop ebx
    pop ecx
    ret
emu387_at_235a:
    push ecx
    push ebx
    {load} mov ebx, edx
    {load} sub edx, edx
    {load} mov ecx, eax
    sar ecx, 0x17
    {noimm8s} and cx, 0xff
    je emu387_at_2393
    shl eax, 8
    cmp cl, 0xff
    je emu387_at_237b
    {noimm8s} add cx, 0x3f80
    jmp emu387_at_2389
emu387_at_237b:
    mov ch, 0xff
    {noimm8s} and eax, 0x7fffffff
    je emu387_at_2389
    {noimm8s} or eax, 0x40000000
emu387_at_2389:
    {load} add ecx, ecx
    rcr cx, 1
    {noimm8s} or eax, 0x80000000
emu387_at_2393:
    mov dword ptr [ebx], edx
    mov dword ptr [ebx + 4], eax
    mov word ptr [ebx + 8], cx
    pop ebx
    pop ecx
    ret
rounding_masks:
    .set discarded_bits, 0
    .rept 32
    .long 0x7fffffff >> discarded_bits
    .set discarded_bits, discarded_bits + 1
    .endr
emu387_at_241f:
    push edi
    {load} mov edi, eax
    {load} sub ebx, ebx
    mov bx, word ptr [edi + 8]
    {noimm8s} cmp dx, 0x400
    je emu387_at_2434
    {noimm8s} cmp dx, 0x800
emu387_at_2434:
    jne emu387_at_243f
    {load} or bh, bh
    jns emu387_at_243f
    {noimm8s} xor dx, 0xc00
emu387_at_243f:
    {noimm8s} cmp dx, 0xc00
    jne emu387_at_244a
    {noimm8s} mov dx, 0x400
emu387_at_244a:
    {noimm8s} and bx, 0x7fff
    {noimm8s} sub bx, 0x403f
    jl emu387_at_2458
    pop edi
    ret
emu387_at_2458:
    mov ecx, dword ptr [edi]
    add bx, 0x20
    jl emu387_at_24ae
    mov eax, dword ptr cs:[ebx*4 + rounding_masks]
    {load} and ecx, eax
    xor dword ptr [edi], ecx
    inc eax
    {noimm8s} cmp dx, 0x400
    je emu387_at_24ac
    cmp dx, 0
    jne emu387_at_2499
    {load} add ecx, ecx
    {load} cmp eax, ecx
    {disp32} ja emu387_at_24ac
    jne emu387_at_2499
    rol eax, 1
    jae emu387_at_248f
    test dword ptr [edi + 4], eax
    jmp emu387_at_2491
emu387_at_248f:
    test dword ptr [edi], eax
emu387_at_2491:
    {disp32} je emu387_at_24ac
    ror eax, 1
emu387_at_2499:
    {load} or ecx, ecx
    je emu387_at_24ac
    add dword ptr [edi], eax
    adc dword ptr [edi + 4], 0
    jae emu387_at_24ac
    rcr dword ptr [edi + 4], 1
    inc word ptr [edi + 8]
emu387_at_24ac:
    pop edi
    ret
emu387_at_24ae:
    push esi
    {noimm8s} mov dword ptr [edi], 0
    mov esi, dword ptr [edi + 4]
    add bx, 0x20
    jl emu387_at_2511
    mov eax, dword ptr cs:[ebx*4 + rounding_masks]
    {load} and esi, eax
    xor dword ptr [edi + 4], esi
    inc eax
    {noimm8s} cmp dx, 0x400
    je emu387_at_250e
    cmp dx, 0
    jne emu387_at_24fe
    rol ecx, 1
    {load} adc esi, esi
    {load} cmp eax, esi
    {disp32} ja emu387_at_250e
    jne emu387_at_24fe
    {load} or ecx, ecx
    {disp32} jne emu387_at_2502
    {load} add eax, eax
    jb emu387_at_24f6
    test dword ptr [edi + 4], eax
emu387_at_24f6:
    {disp32} je emu387_at_250e
    shr eax, 1
emu387_at_24fe:
    {load} or ecx, esi
    je emu387_at_250e
emu387_at_2502:
    add dword ptr [edi + 4], eax
    jae emu387_at_250e
    rcr dword ptr [edi + 4], 1
    inc word ptr [edi + 8]
emu387_at_250e:
    pop esi
    pop edi
    ret
emu387_at_2511:
    {noimm8s} cmp dx, 0x400
    je emu387_at_2546
    cmp dx, 0
    jne emu387_at_2536
    inc bx
    {disp32} jne emu387_at_2546
    {noimm8s} cmp esi, 0x80000000
    jne emu387_at_2536
    {load} or ecx, ecx
    {disp32} je emu387_at_2546
emu387_at_2536:
    {noimm8s} mov dword ptr [edi + 4], 0x80000000
    {noimm8s} or word ptr [edi + 8], 0x3fff
    pop esi
    pop edi
    ret
emu387_at_2546:
    {load} sub eax, eax
    mov dword ptr [edi + 4], eax
    mov word ptr [edi + 8], ax
    pop esi
    pop edi
    ret
# Extended-real coefficients from 386atan.inc.
AtanPoly:
    .tfloat 0.0443895157187
    .tfloat -0.06483193510303
    .tfloat 0.0767936869066
    .tfloat -0.0909037114191074
    .tfloat 0.11111097898051048
    .tfloat -0.14285714102825545
    .tfloat 0.1999999999872945
    .tfloat -0.3333333333332993
    .tfloat 1.0
emu387_at_25ac:
    push edi
    push esi
    push ecx
    {load} mov edi, eax
    mov cx, word ptr [edi + 8]
    shl cx, 1
    jne emu387_at_25ea
    test byte ptr [edx + 9], 0x80
    je emu387_at_25d5
    {noimm8s} mov word ptr [ebx + 8], 0x4000
    {noimm8s} mov dword ptr [ebx + 4], 0xc90fdaa2
    {noimm8s} mov dword ptr [ebx], 0x2168c235
    jmp emu387_at_25e8
emu387_at_25d5:
    {noimm8s} mov word ptr [ebx + 8], 0
    {noimm8s} mov dword ptr [ebx + 4], 0
    {noimm8s} mov dword ptr [ebx], 0
emu387_at_25e8:
    jmp emu387_at_265e
emu387_at_25ea:
    mov cx, word ptr [edx + 8]
    shl cx, 1
    jne emu387_at_2612
    mov ax, word ptr [edi + 8]
    {noimm8s} and ax, 0x8000
    {noimm8s} or ax, 0x3fff
    mov word ptr [ebx + 8], ax
    {noimm8s} mov dword ptr [ebx + 4], 0xc90fdaa2
    {noimm8s} mov dword ptr [ebx], 0x2168c235
    jmp emu387_at_265e
emu387_at_2612:
    mov ch, byte ptr [edi + 9]
    call emu387_at_1d8f
    {load} mov eax, ebx
    call emu387_at_2662
    mov dl, byte ptr [ebx + 9]
    {load} or ch, ch
    js emu387_at_2644
    {load} or dl, dl
    jns emu387_at_2642
    {load} mov eax, ebx
    {noimm8s} push 0x4000
    {noimm8s} push 0xc90fdaa2
    {noimm8s} push 0x2168c235
    call emu387_at_1b5a
emu387_at_2642:
    jmp emu387_at_265e
emu387_at_2644:
    {load} or dl, dl
    jle emu387_at_265e
    {load} mov eax, ebx
    {noimm8s} push 0xc000
    {noimm8s} push 0xc90fdaa2
    {noimm8s} push 0x2168c235
    call emu387_at_1b5a
emu387_at_265e:
    pop ecx
    pop esi
    pop edi
    ret
emu387_at_2662:
    push edi
    push esi
    push ecx
    {load} mov edi, eax
    mov ch, 0
    mov cl, byte ptr [edi + 9]
    and byte ptr [edi + 9], 0x7f
    {noimm8s} cmp word ptr [edi + 8], 0x3fff
    jne emu387_at_26a4
    {noimm8s} cmp dword ptr [edi + 4], 0x80000000
    jne emu387_at_26a4
    cmp dword ptr [edi], 0
    jne emu387_at_26a4
    {noimm8s} mov dword ptr [edi], 0x2168c235
    {noimm8s} mov dword ptr [edi + 4], 0xc90fdaa2
    {noimm8s} mov ax, 0x3ffe
    and cl, 0x80
    {load} or ah, cl
    mov word ptr [edi + 8], ax
    pop ecx
    pop esi
    pop edi
    ret
emu387_at_26a4:
    push edx
    push ebx
    {noimm8s} cmp word ptr [edi + 8], 0x3fff
    jl emu387_at_26da
    push ecx
    mov si, word ptr [edi + 8]
    mov ecx, dword ptr [edi + 4]
    mov ebx, dword ptr [edi]
    shl esi, 0x10
    {noimm8s} mov si, 0x3fff
    {noimm8s} mov edx, 0x80000000
    {noimm8s} mov eax, 0
    call emu387_at_1db9
    mov dword ptr [edi], eax
    mov dword ptr [edi + 4], edx
    mov word ptr [edi + 8], si
    pop ecx
    mov ch, 2
emu387_at_26da:
    mov ax, word ptr [edi + 8]
    {noimm8s} cmp ax, 0x3ffd
    jne emu387_at_26f5
    mov eax, dword ptr [edi + 4]
    {noimm8s} cmp eax, 0x8930a2f4
    jne emu387_at_26f5
    mov eax, dword ptr [edi]
    {noimm8s} cmp eax, 0xf66ab09b
emu387_at_26f5:
    jbe emu387_at_2768
    push ecx
    {noimm8s} mov ebx, 0xc265539e
    {noimm8s} mov ecx, 0xddb3d742
    {noimm8s} mov esi, 0x3fff0000
    mov eax, dword ptr [edi]
    mov edx, dword ptr [edi + 4]
    mov si, word ptr [edi + 8]
    call emu387_at_1b8a
    push eax
    push edx
    push esi
    {noimm8s} mov ebx, 0xc265539e
    {noimm8s} mov ecx, 0xddb3d742
    {noimm8s} mov esi, 0x3fff0000
    mov eax, dword ptr [edi]
    mov edx, dword ptr [edi + 4]
    mov si, word ptr [edi + 8]
    call emu387_at_1f8e
    {load} sub ebx, ebx
    {noimm8s} mov ecx, 0x80000000
    rol esi, 0x10
    {noimm8s} mov si, 0xbfff
    rol esi, 0x10
    call emu387_at_1b8a
    pop ebx
    shl ebx, 0x10
    {load} mov bx, si
    {load} mov esi, ebx
    pop ecx
    pop ebx
    call emu387_at_1db9
    mov dword ptr [edi], eax
    mov dword ptr [edi + 4], edx
    mov word ptr [edi + 8], si
    pop ecx
    or ch, 1
emu387_at_2768:
    {load} mov eax, edi
    lea edx, [AtanPoly]
    {noimm8s} mov ebx, 8
    call emu387_at_31de
    shr ch, 1
    jae emu387_at_2796
    {load} mov eax, edi
    {noimm8s} push 0x3ffe
    {noimm8s} push 0x860a91c1
    {noimm8s} push 0x6b9b2c23
    {load} mov ebx, edi
    call emu387_at_1b5a
emu387_at_2796:
    shr ch, 1
    jae emu387_at_27b6
    {noimm8s} push 0xbfff
    {noimm8s} push 0xc90fdaa2
    {noimm8s} push 0x2168c235
    {load} mov eax, edi
    {load} mov ebx, edi
    call emu387_at_1b5a
    xor byte ptr [ebx + 9], 0x80
emu387_at_27b6:
    cmp cl, 0
    jns emu387_at_27bf
    xor byte ptr [edi + 9], 0x80
emu387_at_27bf:
    pop ebx
    pop edx
    pop ecx
    pop esi
    pop edi
    ret
emu387_at_27c5:
    cmp word ptr [eax + 8], 0
    jne emu387_at_27da
    cmp dword ptr [eax + 4], 0
    jne emu387_at_27da
    cmp dword ptr [eax], 0
    jne emu387_at_27da
    {load} sub eax, eax
    ret
emu387_at_27da:
    cmp word ptr [edx + 8], 0
    jne emu387_at_27fa
    cmp dword ptr [edx + 4], 0
    jne emu387_at_27fa
    cmp dword ptr [edx], 0
    jne emu387_at_27fa
    {load} sub edx, edx
    mov dword ptr [eax], edx
    mov dword ptr [eax + 4], edx
    mov word ptr [eax + 8], dx
    {load} sub eax, eax
    ret
emu387_at_27fa:
    push ebp
    push esi
    push edi
    push edx
    push ecx
    push ebx
    push eax
    mov si, word ptr [eax + 8]
    mov di, word ptr [edx + 8]
    mov ecx, dword ptr [edx + 4]
    mov ebx, dword ptr [edx]
    mov edx, dword ptr [eax + 4]
    mov eax, dword ptr [eax]
    call emu387_at_282b
    pop ecx
    mov dword ptr [ecx], eax
    mov dword ptr [ecx + 4], edx
    mov word ptr [ecx + 8], si
    {load} mov eax, edi
    pop ebx
    pop ecx
    pop edx
    pop edi
    pop esi
    pop ebp
    ret
emu387_at_282b:
    push esi
    push edi
    {noimm8s} and esi, 0x7fff
    {noimm8s} and edi, 0x7fff
    {load} sub esi, edi
    jl emu387_at_288a
    {load} sub edi, edi
emu387_at_283f:
    {load} cmp ecx, edx
    jne emu387_at_284b
    {load} cmp ebx, eax
    {disp32} je emu387_at_284d
emu387_at_284b:
    jae emu387_at_2852
emu387_at_284d:
    {load} sub eax, ebx
    {load} sbb edx, ecx
    stc
emu387_at_2852:
    {load} adc edi, edi
    dec esi
    {disp32} jl emu387_at_2867
    {load} add eax, eax
    {load} adc edx, edx
    jb emu387_at_284d
    {load} or edx, edx
    js emu387_at_283f
    jmp emu387_at_2852
emu387_at_2867:
    {load} sub esi, esi
    {load} or eax, eax
    jne emu387_at_2873
    {load} or edx, edx
    jne emu387_at_2873
    jmp emu387_at_2888
emu387_at_2873:
    {load} or edx, edx
    js emu387_at_287e
    {load} adc eax, eax
    {load} adc edx, edx
    dec esi
    jmp emu387_at_2873
emu387_at_287e:
    pop ecx
    push ecx
    {noimm8s} and ecx, 0x7fff
    {load} add esi, ecx
emu387_at_2888:
    jmp emu387_at_288e
emu387_at_288a:
    {load} add esi, edi
    {load} sub edi, edi
emu387_at_288e:
    pop ecx
    pop ebx
    {noimm8s} and ebx, 0x8000
    {load} or esi, ebx
    {load} or edx, edx
    jne emu387_at_289e
    {load} sub esi, esi
emu387_at_289e:
    {load} xor bx, cx
    jns emu387_at_28a5
    neg edi
emu387_at_28a5:
    ret
emu387_at_28a6:
    push ebx
    push edx
    {load} mov ebx, eax
    mov ax, word ptr cs:[edi + tag_empty]
    {load} mov edx, eax
    and ax, word ptr ds:[ebp + 8]
    {load} cmp ax, dx
    jne emu387_at_28c4
    mov al, 0x41
    mov dh, 0
    jmp emu387_at_2937
emu387_at_28c4:
    not edx
    and word ptr ds:[ebp + 8], dx
    mov ax, word ptr [ebx + 8]
    {load} mov edx, eax
    and dh, 0x80
    rol dh, 1
    shl dh, 1
    {noimm8s} and ax, 0x7fff
    jne emu387_at_28f8
    mov eax, dword ptr [ebx + 4]
    or eax, dword ptr [ebx]
    mov al, 0x44
    jne emu387_at_28f6
    mov ax, word ptr cs:[edi + tag_zero]
    or word ptr ds:[ebp + 8], ax
    mov al, 0x40
emu387_at_28f6:
    jmp emu387_at_2937
emu387_at_28f8:
    {noimm8s} cmp ax, 0x7fff
    jne emu387_at_2920
    mov ax, word ptr cs:[edi + tag_nan]
    or word ptr ds:[ebp + 8], ax
    cmp dword ptr [ebx], 0
    jne emu387_at_2918
    mov eax, dword ptr [ebx + 4]
    {noimm8s} cmp eax, 0x80000000
emu387_at_2918:
    mov al, 1
    jne emu387_at_291e
    mov al, 5
emu387_at_291e:
    jmp emu387_at_2937
emu387_at_2920:
    test byte ptr [ebx + 7], 0x80
    mov al, 4
    jne emu387_at_2937
    mov ax, word ptr cs:[edi + tag_nan]
    or word ptr ds:[ebp + 8], ax
    mov al, 0x44
emu387_at_2937:
    {load} or al, dh
    mov dx, word ptr ds:[ebp + 4]
    {noimm8s} and dx, 0xb8ff
    {load} or dh, al
    mov word ptr ds:[ebp + 4], dx
    pop edx
    pop ebx
    ret
    nop
# Extended-real coefficients from 386log.inc.
APoly:
    .tfloat -0.78956112887491257267
    .tfloat 0.16383943563021534222e+2
    .tfloat -0.64124943423745581147e+2
# Extended-real coefficients from 386log.inc.
BPoly:
    .tfloat 1.0
    .tfloat -0.35667977739034646171e+2
    .tfloat 0.31203222091924532844e+3
    .tfloat -0.76949932108494879777e+3
emu387_at_2994:
    push ebx
    push edx
    push eax
    {noimm8s} push 0x3fff
    {noimm8s} push 0x80000000
    push 0
    {load} mov ebx, eax
    call emu387_at_1b5a
    pop eax
    pop edx
    pop ebx
emu387_at_29ad:
    push edi
    push esi
    push edx
    push ecx
    push ebx
    push eax
    call emu387_at_29f0
    pop eax
    {load} mov ebx, edx
    push edx
    call emu387_at_1f64
    pop edi
    mov si, word ptr [edi + 8]
    mov ecx, dword ptr [edi + 4]
    mov ebx, dword ptr [edi]
    shl esi, 0x10
    {noimm8s} mov si, 0x3fff
    {noimm8s} mov edx, 0xb8aa3b29
    {noimm8s} mov eax, 0x5c17f0bd
    call emu387_at_1f8e
    mov dword ptr [edi], eax
    mov dword ptr [edi + 4], edx
    mov word ptr [edi + 8], si
    pop ebx
    pop ecx
    pop edx
    pop esi
    pop edi
    ret
emu387_at_29f0:
    push edi
    push esi
    push edx
    push ecx
    push ebx
    {load} sub ecx, ecx
    mov cx, word ptr [eax + 8]
    {load} or cx, cx
    js emu387_at_2a02
    jmp emu387_at_2a02
emu387_at_2a02:
    {load} mov edi, eax
    {noimm8s} mov edx, 0x3ffe
    {noimm8s} sub ecx, 0x3ffe
    push ecx
    mov word ptr [edi + 8], dx
    mov eax, dword ptr [edi]
    mov edx, dword ptr [edi + 4]
    {noimm8s} mov esi, 0xbffe3ffe
    {noimm8s} mov ecx, 0x80000000
    {load} sub ebx, ebx
    call emu387_at_1b8a
    {noimm8s} cmp word ptr [edi + 8], 0x3ffe
    jne emu387_at_2a41
    {noimm8s} cmp dword ptr [edi + 4], 0xb504f333
    jne emu387_at_2a41
    {noimm8s} cmp dword ptr [edi], 0xf9de6484
emu387_at_2a41:
    jbe emu387_at_2a5d
    {noimm8s} and esi, 0xffff
    {noimm8s} or esi, 0xbffe0000
    {noimm8s} mov ecx, 0x80000000
    {load} sub ebx, ebx
    call emu387_at_1b8a
    jmp emu387_at_2a69
emu387_at_2a5d:
    mov dword ptr [edi], eax
    mov dword ptr [edi + 4], edx
    mov word ptr [edi + 8], si
    dec dword ptr [esp]
emu387_at_2a69:
    push eax
    push edx
    push esi
    mov eax, dword ptr [edi]
    mov edx, dword ptr [edi + 4]
    mov si, word ptr [edi + 8]
    dec si
    {noimm8s} and esi, 0xffff
    {noimm8s} or esi, 0x3ffe0000
    {noimm8s} mov ecx, 0x80000000
    {load} sub ebx, ebx
    call emu387_at_1b8a
    shl esi, 0x10
    {load} mov ecx, edx
    {load} mov ebx, eax
    pop eax
    {load} mov si, ax
    pop edx
    pop eax
    call emu387_at_1db9
    push eax
    push edx
    push esi
    {load} mov ecx, esi
    shl esi, 0x10
    {load} mov si, cx
    {load} mov ecx, edx
    {load} mov ebx, eax
    call emu387_at_1f8e
    mov dword ptr [edi], eax
    mov dword ptr [edi + 4], edx
    mov word ptr [edi + 8], si
    {noimm8s} mov ebx, 3
    lea ecx, [BPoly]
    call __poly
    push eax
    push edx
    push esi
    mov eax, dword ptr [edi]
    mov edx, dword ptr [edi + 4]
    mov si, word ptr [edi + 8]
    lea ecx, [APoly]
    {noimm8s} mov ebx, 2
    call __poly
    pop ecx
    rol esi, 0x10
    {load} mov si, cx
    rol esi, 0x10
    pop ecx
    pop ebx
    call emu387_at_1db9
    mov ebx, dword ptr [edi]
    mov ecx, dword ptr [edi + 4]
    rol esi, 0x10
    mov si, word ptr [edi + 8]
    rol esi, 0x10
    call emu387_at_1f8e
    rol esi, 0x10
    mov si, word ptr [esp]
    rol esi, 0x10
    mov ecx, dword ptr [esp + 4]
    mov ebx, dword ptr [esp + 8]
    call emu387_at_1f8e
    rol esi, 0x10
    pop ecx
    {load} mov si, cx
    rol esi, 0x10
    pop ecx
    pop ebx
    call emu387_at_1b8a
    pop ecx
    {load} or ecx, ecx
    je emu387_at_2bb2
    push eax
    push edx
    push esi
    {load} mov edx, edi
    {load} mov eax, ecx
    call emu387_at_214e
    mov eax, dword ptr [edi]
    mov edx, dword ptr [edi + 4]
    mov si, word ptr [edi + 8]
    {noimm8s} and esi, 0xffff
    {noimm8s} or esi, 0xbff20000
    {noimm8s} mov ecx, 0xde8082e3
    {noimm8s} mov ebx, 0x865435c
    call emu387_at_1f8e
    pop ecx
    rol esi, 0x10
    {load} mov si, cx
    rol esi, 0x10
    pop ecx
    pop ebx
    call emu387_at_1b8a
    push eax
    push edx
    push esi
    mov eax, dword ptr [edi]
    mov edx, dword ptr [edi + 4]
    mov si, word ptr [edi + 8]
    {noimm8s} and esi, 0xffff
    {noimm8s} or esi, 0x3ffe0000
    {noimm8s} mov ecx, 0xb1800000
    {load} sub ebx, ebx
    call emu387_at_1f8e
    pop ecx
    rol esi, 0x10
    {load} mov si, cx
    rol esi, 0x10
    pop ecx
    pop ebx
    call emu387_at_1b8a
emu387_at_2bb2:
    mov dword ptr [edi], eax
    mov dword ptr [edi + 4], edx
    mov word ptr [edi + 8], si
    pop ebx
    pop ecx
    pop edx
    pop esi
    pop edi
    ret
    nop
# Extended-real coefficients from 386sind.inc.
__sinpoly:
    .tfloat 0.0000000000000028114572543455207631
    .tfloat -0.00000000000076471637318198164759
    .tfloat 0.00000000016059043836821614599
    .tfloat -0.000000025052108385441718775
    .tfloat 0.0000027557319223985890652
    .tfloat -0.00019841269841269841269
    .tfloat 0.0083333333333333333333
    .tfloat -0.16666666666666666666
    .tfloat 1.00000000000000000000
# Extended-real coefficients from 386sind.inc.
__cospoly:
    .tfloat 0.000000000000047794773323873852974
    .tfloat -0.000000000011470745597729724713
    .tfloat 0.0000000020876756987868098979
    .tfloat -0.00000027557319223985890652
    .tfloat 0.000024801587301587301587
    .tfloat -0.0013888888888888888888
    .tfloat 0.041666666666666666666
    .tfloat -0.50000000000000000000
    .tfloat 1.00000000000000000000
# Trigonometric polynomial degrees from 386trig.inc.
Degree:
    .word 0, 1, 2, 3, 4, 4, 5, 5, 6
emu387_at_2c88:
    push ebp
    push edi
    push edx
    push ecx
    push ebx
    {load} mov ebp, esp
    sub esp, 0xc
    {load} mov edi, eax
    {load} sub ecx, ecx
    mov cx, word ptr [eax + 8]
    {noimm8s} and cx, 0x7fff
    {noimm8s} sub cx, 0x3ffe
    cmp cx, 0x20
    jl emu387_at_2caa
emu387_at_2caa:
    push ecx
    push esi
    push edi
    mov si, word ptr [eax + 8]
    {noimm8s} mov di, 0x3ffe
    {noimm8s} mov ecx, 0xc90fdaa2
    {noimm8s} mov ebx, 0x2168c235
    mov edx, dword ptr [eax + 4]
    mov eax, dword ptr [eax]
    call emu387_at_282b
    pop ecx
    mov dword ptr [ecx], eax
    mov dword ptr [ecx + 4], edx
    mov word ptr [ecx + 8], si
    {load} mov eax, edi
    {load} mov edi, ecx
    pop esi
    test byte ptr [edi + 9], 0x80
    je emu387_at_2cf9
    push eax
    {load} mov ebx, edi
    {load} mov eax, edi
    {noimm8s} push 0x3ffe
    {noimm8s} push 0xc90fdaa2
    {noimm8s} push 0x2168c235
    call emu387_at_1b5a
    pop eax
    dec eax
emu387_at_2cf9:
    {load} mov ebx, esi
    {load} mov ah, bl
    and bl, 2
    {load} add al, bl
    and al, 7
    push eax
    test al, 1
    je emu387_at_2d25
    {noimm8s} push 0xbffe
    {noimm8s} push 0xc90fdaa2
    {noimm8s} push 0x2168c235
    {load} mov eax, edi
    {load} mov ebx, edi
    call emu387_at_1b5a
    xor byte ptr [ebx + 9], 0x80
emu387_at_2d25:
    {load} sub ecx, ecx
    mov cx, word ptr [edi + 8]
    {noimm8s} sub cx, 0x3ffe
    cmp cx, -0x20
    jge emu387_at_2d4f
    {noimm8s} mov dword ptr [ebp - 0xc], 0
    {noimm8s} mov dword ptr [ebp - 8], 0x80000000
    {noimm8s} mov word ptr [ebp - 4], 0x3fff
    {disp32} jmp emu387_at_2de6
emu387_at_2d4f:
    {load} or cx, cx
    js emu387_at_2d58
    {noimm8s} mov cx, 0
emu387_at_2d58:
    neg cx
    cmp cx, 8
    jle emu387_at_2d65
    {noimm8s} mov cx, 8
emu387_at_2d65:
    mov cx, word ptr cs:[ecx*2 + Degree]
    push ecx
    mov eax, dword ptr [ebp - 0x14]
    inc al
    and al, 2
    jne emu387_at_2d7f
    cmp ah, 1
    je emu387_at_2d7f
    jmp emu387_at_2dbd
emu387_at_2d7f:
    push eax
    mov eax, dword ptr [edi]
    mov edx, dword ptr [edi + 4]
    mov si, word ptr [edi + 8]
    shl esi, 0x10
    mov si, word ptr [edi + 8]
    {load} mov ebx, eax
    {load} mov ecx, edx
    call emu387_at_1f8e
    mov ecx, dword ptr [ebp - 0x18]
    {noimm8s} mov ebx, 8
    {load} sub ebx, ecx
    lea ecx, [ecx + ecx*4]
    lea ecx, [ecx*2 + __cospoly]
    call __poly
    mov dword ptr [ebp - 0xc], eax
    mov dword ptr [ebp - 8], edx
    mov word ptr [ebp - 4], si
    pop eax
emu387_at_2dbd:
    cmp al, 0
    je emu387_at_2dc8
    cmp ah, 1
    je emu387_at_2dc8
    jmp emu387_at_2de6
emu387_at_2dc8:
    {load} mov eax, edi
    mov ecx, dword ptr [ebp - 0x18]
    {noimm8s} mov ebx, 8
    {load} sub ebx, ecx
    lea ecx, [ecx + ecx*4]
    {load} add ecx, ecx
    lea edx, [__sinpoly]
    {load} add edx, ecx
    call emu387_at_31de
emu387_at_2de6:
    mov eax, dword ptr [ebp - 0x14]
    inc al
    and al, 2
    je emu387_at_2dfb
    mov eax, dword ptr [ebp - 0xc]
    mov edx, dword ptr [ebp - 8]
    mov si, word ptr [ebp - 4]
    jmp emu387_at_2e04
emu387_at_2dfb:
    mov eax, dword ptr [edi]
    mov edx, dword ptr [edi + 4]
    mov si, word ptr [edi + 8]
emu387_at_2e04:
    mov ecx, dword ptr [ebp - 0x14]
    test cl, 4
    je emu387_at_2e11
    {noimm8s} xor si, 0x8000
emu387_at_2e11:
    cmp ch, 1
    jne emu387_at_2e6e
    rol esi, 0x10
    add cl, 2
    {load} mov bl, cl
    inc bl
    and bl, 2
    je emu387_at_2e34
    and cl, 4
    mov ebx, dword ptr [ebp - 0xc]
    mov ecx, dword ptr [ebp - 8]
    mov si, word ptr [ebp - 4]
    jmp emu387_at_2e40
emu387_at_2e34:
    and cl, 4
    mov ebx, dword ptr [edi]
    mov ecx, dword ptr [edi + 4]
    mov si, word ptr [edi + 8]
emu387_at_2e40:
    je emu387_at_2e48
    {noimm8s} xor esi, 0x8000
emu387_at_2e48:
    rol esi, 0x10
    {load} or ebx, ebx
    jne emu387_at_2e69
    {load} or ecx, ecx
    jne emu387_at_2e69
    {noimm8s} test esi, 0x7fff0000
    jne emu387_at_2e69
    {load} sub eax, eax
    {noimm8s} mov edx, 0x80000000
    {noimm8s} or si, 0x7fff
    jmp emu387_at_2e6e
emu387_at_2e69:
    call emu387_at_1db9
emu387_at_2e6e:
    mov dword ptr [edi], eax
    mov dword ptr [edi + 4], edx
    mov word ptr [edi + 8], si
    {load} mov esp, ebp
    pop ebx
    pop ecx
    pop edx
    pop edi
    pop ebp
    ret
emu387_at_2e7f:
    push esi
    {load} sub esi, esi
    call emu387_at_2c88
    pop esi
    ret
emu387_at_2e89:
    push esi
    {noimm8s} mov esi, 2
    call emu387_at_2c88
    pop esi
    ret
emu387_at_2e96:
    push esi
    {noimm8s} mov esi, 1
    call emu387_at_2c88
    pop esi
    ret
    nop
# Extended-real coefficients from 386f2xm1.inc.
ExpConsts:
    .tfloat 1.0442737824274138403
    .tfloat 1.0905077326652576592
    .tfloat 1.1892071150027210667
    .tfloat 1.4142135623730950488
emu387_at_2ecc:
    push ebp
    push edi
    push esi
    push edx
    push ecx
    push ebx
    {load} mov edi, eax
    {load} sub esi, esi
    mov cx, word ptr [edi + 8]
    and byte ptr [edi + 9], 0x7f
    cmp word ptr [edi + 8], 0
    jne emu387_at_2eee
    cmp dword ptr [edi + 4], 0
    jne emu387_at_2eee
    cmp dword ptr [edi], 0
emu387_at_2eee:
    je emu387_at_2f56
    {load} or cx, cx
    jns emu387_at_2f0f
    dec esi
    {noimm8s} push 0xbfff
    {noimm8s} push 0x80000000
    push 0
    {load} mov eax, edi
    {load} mov ebx, edi
    call emu387_at_1b5a
    xor byte ptr [ebx + 9], 0x80
emu387_at_2f0f:
    mov bx, word ptr [edi + 8]
    add bx, 4
    {load} sub ecx, ecx
    mov edx, dword ptr [edi + 4]
    mov eax, dword ptr [edi]
emu387_at_2f1e:
    {noimm8s} cmp bx, 0x3fff
    jb emu387_at_2f2f
    {load} add eax, eax
    {load} adc edx, edx
    {load} adc ecx, ecx
    dec bx
    jmp emu387_at_2f1e
emu387_at_2f2f:
    {load} or edx, edx
    jne emu387_at_2f35
    {load} or eax, eax
emu387_at_2f35:
    jne emu387_at_2f3b
    {load} sub ebx, ebx
    jmp emu387_at_2f4b
emu387_at_2f3b:
    {load} or edx, edx
    js emu387_at_2f47
    {load} add eax, eax
    {load} adc edx, edx
    dec bx
    jmp emu387_at_2f3b
emu387_at_2f47:
    sub bx, 4
emu387_at_2f4b:
    mov dword ptr [edi], eax
    mov dword ptr [edi + 4], edx
    mov word ptr [edi + 8], bx
    jmp emu387_at_2f58
emu387_at_2f56:
    {load} sub ecx, ecx
emu387_at_2f58:
    push esi
    push ecx
    mov eax, dword ptr [edi]
    mov edx, dword ptr [edi + 4]
    mov si, word ptr [edi + 8]
    shl esi, 0x10
    mov si, word ptr [edi + 8]
    {load} mov ebx, eax
    {load} mov ecx, edx
    call emu387_at_1f8e
    push eax
    push edx
    push esi
    {noimm8s} mov ecx, 0xa6829a79
    {noimm8s} mov ebx, 0x1bf21f8c
    {noimm8s} and esi, 0xffff
    {noimm8s} or esi, 0x40030000
    call emu387_at_1b8a
    {load} mov ebp, esp
    xchg dword ptr [ebp + 8], eax
    xchg dword ptr [ebp + 4], edx
    {disp8} xchg dword ptr [ebp], esi
    {noimm8s} mov ecx, 0xec96f0d6
    {noimm8s} mov ebx, 0x9d7bfdb
    {noimm8s} and esi, 0xffff
    {noimm8s} or esi, 0x3ffa0000
    call emu387_at_1f8e
    {noimm8s} mov ecx, 0xe6d5051a
    {noimm8s} mov ebx, 0xe536e187
    {noimm8s} and esi, 0xffff
    {noimm8s} or esi, 0x40010000
    call emu387_at_1b8a
    mov ebx, dword ptr [edi]
    mov ecx, dword ptr [edi + 4]
    rol esi, 0x10
    mov si, word ptr [edi + 8]
    rol esi, 0x10
    call emu387_at_1f8e
    push eax
    push edx
    push esi
    {noimm8s} xor esi, 0x8000
    rol esi, 0x10
    {disp8} mov si, word ptr [ebp]
    rol esi, 0x10
    mov ebx, dword ptr [ebp + 8]
    mov ecx, dword ptr [ebp + 4]
    call emu387_at_1b8a
    xchg dword ptr [ebp - 4], eax
    xchg dword ptr [ebp - 8], edx
    xchg dword ptr [ebp - 0xc], esi
    rol esi, 0x10
    {disp8} mov si, word ptr [ebp]
    rol esi, 0x10
    mov ebx, dword ptr [ebp + 8]
    mov ecx, dword ptr [ebp + 4]
    call emu387_at_1b8a
    rol esi, 0x10
    mov si, word ptr [ebp - 0xc]
    rol esi, 0x10
    pop ecx
    pop ecx
    pop ebx
    call emu387_at_1db9
    mov dword ptr [edi], eax
    mov dword ptr [edi + 4], edx
    mov word ptr [edi + 8], si
    add esp, 0xc
    pop ecx
    lea esi, [ExpConsts]
emu387_at_3047:
    {load} or ecx, ecx
    je emu387_at_307f
    shr ecx, 1
    jae emu387_at_307a
    push ecx
    push esi
    mov ax, word ptr [edi + 8]
    mov ecx, dword ptr [edi + 4]
    mov ebx, dword ptr [edi]
    shl eax, 0x10
    mov ax, word ptr cs:[esi + 8]
    mov edx, dword ptr cs:[esi + 4]
    mov esi, dword ptr cs:[esi]
    xchg esi, eax
    call emu387_at_1f8e
    mov dword ptr [edi], eax
    mov dword ptr [edi + 4], edx
    mov word ptr [edi + 8], si
    pop esi
    pop ecx
emu387_at_307a:
    lea esi, [esi + 0xa]
    jmp emu387_at_3047
emu387_at_307f:
    pop esi
    add word ptr [edi + 8], si
    {load} mov eax, edi
    {noimm8s} push 0xbfff
    {noimm8s} push 0x80000000
    push 0
    {load} mov ebx, edi
    call emu387_at_1b5a
    pop ebx
    pop ecx
    pop edx
    pop esi
    pop edi
    pop ebp
    ret
emu387_at_30a0:
    push edi
    push esi
    push edx
    push ecx
    push ebx
    mov cx, word ptr [eax + 8]
    mov edx, dword ptr [eax + 4]
    mov ebx, dword ptr [eax]
    {load} or ebx, ebx
    jne emu387_at_30e6
    {load} or edx, edx
    jne emu387_at_30db
    {load} add cx, cx
    {disp32} je emu387_at_3166
emu387_at_30bf:
    {noimm8s} mov word ptr [eax + 8], 0xffff
    {noimm8s} mov dword ptr [eax + 4], 0
    {noimm8s} mov dword ptr [eax], 0
emu387_at_30d2:
    or byte ptr [eax + 7], 0xc0
    {disp32} jmp emu387_at_3166
emu387_at_30db:
    {noimm8s} cmp cx, 0x7fff
    {disp32} je emu387_at_3166
emu387_at_30e6:
    {load} mov edx, ecx
    and dh, 0x7f
    {noimm8s} cmp dx, 0x7fff
    je emu387_at_30d2
    {load} add cx, cx
    jb emu387_at_30d2
    shr cx, 1
    je emu387_at_3103
    mov edx, dword ptr [eax + 4]
    {load} add edx, edx
    jae emu387_at_30bf
emu387_at_3103:
    mov edx, dword ptr [eax + 4]
    {load} sub edi, edi
    push eax
    {noimm8s} sub cx, 0x3fff
    sar cx, 1
    jb emu387_at_3119
    shr edx, 1
    rcr ebx, 1
    rcr edi, 1
emu387_at_3119:
    {noimm8s} add cx, 0x3fff
    mov word ptr [eax + 8], cx
    {load} mov ecx, edx
    {load} mov eax, ebx
    {load} mov esi, edx
    stc
    rcr esi, 1
    inc edx
    je emu387_at_314c
    dec edx
emu387_at_312f:
    div esi
    dec esi
    {load} cmp esi, eax
    jbe emu387_at_3141
    inc esi
    {load} add esi, eax
    rcr esi, 1
    {load} mov edx, ecx
    {load} mov eax, ebx
    jmp emu387_at_312f
emu387_at_3141:
    inc esi
    {load} mov ecx, eax
    {load} mov eax, edi
    div esi
    {load} add esi, ecx
    jmp emu387_at_3155
emu387_at_314c:
    {load} cmp eax, esi
    je emu387_at_315e
    xchg edx, eax
    {load} mov eax, edi
    div esi
emu387_at_3155:
    {load} sub edx, edx
    stc
    rcr esi, 1
    rcr eax, 1
    {load} adc eax, edx
emu387_at_315e:
    {load} adc edx, esi
    pop esi
    mov dword ptr [esi], eax
    mov dword ptr [esi + 4], edx
emu387_at_3166:
    pop ebx
    pop ecx
    pop edx
    pop esi
    pop edi
    ret
__EvalPoly:
    push esi
    push ecx
    push eax
    {load} mov ecx, edx
    mov si, word ptr [eax + 8]
    mov edx, dword ptr [eax + 4]
    mov eax, dword ptr [eax]
    call __poly
    pop ecx
    mov dword ptr [ecx], eax
    mov dword ptr [ecx + 4], edx
    mov word ptr [ecx + 8], si
    pop ecx
    pop esi
    ret
__poly:
    push ebp
    push edi
    push ecx
    push ebx
    push esi
    push edx
    push eax
    {load} mov ebp, esp
    {load} mov edi, ecx
    mov eax, dword ptr cs:[edi]
    mov edx, dword ptr cs:[edi + 4]
    mov si, word ptr cs:[edi + 8]
emu387_at_31a3:
    rol esi, 0x10
    mov si, word ptr [ebp + 8]
    rol esi, 0x10
    {disp8} mov ebx, dword ptr [ebp]
    mov ecx, dword ptr [ebp + 4]
    call emu387_at_1f8e
    lea edi, [edi + 0xa]
    mov ebx, dword ptr cs:[edi]
    mov ecx, dword ptr cs:[edi + 4]
    rol esi, 0x10
    mov si, word ptr cs:[edi + 8]
    rol esi, 0x10
    call emu387_at_1b8a
    dec dword ptr [ebp + 0xc]
    jne emu387_at_31a3
    add esp, 0x10
    pop ecx
    pop edi
    pop ebp
    ret
emu387_at_31de:
    push edi
    push esi
    push ecx
    push ebx
    push edx
    {load} mov edi, eax
    mov eax, dword ptr [edi]
    mov edx, dword ptr [edi + 4]
    mov si, word ptr [edi + 8]
    shl esi, 0x10
    mov si, word ptr [edi + 8]
    {load} mov ebx, eax
    {load} mov ecx, edx
    call emu387_at_1f8e
    pop ecx
    pop ebx
    call __poly
    rol esi, 0x10
    mov ebx, dword ptr [edi]
    mov ecx, dword ptr [edi + 4]
    mov si, word ptr [edi + 8]
    rol esi, 0x10
    call emu387_at_1f8e
    mov dword ptr [edi], eax
    mov dword ptr [edi + 4], edx
    mov word ptr [edi + 8], si
    pop ecx
    pop esi
    pop edi
    ret
ps_module_end:
