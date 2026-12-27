; GF1 initialization list. Recovered from gf1ainit.asm in AUDIO_WF.LIB.
        .386
        .model flat

        .data
_GF1INITS segment word public use32 'DATA'
Gf1InitStart label byte
_GF1INITS ends
_GF1INIT segment word public use32 'DATA'
_GF1INIT ends
_GF1INITE segment word public use32 'DATA'
Gf1InitEnd label byte
_GF1INITE ends
DGROUP  group _GF1INITS, _GF1INIT, _GF1INITE
        public Gf1InitEnd, Gf1InitStart

        .code
        public gf1_asm_init_
gf1_asm_init_:
        push    ebx
        push    ecx
        push    edx
        push    esi
        push    edi
        mov     esi,offset DGROUP:Gf1InitStart
        mov     edi,offset DGROUP:Gf1InitEnd

; Each record holds flags, priority and a four-byte callback.
        mov     ebx,esi
clear_flags:
        cmp     ebx,edi
        je      select_next
        and     byte ptr [ebx],1
        add     ebx,6
        jmp     clear_flags

select_next:
        mov     eax,256
        mov     edx,edi
        mov     ebx,esi
scan:
        cmp     ebx,edi
        je      selected
        test    byte ptr [ebx],2
        jnz     short advance
        movzx   ecx,byte ptr [ebx+1]
        cmp     ecx,eax
        jae     short advance
        mov     eax,ecx
        mov     edx,ebx
advance:
        add     ebx,6
        jmp     scan

selected:
        cmp     edx,edi
        je      complete
        mov     ebx,edx
        or      byte ptr [ebx],2
        call    dword ptr [ebx+2]
        cmp     eax,0
        jne     done
        jmp     select_next
complete:
        xor     eax,eax
done:
        pop     edi
        pop     esi
        pop     edx
        pop     ecx
        pop     ebx
        ret
        end
