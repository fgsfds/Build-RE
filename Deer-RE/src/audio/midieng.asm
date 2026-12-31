; Creative AWE32 channel setup, register I/O, voice allocation and
; SoundFont updates in the AUDIO_WF.LIB member midieng.c.
; Arguments use the Pascal stack convention. Select and data port I/O must
; be contiguous while IF is clear. Preserve the caller's interrupt state.
        .386p
        .model flat
        .data
midi_data label dword
        extrn   _awe32SoundPad:dword, _awe32Scratch:dword, _awe32MIDIChannel:byte
        extrn   _awe32BaseAddx:word
        extrn   _awe32NumG:word, _awe32GChannel:word, _awe32SFont:dword
        .code

        include awereg.inc

        public  ___midieng_code, AWE32INITMIDI

; Return the address of the original MIDIENG data segment.
        nosmart
___midieng_code:
        lea     eax,midi_data
        smart
        ret
        nop

; AWE32PROGRAMCHANGE is local to this member, beyond the rebuilt
; prefix. Its public address and this near call are checked at link time.
AWE32PROGRAMCHANGE equ ___midieng_code+17f8h

AWE32INITMIDI:
        push    ebp
        push    edi
        push    esi
        push    ebx
        cmp     _awe32SoundPad,0
        je      short reset_channels
        mov     _awe32Scratch[124h],offset _awe32SoundPad
reset_channels:
        sub     ebx,ebx
        mov     di,200h
        mov     si,0ffffh
        sub     ebp,ebp

; Clear the controllers in each 30-byte channel record, then select
; program zero through the same Pascal interface used by the game.
next_channel:
        movzx   ecx,bp
        push    ebp
        mov_reg eax,ecx
        shl     eax,4
        sub     eax,ecx
        shl     eax,1
        mov     _awe32MIDIChannel[eax+5],80h
        mov     _awe32MIDIChannel[eax+2],0
        mov     _awe32MIDIChannel[eax+6],7fh
        mov     _awe32MIDIChannel[eax+7],64h
        mov     word ptr _awe32MIDIChannel[eax+8],bx
        mov     word ptr _awe32MIDIChannel[eax+10],bx
        mov     word ptr _awe32MIDIChannel[eax+12],di
        mov     word ptr _awe32MIDIChannel[eax+24],si
        mov     word ptr _awe32MIDIChannel[eax+26],si
        mov     word ptr _awe32MIDIChannel[eax+22],bx
        mov     word ptr _awe32MIDIChannel[eax+14],bx
        mov     word ptr _awe32MIDIChannel[eax+16],bx
        mov     word ptr _awe32MIDIChannel[eax+18],bx
        mov     word ptr _awe32MIDIChannel[eax+20],si
        push    0
        call    AWE32PROGRAMCHANGE
        inc     ebp
        cmp     bp,16
        jb      short next_channel
        sub     eax,eax
        pop     ebx
        pop     esi
        pop     edi
        pop     ebp
        ret
        nop

        public  AWE32REGW, AWE32REGRW, AWE32REGDW, AWE32REGRDW
        public  ___awe32AllocGChannel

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

; Search voices in three interleaved groups. The caller supplies two
; one-byte tags in dword slots at EBP+16 and EBP+12. Return the chosen
; index in EAX. The library consumes all three argument slots.
___awe32AllocGChannel:
        push    ebp
        mov_reg ebp,esp
        sub     esp,8
        push    edi
        push    esi
        push    ebx
        pushfd
        mov     eax,[esp]
        test    ah,2
        jz      short scan_voices
        cli
scan_voices:
        mov     edx,-1
        mov     cx,_awe32NumG
        lea     ebx,[ecx-1]
        mov_reg edi,edx
        mov     dword ptr [ebp-8],0
        jmp     short check_group
        nop
        nop
        nop
next_group:
        mov     [ebp-8],esi
        mov_reg ebx,eax
check_group:
        cmp     [ebp-8],cx
        jae     empty_group
        mov     esi,[ebp-8]
        mov     [ebp-4],ebx
        jmp     short check_voice
        nop
next_voice:
        mov     [ebp-4],eax
check_voice:
        movzx   eax,si
        lea     eax,[eax+eax*4]
        shl     eax,2
        mov     bx,_awe32GChannel[eax]
        cmp     bx,0ffffh
        je      short read_level
        cmp     bx,1000h
        jae     short keep_voice

; EDI holds the lowest score. A free voice has tag FFFFh. Charge an
; occupied voice extra, with another penalty for a low byte of FFh.
read_level:
        mov_reg eax,esi
        or      ah,30h
        push    eax
        call    AWE32REGRDW
        shr     eax,16
        movzx   eax,ax
        cmp     bx,0ffffh
        je      short use_level
        add     eax,200h
        movzx   ecx,bl
        cmp     cl,0ffh
        jne     short use_level
        lea     ebx,[eax+300h]
        jmp     short read_envelope
        nop
        nop
use_level:
        mov_reg ebx,eax
read_envelope:
        mov_reg eax,esi
        or      ah,54h
        push    eax
        call    AWE32REGRW
        test    ah,80h
        jnz     short use_score
        lea     edx,[ebx+1000h]
        jmp     short compare_score
        nop
        nop
use_score:
        mov_reg edx,ebx
compare_score:
        mov     cx,_awe32NumG
        cmp     edx,edi
        ja      short keep_voice
        mov_reg edi,edx
        mov_reg eax,esi
        jmp     short advance_voice
        nop
keep_voice:
        mov     eax,[ebp-4]
advance_voice:
        add     si,3
        cmp     si,cx
        jb      next_voice
advance_group:
        mov     si,[ebp-8]
        inc     esi
        cmp     si,3
        jb      next_group

; The last score triggers a second scan, even if another voice scored
; lower. Compare 24-bit addresses to find a four-sample loop whose
; start has been reached. The doubleword reader still returns flags.
        mov     [ebp-4],eax
        cmp     edx,0d00h
        jb      short use_choice
        sub     esi,esi
        cmp     si,cx
        jae     short use_choice
check_loop:
        mov_reg eax,esi
        or      ah,4
        push    eax
        call    AWE32REGRDW
        mov_reg ebx,eax
        and     ebx,0ffffffh
        mov_reg eax,esi
        or      ah,60h
        push    eax
        call    AWE32REGRDW
        mov_reg edi,eax
        and     edi,0ffffffh
        cmp     ebx,edi
        jb      short next_loop
        mov_reg eax,esi
        or      ah,70h
        push    eax
        call    AWE32REGRDW
        and     eax,0ffffffh
        add     edi,4
        cmp     edi,eax
        je      short assign_voice
next_loop:
        inc     esi
        cmp     si,_awe32NumG
        jb      short check_loop
use_choice:
        mov     esi,[ebp-4]
assign_voice:
        mov     ax,[ebp+16]
        shl     eax,8
        or      ax,[ebp+12]
        movzx   ecx,si
        lea     ecx,[ecx+ecx*4]
        shl     ecx,2
        mov     _awe32GChannel[ecx],ax
        mov_reg eax,esi
        or      ah,54h
        push    eax
        push    807fh
        call    AWE32REGW
        restore_if
        mov_reg eax,esi
        return_to_caller 12
        nop
        nop
empty_group:
        mov_reg eax,ebx
        jmp     advance_group
        nop

; Update one parameter in a 124-byte SoundFont record. Parameters
; 0..3 accumulate dwords and 4 accumulates a word. Later parameters
; replace a word. Each of the seven call sites supplies three slots.
update_parameter:
        push    esi
        mov     cx,[esp+12]
        mov     eax,[esp+16]
        movzx   esi,word ptr [esp+8]
        mov_reg edx,esi
        shl     edx,5
        sub     edx,esi
        shl     edx,2
        and     cx,cx
        jnz     short check_parameter
add_parameter:
        movzx   ecx,cx
        lea     ecx,[edx+ecx*4]
        add     _awe32SFont[ecx],eax
        jmp     short parameter_done
add_word:
        add     word ptr _awe32SFont[edx+16],ax
        jmp     short parameter_done
        nop
        nop
        nop
check_parameter:
        cmp     cx,1
        je      short add_parameter
        cmp     cx,2
        je      short add_parameter
        cmp     cx,3
        je      short add_parameter
        cmp     cx,4
        je      short add_word
        movzx   ecx,cx
        lea     ecx,[edx+ecx*2]
        mov     word ptr _awe32SFont[ecx+8],ax
parameter_done:
        pop     esi
        ret     12
        nop
        nop
        nop
        end
