; DOS GetMyAngle, reconstructed against the Watcom symbols and PCExhumed trigdat.cpp.
; Watcom register convention: x in eax, y in edx. ANG_TABLE is relative to DGROUP.
bits 32
cpu 386

%macro return_angle 0
    pop edi
    pop esi
    pop ecx
    pop ebx
    ret
%endmacro

GetMyAngle:
    push ebx
    push ecx
    push esi
    push edi
    mov ebx, eax
    mov ecx, edx
    mov esi, edx
    neg ebx
    shl esi, 11
    test ebx, ebx
    jl near .right
    mov edx, ebx
    shl edx, 11
    test ecx, ecx
    jl short .lower_left
    cmp ebx, ecx
    jne short .upper_left
    mov eax, 768
    return_angle
.upper_left:
    cmp ecx, ebx
    jle short .left_horizontal
    mov eax, edx
    sar edx, 31
    idiv ecx
    mov edx, eax
    and edx, 2047
    add edx, edx
    mov ax, [edx + ANG_TABLE]
.add_half_quadrant:
    add ah, 2
    jmp near .wrap
.left_horizontal:
    mov edx, esi
    mov eax, esi
    sar edx, 31
    idiv ebx
    and eax, strict dword 2047
    mov edx, 512
    mov di, [nosplit eax*2 + ANG_TABLE]
    mov eax, edx
    sub eax, edi
    jmp short .add_half_quadrant
.lower_left:
    neg ecx
    cmp ebx, ecx
    jne short .lower_left_off_diagonal
    mov eax, 1280
    return_angle
.lower_left_off_diagonal:
    jle short .lower_left_vertical
    mov edx, ecx
    shl edx, 11
    mov eax, edx
    sar edx, 31
    idiv ebx
    and eax, strict dword 2047
    mov ax, [nosplit eax*2 + ANG_TABLE]
    add ah, 4
    jmp near .wrap
.lower_left_vertical:
    mov eax, edx
    sar edx, 31
    idiv ecx
    and eax, strict dword 2047
    mov edx, 1024
    mov si, [nosplit eax*2 + ANG_TABLE]
    mov eax, edx
    sub eax, esi
    jmp short .add_half_quadrant
.right:
    test edx, edx
    jge short .upper_right
    neg ebx
    neg ecx
    cmp ebx, ecx
    jne short .lower_right
    mov eax, 1792
    return_angle
.lower_right:
    jge short .lower_right_horizontal
    mov edx, ebx
    shl edx, 11
    mov eax, edx
    sar edx, 31
    idiv ecx
    and eax, strict dword 2047
    mov ax, [nosplit eax*2 + ANG_TABLE]
    add ah, 6
    jmp near .wrap
.lower_right_horizontal:
    mov edx, ecx
    shl edx, 11
    mov eax, edx
    sar edx, 31
    idiv ebx
    and eax, strict dword 2047
    mov edx, 1536
    mov cx, [nosplit eax*2 + ANG_TABLE]
    mov eax, edx
    sub eax, ecx
    jmp near .add_half_quadrant
.upper_right:
    neg ebx
    cmp ebx, edx
    jne short .upper_right_off_diagonal
    mov eax, 256
    return_angle
.upper_right_off_diagonal:
    jle short .upper_right_vertical
    mov edx, esi
    mov eax, esi
    sar edx, 31
    idiv ebx
    and eax, strict dword 2047
    mov ax, [nosplit eax*2 + ANG_TABLE]
    add ah, 8
    jmp short .wrap
.upper_right_vertical:
    mov edx, ebx
    shl edx, 11
    mov eax, edx
    sar edx, 31
    idiv ecx
    and eax, strict dword 2047
    mov edx, 2048
    mov bx, [nosplit eax*2 + ANG_TABLE]
    mov eax, edx
    sub eax, ebx
    add ah, 2
.wrap:
    and ah, 7
    return_angle
