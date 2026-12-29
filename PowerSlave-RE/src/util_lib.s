# Reconstructed util_lib.c module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
check_parm_delimiters:
    # Three strtok delimiter characters; the caller copies exactly three bytes.
    .ascii "\\-/"
    nop
Error_:
    push ebx
    push ecx
    push edx
    sub esp, 0x20
    cmp dword ptr [_MemoryZone + 32], 0
    jne util_lib_at_0068
    {noimm8s} mov ebx, 1
    {noimm8s} mov edx, 3
    mov dword ptr [_MemoryZone + 32], ebx
    call ShutDown_
    mov ebx, esp
    {noimm8s} mov eax, 0x10
    mov word ptr [esp], dx
    mov edx, esp
    call int386_
    lea edx, [esp + 0x34]
    mov eax, dword ptr [esp + 0x30]
    mov dword ptr [esp + 0x1c], edx
    lea edx, [esp + 0x1c]
    xor ecx, ecx
    call vprintf_
    {noimm8s} push OFFSET FLAT:__nullarea + 17324
    mov dword ptr [esp + 0x20], ecx
    call printf_
    add esp, 4
    {noimm8s} mov eax, 1
    call exit_
util_lib_at_0068:
    add esp, 0x20
    pop edx
    pop ecx
    pop ebx
    ret
    nop
CheckParm_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    sub esp, 4
    mov ecx, eax
    mov edi, esp
    {noimm8s} mov esi, OFFSET FLAT:check_parm_delimiters
    mov bl, 1
    movsw word ptr es:[edi], word ptr [esi]
    movsb byte ptr es:[edi], byte ptr [esi]
    jmp util_lib_at_00af
util_lib_at_0088:
    mov edx, dword ptr [__argv]
    mov eax, dword ptr [edx + eax*4]
    mov edx, esp
    call strtok_
    test eax, eax
    je util_lib_at_00ad
    mov edx, eax
    mov eax, ecx
    call _stricmp_
    test eax, eax
    jne util_lib_at_00ad
    mov al, bl
    jmp util_lib_at_00be
util_lib_at_00ad:
    inc bl
util_lib_at_00af:
    mov edx, dword ptr [__argc]
    movsx eax, bl
    cmp eax, edx
    jl util_lib_at_0088
    xor al, al
util_lib_at_00be:
    add esp, 4
    pop edi
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
    nop
GetPalette_:
    push ebx
    push ecx
    push edx
    push esi
    mov esi, eax
    {noimm8s} mov edx, 0x3c7
    xor al, al
    out dx, al
    xor ebx, ebx
    {noimm8s} mov edx, 0x3c9
    movsx ecx, bx
    {noimm8s} cmp ecx, 0x300
    jl util_lib_at_00ed
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
util_lib_at_00ed:
    sub eax, eax
    in al, dx
    shl al, 2
    inc ebx
    mov byte ptr [ecx + esi], al
    movsx ecx, bx
    {noimm8s} cmp ecx, 0x300
    jl util_lib_at_00ed
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
    nop
SetPalette_:
    push ebx
    push ecx
    push edx
    mov ecx, eax
    {noimm8s} mov edx, 0x3c8
    xor al, al
    out dx, al
    xor ebx, ebx
    {noimm8s} mov edx, 0x3c9
    movsx eax, bx
    {noimm8s} cmp eax, 0x300
    jl util_lib_at_012a
    pop edx
    pop ecx
    pop ebx
    ret
util_lib_at_012a:
    mov al, byte ptr [ecx + eax]
    {noimm8s} and eax, 0xff
    sar eax, 2
    inc ebx
    out dx, al
    movsx eax, bx
    {noimm8s} cmp eax, 0x300
    jl util_lib_at_012a
    pop edx
    pop ecx
    pop ebx
    ret
    {disp8} lea eax, [eax]
NormalizePalette_:
    push ebx
    push ecx
    push edx
    mov ecx, eax
    xor eax, eax
    movsx edx, ax
    {noimm8s} cmp edx, 0x300
    jl util_lib_at_015e
    pop edx
    pop ecx
    pop ebx
    ret
util_lib_at_015e:
    xor ebx, ebx
    mov bl, byte ptr [ecx + edx]
    sar ebx, 2
    inc eax
    mov byte ptr [ecx + edx], bl
    movsx edx, ax
    {noimm8s} cmp edx, 0x300
    jl util_lib_at_015e
    pop edx
    pop ecx
    pop ebx
    ret
    {disp8} lea eax, [eax]
GraphicsMode_:
    push ebx
    push edx
    sub esp, 0x1c
    {noimm8s} mov edx, 0x13
    mov ebx, esp
    {noimm8s} mov eax, 0x10
    mov word ptr [esp], dx
    mov edx, esp
    call int386_
    add esp, 0x1c
    pop edx
    pop ebx
    ret
    {load} mov eax, eax
TextMode_:
    push ebx
    push edx
    sub esp, 0x1c
    {noimm8s} mov edx, 3
    mov ebx, esp
    {noimm8s} mov eax, 0x10
    mov word ptr [esp], dx
    mov edx, esp
    call int386_
    add esp, 0x1c
    pop edx
    pop ebx
    ret
    {load} mov eax, eax
ParseHex_:
    push ebx
    push ecx
    push edx
    mov ecx, eax
    mov ebx, eax
    mov ah, byte ptr [eax]
    xor edx, edx
    test ah, ah
    je util_lib_at_022b
util_lib_at_01d3:
    xor eax, eax
    mov al, byte ptr [ebx]
    shl edx, 4
    cmp eax, 0x30
    jl util_lib_at_01eb
    cmp eax, 0x39
    jg util_lib_at_01eb
    sub eax, 0x30
    add edx, eax
    jmp util_lib_at_0223
util_lib_at_01eb:
    xor eax, eax
    mov al, byte ptr [ebx]
    cmp eax, 0x61
    jl util_lib_at_0200
    cmp eax, 0x66
    jg util_lib_at_0200
    sub eax, 0x57
    add edx, eax
    jmp util_lib_at_0223
util_lib_at_0200:
    xor eax, eax
    mov al, byte ptr [ebx]
    cmp eax, 0x41
    jl util_lib_at_0215
    cmp eax, 0x46
    jg util_lib_at_0215
    sub eax, 0x37
    add edx, eax
    jmp util_lib_at_0223
util_lib_at_0215:
    push ecx
    {noimm8s} push OFFSET FLAT:__nullarea + 17328
    call Error_
    add esp, 8
util_lib_at_0223:
    mov al, byte ptr [ebx + 1]
    inc ebx
    test al, al
    jne util_lib_at_01d3
util_lib_at_022b:
    mov eax, edx
    pop edx
    pop ecx
    pop ebx
    ret
    {disp8} lea eax, [eax]
ParseNum_:
    push edx
    xor edx, edx
    mov dl, byte ptr [eax]
    cmp edx, 0x24
    jne util_lib_at_0246
    inc eax
    call ParseHex_
    pop edx
    ret
util_lib_at_0246:
    cmp edx, 0x30
    jne util_lib_at_025f
    xor edx, edx
    mov dl, byte ptr [eax + 1]
    cmp edx, 0x78
    jne util_lib_at_025f
    add eax, 2
    call ParseHex_
    pop edx
    ret
util_lib_at_025f:
    call atol_
    pop edx
    ret
    {load} mov eax, eax
MotoShort_:
    push edx
    mov dl, al
    cwde
    sar eax, 8
    {noimm8s} and eax, 0xff
    xor dh, dh
    shl edx, 8
    xor ah, ah
    add eax, edx
    pop edx
    {load} mov eax, eax
IntelShort_:
    ret
    {disp8} lea eax, [eax]
MotoLong_:
    push ebx
    push edx
    mov edx, eax
    sar edx, 8
    mov bl, al
    {noimm8s} and edx, 0xff
    mov bh, dl
    mov edx, eax
    sar edx, 0x10
    sar eax, 0x18
    {noimm8s} and edx, 0xff
    {noimm8s} and eax, 0xff
    mov dh, al
    xor eax, eax
    mov al, bl
    shl eax, 0x18
    mov bl, bh
    {noimm8s} and ebx, 0xff
    shl ebx, 0x10
    add ebx, eax
    xor eax, eax
    mov al, dl
    shl eax, 8
    add ebx, eax
    xor eax, eax
    mov al, dh
    add eax, ebx
    pop edx
    pop ebx
    nop
IntelLong_:
    ret
    {disp8} lea eax, [eax]
HeapSort_:
    push esi
    push edi
    mov esi, eax
    mov edi, ebx
    imul edx, ebx
    mov eax, dword ptr [esp + 0xc]
    mov dword ptr [_Switch], eax
    mov eax, esi
    sub eax, ebx
    mov dword ptr [_Base], eax
    mov dword ptr [_Switch + 8], edx
    mov eax, edx
    sar edx, 0x1f
    idiv ebx
    mov edx, eax
    sar edx, 0x1f
    {load} sub eax, edx
    sar eax, 1
    mov dword ptr [_Width], ebx
    mov ebx, eax
    imul ebx, edi
    mov dword ptr [_Comp], ecx
    cmp ebx, edi
    jl util_lib_at_033e
util_lib_at_031a:
    mov edx, dword ptr [_Switch + 8]
    mov eax, ebx
    mov dword ptr [_Switch + 12], ebx
    call newsift_down_
    mov ebx, dword ptr [_Switch + 12]
    mov eax, dword ptr [_Width]
    sub ebx, eax
    cmp ebx, eax
    jge util_lib_at_031a
util_lib_at_033e:
    mov eax, dword ptr [_Width]
    add eax, eax
    mov ebx, dword ptr [_Switch + 8]
    mov dword ptr [_Switch + 4], eax
    cmp ebx, eax
    jl util_lib_at_0392
util_lib_at_0354:
    mov edx, dword ptr [_Base]
    mov eax, esi
    add edx, ebx
    mov dword ptr [_Switch + 12], ebx
    call dword ptr [_Switch]
    mov ebx, dword ptr [_Switch + 12]
    mov eax, dword ptr [_Width]
    sub ebx, eax
    mov edx, ebx
    mov dword ptr [_Switch + 12], ebx
    call newsift_down_
    mov ebx, dword ptr [_Switch + 12]
    cmp ebx, dword ptr [_Switch + 4]
    jge util_lib_at_0354
util_lib_at_0392:
    mov dword ptr [_Switch + 12], ebx
    pop edi
    pop esi
    {noimm8s} ret 4
    {disp8} lea eax, [eax]
newsift_down_:
    push ebx
    push ecx
    push esi
    mov ecx, eax
    mov esi, edx
util_lib_at_03a7:
    lea ebx, [ecx + ecx]
    cmp ebx, esi
    jg util_lib_at_0400
    mov eax, dword ptr [_Width]
    add eax, ebx
    cmp eax, esi
    jg util_lib_at_03d8
    mov edx, dword ptr [_Base]
    mov eax, dword ptr [_Width]
    add edx, ebx
    add eax, edx
    call dword ptr [_Comp]
    test eax, eax
    jle util_lib_at_03d8
    add ebx, dword ptr [_Width]
util_lib_at_03d8:
    mov eax, dword ptr [_Base]
    lea edx, [eax + ebx]
    add eax, ecx
    call dword ptr [_Comp]
    test eax, eax
    jge util_lib_at_0400
    mov eax, dword ptr [_Base]
    lea edx, [eax + ebx]
    add eax, ecx
    call dword ptr [_Switch]
    mov ecx, ebx
    jmp util_lib_at_03a7
util_lib_at_0400:
    pop esi
    pop ecx
    pop ebx
    ret
SafeMalloc_:
    push ebx
    push edx
    mov edx, eax
    call _nmalloc_
    mov ebx, eax
    test eax, eax
    jne util_lib_at_0421
    push edx
    {noimm8s} push OFFSET FLAT:__nullarea + 17348
    call Error_
    add esp, 8
util_lib_at_0421:
    mov eax, ebx
    pop edx
    pop ebx
    ret
    {load} mov eax, eax
SafeFree_:
    push edx
    mov edx, eax
    test eax, eax
    jne util_lib_at_043c
    {noimm8s} push OFFSET FLAT:__nullarea + 17384
    call Error_
    add esp, 4
util_lib_at_043c:
    mov eax, edx
    call _nfree_
    pop edx
    ret
    # Regenerate zero-filled link alignment to the next 16-byte boundary.
    .zero (-(CODE_ORG + (. - ps_module_start))) & 15
ps_module_end:
