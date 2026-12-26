; Watcom decimal conversion primitives for the 386, MATH387R.LIB.
bits 32
segment _TEXT public use32 class=CODE align=2
segment _DATA public use32 class=DATA align=2
group DGROUP _DATA
global __CmpBigInt, __Rnd2Int, __Bin2String
segment _TEXT

; Return the signed correction to the decimal exponent estimate in EAX.
; The candidate is a little-endian integer at EDX. The comparison table
; uses high words first so the common case needs just one comparison.
__CmpBigInt:
    push edi
    push ecx
    call get_powers
    inc eax
    lea edi, [edi + eax*8]
    mov ecx, [edx]
    mov edx, [edx + 4]
    sub eax, eax
.higher:
    cmp edx, [cs:edi]
    jne .check_high
    cmp ecx, [cs:edi + 4]
.check_high:
    jb .down
    add edi, 8
    inc eax
    jmp .higher
.down:
    sub edi, 8
.lower:
    cmp edx, [cs:edi]
    jne .check_low
    cmp ecx, [cs:edi + 4]
.check_low:
    jae .done
    sub edi, 8
    dec eax
    jmp .lower
.done:
    pop ecx
    pop edi
    ret

; Round a nonnegative double at EAX into the 64-bit integer at EDX.
; 1075 is the exponent bias plus the 52 stored fraction bits.
__Rnd2Int:
    push ebx
    push ecx
    push edx
    push ebp
    push esi
    push edx
    mov ebp, eax
    mov ecx, [ebp]
    mov ebx, [ebp + 4]
    mov ebp, ebx
    and ebp, 0xfff00000
    xor ebx, ebp
    xor ebx, 0x100000
    shr ebp, 20
    sub ebp, 1075
    je .store
    jbe .fraction
.left:
    shl ecx, 1
    rcl ebx, 1
    dec ebp
    jne .left
    jmp .store
.fraction:
    sub eax, eax
    sub esi, esi
.right:
    shr ebx, 1
    rcr ecx, 1
    rcr eax, 1
    adc esi, esi
    inc ebp
    jne .right
    cmp eax, 0x80000000
    jb .store
    jne .increment
    or esi, esi
    jne .increment
    test ecx, 1
    je .store
.increment:
    add ecx, 1
    adc ebx, 0
.store:
    pop ebp
    mov [ebp], ecx
    mov [ebp + 4], ebx
    pop esi
    pop ebp
    pop edx
    pop ecx
    pop ebx
    ret

; Format exactly EBX digits into EDX. Take four digits at a time from
; the integer at EAX and work backwards from the terminating null byte.
__Bin2String:
    push ebp
    push edi
    push ecx
    push ebx
    mov ebp, eax
    mov ecx, [ebp]
    mov eax, [ebp + 4]
    mov ebp, edx
    add ebp, ebx
    mov byte [ebp], 0
    push eax
.group:
    pop eax
    mov edi, 10000
    sub edx, edx
    or eax, eax
    jne .high
    or ecx, ecx
    jne .low
    push eax
    jmp .digits
.high:
    div edi
.low:
    xchg ecx, eax
    div edi
    xchg ecx, eax
    push eax
    mov eax, edx
    mov dl, 100
    div dl
    mov dl, ah
    mov ah, 0
    aam
    xchg edx, eax
    mov ah, 0
    aam
.digits:
    add ax, 0x3030
    add dx, 0x3030
    sub ebp, 4
    mov [ebp + 3], al
    dec ebx
    je .done
    mov [ebp + 2], ah
    dec ebx
    je .done
    mov [ebp + 1], dl
    dec ebx
    je .done
    mov [ebp], dh
    dec ebx
    jne .group
.done:
    pop eax
    pop ebx
    pop ecx
    pop edi
    pop ebp
    ret

; Recover the CS-relative address from the return stack. Include both
; sentinel values and the twenty powers from 10^0 through 10^19.
get_powers:
    call .address
    dd 0, 0
%assign power 1
%rep 20
    dd (power >> 32), (power & 0xffffffff)
    %assign power power * 10
%endrep
    dd -1, -1
.address:
    pop edi
    ret
