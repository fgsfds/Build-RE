; GF1 port delay and relocation. Recovered from gf1init2.asm in AUDIO_WF.LIB.
        .386
        .model flat
        .data
        include gfports.inc

        dd      0

        .code
        public  gf1_delay_, gf1_init_ports_
        db      5 dup (0)

gf1_delay_:
        push    ecx
        push    edx
        mov     ecx,21
        mov     dx,_gf1_mix_control
poll:
        in      al,dx
        loopne  poll
        pop     edx
        pop     ecx
        ret

; EAX is the new base. Relocate the thirteen port words in place.
gf1_init_ports_:
        push    ebx
        push    ecx
        push    esi
        cmp     eax,210h
        jb      bad_port
        cmp     eax,260h
        ja      bad_port
        movzx   ebx,_gf1_mix_control
        sub     eax,ebx
        jz      ready
        mov     esi,offset _gf1_mix_control
        mov     ecx,13
adjust:
        add     [esi],ax
        add     esi,2
        loop    adjust
ready:
        xor     eax,eax
        jmp     done
bad_port:
        mov     eax,1
done:
        pop     esi
        pop     ecx
        pop     ebx
        ret
        end
