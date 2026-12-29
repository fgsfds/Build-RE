; Original Deer MACT game port routine reconstructed from MACT386.LIB.
; The game port reports a bit per axis until the axis timer expires.
; Count polls for each enabled axis and stop when all bits clear or timeout.
        .386
        .model flat
_TEXT   segment word public use32 'CODE'
_TEXT   ends
_DATA   segment word public use32 'DATA'
        public _Joy_x1, _Joy_y1, _Joy_x2, _Joy_y2, _Joy_mask
_Joy_x1   dd ?
_Joy_y1   dd ?
_Joy_x2   dd ?
_Joy_y2   dd ?
_Joy_mask db ?
_DATA   ends

; Private, classless segment. The Deer linker gave this its own LE object.
TEXT    segment para private use32
        assume cs:TEXT, ds:FLAT
        public JoyStick_Vals_
JoyStick_Vals_ proc near
        pushf
        push    ebp
        xor     eax,eax
        mov     ah,_Joy_mask
        mov     edx,201h
        xor     ebx,ebx
        xor     ecx,ecx
        xor     esi,esi
        xor     edi,edi
        xor     ebp,ebp
        cli
        out     dx,al
poll:
        inc     edi
        cmp     edi,5000
        je      done
        in      al,dx
        and     al,ah
        test    al,1
        jz      check_y1
        inc     ebx
check_y1:
        test    al,2
        jz      check_x2
        inc     ecx
check_x2:
        test    al,4
        jz      check_y2
        inc     ebp
check_y2:
        test    al,8
        jz      check_axes
        inc     esi
check_axes:
        test    al,0fh
        jnz     poll
done:
        sti
        mov     _Joy_x1,ebx
        mov     _Joy_y1,ecx
        mov     _Joy_x2,ebp
        mov     _Joy_y2,esi
        pop     ebp
        popf
        ret
JoyStick_Vals_ endp
TEXT    ends
        end
