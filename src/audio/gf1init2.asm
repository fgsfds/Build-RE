; GF1 port delay and relocation. NASM port of GF1INIT2.ASM, see SOURCE.md.
%include "gf1omf.inc"
group DGROUP _DATA
%include "gfports.inc"
    dd      0

segment _TEXT
global gf1_delay_, gf1_init_ports_
    times 5 db 0

; IN preserves ZF, so the incoming ZF selects one read or all 21.
gf1_delay_:
    push    ecx
    push    edx
    mov     ecx, 21
    mov     dx, [_gf1_mix_control]
.poll:
    in      al, dx
    loopne  .poll
    pop     edx
    pop     ecx
    ret

; EAX is the requested base. Adjust the thirteen port words in place.
gf1_init_ports_:
    push    ebx
    push    ecx
    push    esi
    cmp     eax, 210h
    forward jb, .bad_port
    cmp     eax, 260h
    forward ja, .bad_port
    movzx   ebx, word [_gf1_mix_control]
    rr      sub, eax, ebx
    forward jz, .ready
    mov     esi, _gf1_mix_control
    mov     ecx, 13
.adjust:
    add     [esi], ax
    add     esi, 2
    loop    .adjust
.ready:
    rr      xor, eax, eax
    forward jmp, .done
.bad_port:
    mov     eax, 1
.done:
    pop     esi
    pop     ecx
    pop     ebx
    ret
