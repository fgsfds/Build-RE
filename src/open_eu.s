# Reconstructed open module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
open_:
    push ebx
    push edx
    lea eax, [esp + 0x14]
    add eax, 4
    mov eax, dword ptr [eax - 4]
    push eax
    push 0
    mov edx, dword ptr [esp + 0x18]
    push edx
    mov ebx, dword ptr [esp + 0x18]
    push ebx
    call sopen_
    add esp, 0x10
    pop edx
    pop ebx
    ret
sopen_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    sub esp, 0xc
    mov esi, dword ptr [esp + 0x24]
open_at_0030:
    movzx edi, byte ptr [esi]
    cmp edi, 0x20
    jne open_at_003b
    inc esi
    jmp open_at_0030
open_at_003b:
    mov eax, dword ptr [esp + 0x28]
    {noimm8s} and eax, 0x83
    mov dword ptr [esp + 4], eax
    mov al, byte ptr [esp + 4]
    mov ah, byte ptr [esp + 0x2c]
    mov edx, esi
    or al, ah
    {noimm8s} mov edi, 0xffffffff
    mov ah, 0x3d
    int 0x21
    rcl eax, 1
    ror eax, 1
    mov dword ptr [esp], eax
    test eax, eax
    jl open_at_006e
    xor edi, edi
    mov di, word ptr [esp]
open_at_006e:
    mov dl, byte ptr [esp + 0x28]
    test dl, 3
    {disp32} je open_at_00f1
    cmp edi, -1
    {disp32} je open_at_00f1
    mov eax, edi
    call isatty_
    test eax, eax
    jne open_at_00f1
    test byte ptr [esp + 0x29], 4
    je open_at_00b9
    test dl, 0x20
    je open_at_00b9
    mov ebx, edi
    mov ah, 0x3e
    int 0x21
    rcl eax, 1
    ror eax, 1
    {noimm8s} mov eax, 7
    call __set_errno_
    {noimm8s} mov eax, 0xffffffff
    {disp32} jmp open_at_0204
open_at_00b9:
    test byte ptr [esp + 0x28], 0x40
    je open_at_00f1
    lea edx, [esp + 8]
    mov ebx, edi
    xor ecx, ecx
    mov ah, 0x40
    int 0x21
    rcl eax, 1
    ror eax, 1
    mov dword ptr [esp], eax
    test eax, eax
    jge open_at_00f1
    mov ebx, edi
    mov ah, 0x3e
    int 0x21
    rcl eax, 1
    ror eax, 1
open_at_00e1:
    xor eax, eax
    mov ax, word ptr [esp]
    call __set_errno_dos_
    {disp32} jmp open_at_0204
open_at_00f1:
    cmp edi, -1
    {disp32} jne open_at_0193
    test byte ptr [esp + 0x28], 0x20
    je open_at_00e1
    xor eax, eax
    mov ax, word ptr [esp]
    cmp eax, 2
    jne open_at_00e1
    lea eax, [esp + 0x30]
    add eax, 4
    mov eax, dword ptr [eax - 4]
    test eax, eax
    jne open_at_011f
    {noimm8s} mov eax, 0x180
open_at_011f:
    mov edx, dword ptr [___umaskval]
    not edx
    and eax, edx
    xor ecx, ecx
    test al, 0x80
    jne open_at_0134
    {noimm8s} mov ecx, 1
open_at_0134:
    {noimm8s} and ecx, 0xff
    mov edx, esi
    mov ah, 0x3c
    int 0x21
    rcl eax, 1
    ror eax, 1
    mov dword ptr [esp], eax
    test eax, eax
    jl open_at_00e1
    xor edi, edi
    mov edx, dword ptr [esp + 0x2c]
    mov di, word ptr [esp]
    test edx, edx
    je open_at_0193
    mov ebx, edi
    mov ah, 0x3e
    int 0x21
    rcl eax, 1
    ror eax, 1
    mov dword ptr [esp], eax
    test eax, eax
    {disp32} jl open_at_00e1
    mov al, byte ptr [esp + 4]
    mov ch, byte ptr [esp + 0x2c]
    mov edx, esi
    or al, ch
    mov ah, 0x3d
    int 0x21
    rcl eax, 1
    ror eax, 1
    mov dword ptr [esp], eax
    test eax, eax
    {disp32} jl open_at_00e1
    xor edi, edi
    mov di, word ptr [esp]
open_at_0193:
    mov eax, edi
    call __IOMode_
    and al, 0x3c
    mov edx, eax
    mov eax, edi
    call isatty_
    test eax, eax
    je open_at_01ac
    or dh, 0x20
open_at_01ac:
    and byte ptr [esp + 4], 0x7f
    cmp dword ptr [esp + 4], 2
    jne open_at_01bb
    or dl, 3
open_at_01bb:
    cmp dword ptr [esp + 4], 0
    jne open_at_01c5
    or dl, 1
open_at_01c5:
    cmp dword ptr [esp + 4], 1
    jne open_at_01cf
    or dl, 2
open_at_01cf:
    test byte ptr [esp + 0x28], 0x10
    je open_at_01d9
    or dl, 0x80
open_at_01d9:
    mov eax, edx
    mov bl, byte ptr [esp + 0x29]
    or al, 0x40
    test bl, 3
    je open_at_01ed
    test bl, 2
    je open_at_01fb
    jmp open_at_01f9
open_at_01ed:
    {noimm8s} cmp dword ptr [__fmode], 0x200
    jne open_at_01fb
open_at_01f9:
    mov edx, eax
open_at_01fb:
    mov eax, edi
    call __SetIOMode_
    mov eax, edi
open_at_0204:
    add esp, 0xc
    pop edi
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
__set_binary_:
    push ebx
    push ecx
    push edx
    push esi
    sub esp, 4
    mov esi, eax
    call __IOMode_
    or al, 0x40
    mov ebx, eax
    mov edx, eax
    mov eax, esi
    call __SetIOMode_
    test bh, 0x20
    je open_at_0268
    mov ebx, esi
    mov al, 0
    mov ah, 0x44
    int 0x21
    rcl edx, 1
    ror edx, 1
    mov dword ptr [esp], edx
    test edx, edx
    jge open_at_024d
open_at_0240:
    xor eax, eax
    mov ax, word ptr [esp]
    call __set_errno_dos_
    jmp open_at_026a
open_at_024d:
    mov dl, byte ptr [esp]
    mov ebx, esi
    or dl, 0x20
    mov dh, 0
    mov al, 1
    mov ah, 0x44
    int 0x21
    rcl edx, 1
    ror edx, 1
    mov dword ptr [esp], edx
    test edx, edx
    jl open_at_0240
open_at_0268:
    xor eax, eax
open_at_026a:
    add esp, 4
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
ps_module_end:
