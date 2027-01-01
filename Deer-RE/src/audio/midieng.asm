; Creative AWE32 channel setup, register I/O, voice allocation,
; SoundFont updates and MIDI events from AUDIO_WF.LIB member midieng.c.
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

; INITMIDI calls the program selector at its address after placement.
program_address equ ___midieng_code+17f8h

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
        call    program_address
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

; The exact linker places this suffix at program_address. The archive
; supplies the intervening note handlers and controller dispatch.
        public  AWE32PROGRAMCHANGE
channel_offset  equ 28h
slot_index      equ 24h
bank_pointer    equ 20h
wanted_bank     equ 1ch
drum_program    equ 18h
drum_slot       equ 14h
no_match        equ 10h
preset_bank     equ 0ch
program_arg     equ 30h
channel_arg     equ 34h
bank_table      equ _awe32Scratch+124h

; The channel number wraps at sixteen. Apply any pending bank before
; resetting both selection words in the 30-byte channel record.
AWE32PROGRAMCHANGE:
        sub     esp,20h
        push    edi
        push    esi
        push    ebx
        mov     cx,1
        mov     dx,[esp+channel_arg]
        and     dx,0fh
        movzx   eax,dx
        mov_reg esi,eax
        shl     esi,4
        mov     [esp+channel_offset],esi
        sub     [esp+channel_offset],eax
        mov     eax,[esp+channel_offset]
        shl     eax,1
        mov     [esp+channel_offset],eax
        mov     ax,word ptr _awe32MIDIChannel[eax+20]
        cmp     ax,0ffffh
        je      short reset_selection
        mov     esi,[esp+channel_offset]
        mov     word ptr _awe32MIDIChannel[esi+18],ax
reset_selection:
        sub     esi,esi
        mov     eax,[esp+channel_offset]
        mov     word ptr _awe32MIDIChannel[eax+16],si
        mov     word ptr _awe32MIDIChannel[eax],si
        cmp     dl,9
        jne     melodic_channel

; Drum presets use bank 128. Keep the greatest program no higher than
; the request. A later equal program replaces the earlier selection.
        mov     ax,[esp+program_arg]
        mov     [esp+drum_program],eax
        sub     eax,eax
        mov     dword ptr [esp+drum_slot],0
        jmp     short scan_drum_slot
        nop
next_drum_slot:
        mov     [esp+drum_slot],edx
scan_drum_slot:
        movzx   edx,word ptr [esp+drum_slot]
        mov     edx,bank_table[edx*4]
        mov     [esp+bank_pointer],edx
        and     edx,edx
        jz      short advance_drum_slot
        sub     edi,edi
        mov     edx,[esp+bank_pointer]
        mov     esi,[edx]
        mov     dl,[esi+1]
        cmp     dl,0ffh
        je      short advance_drum_slot
        mov     [esp+preset_bank],edx
        mov_reg ebx,esi
        mov_reg edx,eax
        mov     eax,[esp+drum_slot]
        mov     [esp+slot_index],eax
        jmp     short test_drum
        nop
        nop
next_drum:
        mov     [esp+preset_bank],edx
        mov_reg edx,eax
test_drum:
        cmp     byte ptr [esp+preset_bank],80h
        jne     short keep_drum
        movzx   eax,byte ptr [ebx]
        cmp     ax,[esp+drum_program]
        ja      short keep_drum
        cmp     al,dl
        jb      short keep_drum
        mov     edx,[esp+channel_offset]
        mov     ecx,[esp+slot_index]
        mov     word ptr _awe32MIDIChannel[edx+16],cx
        mov     word ptr _awe32MIDIChannel[edx],di
        mov     ecx,[esp+bank_pointer]
        mov     esi,[ecx]
        sub     ecx,ecx
        jmp     short advance_drum
        nop
keep_drum:
        mov_reg eax,edx
advance_drum:
        inc     edi
        movzx   edx,di
        lea     ebx,[esi+edx*4]
        mov     dl,[esi+edx*4+1]
        cmp     dl,0ffh
        jne     short next_drum
        mov     edx,[esp+slot_index]
        mov     [esp+drum_slot],edx
advance_drum_slot:
        mov     dx,[esp+drum_slot]
        inc     edx
        cmp     dx,64
        jl      next_drum_slot
        mov_reg eax,ecx
        and     al,al
        jz      program_done
        mov     [esp+no_match],eax
try_bank_zero:
        sub     ecx,ecx
        jmp     short scan_bank
melodic_channel:
        mov     [esp+no_match],ecx
        mov     cx,word ptr _awe32MIDIChannel[eax+18]

; The ordinary search accepts the first exact match. Each four-byte
; record contains program and bank bytes. Bank FFh ends the list.
scan_bank:
        mov     bx,[esp+program_arg]
        sub     eax,eax
        mov     [esp+wanted_bank],ecx
scan_slot:
        movzx   eax,ax
        mov     edx,bank_table[eax*4]
        and     edx,edx
        jz      short advance_slot
        sub     ecx,ecx
        mov     edi,[edx]
        mov     dl,[edi+1]
        cmp     dl,0ffh
        je      short advance_slot
        mov_reg esi,edi
test_preset:
        movzx   edx,dl
        cmp     dx,[esp+wanted_bank]
        jne     short advance_preset
        movzx   edx,byte ptr [esi]
        cmp     dx,bx
        je      short select_preset
advance_preset:
        inc     ecx
        movzx   ecx,cx
        lea     esi,[edi+ecx*4]
        mov     dl,[edi+ecx*4+1]
        cmp     dl,0ffh
        jne     short test_preset
advance_slot:
        inc     eax
        ax_imm8 cmp,ax,64
        jl      short scan_slot
        cmp     word ptr [esp+wanted_bank],0
        jne     short try_bank_zero
        mov     eax,[esp+no_match]
        jmp     short program_done
        nop
        nop
        nop
select_preset:
        mov     edx,[esp+channel_offset]
        mov     word ptr _awe32MIDIChannel[edx+16],ax
        mov     word ptr _awe32MIDIChannel[edx],cx
        sub     eax,eax

; AX is zero for a match and one for a miss. The driver ignores it.
program_done:
        pop     ebx
        pop     esi
        pop     edi
        add     esp,20h
        ret     8
        nop
        nop
        nop

; The assembler emits the suffix immediately after the channel routines.
; Near calls back into the prefix or the archive use the distance at
; the program selector's original placement.
suffix_gap      equ program_address-AWE32PROGRAMCHANGE
write_word      equ AWE32REGW-suffix_gap
write_pair      equ AWE32REGDW-suffix_gap
pressure_update equ ___midieng_code+1204h-suffix_gap

        public  AWE32POLYKEYPRESSURE, AWE32CHANNELPRESSURE
        public  AWE32PITCHBEND, AWE32SYSEX, ___midieng_ecode

; Per-key pressure is ignored. Channel pressure is scaled in steps of 30.
AWE32POLYKEYPRESSURE:
        sub     eax,eax
        ret     12
        nop
        nop
        nop

AWE32CHANNELPRESSURE:
        push    ebp
        mov_reg ebp,esp
        mov     ax,[ebp+8]
        mov     ecx,30
        sub     edx,edx
        div     cx
        mov     dx,[ebp+12]
        and     dx,0fh
        movzx   edx,dx
        mov_reg ecx,edx
        shl     ecx,4
        sub     ecx,edx
        shl     ecx,1
        mov     word ptr _awe32MIDIChannel[ecx+10],ax
        mov     ax,word ptr _awe32MIDIChannel[ecx+8]
        mov_reg ecx,eax
        shl     ecx,4
        sub     cx,ax
        shl     ecx,1
        push    ecx
        push    edx
        call    pressure_update
        leave
        ret     8

; Compose the 14-bit pitch wheel value around its centre. The high byte
; of the configured range selects the bend depth, defaulting to two.
AWE32PITCHBEND:
        push    ebp
        mov_reg ebp,esp
        push    edi
        push    esi
        push    ebx
        movzx   ecx,byte ptr [ebp+8]
        shl     ecx,7
        movzx   eax,byte ptr [ebp+12]
        lea     edx,[eax+ecx-2000h]
        mov     di,[ebp+16]
        mov_reg eax,edi
        and     eax,0fh
        mov_reg ecx,eax
        shl     ecx,4
        sub     ecx,eax
        shl     ecx,1
        movzx   eax,word ptr _awe32MIDIChannel[ecx+12]
        shr     eax,8
        movzx   eax,al
        and     al,al
        jne     short have_range
        mov     al,2

; Multiply by 341 pitch units, then divide the signed product by 8192
; with truncation toward zero. Keep the low word for each voice.
have_range:
        movzx   esi,al
        lea     eax,[esi+esi*4]
        lea     eax,[esi+eax*4]
        lea     eax,[esi+eax*4]
        lea     eax,[esi+eax*4]
        movsx   esi,ax
        movsx   eax,dx
        imul    eax,esi
        mov_reg ebx,eax
        sar     ebx,12
        shr     ebx,19
        add     ebx,eax
        sar     ebx,13
        mov     word ptr _awe32MIDIChannel[ecx+14],bx

        sub     esi,esi
        mov     ax,_awe32NumG
        cmp     si,ax
        jae     short bend_done
bend_voice:
        movzx   ecx,si
        lea     ecx,[ecx+ecx*4]
        shl     ecx,2
        movzx   edx,word ptr _awe32GChannel[ecx]
        sar     edx,8
        cmp     dx,0ffh
        je      short bend_next
        and     dx,0fh
        cmp     dx,di
        jne     short bend_next
        movzx   ecx,word ptr _awe32GChannel[ecx+12]
        movsx   eax,bx
        add     eax,ecx
        cmp     eax,0ffffh
        jl      short bend_write
        mov     eax,0ffffh
bend_write:
        mov_reg ecx,esi
        or      ch,8
        push    ecx
        movzx   eax,ax
        push    eax
        call    write_word
        mov     ax,_awe32NumG
bend_next:
        inc     esi
        cmp     si,ax
        jb      short bend_voice
bend_done:
        sub     eax,eax
        pop     ebx
        pop     esi
        pop     edi
        leave
        ret     12
        nop
        nop
        nop

; The 38h System Exclusive pattern selects one of eight presets.
; Each 16-byte record supplies three words and two dwords.
chorus_table    equ midi_data+300h
set_chorus:
        push    ebp
        mov_reg ebp,esp
        push    esi
        mov     ax,[ebp+8]
        ax_imm8 cmp,ax,8
        jb      short chorus_preset
        mov     ax,1
        jmp     short chorus_done
chorus_preset:
        push    3409h
        movzx   esi,ax
        shl     esi,4
        mov     ax,word ptr chorus_table[esi]
        push    eax
        call    write_word
        push    340ch
        mov     ax,word ptr chorus_table[esi+2]
        push    eax
        call    write_word
        push    3603h
        mov     ax,word ptr chorus_table[esi+4]
        push    eax
        call    write_word
        push    1409h
        push    dword ptr chorus_table[esi+8]
        call    write_pair
        push    140ah
        push    dword ptr chorus_table[esi+12]
        call    write_pair
        push    140dh
        push    8000h
        call    write_pair
        push    140eh
        push    0
        call    write_pair
        sub     eax,eax
chorus_done:
        pop     esi
        leave
        ret     4
        nop
        nop

; The 30h pattern uses 28 register selectors followed by eight rows
; of 28 words. Each selector combines a bank index and a voice.
reverb_select   equ midi_data+380h
reverb_table    equ midi_data+39ch
set_reverb:
        push    ebp
        mov_reg ebp,esp
        sub     esp,8
        push    edi
        push    esi
        mov     ax,[ebp+8]
        ax_imm8 cmp,ax,8
        jb      short reverb_preset
        mov     ax,1
        jmp     short reverb_done
reverb_preset:
        mov     word ptr [ebp-8],2400h
        mov     word ptr [ebp-6],2600h
        mov     word ptr [ebp-4],3400h
        mov     word ptr [ebp-2],3600h
        movzx   eax,ax
        mov_reg edi,eax
        shl     edi,3
        sub     edi,eax
        shl     edi,3
        sub     esi,esi
reverb_register:
        mov_reg edx,esi
        movsx   edx,dx
        mov     al,byte ptr reverb_select[edx]
        mov_reg ecx,eax
        shr     cl,5
        movzx   ecx,cl
        lea     ecx,[ebp+ecx*2]
        ax_imm8 and,ax,1fh
        or      ax,[ecx-8]
        push    eax
        lea     eax,[edi+edx*2]
        mov     ax,word ptr reverb_table[eax]
        push    eax
        call    write_word
        inc     esi
        cmp     si,28
        jl      short reverb_register
        sub     eax,eax
reverb_done:
        pop     esi
        pop     edi
        leave
        ret     4
        nop
        nop

; Two 24-byte entries hold a message pattern, argument offset and
; callback. FEh consumes one arbitrary byte. FFh dispatches the match.
sysex_table     equ midi_data+55ch
AWE32SYSEX:
        push    ebp
        mov_reg ebp,esp
        sub     esp,4
        push    edi
        push    esi
        push    ebx
        mov     ax,[ebp+8]
        mov     esi,[ebp+12]
        mov     dword ptr [ebp-4],0
        jmp     short sysex_pattern
        nop
        nop
        nop
sysex_advance:
        mov     [ebp-4],ecx
sysex_pattern:
        movzx   ecx,word ptr [ebp-4]
        lea     ecx,[ecx+ecx*2]
        shl     ecx,3
        lea     edx,sysex_table[ecx]
        sub     edi,edi
        cmp     di,ax
        jae     short sysex_next
sysex_compare:
        mov     bl,[edx]
        cmp     bl,0feh
        je      short sysex_wildcard
        cmp     bl,0ffh
        je      short sysex_apply
        movzx   edi,di
        cmp     bl,[esi+edi]
        jne     short sysex_next
sysex_wildcard:
        inc     edi
        inc     edx
        cmp     di,ax
        jb      short sysex_compare
sysex_next:
        mov     cx,[ebp-4]
        inc     ecx
        cmp     cx,2
        jl      short sysex_advance
        mov     ax,1
        jmp     short sysex_done
        nop
        nop
sysex_apply:
        movzx   eax,word ptr sysex_table[ecx+16]
        movzx   eax,byte ptr [esi+eax]
        push    eax
        call    dword ptr sysex_table[ecx+20]
sysex_done:
        pop     ebx
        pop     esi
        pop     edi
        leave
        ret     12
        nop
        nop
        nop

___midieng_ecode:
        nosmart
        lea     eax,midi_data+58ch
        smart
        ret
        nop
        end
