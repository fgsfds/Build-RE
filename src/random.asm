; DOS game PRNG, reconstructed with the original Watcom calling convention.
; The three DGROUP-relative state addresses are bound at build time.
bits 32
cpu 386

InitRandom:
    push ebx
    push ecx
    push edx
    mov ebx, 0x11111111
    xor edx, edx
    mov ecx, 0x01010101
    mov [SEED_A], edx
    mov [SEED_B], ebx
    mov [SEED_C], ecx
    pop edx
    pop ecx
    pop ebx
    ret

RandomBit:
    push ebx
    push ecx
    push edx
    push esi
    mov edx, [SEED_A]
    mov eax, [SEED_A]
    shr edx, 31
    shr eax, 6
    xor eax, edx
    mov edx, [SEED_A]
    shr edx, 4
    xor edx, eax
    mov eax, [SEED_A]
    shr eax, 2
    xor edx, eax
    mov eax, [SEED_A]
    shr eax, 1
    mov ebx, [SEED_A]
    xor edx, eax
    xor edx, ebx
    and edx, 1
    shl edx, 31
    or edx, eax
    mov eax, [SEED_B]
    mov [SEED_A], edx
    mov edx, [SEED_B]
    shr eax, 2
    shr edx, 30
    xor edx, eax
    and edx, 1
    mov eax, [SEED_B]
    shl edx, 30
    shr eax, 1
    or edx, eax
    mov eax, [SEED_C]
    mov [SEED_B], edx
    mov edx, [SEED_C]
    shr eax, 1
    shr edx, 28
    xor edx, eax
    and edx, 1
    shl edx, 28
    or edx, eax
    mov ecx, [SEED_A]
    mov [SEED_C], edx
    test ecx, ecx
    sete al
    and eax, strict dword 255
    mov esi, [SEED_B]
    and edx, eax
    mov eax, ecx
    and eax, esi
    or eax, edx
    and eax, 1
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret

RandomByte:
    push edx
    call RandomBit
    mov edx, eax
    call RandomBit
    shl edx, 7
    shl eax, 6
    or edx, eax
%assign shift 5
%rep 4
    call RandomBit
    shl eax, shift
    or edx, eax
%assign shift shift - 1
%endrep
    call RandomBit
    add eax, eax
    or edx, eax
    call RandomBit
    or eax, edx
    pop edx
    ret

%macro random_pair 2
    push edx
    call %1
    mov edx, eax
    shl edx, %2
    call %1
    or eax, edx
    pop edx
    ret
%endmacro

RandomWord:
    random_pair RandomByte, 8

RandomLong:
    random_pair RandomWord, 16

RandomSize:
    push ebx
    push edx
    mov edx, eax
    xor eax, eax
.next:
    mov ebx, edx
    dec edx
    test bx, bx
    jle short .done
    lea ebx, [eax + eax]
    call RandomBit
    or eax, ebx
    jmp short .next
.done:
    pop edx
    pop ebx
    ret
