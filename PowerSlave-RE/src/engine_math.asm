; Build Engine & Tools Copyright (c) 1993-1997 Ken Silverman.
; Reconstructed DOS engine routines. See BUILDLIC.TXT.
bits 32
cpu 386
org CODE_ORG

%macro return_build_math 0
    pop edx
    pop ecx
    pop ebx
    ret
%endmacro

ksqrt_:
    push ebx
    push ecx
    push edx
    test eax, eax
    jns short .positive
    neg eax
.positive:
    bsr ecx, eax
    cmp cl, 11
    jge short .large
    movzx eax, word [nosplit eax*2 + SQRT_TABLE]
    jmp short .scale
.large:
    sub cl, 9
    and cl, 0xfe
    sar eax, cl
    movzx eax, word [nosplit eax*2 + SQRT_TABLE]
    sar cl, 1
    shl eax, cl
.scale:
    sar eax, 10
    return_build_math

krecip_:
    push ebx
    push ecx
    push edx
    mov edx, eax
    test eax, eax
    jns short .positive
    neg eax
.positive:
    mov [FPU_TEMP], eax
    fild dword [FPU_TEMP]
    fstp dword [FPU_TEMP]
    mov ecx, [FPU_TEMP]
    shr ecx, 23
    sub cl, 136
    jns short .large
    mov eax, [eax*4 + RECIP_TABLE]
    jmp short .sign
.large:
    shr eax, cl
    mov eax, [eax*4 + RECIP_TABLE]
    shr eax, cl
.sign:
    test edx, edx
    jns short .return
    neg eax
.return:
    return_build_math

initksqrt_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    xor edi, edi
    jmp near .test_index
.entry:
    mov esi, edi
    mov ecx, 128
    shl esi, 20
.newton:
    mov eax, esi
    xor edx, edx
    div ecx
    mov ebx, ecx
    add ecx, eax
    shr ecx, 1
    mov eax, ebx
    sub eax, ecx
    inc eax
    cmp eax, 2
    ja .newton
    mov ebx, ecx
    imul ebx, ecx
    sub ebx, esi
.round_down:
    mov eax, ebx
    lea edx, [ecx+ecx]
    sub eax, edx
    inc eax
    test eax, eax
    jns .lower_abs
    neg eax
.lower_abs:
    mov esi, eax
    mov eax, ebx
    test eax, eax
    jns .error_abs_down
    neg eax
.error_abs_down:
    cmp esi, eax
    jge .round_up
    mov eax, edx
    neg eax
    inc eax
    dec ecx
    add ebx, eax
    jmp .round_down
.round_up:
    lea esi, [ecx+ecx]
    lea eax, [ebx+esi+1]
    test eax, eax
    jns .upper_abs
    neg eax
.upper_abs:
    mov edx, eax
    mov eax, ebx
    test eax, eax
    jns .error_abs_up
    neg eax
.error_abs_up:
    cmp edx, eax
    jge .store
    inc esi
    inc ecx
    add ebx, esi
    jmp .round_up
.store:
    inc edi
    mov [nosplit edi*2 + SQRT_BIAS], cx
.test_index:
    cmp edi, 2048
    jb short .entry
    jmp near SHARED_RETURN
