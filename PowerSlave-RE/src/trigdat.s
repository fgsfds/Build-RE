# Reconstructed trigdat.c module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
GetMyAngle_:
    push ebx
    push ecx
    push esi
    push edi
    mov ebx, eax
    mov ecx, edx
    mov esi, edx
    neg ebx
    shl esi, 0xb
    test ebx, ebx
    {disp32} jl trigdat_at_00c5
    mov edx, ebx
    shl edx, 0xb
    test ecx, ecx
    jl trigdat_at_0073
    cmp ebx, ecx
    jne trigdat_at_002e
    {noimm8s} mov eax, 0x300
    pop edi
    pop esi
    pop ecx
    pop ebx
    ret
trigdat_at_002e:
    cmp ecx, ebx
    jle trigdat_at_0052
    mov eax, edx
    sar edx, 0x1f
    idiv ecx
    mov edx, eax
    {noimm8s} and edx, 0x7ff
    add edx, edx
    mov ax, word ptr [edx + _AngTable]
trigdat_at_004a:
    add ah, 2
    {disp32} jmp trigdat_at_0177
trigdat_at_0052:
    mov edx, esi
    mov eax, esi
    sar edx, 0x1f
    idiv ebx
    {noimm8s} and eax, 0x7ff
    {noimm8s} mov edx, 0x200
    mov di, word ptr [eax*2 + _AngTable]
    mov eax, edx
    sub eax, edi
    jmp trigdat_at_004a
trigdat_at_0073:
    neg ecx
    cmp ebx, ecx
    jne trigdat_at_0083
    {noimm8s} mov eax, 0x500
    pop edi
    pop esi
    pop ecx
    pop ebx
    ret
trigdat_at_0083:
    jle trigdat_at_00a6
    mov edx, ecx
    shl edx, 0xb
    mov eax, edx
    sar edx, 0x1f
    idiv ebx
    {noimm8s} and eax, 0x7ff
    mov ax, word ptr [eax*2 + _AngTable]
    add ah, 4
    {disp32} jmp trigdat_at_0177
trigdat_at_00a6:
    mov eax, edx
    sar edx, 0x1f
    idiv ecx
    {noimm8s} and eax, 0x7ff
    {noimm8s} mov edx, 0x400
    mov si, word ptr [eax*2 + _AngTable]
    mov eax, edx
    sub eax, esi
    jmp trigdat_at_004a
trigdat_at_00c5:
    test edx, edx
    jge trigdat_at_0125
    neg ebx
    neg ecx
    cmp ebx, ecx
    jne trigdat_at_00db
    {noimm8s} mov eax, 0x700
    pop edi
    pop esi
    pop ecx
    pop ebx
    ret
trigdat_at_00db:
    jge trigdat_at_00fe
    mov edx, ebx
    shl edx, 0xb
    mov eax, edx
    sar edx, 0x1f
    idiv ecx
    {noimm8s} and eax, 0x7ff
    mov ax, word ptr [eax*2 + _AngTable]
    add ah, 6
    {disp32} jmp trigdat_at_0177
trigdat_at_00fe:
    mov edx, ecx
    shl edx, 0xb
    mov eax, edx
    sar edx, 0x1f
    idiv ebx
    {noimm8s} and eax, 0x7ff
    {noimm8s} mov edx, 0x600
    mov cx, word ptr [eax*2 + _AngTable]
    mov eax, edx
    sub eax, ecx
    {disp32} jmp trigdat_at_004a
trigdat_at_0125:
    neg ebx
    cmp ebx, edx
    jne trigdat_at_0135
    {noimm8s} mov eax, 0x100
    pop edi
    pop esi
    pop ecx
    pop ebx
    ret
trigdat_at_0135:
    jle trigdat_at_0152
    mov edx, esi
    mov eax, esi
    sar edx, 0x1f
    idiv ebx
    {noimm8s} and eax, 0x7ff
    mov ax, word ptr [eax*2 + _AngTable]
    add ah, 8
    jmp trigdat_at_0177
trigdat_at_0152:
    mov edx, ebx
    shl edx, 0xb
    mov eax, edx
    sar edx, 0x1f
    idiv ecx
    {noimm8s} and eax, 0x7ff
    {noimm8s} mov edx, 0x800
    mov bx, word ptr [eax*2 + _AngTable]
    mov eax, edx
    sub eax, ebx
    add ah, 2
trigdat_at_0177:
    and ah, 7
    pop edi
    pop esi
    pop ecx
    pop ebx
    ret
AngleDiff_:
    movsx edx, dx
    cwde
    sub edx, eax
    mov eax, edx
    {noimm8s} and eax, 0x7ff
    {noimm8s} cmp eax, 0x400
    jle trigdat_at_019c
    {noimm8s} mov edx, 0x800
    sub edx, eax
    mov eax, edx
trigdat_at_019c:
    ret
AnglePick_:
    push ebx
    mov ebx, edx
    movsx edx, dx
    cwde
    call AngleDiff_
    cwde
    {noimm8s} cmp eax, 0x200
    jle trigdat_at_01b4
    xor bh, 4
trigdat_at_01b4:
    mov eax, ebx
    pop ebx
    ret
AngleDelta_:
    push ecx
    sub edx, eax
    test dx, dx
    jge trigdat_at_01cf
    movsx eax, dx
    {noimm8s} cmp eax, 0xfffffc00
    jge trigdat_at_01e4
    add dh, 8
    jmp trigdat_at_01e4
trigdat_at_01cf:
    movsx eax, dx
    {noimm8s} cmp eax, 0x400
    jle trigdat_at_01e4
    {noimm8s} mov eax, 0x800
    sub eax, edx
    mov edx, eax
    neg edx
trigdat_at_01e4:
    movsx eax, dx
    movsx ecx, bx
    call abs_
    cmp eax, ecx
    jle trigdat_at_0202
    test dx, dx
    jge trigdat_at_0200
    mov edx, ebx
    neg edx
    mov eax, edx
    pop ecx
    ret
trigdat_at_0200:
    mov edx, ebx
trigdat_at_0202:
    mov eax, edx
    pop ecx
    ret
ps_module_end:
