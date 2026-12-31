; Four Creative AWE32 register transactions in AUDIO_WF.LIB, midieng.c.
; Arguments use the Pascal stack convention. Select and data port I/O must
; be contiguous while IF is clear. Preserve the caller's interrupt state.
        .386p
        .model flat
        .data
        extrn   _awe32BaseAddx:word
        .code

; High C emits the r/m32 destination form of a register MOV. TASM chooses
; the other direction, so compose ModR/M from the two register numbers.
reg_eax equ 0
reg_ecx equ 1
reg_edx equ 2
reg_ebx equ 3
reg_esp equ 4
reg_ebp equ 5
reg_esi equ 6
reg_edi equ 7
mov_reg macro dest,source
        db      089h, 0c0h + (reg_&source shl 3) + reg_&dest
        endm

        public  AWE32REGW, AWE32REGRW, AWE32REGDW, AWE32REGRDW

; Bits 0..4 select a voice and 12..14 select the command. The data bank
; comes from bits 10..11 and bit 9 selects the upper word port.
select_reg macro   argument
        local   disabled
        push    ebp
        mov_reg ebp,esp
        push    edi
        push    esi
        push    ebx
        pushfd
        mov     eax,[esp]
        test    ah,2
        jz      short disabled
        cli
disabled:
        movzx   esi,_awe32BaseAddx
        lea     ebx,[esi+802h]
        mov     cx,[ebp+argument]
        mov_reg edx,ecx
        and     dx,1fh
        movzx   ecx,cx
        mov_reg edi,ecx
        sar     edi,7
        and     di,0e0h
        or      di,dx
        mov_reg eax,edi
        movsx   eax,ax
        mov_reg edx,ebx
        out     dx,ax
        endm

word_port macro
        mov_reg edx,ecx
        sar     edx,8
        and     edx,2
        or      edx,esi
        and     ecx,0c00h
        add     edx,ecx
        endm

pair_port macro
        mov_reg edi,ecx
        sar     edi,8
        and     edi,2
        or      edi,esi
        and     ecx,0c00h
        lea     edx,[ecx+edi]
        endm

restore_if macro
        local   done
        pop     eax
        test    ah,2
        jz      short done
        sti
done:
        endm

return_to_caller macro argument_bytes
        pop     ebx
        pop     esi
        pop     edi
        leave
        ret     argument_bytes
        endm

AWE32REGW:
        select_reg 12
        word_port
        mov     ax,[ebp+8]
        out     dx,ax
        restore_if
        return_to_caller 8
        nop
        nop

AWE32REGRW:
        select_reg 8
        word_port
        in      ax,dx
        mov_reg ecx,eax
        restore_if
        mov_reg eax,ecx
        return_to_caller 4
        nop
        nop

AWE32REGDW:
        select_reg 12
        pair_port
        mov     esi,[ebp+8]
        movzx   eax,si
        out     dx,ax
        lea     edx,[ecx+edi+2]
        shr     esi,16
        movzx   eax,si
        out     dx,ax
        restore_if
        return_to_caller 8
        nop
        nop
        nop

AWE32REGRDW:
        select_reg 8
        pair_port
        in      ax,dx
        movzx   esi,ax
        lea     edx,[ecx+edi+2]
        in      ax,dx
        cwde
        shl     eax,16
        or      eax,esi
        ; The library discards the combined result when it restores IF from EAX.
        restore_if
        return_to_caller 4
        nop
        nop
        end
