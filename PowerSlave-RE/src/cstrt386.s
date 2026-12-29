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
_cstart_:
    jmp startup

# DOS/4GW scans for the WATCOM signature in this runtime notice.
watcom_runtime_notice:
    .ascii "WATCOM C/C++32 Run-Time system. (c) Copyright by "
    .ascii "WATCOM International Corp. 1988-199"
    .byte 0x30 + WATCOM_COPYRIGHT_LAST_YEAR - 1990
    .ascii ". All rights reserved."
    {disp8} lea eax, [eax]
    # Keep the BEGTEXT segment present through its linker reference.
    .long ___begtext
console_name:
    .asciz "con"

startup:
    # Initialize stack state and query DOS for an extender signature.
    sti
    and esp, 0xfffffffc
    mov ebx, esp
    mov dword ptr [__STACKTOP], ebx
    mov dword ptr [__curbrk], ebx
    {noimm8s} mov ax, 0x24
    mov word ptr [__psp], ax
    {noimm8s} mov ebx, 0x50484152
    sub eax, eax
    mov ah, 0x30
    int 0x21
    mov byte ptr [__osmajor], al
    mov byte ptr [__osminor], ah
    mov ecx, eax
    sub esi, esi
    {noimm8s} mov edi, 0x81
    shr eax, 0x10
    {noimm8s} cmp ax, 0x4458
    jne check_causeway
    # Phar Lap exposes the PSP and environment through fixed selectors.
    sub bl, 0x30
    mov al, bl
    mov ah, 0
    push eax
    data16
    mov es, word ptr [__psp]
    mov ebx, dword ptr es:[0x5c]
    {noimm8s} add ebx, 0xfff
    {noimm8s} and ebx, 0xfffff000
    mov dword ptr [__curbrk], ebx
    shr ebx, 0xc
    mov ax, ds
    mov es, eax
    mov ah, 0x4a
    int 0x21
    pop eax
    mov bx, ds
    {noimm8s} mov cx, 0x2c
    jmp extender_detected
check_causeway:
    {noimm8s} cmp ax, 0x4243
    jne check_rational
    # CauseWay passes the GDA address in EDX.
    mov dword ptr [__GDAptr], edx
    mov esi, edx
    mov edx, dword ptr [esi + 0x1c]
    mov ebx, esp
    sub ebx, edx
    mov ah, 0x4a
    int 0x21
    mov bx, ds
    data16
    mov word ptr [__psp], ds
    mov eax, dword ptr [esi + 0x10]
    add edi, eax
    sub esi, esi
    mov si, word ptr [eax + 0x2c]
    shl esi, 4
    mov cx, ds
    mov al, 9
    mov ah, 0
extender_detected:
    jmp save_extender
check_rational:
    # DOS/4G detection and DPMI data selector base query.
    {noimm8s} mov dx, 0x78
    {noimm8s} mov ax, 0xff00
    int 0x21
    cmp al, 0
    je unknown_extender
    mov ax, gs
    cmp ax, 0
    je check_rational_dgroup_base
    mov word ptr [__D16Infoseg], ax
check_rational_dgroup_base:
    {noimm8s} mov ax, 6
    mov bx, ds
    int 0x31
    mov al, 1
    mov ah, 0
    or dx, cx
    je save_psp
    mov ah, 1
save_psp:
    data16
    mov word ptr [__psp], es
    # Keep operand-size prefix before ES override; CPU operation loads CX.
    data16
    mov ecx, dword ptr es:[0x2c]
    jmp save_extender
unknown_extender:
    mov dx, ds
    {noimm8s} mov cx, 0x24
    mov ds, ecx
    {noimm8s} mov cx, 0x2c
    mov ds, edx
    {noimm8s} mov bx, 0x17
    mov al, 0
    mov ah, 0
save_extender:
    mov byte ptr [__Extender], al
    mov byte ptr [__ExtenderSubtype], ah
    mov es, ebx
    data16
    mov word ptr es:[saved_ds], ds
    mov dword ptr [__Envptr], esi
    mov word ptr [__Envseg], cx
    # Copy the command line from the PSP to the aligned bottom of the stack.
    push esi
    data16
    mov es, word ptr [__psp]
    ds
    {noimm8s} mov edx, OFFSET FLAT:BSS_END
    add edx, 0xf
    and dl, 0xf0
    sub ecx, ecx
    mov cl, byte ptr es:[edi - 1]
    cld
    mov al, 0x20
    repe scasb al, byte ptr es:[edi]
    lea esi, [edi - 1]
    mov edi, edx
    mov bx, es
    mov dx, ds
    mov ds, ebx
    mov es, edx
    je terminate_command_line
    inc ecx
    rep movsb byte ptr es:[edi], byte ptr [esi]
terminate_command_line:
    sub al, al
    stosb byte ptr es:[edi], al
    stosb byte ptr es:[edi], al
    pop esi
    dec edi
    push edi
    push edx
    es
    data16
    mov ds, word ptr [__Envseg]
    # Scan the environment for no87= and copy the following program name.
    sub ebp, ebp
check_no87:
    mov eax, dword ptr [esi]
    {noimm8s} or eax, 0x20202020
    {noimm8s} cmp eax, 0x37386f6e
    jne skip_environment_value
    cmp byte ptr [esi + 4], 0x3d
    jne skip_environment_value
    inc ebp
skip_environment_value:
    cmp byte ptr [esi], 0
    lodsb al, byte ptr [esi]
    jne skip_environment_value
    cmp byte ptr [esi], 0
    jne check_no87
    lodsb al, byte ptr [esi]
    inc esi
    inc esi
copy_program_name:
    cmp byte ptr [esi], 0
    movsb byte ptr es:[edi], byte ptr [esi]
    jne copy_program_name
    pop ds
    pop esi
    mov ebx, esp
    mov word ptr [__no87], bp
    mov dword ptr [__STACKLOW], edi
    mov dword ptr [__dynend], ebx
    # Zero the BSS. Rational DOS/4G has already cleared pages after the first.
    ds
    {noimm8s} mov ecx, OFFSET FLAT:BSS_END
    ds
    {noimm8s} mov edi, OFFSET FLAT:_cPupData
    sub ecx, edi
    cmp byte ptr [__Extender], 1
    jne zero_bss
    {noimm8s} cmp ecx, 0x1000
    jbe zero_bss
    {noimm8s} mov ecx, 0x1000
zero_bss:
    mov dl, cl
    shr ecx, 2
    sub eax, eax
    rep stosd dword ptr es:[edi], eax
    mov cl, dl
    and cl, 3
    rep stosb byte ptr es:[edi], al
    ds
    {noimm8s} mov eax, OFFSET FLAT:BSS_END
    add eax, 0xf
    and al, 0xf0
    mov dword ptr [__LpCmdLine], eax
    mov dword ptr [__LpPgmName], esi
    {noimm8s} mov eax, 0xff
    call __InitRtns
    sub ebp, ebp
    call __CMain
__exit_:
    jmp finalize_and_exit
__do_exit_with_msg__:
    # Open the DOS console and send it the caller's zero-terminated message.
    push edx
    push eax
    {noimm8s} mov edx, OFFSET FLAT:console_name
    {noimm8s} mov ax, 0x3d01
    int 0x21
    mov bx, ax
    pop edx
    mov esi, edx
    cld
count_message_bytes:
    lodsb al, byte ptr [esi]
    cmp al, 0
    jne count_message_bytes
    mov ecx, esi
    sub ecx, edx
    dec ecx
    mov ah, 0x40
    int 0x21
    pop eax
finalize_and_exit:
    push eax
    {noimm8s} mov eax, 0
    {noimm8s} mov edx, 0xff
    call __FiniRtns
    pop eax
    mov ah, 0x4c
    int 0x21
    {disp8} lea eax, [eax]

__GETDS:
    data16
    mov ds, word ptr cs:[saved_ds]
    ret
saved_ds:
    # Written by startup through ES and read by __GETDS through CS.
    .short 0
    .zero (-(CODE_ORG + (. - ps_module_start))) & 3
ps_module_end:
