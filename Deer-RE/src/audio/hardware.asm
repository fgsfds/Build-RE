; Program voices 30 and 31 using the AWE32 register writers in midieng.asm.
; HARDWARE+0590 is a private near procedure called by AWE32INITHARDWARE
; and AWE32TERMINATE. Each writer removes both arguments on return.
        .386p
        .model flat
        .data
        extrn   _awe32BaseAddx:word
        .code
        extrn   AWE32REGW:near, AWE32REGDW:near
        include awereg.inc

write_pair macro code,value
        push    code
        push    value
        call    AWE32REGDW
        endm

setup_voices:
        push    ebp
        mov_reg ebp,esp
        push    edi
        push    esi
        push    ebx

        push    541eh
        mov     si,80h              ; AWE32REGW consumes only the low word
        push    esi
        call    AWE32REGW
        write_pair 601eh,-32
        write_pair 701eh,0ffffe8h
        write_pair 101eh,0
        write_pair 001eh,0
        write_pair 041eh,0ffffe3h
        push    541fh
        push    esi
        call    AWE32REGW
        write_pair 601fh,0fffff0h
        write_pair 701fh,0fffff8h
        write_pair 101fh,0ffh
        write_pair 001fh,8000h
        write_pair 041fh,0fffff3h

        mov     cx,_awe32BaseAddx
        lea     edx,[ecx+802h]
        lea     esi,[ecx+400h]
        pushfd
        mov     eax,[esp]
        test    ah,2
        jz      short disabled
        cli
disabled:
        movzx   ebx,dx
        mov_reg edx,ebx
        mov     ax,3eh
        out     dx,ax
        movzx   edx,cx
        sub     edi,edi
        mov_reg eax,edi
        out     dx,ax
        add     cx,2

; Poll bit 12 on the address port through its rising and falling edges.
wait_high:
        mov_reg edx,ebx
        in      ax,dx
        cwde
        test    ah,10h
        jz      short wait_high
wait_low:
        mov_reg edx,ebx
        in      ax,dx
        cwde
        test    ah,10h
        jnz     short wait_low

        movzx   edx,cx
        mov     ax,4828h
        out     dx,ax
        mov_reg edx,ebx
        mov     ax,3ch
        out     dx,ax
        movzx   edx,si
        mov_reg eax,edi
        out     dx,ax
        pop     eax
        test    ah,2
        jz      short restored
        sti
restored:
        write_pair 301eh,-1
        write_pair 301fh,-1
        pop     ebx
        pop     esi
        pop     edi
        leave
        ret
        end
