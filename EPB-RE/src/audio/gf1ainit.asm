; GF1 ordered startup list. NASM port of GF1AINIT.ASM, see SOURCE.md.
%include "gf1omf.inc"

segment _GF1INITS public use32 class=DATA align=2
global Gf1InitStart
Gf1InitStart:
segment _GF1INIT public use32 class=DATA align=2
segment _GF1INITE public use32 class=DATA align=2
global Gf1InitEnd
Gf1InitEnd:
group DGROUP _GF1INITE _GF1INIT _GF1INITS _DATA

segment _TEXT
global gf1_asm_init_
gf1_asm_init_:
    push    ebx
    push    ecx
    push    edx
    push    esi
    push    edi
    mov     esi, Gf1InitStart wrt DGROUP
    mov     edi, Gf1InitEnd wrt DGROUP

; Each six-byte record holds flags, priority and a function pointer.
    rr      mov, ebx, esi
.clear_flags:
    rr      cmp, ebx, edi
    forward je, .select_next
    and     byte [ebx], 1
    add     ebx, 6
    jmp     .clear_flags

.select_next:
    mov     eax, 256
    rr      mov, edx, edi
    rr      mov, ebx, esi
.scan:
    rr      cmp, ebx, edi
    forward je, .selected
    test    byte [ebx], 2
    jnz     short .advance
    movzx   ecx, byte [ebx+1]
    rr      cmp, ecx, eax
    jae     short .advance
    rr      mov, eax, ecx
    rr      mov, edx, ebx
.advance:
    add     ebx, 6
    jmp     .scan

.selected:
    rr      cmp, edx, edi
    forward je, .complete
    rr      mov, ebx, edx
    or      byte [ebx], 2
    call    dword [ebx+2]
    cmp     eax, 0
    forward jne, .done
    jmp     .select_next
.complete:
    rr      xor, eax, eax
.done:
    pop     edi
    pop     esi
    pop     edx
    pop     ecx
    pop     ebx
    ret
