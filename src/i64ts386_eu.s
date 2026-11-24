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
#* Description:  64-bit decimal comparison, rounding and digit formatting.
#*
#*****************************************************************************
# PowerSlave-RE modifications (2026-11-24): GNU syntax, generated powers,
# and retail MOV AH,0 encodings in place of upstream XOR AH,AH.
# Reconstructed i64ts386 module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
__CmpBigInt:
    push edi
    push ecx
    call getpow10
    inc eax
    lea edi, [edi + eax*8]
    mov ecx, dword ptr [edx]
    mov edx, dword ptr [edx + 4]
    sub eax, eax
i64ts386_at_0012:
    cmp edx, dword ptr cs:[edi]
    jne i64ts386_at_001b
    cmp ecx, dword ptr cs:[edi + 4]
i64ts386_at_001b:
    jb i64ts386_at_0023
    add edi, 8
    inc eax
    jmp i64ts386_at_0012
i64ts386_at_0023:
    sub edi, 8
i64ts386_at_0026:
    cmp edx, dword ptr cs:[edi]
    jne i64ts386_at_002f
    cmp ecx, dword ptr cs:[edi + 4]
i64ts386_at_002f:
    jae i64ts386_at_0037
    sub edi, 8
    dec eax
    jmp i64ts386_at_0026
i64ts386_at_0037:
    pop ecx
    pop edi
    ret
__Rnd2Int:
    push ebx
    push ecx
    push edx
    push ebp
    push esi
    push edx
    mov ebp, eax
    {disp8} mov ecx, dword ptr [ebp]
    mov ebx, dword ptr [ebp + 4]
    mov ebp, ebx
    {noimm8s} and ebp, 0xfff00000
    xor ebx, ebp
    {noimm8s} xor ebx, 0x100000
    shr ebp, 0x14
    {noimm8s} sub ebp, 0x433
    je i64ts386_at_0098
    jbe i64ts386_at_006e
i64ts386_at_0065:
    shl ecx, 1
    rcl ebx, 1
    dec ebp
    jne i64ts386_at_0065
    jmp i64ts386_at_0098
i64ts386_at_006e:
    sub eax, eax
    sub esi, esi
i64ts386_at_0072:
    shr ebx, 1
    rcr ecx, 1
    rcr eax, 1
    adc esi, esi
    inc ebp
    jne i64ts386_at_0072
    {noimm8s} cmp eax, 0x80000000
    jb i64ts386_at_0098
    jne i64ts386_at_0092
    or esi, esi
    jne i64ts386_at_0092
    {noimm8s} test ecx, 1
    je i64ts386_at_0098
i64ts386_at_0092:
    add ecx, 1
    adc ebx, 0
i64ts386_at_0098:
    pop ebp
    {disp8} mov dword ptr [ebp], ecx
    mov dword ptr [ebp + 4], ebx
    pop esi
    pop ebp
    pop edx
    pop ecx
    pop ebx
    ret
__Bin2String:
    push ebp
    push edi
    push ecx
    push ebx
    mov ebp, eax
    {disp8} mov ecx, dword ptr [ebp]
    mov eax, dword ptr [ebp + 4]
    mov ebp, edx
    add ebp, ebx
    {disp8} mov byte ptr [ebp], 0
    push eax
i64ts386_at_00ba:
    pop eax
    {noimm8s} mov edi, 0x2710
    sub edx, edx
    or eax, eax
    jne i64ts386_at_00cd
    or ecx, ecx
    jne i64ts386_at_00cf
    push eax
    jmp i64ts386_at_00e5
i64ts386_at_00cd:
    div edi
i64ts386_at_00cf:
    xchg ecx, eax
    div edi
    xchg ecx, eax
    push eax
    mov eax, edx
    mov dl, 0x64
    div dl
    mov dl, ah
    mov ah, 0
    aam 0xa
    xchg edx, eax
    mov ah, 0
    aam 0xa
i64ts386_at_00e5:
    {noimm8s} add ax, 0x3030
    {noimm8s} add dx, 0x3030
    sub ebp, 4
    mov byte ptr [ebp + 3], al
    dec ebx
    je i64ts386_at_0109
    mov byte ptr [ebp + 2], ah
    dec ebx
    je i64ts386_at_0109
    mov byte ptr [ebp + 1], dl
    dec ebx
    je i64ts386_at_0109
    {disp8} mov byte ptr [ebp], dh
    dec ebx
    jne i64ts386_at_00ba
i64ts386_at_0109:
    pop eax
    pop ebx
    pop ecx
    pop edi
    pop ebp
    ret
getpow10:
    # The nested return address is table data, consumed by POP EDI below.
    call pow10end
pow10table:
    # Each big integer stores the HIGH dword before the LOW dword.
    .long 0, 0
    .set exponent, 0
    .set pow10_value, 1
    .rept 20
    .long (pow10_value >> 32) & 0xffffffff, pow10_value & 0xffffffff
    .if exponent < 19
    .set pow10_value, pow10_value * 10
    .endif
    .set exponent, exponent + 1
    .endr
    .long 0xffffffff, 0xffffffff
pow10end:
    pop edi
    ret
    # Regenerate zero-filled link alignment to the next 4-byte boundary.
    .zero (-(CODE_ORG + (. - ps_module_start))) & 3
ps_module_end:
