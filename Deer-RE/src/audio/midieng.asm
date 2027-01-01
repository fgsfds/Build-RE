; Creative AWE32 channel setup, register I/O, voice allocation,
; SoundFont playback and MIDI events from AUDIO_WF.LIB member midieng.c.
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

; MIDI channels occupy 30 bytes, hardware voices 20. Preserve High C's
; original index arithmetic and the independent caller-selected registers.
channel_index macro target,index
        mov_reg target,index
        shl     target,4
        sub     target,index
        shl     target,1
        endm

voice_index macro target,index
        lea     target,[index+index*4]
        shl     target,2
        endm

velocity_curve   equ midi_data+180h
volume_curve     equ midi_data+200h
expression_curve equ midi_data+280h

        public  ___midieng_code, AWE32INITMIDI

; Return the address of the original MIDIENG data segment.
        nosmart
___midieng_code:
        lea     eax,midi_data
        smart
        ret
        nop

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
        channel_index eax,ecx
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
        voice_index ecx,ecx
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

; Walk the packed preset and instrument lists for one note. Each table
; has an extra boundary entry. Generator records occupy three bytes in
; the bank and expand to two words in the shared scratch area.
bank_table      equ _awe32Scratch+124h
generator_id    equ _awe32Scratch+224h
generator_value equ _awe32Scratch+226h
font_defaults   equ midi_data+4
gen_instrument  equ 41
gen_key_range   equ 43
gen_vel_range   equ 44
gen_key         equ 46
gen_velocity    equ 47
gen_sample      equ 53

; Local offsets in the resolver's stack frame.
gen_type        equ 04h
gen_count       equ 08h
have_sample     equ 0ch
sample_number   equ 10h
inst_gen        equ 14h
note_key        equ 18h
bank_record     equ 1ch
note_velocity   equ 20h
bank_index      equ 24h
zone_count      equ 28h
inst_gen_end    equ 2ch
preset_match    equ 30h
layer_count     equ 34h
zone_base       equ 38h
inst_zone       equ 3ch
inst_zone_end   equ 40h
preset_gen      equ 44h
preset_gen_end  equ 48h
preset_base     equ 4ch
preset_zone     equ 50h
preset_zone_end equ 54h

; Range endpoints are inclusive. A failed test skips the rest of
; this zone's generators. The low endpoint is in AL, the high in AH.
preset_range macro kind,argument
        local   outside,matched,skip
        cmp     dl,kind
        jne     short skip
        movzx   ebx,ax
        sar     ebx,8
        movzx   edi,al
        cmp     [ebp-argument],di
        jb      short outside
        cmp     [ebp-argument],bx
        ja      short outside
        mov     ebx,1
        jmp     short matched
        nop
outside:
        sub     ebx,ebx
matched:
        and     bl,bl
        jz      reject_preset
skip:
        endm

instrument_range macro kind,argument,padding
        local   outside,matched,skip
        cmp     byte ptr [ebp-gen_type],kind
        jne     short skip
        movzx   ebx,ax
        sar     ebx,8
        movzx   ecx,al
        cmp     argument,cx
        jb      short outside
        cmp     argument,bx
        ja      short outside
        mov     ecx,1
        jmp     short matched
        rept    padding
        nop
        endm
outside:
        sub     ecx,ecx
matched:
        and     cl,cl
        jz      reject_instrument
skip:
        endm

resolve_layers:
        push    ebp
        mov_reg ebp,esp
        sub     esp,54h
        push    edi
        push    esi
        push    ebx
        movzx   edx,word ptr [ebp+8]
        mov     esi,bank_table[edx*4]
        and     esi,esi
        jnz     short read_preset
        sub     eax,eax
        jmp     layers_done
        nop
read_preset:
        sub     eax,eax
        mov     edi,[esi]
        movzx   ecx,word ptr [ebp+12]
        mov     bx,[edi+ecx*4+2]
        mov     di,[edi+ecx*4+6]
        cmp     bx,di
        jae     layers_done
        mov     cx,[ebp+16]
        mov     [ebp-note_key],ecx
        mov     cx,[ebp+20]
        mov     [ebp-note_velocity],ecx
        sub     ecx,ecx
        mov     [ebp-preset_zone],ebx
        mov     [ebp-layer_count],eax
        mov     [ebp-preset_zone_end],edi
        jmp     short read_zone
        nop
        nop
reload_preset:
        mov     esi,bank_table[edx*4]
        mov     [ebp-preset_zone],edi
        mov     [ebp-layer_count],eax
read_zone:
        mov     ebx,[esi+4]
        movzx   eax,word ptr [ebp-preset_zone]
        mov     di,[ebx+eax*2]
        mov     ax,[ebx+eax*2+2]
        cmp     di,ax
        jae     empty_preset
        mov     [ebp-preset_gen],edi
        mov     dword ptr [ebp-preset_match],0
        mov     edi,[ebp-layer_count]
        mov     [ebp-zone_count],edi
        mov     [ebp-bank_index],edx
        mov     [ebp-preset_base],ecx
        mov     [ebp-preset_gen_end],eax
        jmp     short read_generator
        nop
        nop
        nop
reload_generator:
        mov     esi,[ebp-bank_index]
        mov     esi,bank_table[esi*4]
        mov     [ebp-preset_gen],edi
        mov     [ebp-preset_match],edx
        mov     [ebp-zone_count],eax
read_generator:
        mov     edi,[esi+8]
        movzx   eax,word ptr [ebp-preset_gen]
        lea     eax,[eax+eax*2]
        movzx   edx,byte ptr [edi+eax]
        mov     ax,[edi+eax+1]
        preset_range gen_key_range,note_key
        preset_range gen_vel_range,note_velocity
        movsx   ecx,cx
        mov     word ptr generator_id[ecx*4],dx
        mov     word ptr generator_value[ecx*4],ax
        inc     ecx
        mov     [ebp-gen_count],ecx
        mov_reg ecx,esi
        mov     esi,[ebp-preset_match]
        mov     [ebp-have_sample],esi
        mov     esi,[ebp-zone_count]
        mov     edi,[ebp-note_key]
        jmp     short test_instrument
        nop
        nop
        nop
nested_instrument:
        mov     [ebp-note_velocity],edx
        mov     ecx,[ebp-bank_record]
        mov     edx,[ebp-gen_type]
test_instrument:
        cmp     byte ptr [ebp-have_sample],0
        jne     accepted_preset
        cmp     dl,gen_instrument
        jne     save_generator

; The instrument number indexes a second set of zone boundaries.
        mov     edx,[ecx+12]
        movsx   ebx,ax
        mov     ax,[edx+ebx*2]
        mov     bx,[edx+ebx*2+2]
        cmp     ax,bx
        jae     empty_instrument
        mov     edx,[ebp-gen_count]
        mov     [ebp-zone_base],edx
        mov     [ebp-inst_zone],eax
        mov     [ebp-inst_zone_end],ebx
        jmp     short read_instrument
        nop
        nop
reload_instrument:
        mov     ecx,[ebp-bank_index]
        mov     ecx,bank_table[ecx*4]
        mov     [ebp-zone_base],eax
        mov     [ebp-inst_zone],ebx
        mov     [ebp-have_sample],edx
read_instrument:
        mov     edx,[ecx+16]
        movzx   eax,word ptr [ebp-inst_zone]
        mov     bx,[edx+eax*2]
        mov     ax,[edx+eax*2+2]
        cmp     bx,ax
        jae     empty_zone
        mov     edx,[ebp-zone_base]
        mov     [ebp-gen_count],edx
        mov     [ebp-inst_gen],ebx
        mov     edx,[ebp-note_velocity]
        mov     [ebp-inst_gen_end],eax
        mov     [ebp-bank_record],ecx
        jmp     short read_inst_gen
advance_inst_gen:
        mov     [ebp-gen_count],eax
        mov     [ebp-inst_gen],ecx
read_inst_gen:
        mov     eax,[ebp-bank_record]
        mov     ecx,[eax+20]
        movzx   eax,word ptr [ebp-inst_gen]
        lea     ebx,[eax+eax*2]
        movzx   eax,byte ptr [ecx+ebx]
        mov     [ebp-gen_type],eax
        mov     ax,[ecx+ebx+1]
        cmp     byte ptr [ebp-gen_type],gen_instrument
        je      nested_instrument
        cmp     byte ptr [ebp-gen_type],gen_sample
        je      create_layer
        instrument_range gen_key_range,di,1
        instrument_range gen_vel_range,dx,2
        movsx   ebx,word ptr [ebp-gen_count]
        mov     ecx,[ebp-gen_type]
        mov     word ptr generator_id[ebx*4],cx
        mov     word ptr generator_value[ebx*4],ax
        mov     ax,[ebp-gen_count]
        inc     eax
        mov     cx,[ebp-inst_gen]
        inc     ecx
        cmp     cx,[ebp-inst_gen_end]
        jb      advance_inst_gen
        mov     [ebp-note_velocity],edx
        jmp     zone_finished
        nop
        nop
        nop

; A sample begins a new 124-byte record. Apply key and velocity first,
; then replay the collected generator values in their original order.
create_layer:
        mov     [ebp-sample_number],eax
        mov     [ebp-note_velocity],edx
        mov_reg ecx,esi
        movsx   ecx,cx
        mov_reg eax,ecx
        shl     eax,5
        sub     eax,ecx
        shl     eax,2
        push    esi
        push    edi
        lea     edi,_awe32SFont[eax]
        nosmart
        lea     esi,font_defaults
        smart
        cld
        mov     ecx,31
        rep     movsd
        pop     edi
        movzx   eax,di
        pop     esi
        push    eax
        push    gen_key
        push    esi
        call    update_parameter
        movzx   eax,word ptr [ebp-note_velocity]
        push    eax
        push    gen_velocity
        push    esi
        call    update_parameter
        sub     ebx,ebx
        cmp     bx,[ebp-gen_count]
        jge     short apply_sample
apply_generator:
        movsx   ecx,bx
        movsx   eax,word ptr generator_value[ecx*4]
        push    eax
        mov     ax,word ptr generator_id[ecx*4]
        push    eax
        push    esi
        call    update_parameter
        inc     ebx
        cmp     bx,[ebp-gen_count]
        jl      short apply_generator

; Add the sample start, end and loop points. Each call reloads the bank.
sample_point macro index
        mov     eax,[ebp-bank_index]
        mov     eax,bank_table[eax*4]
        mov     eax,[eax+24]
        if      index eq 0
        movsx   ebx,word ptr [ebp-sample_number]
        shl     ebx,4
        endif
        push    dword ptr [eax+ebx+index*4]
        push    index
        push    esi
        call    update_parameter
        endm
apply_sample:
        sample_point 0
        sample_point 1
        sample_point 2
        sample_point 3
        mov     ecx,_awe32Scratch[118h]
        and     ecx,ecx
        jz      short count_layer
        mov_reg eax,esi
        or      ah,80h
        push    eax
        call    ecx
count_layer:
        inc     si
        cmp     si,4
        je      full_layers
        mov     eax,[ebp-zone_base]
        mov     edx,1
        jmp     short next_inst_zone
        nop
        nop
empty_zone:
        mov     eax,[ebp-zone_base]
        jmp     short zone_finished
        nop
        nop
        nop
reject_instrument:
        mov     [ebp-note_velocity],edx
        mov     eax,[ebp-gen_count]
zone_finished:
        mov     edx,[ebp-have_sample]
next_inst_zone:
        mov     bx,[ebp-inst_zone]
        inc     ebx
        cmp     bx,[ebp-inst_zone_end]
        jb      reload_instrument
        mov     [ebp-note_key],edi
        jmp     short restore_preset
        nop
        nop
        nop
empty_instrument:
        mov     [ebp-note_key],edi
        mov     edx,[ebp-have_sample]
restore_preset:
        mov     ecx,[ebp-preset_base]
        jmp     short next_generator
        nop
save_generator:
        mov     [ebp-note_key],edi
        mov     ecx,[ebp-gen_count]
        mov     edx,[ebp-have_sample]
next_generator:
        mov_reg eax,esi
        mov     di,[ebp-preset_gen]
        inc     edi
        cmp     di,[ebp-preset_gen_end]
        jb      reload_generator
        mov     edx,[ebp-bank_index]
        jmp     short next_preset
        nop
empty_preset:
        mov     eax,[ebp-layer_count]
        jmp     short next_preset
        nop
        nop
        nop
reject_preset:
        mov     edx,[ebp-bank_index]
        mov     eax,[ebp-zone_count]
        jmp     short next_preset
accepted_preset:
        mov     [ebp-note_key],edi
        mov     edx,[ebp-bank_index]
        mov     ecx,[ebp-gen_count]
        mov_reg eax,esi
next_preset:
        mov     di,[ebp-preset_zone]
        inc     edi
        cmp     di,[ebp-preset_zone_end]
        jb      reload_preset
layers_done:
        return_to_caller 16
        nop
        nop
        nop
full_layers:
        mov_reg eax,esi
        jmp     short layers_done

; High C selects the same MOV direction for the word registers.
mov_word macro dest,source
        db      66h
        mov_reg e&dest,e&source
        endm

; Split signed cents into whole octaves and a nonnegative remainder.
; Clamp positive octaves to one, then scale the fraction to 12 bits.
pitch_from_cents:
        push    edi
        push    esi
        sub     ecx,ecx
        mov     di,[esp+12]
        and     di,di
        jl      short pitch_negative
        mov     si,1200
        mov_word ax,di
        cwd
        idiv    si
        mov_reg ecx,eax
        mov_reg eax,edi
        jmp     short pitch_fraction
pitch_negative:
        and     di,di
        jge     short pitch_zero
        mov_reg eax,edi
pitch_octave:
        dec     ecx
        add     ax,1200
        and     ax,ax
        jge     short pitch_adjusted
        dec     ecx
        add     ax,1200
        and     ax,ax
        jge     short pitch_adjusted
        dec     ecx
        add     ax,1200
        and     ax,ax
        jl      short pitch_octave
pitch_adjusted:
        mov     si,1200
        jmp     short pitch_fraction
        nop
pitch_zero:
        mov     si,1200
        mov_reg eax,edi
pitch_fraction:
        cwd
        idiv    si
        cmp     cx,1
        jle     short pitch_in_range
        mov     cx,1
pitch_in_range:
        movsx   eax,dx
        shl     eax,12
        mov     esi,1200
        cdq
        idiv    esi
        shl     ecx,12
        add     cx,0e000h
        or      cx,ax
        movzx   eax,cx
        pop     esi
        pop     edi
        ret     4
        nop
        nop

; Resolve at most four layers, reserve all voices, then program the
; hardware in layer order. Keep the full channel number for the tag
; and its low four bits for the channel record.
loop_limit      equ 04h
release_command equ 08h
velocity_loss   equ 0ch
voice_id        equ 10h
event_key       equ 14h
event_channel   equ 18h
pitch_delta     equ 1ch
bent_pitch      equ 20h
midi_index      equ 24h
midi_record     equ 28h
loop_origin     equ 2ch
pitch_command   equ 30h
sample_origin   equ 34h
layer_number    equ 38h
voice_tag       equ 3ch
layer_limit     equ 40h
voice_list      equ 44h
decay_curve     equ midi_data+80h

start_note:
        push    ebp
        mov_reg ebp,esp
        sub     esp,44h
        push    edi
        push    esi
        push    ebx
        mov     ax,[ebp+8]
        mov     [ebp-event_channel],eax
        and     eax,15
        mov     [ebp-midi_index],eax
        channel_index ecx,eax
        lea     eax,_awe32MIDIChannel[ecx]
        mov     [ebp-midi_record],eax
        mov     ax,[ebp+16]
        push    eax
        mov     ax,[ebp+12]
        mov     [ebp-event_key],eax
        push    eax
        mov     ax,word ptr _awe32MIDIChannel[ecx]
        push    eax
        mov     ax,word ptr _awe32MIDIChannel[ecx+16]
        push    eax
        call    resolve_layers
        and     ax,ax
        jnz     short reserve_layers
        mov     ax,1
        jmp     attack_done
reserve_layers:
        sub     esi,esi
        cmp     si,ax
        jge     short check_layers
        mov     di,0ffh
        mov_reg ebx,eax
reserve_voice:
        push    edi
        push    0feh
        push    0
        call    ___awe32AllocGChannel
        mov_reg ecx,esi
        movsx   ecx,cx
        mov     [ebp+ecx-voice_list],al
        inc     esi
        cmp     si,bx
        jl      short reserve_voice
        mov_reg eax,ebx
check_layers:
        sub     edx,edx
        cmp     dx,ax
        jge     layers_ready
        mov     cx,[ebp-event_channel]
        shl     ecx,8
        or      cx,[ebp-event_key]
        mov     [ebp-voice_tag],ecx
        mov     [ebp-layer_number],edx
        mov     [ebp-layer_limit],eax
        jmp     short load_layer
advance_layer:
        mov     [ebp-layer_number],eax
load_layer:
        movsx   eax,word ptr [ebp-layer_number]
        mov     cl,[ebp+eax-voice_list]
        movzx   ecx,cl
        mov     [ebp-voice_id],ecx
        movzx   ecx,cl
        voice_index ecx,ecx
        lea     edi,_awe32GChannel[ecx]
        mov_reg ebx,eax
        shl     ebx,5
        sub     ebx,eax
        shl     ebx,2
        lea     esi,_awe32SFont[ebx]
        mov     ax,[ebp-voice_id]
        or      ah,8
        mov     [ebp-pitch_command],eax
        push    eax
        push    0e000h
        call    AWE32REGW

; Percussion uses the shortest delay for a maximum attack rate.
; Melodic instruments scale the filter cutoff by velocity.
        cmp     byte ptr [ebp-midi_index],9
        jne     short melodic_layer
        cmp     word ptr _awe32SFont[ebx+3ch],127
        jne     short drum_attack
        mov     word ptr _awe32SFont[ebx+3ah],0b7ffh
drum_attack:
        cmp     word ptr [esi+4ch],127
        jne     short layer_pitch
        mov     word ptr [esi+4ah],0b7ffh
        jmp     short layer_pitch
        nop
        nop
        nop
melodic_layer:
        cmp     word ptr _awe32SFont[ebx+4ch],125
        jge     short layer_pitch
        mov     ax,word ptr _awe32SFont[ebx+66h]
        ax_imm8 cmp,ax,70
        jae     short cutoff_velocity
        mov     ax,70
cutoff_velocity:
        movsx   ecx,word ptr [esi+18h]
        cwde
        imul    eax,ecx
        add     eax,64
        mov     ecx,127
        cdq
        idiv    ecx
        mov     [esi+18h],ax

; Form the pitch in cents from the key and coarse and fine tuning.
; The half-scale path rounds a negative value toward zero.
layer_pitch:
        movsx   eax,word ptr [esi+64h]
        movsx   ecx,word ptr [esi+6eh]
        add     ecx,eax
        lea     edx,[ecx+ecx*2]
        lea     edx,[ecx+edx*8]
        mov     cx,[esi+70h]
        lea     edx,[ecx+edx*4]
        sub     dx,[esi+76h]
        cmp     word ptr [esi+78h],1
        jne     short full_scale
        mov_reg ecx,edx
        shr     cx,15
        add     cx,dx
        sar     cx,1
        mov     [ebp-pitch_delta],ecx
        jmp     short scale_envelope
        nop
        nop
        nop
full_scale:
        mov     [ebp-pitch_delta],edx
scale_envelope:
        movzx   ecx,word ptr [esi+50h]
        mov     dx,[esi+4eh]
        cmp     byte ptr [ebp-midi_index],9
        je      short convert_hold
        add     eax,-60
        movsx   ebx,word ptr [esi+56h]
        imul    ebx,eax
        sub     dx,bx
        mov     [esi+4eh],dx
        and     dx,dx
        jge     short scale_decay
        mov     word ptr [esi+4eh],0
        sub     edx,edx
scale_decay:
        movsx   ebx,word ptr [esi+58h]
        imul    ebx,eax
        sub     ecx,ebx
        and     ecx,ecx
        jge     short limit_decay
        sub     ecx,ecx
limit_decay:
        cmp     ecx,0ffffh
        jle     short convert_hold
        mov     ecx,0ffffh

; Convert hold time to register units. Take the first entry in the
; descending decay table strictly below the scaled decay time.
convert_hold:
        movsx   eax,dx
        mov     ebx,92
        cdq
        idiv    ebx
        mov     ebx,127
        sub     bx,ax
        mov     [esi+4eh],bx
        mov     dx,63
        sub     eax,eax
find_decay:
        cwde
        cmp     cx,word ptr decay_curve[eax*2]
        ja      short save_decay
        inc     eax
        cwde
        cmp     cx,word ptr decay_curve[eax*2]
        ja      short save_decay
        inc     eax
        dec     dx
        jnz     short find_decay
        cwde
        cmp     cx,word ptr decay_curve[eax*2]
        jbe     short last_decay
save_decay:
        mov     [esi+50h],ax
        jmp     short sample_loop
        nop
        nop
        nop
last_decay:
        inc     eax
        cwde
        cmp     cx,word ptr decay_curve[eax*2]
        ja      short save_decay
        mov     word ptr [esi+50h],127

; A looped sample can release into its tail when ten words remain.
; Otherwise NOTE OFF leaves its loop addresses alone.
sample_loop:
        mov     eax,[esi]
        add     eax,-46
        mov     [ebp-sample_origin],eax
        movsx   eax,word ptr [esi+74h]
        test    al,1
        jz      short one_shot
        mov     edx,[esi+8]
        mov     ecx,[esi+12]
        lea     eax,[ecx+1]
        mov     [ebp-loop_limit],eax
        mov     eax,[esi+4]
        mov_reg ebx,eax
        sub     ebx,ecx
        cmp     ebx,10
        jge     short release_tail
        mov     dword ptr [edi+16],0
        mov     [ebp-loop_origin],edx
        jmp     short tune_sample
        nop
        nop
release_tail:
        add     eax,4
        mov     [edi+16],eax
        mov     [ebp-loop_origin],edx
        jmp     short tune_sample
        nop
one_shot:
        mov     dword ptr [edi+16],0
        mov     eax,[esi+4]
        lea     ecx,[eax+4]
        add     eax,8
        mov     [ebp-loop_limit],eax
        mov     [ebp-loop_origin],ecx
tune_sample:
        mov     ax,[esi+16]
        add     ax,[ebp-pitch_delta]
        push    eax
        call    pitch_from_cents
        mov     [edi+12],ax

; Keep the unbent pitch and both envelope releases in the voice.
        mov     edx,[ebp-midi_record]
        mov     cx,[edx+18]
        mov     [edi+2],cl
        mov     ecx,[ebp-midi_record]
        mov     cx,[ecx]
        mov     [edi+3],cl
        mov     cx,[esi+68h]
        mov     [edi+6],cx
        mov     cx,[esi+66h]
        mov     [edi+4],cx
        mov     cx,[esi+12h]
        mov     [edi+14],cx
        mov     cx,[esi+54h]
        mov     [edi+8],cx
        mov     cx,[esi+44h]
        mov     [edi+10],cx
        mov     ecx,[ebp-midi_record]
        mov     cx,[ecx+14]
        and     cx,cx
        jz      short use_pitch
        movsx   ecx,cx
        movzx   edx,ax
        add     edx,ecx
        cmp     edx,0ffffh
        jle     short add_bend
        mov     dword ptr [ebp-bent_pitch],0ffffh
        jmp     short layer_volume
add_bend:
        add     ax,cx
use_pitch:
        mov     [ebp-bent_pitch],eax

; Apply the same attenuation curves as a later volume controller.
layer_volume:
        movzx   eax,byte ptr [esi+66h]
        mov     al,byte ptr velocity_curve[eax]
        movzx   eax,al
        mov     [ebp-velocity_loss],eax
        mov     ecx,[ebp-midi_record]
        movzx   edx,byte ptr [ecx+7]
        movsx   ebx,word ptr [esi+68h]
        mov     ecx,127
        sub     ecx,ebx
        lea     ebx,[ecx+ecx*2]
        mov_reg ecx,ebx
        sar     ecx,2
        shr     ecx,29
        add     ecx,ebx
        sar     ecx,3
        movzx   eax,al
        movzx   edx,byte ptr volume_curve[edx]
        add     ax,dx
        add     ax,cx
        movzx   eax,ax
        shl     eax,3
        mov     ebx,3
        cdq
        idiv    ebx
        mov_reg ebx,eax
        cmp     bx,255
        jae     short mute_layer
        cmp     byte ptr [ebp-velocity_loss],50
        jae     short mute_layer
        cmp     cx,47
        jb      short layer_expression
mute_layer:
        mov     bx,255
        jmp     short program_voice
        nop
        nop
        nop
layer_expression:
        mov     eax,[ebp-midi_record]
        movzx   edx,byte ptr [eax+6]
        mov     eax,255
        movzx   ecx,bx
        sub     eax,ecx
        movzx   ecx,byte ptr expression_curve[edx]
        imul    eax,ecx
        mov     ecx,127
        cdq
        idiv    ecx
        add     bx,ax

; The high byte selects the register. Pack two parameters when the
; hardware shares one word between the two SoundFont fields.
voice_command macro command
        mov     ax,[ebp-voice_id]
        or      ah,command
        push    eax
        endm

voice_word macro command,position
        voice_command command
        mov     ax,[esi+position]
        push    eax
        call    AWE32REGW
        endm

voice_pair macro command,high_part,low_part
        voice_command command
        mov     ax,[esi+high_part]
        shl     eax,8
        or      ax,[esi+low_part]
        movzx   eax,ax
        push    eax
        call    AWE32REGW
        endm

voice_address macro command
        mov     cx,[ebp-voice_id]
        or      ch,command
        push    ecx
        push    eax
        call    AWE32REGDW
        endm

; Set envelopes, pitch, filter, LFOs and vibrato before starting playback.
program_voice:
        mov     ax,[ebp-voice_id]
        or      ah,54h
        mov     [ebp-release_command],eax
        push    eax
        push    80h
        call    AWE32REGW
        voice_command 30h
        push    0ffffh
        call    AWE32REGDW
        voice_word 44h,4ah
        voice_command 46h
        mov     ax,[esi+4eh]
        shl     eax,8
        or      ax,[esi+4ch]
        and     eax,7f7fh
        push    eax
        call    AWE32REGW
        voice_word 64h,3ah
        voice_pair 66h,3eh,3ch
        voice_pair 74h,42h,40h
        push    dword ptr [ebp-pitch_command]
        push    dword ptr [ebp-bent_pitch]
        call    AWE32REGW
        voice_command 18h
        mov     ax,[esi+18h]
        shl     eax,8
        or      ax,bx
        movzx   eax,ax
        push    eax
        call    AWE32REGW
        voice_word 56h,32h
        voice_word 76h,36h
        voice_pair 28h,16h,1eh
        movsx   eax,word ptr [esi+12h]
        mov     edx,[ebp-midi_record]
        movsx   ecx,word ptr [edx+8]
        add     ecx,eax
        movsx   eax,word ptr [edx+10]
        add     eax,ecx
        cmp     eax,127
        jle     short layer_vibrato
        mov     eax,127
layer_vibrato:
        mov     cx,[ebp-voice_id]
        or      ch,38h
        push    ecx
        shl     eax,8
        or      ax,[esi+1ch]
        movzx   eax,ax
        push    eax
        call    AWE32REGW
        voice_pair 48h,22h,34h
        voice_pair 58h,14h,38h

; Combine the channel and layer effect sends. The original read
; supplies saved flags when the reverb field is replaced.
        mov     bx,[ebp-voice_id]
        or      bh,10h
        push    ebx
        call    AWE32REGRDW
        and     ah,0
        mov     ecx,[ebp-midi_record]
        movzx   ecx,byte ptr [ecx+3]
        add     cx,[esi+28h]
        cmp     cx,255
        jbe     short layer_reverb
        mov     cx,255
layer_reverb:
        push    ebx
        movzx   ecx,cx
        shl     ecx,8
        or      ecx,eax
        push    ecx
        call    AWE32REGDW
        movsx   ecx,word ptr [esi+2ah]
        shl     ecx,1
        mov     eax,126
        sub     eax,ecx
        mov     ecx,[ebp-midi_record]
        movzx   ecx,byte ptr [ecx+5]
        add     eax,ecx
        cmp     eax,255
        jle     short limit_pan
        mov     eax,255
limit_pan:
        and     eax,eax
        jge     short layer_pan
        sub     eax,eax
layer_pan:
        shl     eax,24
        or      eax,[ebp-loop_origin]
        voice_address 60h
        mov     eax,[ebp-midi_record]
        movzx   eax,byte ptr [eax+4]
        add     ax,[esi+26h]
        cmp     ax,255
        jbe     short layer_chorus
        mov     ax,255
layer_chorus:
        movzx   eax,ax
        shl     eax,24
        or      eax,[ebp-loop_limit]
        voice_address 70h
        movsx   eax,word ptr [esi+1ah]
        shl     eax,28
        or      eax,[ebp-sample_origin]
        voice_address 4
        push    dword ptr [ebp-release_command]
        mov     ax,[esi+52h]
        shl     eax,8
        or      ax,[esi+50h]
        movzx   eax,ax
        push    eax
        call    AWE32REGW

; Publish the channel and key tag only after the final register write.
        mov     eax,[ebp-voice_tag]
        mov     [edi],ax
        mov     ax,[ebp-layer_number]
        inc     eax
        cmp     ax,[ebp-layer_limit]
        jl      advance_layer
layers_ready:
        sub     eax,eax
attack_done:
        return_to_caller 12

; NOTE OFF compares a 12-bit channel/key tag, ignoring the high flags.
; With sustain down, mark the key released but keep the voice allocated.
        public  AWE32NOTEOFF, AWE32NOTEON
AWE32NOTEOFF:
        push    ebp
        mov_reg ebp,esp
        sub     esp,8
        push    edi
        push    esi
        push    ebx
        movzx   eax,word ptr [ebp+16]
        mov_reg ecx,eax
        shl     ecx,8
        movzx   edx,word ptr [ebp+12]
        or      edx,ecx
        sub     esi,esi
        mov     cx,_awe32NumG
        cmp     si,cx
        jae     release_done
        mov     [ebp-4],eax
        mov     [ebp-8],edx
release_scan:
        movzx   eax,si
        voice_index edi,eax
        mov     ax,_awe32GChannel[edi]
        movzx   edx,ax
        sar     edx,8
        cmp     edx,0ffh
        je      release_next
        mov_reg edx,eax
        and     dx,0fffh
        cmp     dx,[ebp-8]
        jne     release_next
        mov     edx,[ebp-4]
        shl     edx,4
        sub     edx,[ebp-4]
        shl     edx,1
        cmp     _awe32MIDIChannel[edx+2],0
        jne     release_held

; End both envelopes. A nonzero end address redirects the loop to a
; four-sample interval. The original doubleword reader returns flags.
        mov     _awe32GChannel[edi],0ffffh
        mov_reg eax,esi
        or      ah,54h
        push    eax
        mov     ax,_awe32GChannel[edi+8]
        or      ah,80h
        push    eax
        call    AWE32REGW
        mov_reg eax,esi
        or      ah,74h
        push    eax
        mov     ax,_awe32GChannel[edi+10]
        or      ah,80h
        push    eax
        call    AWE32REGW
        cmp     dword ptr _awe32GChannel[edi+16],0
        je      short release_count
        mov_reg ebx,esi
        or      bh,70h
        push    ebx
        call    AWE32REGRDW
        push    ebx
        and     eax,0ff000000h
        mov     ecx,dword ptr _awe32GChannel[edi+16]
        add     ecx,4
        or      ecx,eax
        push    ecx
        call    AWE32REGDW
        mov_reg ebx,esi
        or      bh,60h
        push    ebx
        call    AWE32REGRDW
        push    ebx
        and     eax,0ff000000h
        or      eax,dword ptr _awe32GChannel[edi+16]
        push    eax
        call    AWE32REGDW
release_count:
        mov     cx,_awe32NumG
        jmp     short release_next
        nop
        nop
        nop
release_held:
        or      al,0ffh
        mov     _awe32GChannel[edi],ax
release_next:
        inc     esi
        cmp     si,cx
        jb      release_scan
release_done:
        sub     eax,eax
        return_to_caller 12

; Zero velocity means NOTE OFF. The private attack routine takes its
; three Pascal arguments in the opposite order from the public entry.
AWE32NOTEON:
        push    ebp
        mov_reg ebp,esp
        mov     dx,[ebp+8]
        mov     cx,[ebp+16]
        mov     ax,[ebp+12]
        and     dx,dx
        jnz     short attack_note
        push    ecx
        push    eax
        push    0
        call    AWE32NOTEOFF
        jmp     short note_done
        nop
attack_note:
        push    edx
        push    eax
        push    ecx
        call    start_note
note_done:
        leave
        ret     12

; Each private controller takes value first, channel second. Volume
; matches the entire high tag byte. The other controllers generally
; mask that byte to four bits after excluding unallocated voices.
set_volume:
        push    ebp
        mov_reg ebp,esp
        sub     esp,8
        push    edi
        push    esi
        push    ebx
        movzx   edx,word ptr [ebp+8]
        channel_index ecx,edx
        mov     bx,[ebp+12]
        mov     _awe32MIDIChannel[ecx+7],bl
        sub     esi,esi
        mov     ax,_awe32NumG
        cmp     si,ax
        jae     volume_done
        mov     [ebp-8],edx
        mov     [ebp-4],ecx
        mov     [ebp+12],bx
volume_scan:
        movzx   ecx,si
        voice_index edi,ecx
        movzx   ecx,_awe32GChannel[edi]
        sar     ecx,8
        cmp     ecx,[ebp-8]
        jne     volume_next
        movzx   eax,byte ptr _awe32GChannel[edi+4]
        mov     cl,byte ptr velocity_curve[eax]
        movzx   ecx,cl
        movzx   edx,byte ptr [ebp+12]

; Combine velocity and channel attenuation with 3/8 of the level
; deficit. Round the signed division toward zero, then scale by 8/3.
        movzx   edi,_awe32GChannel[edi+6]
        mov     eax,127
        sub     eax,edi
        lea     eax,[eax+eax*2]
        mov_reg edi,eax
        sar     edi,2
        shr     edi,29
        add     edi,eax
        sar     edi,3
        movzx   eax,cl
        movzx   edx,byte ptr volume_curve[edx]
        add     ax,dx
        add     ax,di
        movzx   eax,ax
        shl     eax,3
        mov     ebx,3
        cdq
        idiv    ebx
        mov_reg ebx,eax
        cmp     bx,255
        jae     short mute_voice
        cmp     cl,50
        jae     short mute_voice
        cmp     di,47
        jb      short apply_expression
mute_voice:
        mov     bx,255
        jmp     short write_volume
        nop
        nop
        nop
apply_expression:
        mov     eax,[ebp-4]
        movzx   ecx,_awe32MIDIChannel[eax+6]
        mov     eax,255
        movzx   edx,bx
        sub     eax,edx
        movzx   ecx,byte ptr expression_curve[ecx]
        imul    eax,ecx
        mov     ecx,127
        cdq
        idiv    ecx
        add     bx,ax
write_volume:
        mov_reg edi,esi
        or      di,1800h
        push    edi
        call    AWE32REGRW
        push    edi
        and     ax,0ff00h
        or      ax,bx
        push    eax
        call    AWE32REGW
        mov     ax,_awe32NumG
volume_next:
        inc     esi
        cmp     si,ax
        jb      volume_scan
volume_done:
        sub     eax,eax
        return_to_caller 8
        nop
        nop
        nop

; Releasing the pedal ends the volume envelope of each held note.
; The set path uses the full channel index. The clear path masks it.
set_sustain:
        push    ebp
        mov_reg ebp,esp
        push    edi
        push    esi
        push    ebx
        mov     si,[ebp+8]
        cmp     word ptr [ebp+12],64
        jae     pedal_down
        mov_reg ecx,esi
        and     ecx,15
        channel_index eax,ecx
        mov     _awe32MIDIChannel[eax+2],0
        sub     edi,edi
        mov     dx,_awe32NumG
        cmp     di,dx
        jae     short sustain_done
sustain_scan:
        movzx   eax,di
        voice_index ebx,eax
        mov     ax,_awe32GChannel[ebx]
        movzx   ecx,al
        movzx   eax,ax
        sar     eax,8
        cmp     cl,0ffh
        jne     short sustain_next
        cmp     ax,0ffh
        je      short sustain_next
        ax_imm8 and,ax,15
        cmp     ax,si
        jne     short sustain_next
        mov     _awe32GChannel[ebx],0ffffh
        mov_reg eax,edi
        or      ah,54h
        push    eax
        mov     ax,_awe32GChannel[ebx+8]
        or      ah,80h
        push    eax
        call    AWE32REGW
        mov     dx,_awe32NumG
sustain_next:
        inc     edi
        cmp     di,dx
        jb      short sustain_scan
sustain_done:
        sub     eax,eax
        return_to_caller 8
        nop
        nop
pedal_down:
        movzx   eax,si
        channel_index ecx,eax
        mov     _awe32MIDIChannel[ecx+2],1
        jmp     short sustain_done
        nop
        nop
        nop

; Modulation, channel pressure and per-voice vibrato share the high
; byte of the same register. Clamp only the upper end of the sum.
pressure_update:
        push    ebp
        mov_reg ebp,esp
        sub     esp,8
        push    edi
        push    esi
        push    ebx
        mov     ax,[ebp+12]
        mov     ecx,30
        sub     edx,edx
        div     cx
        mov     dx,[ebp+8]
        movzx   ecx,dx
        channel_index edi,ecx
        mov     word ptr _awe32MIDIChannel[edi+8],ax
        sub     esi,esi
        mov     cx,_awe32NumG
        cmp     si,cx
        jae     short pressure_done
        mov     [ebp-8],eax
        mov     [ebp+8],dx
        mov     [ebp-4],edi
pressure_scan:
        movzx   eax,si
        voice_index edx,eax
        movzx   eax,_awe32GChannel[edx]
        sar     eax,8
        cmp     ax,0ffh
        je      short pressure_next
        ax_imm8 and,ax,15
        cmp     ax,[ebp+8]
        jne     short pressure_next
        mov     eax,[ebp-4]
        movsx   eax,word ptr _awe32MIDIChannel[eax+10]
        movsx   ecx,word ptr [ebp-8]
        add     ecx,eax
        movsx   eax,_awe32GChannel[edx+14]
        add     eax,ecx
        ax_imm8 cmp,ax,127
        jle     short pressure_write
        mov     ax,127
pressure_write:
        mov_reg edi,eax
        shl     edi,8
        mov_reg ebx,esi
        or      bh,38h
        push    ebx
        call    AWE32REGRW
        push    ebx
        movzx   eax,al
        or      ax,di
        push    eax
        call    AWE32REGW
        mov     cx,_awe32NumG
pressure_next:
        inc     esi
        cmp     si,cx
        jb      short pressure_scan
pressure_done:
        sub     eax,eax
        return_to_caller 8
        nop

; Data entry uses two different encodings. Registered parameter zero
; selects pitch sensitivity with a byte per part. Nonregistered data
; uses a 14-bit value and delegates the update to the installed driver.
set_data_high:
        push    ebp
        mov_reg ebp,esp
        push    edi
        push    esi
        mov     di,[ebp+8]
        movzx   eax,di
        channel_index edx,eax
        mov     ax,word ptr _awe32MIDIChannel[edx+22]
        cmp     ax,100h
        jne     short high_mode
        cmp     word ptr _awe32MIDIChannel[edx+24],0
        jne     short high_missing
        movzx   ecx,_awe32MIDIChannel[edx+12]
        mov     word ptr _awe32MIDIChannel[edx+12],cx
        mov     ax,[ebp+12]
        shl     eax,8
        or      ax,cx
        mov     word ptr _awe32MIDIChannel[edx+12],ax
        sub     eax,eax
        jmp     short high_done
        nop
high_nrpn:
        mov     ecx,_awe32Scratch[118h]
        and     ecx,ecx
        jz      short high_missing
        mov     ax,word ptr _awe32MIDIChannel[edx+28]
        ax_imm8 and,ax,127
        mov     word ptr _awe32MIDIChannel[edx+28],ax
        mov     si,[ebp+12]
        shl     esi,7
        or      si,ax
        mov     word ptr _awe32MIDIChannel[edx+28],si
        push    edi
        call    ecx
        jmp     short high_done
        nop
        nop
high_mode:
        cmp     ax,200h
        je      short high_nrpn
high_missing:
        mov     ax,1
high_done:
        pop     esi
        pop     edi
        leave
        ret     8

set_data_low:
        push    ebp
        mov_reg ebp,esp
        push    esi
        mov     si,[ebp+8]
        movzx   eax,si
        channel_index ecx,eax
        mov     ax,word ptr _awe32MIDIChannel[ecx+22]
        cmp     ax,100h
        jne     short low_mode
        cmp     word ptr _awe32MIDIChannel[ecx+24],0
        jne     short low_missing
        mov     ax,word ptr _awe32MIDIChannel[ecx+12]
        and     ax,0ff00h
        mov     word ptr _awe32MIDIChannel[ecx+12],ax
        or      ax,[ebp+12]
        mov     word ptr _awe32MIDIChannel[ecx+12],ax
        sub     eax,eax
        jmp     short low_done
low_nrpn:
        mov     edx,_awe32Scratch[118h]
        and     edx,edx
        jz      short low_missing
        mov     ax,word ptr _awe32MIDIChannel[ecx+28]
        and     ax,0ff80h
        mov     word ptr _awe32MIDIChannel[ecx+28],ax
        or      ax,[ebp+12]
        mov     word ptr _awe32MIDIChannel[ecx+28],ax
        push    esi
        call    edx
        jmp     short low_done
low_mode:
        cmp     ax,200h
        je      short low_nrpn
low_missing:
        mov     ax,1
low_done:
        pop     esi
        leave
        ret     8
        nop

; Reset the controller fields and call the optional NRPN selector
; with value zero. Keep the current program and pressure.
reset_controllers:
        push    ebp
        mov_reg ebp,esp
        push    esi
        mov     si,[ebp+8]
        and     si,15
        movzx   eax,si
        channel_index edx,eax
        sub     eax,eax
        mov     _awe32MIDIChannel[edx+3],0
        mov     _awe32MIDIChannel[edx+4],0
        mov     _awe32MIDIChannel[edx+5],128
        mov     _awe32MIDIChannel[edx+6],127
        mov     _awe32MIDIChannel[edx+7],100
        mov     word ptr _awe32MIDIChannel[edx+8],ax
        mov     _awe32MIDIChannel[edx+2],0
        mov     word ptr _awe32MIDIChannel[edx+14],ax
        mov     word ptr _awe32MIDIChannel[edx+12],200h
        mov     cx,0ffffh
        mov     word ptr _awe32MIDIChannel[edx+24],cx
        mov     word ptr _awe32MIDIChannel[edx+26],cx
        mov     word ptr _awe32MIDIChannel[edx+18],ax
        mov     word ptr _awe32MIDIChannel[edx+20],cx
        mov     eax,_awe32Scratch[120h]
        and     eax,eax
        jz      short reset_done
        push    esi
        push    0
        call    eax
reset_done:
        sub     eax,eax
        pop     esi
        leave
        ret     8

; The all-notes-off controller frees matching voices unconditionally.
all_notes_off:
        push    ebp
        mov_reg ebp,esp
        push    edi
        push    esi
        sub     esi,esi
        mov     cx,_awe32NumG
        cmp     si,cx
        jae     short all_off_done
        mov     di,[ebp+8]
all_off_scan:
        movzx   eax,si
        voice_index edx,eax
        movzx   eax,_awe32GChannel[edx]
        sar     eax,8
        cmp     ax,0ffh
        je      short all_off_next
        ax_imm8 and,ax,15
        cmp     ax,di
        jne     short all_off_next
        mov     _awe32GChannel[edx],0ffffh
        mov_reg eax,esi
        or      ah,54h
        push    eax
        push    807fh
        call    AWE32REGW
        mov     cx,_awe32NumG
all_off_next:
        inc     esi
        cmp     si,cx
        jb      short all_off_scan
all_off_done:
        sub     eax,eax
        pop     esi
        pop     edi
        leave
        ret     8
        nop

controller_call macro routine
        mov     ax,[ebp+8]
        push    eax
        mov     ax,[ebp+16]
        push    eax
        call    routine
        endm

; Both effect sends use twice the integer quotient of 45*value/100.
effect_send macro position
        mov     cx,[ebp+8]
        lea     eax,[ecx+ecx*4]
        lea     eax,[ecx+eax*2]
        lea     eax,[ecx+eax*4]
        mov     ecx,100
        sub     edx,edx
        div     cx
        shl     eax,1
        movzx   edx,word ptr [ebp+16]
        channel_index ecx,edx
        mov     _awe32MIDIChannel[ecx+position],al
        endm

; High C handles controllers 38 and 64 directly and uses jump tables
; for ranges 0..11 and 91..123. Parameters 98 and 99 return the status
; from their callbacks. The other recognized controls return zero.
        public  AWE32CONTROLLER
AWE32CONTROLLER:
        push    ebp
        mov_reg ebp,esp
        mov     ax,[ebp+12]
        ax_imm8 cmp,ax,64
        ja      cc_upper
        je      cc_sustain
        ax_imm8 cmp,ax,38
        jne     cc_lower
        controller_call set_data_low
        jmp     cc_ok
        nop
        nop
        nop
cc_bank:
        mov     ax,[ebp+8]
        movzx   edx,word ptr [ebp+16]
        channel_index ecx,edx
        cmp     word ptr _awe32MIDIChannel[ecx+20],0ffffh
        jne     short cc_pending
        mov     word ptr _awe32MIDIChannel[ecx+18],ax
cc_pending:
        mov     word ptr _awe32MIDIChannel[ecx+20],ax
        jmp     cc_ok
        nop
cc_modulation:
        controller_call pressure_update
        jmp     cc_ok
cc_data:
        controller_call set_data_high
        jmp     cc_ok
cc_volume:
        controller_call set_volume
        jmp     cc_ok
cc_pan:
        movzx   eax,word ptr [ebp+8]
        shl     eax,1
        mov     edx,254
        sub     dl,al
        movzx   ecx,word ptr [ebp+16]
        channel_index eax,ecx
        mov     _awe32MIDIChannel[eax+5],dl
        jmp     cc_ok
        nop
        nop
        nop
cc_expression:
        mov     cx,[ebp+16]
        mov     ax,[ebp+8]
        movzx   ecx,cx
        channel_index edx,ecx
        mov     _awe32MIDIChannel[edx+6],al
        movzx   eax,_awe32MIDIChannel[edx+7]
        push    eax
        push    ecx
        call    set_volume
        jmp     cc_ok
        nop
        nop
        nop
cc_sustain:
        controller_call set_sustain
        jmp     cc_ok
cc_reverb:
        effect_send 3
        jmp     cc_ok
        nop
        nop
        nop
cc_chorus:
        effect_send 4
        jmp     cc_ok
        nop
        nop
        nop
cc_rpn_low:
        movzx   eax,word ptr [ebp+16]
        channel_index edx,eax
        mov     word ptr _awe32MIDIChannel[edx+22],100h
        mov     cx,word ptr _awe32MIDIChannel[edx+24]
        and     cx,0ff00h
        mov     word ptr _awe32MIDIChannel[edx+24],cx
        movzx   eax,byte ptr [ebp+8]
        jmp     short cc_set_rpn
        nop
cc_rpn_high:
        movzx   eax,word ptr [ebp+16]
        channel_index edx,eax
        mov     word ptr _awe32MIDIChannel[edx+22],100h
        movzx   ecx,_awe32MIDIChannel[edx+24]
        mov     word ptr _awe32MIDIChannel[edx+24],cx
        mov     ax,[ebp+8]
        shl     eax,8
cc_set_rpn:
        or      ax,cx
        mov     word ptr _awe32MIDIChannel[edx+24],ax
        jmp     short cc_ok
        nop
cc_reset:
        controller_call reset_controllers
        jmp     short cc_ok
        nop
        nop
        nop
cc_notes_off:
        controller_call all_notes_off
cc_ok:
        sub     eax,eax
        jmp     short cc_done
        nop
cc_nrpn_low:
        mov     ecx,_awe32Scratch[11ch]
        and     ecx,ecx
        jz      short cc_unknown
        mov     ax,[ebp+16]
        push    eax
        mov     ax,[ebp+8]
        push    eax
        call    ecx
        jmp     short cc_done
cc_nrpn_high:
        mov     eax,_awe32Scratch[120h]
        and     eax,eax
        jz      short cc_unknown
        mov     cx,[ebp+16]
        push    ecx
        mov     cx,[ebp+8]
        push    ecx
        call    eax
        jmp     short cc_done
        nop
cc_unknown:
        mov     ax,1
cc_done:
        leave
        ret     12

; Name the table before the jump so the base fixup precedes the
; case targets. The jump occupies eight bytes and the gap three.
cc_lower:
        ax_imm8 cmp,ax,11
        ja      short cc_unknown
        movzx   eax,ax
cc_0            equ $+11
        jmp     dword ptr cs:cc_0[eax*4]
        nop
        nop
        nop
        .errnz  $-cc_0
        dd      offset cc_bank, offset cc_modulation
        rept    4
        dd      offset cc_unknown
        endm
        dd      offset cc_data, offset cc_volume
        rept    2
        dd      offset cc_unknown
        endm
        dd      offset cc_pan, offset cc_expression

cc_upper:
        ax_imm8 add,ax,-91
        ax_imm8 cmp,ax,32
        ja      short cc_unknown
        movzx   eax,ax
cc_91           equ $+11
        jmp     dword ptr cs:cc_91[eax*4]
        nop
        nop
        nop
        .errnz  $-cc_91
        dd      offset cc_reverb, offset cc_unknown, offset cc_chorus
        rept    4
        dd      offset cc_unknown
        endm
        dd      offset cc_nrpn_low, offset cc_nrpn_high
        dd      offset cc_rpn_low, offset cc_rpn_high
        rept    19
        dd      offset cc_unknown
        endm
        dd      offset cc_reset, offset cc_unknown, offset cc_notes_off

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
        channel_index ecx,edx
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
        channel_index ecx,eax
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
        voice_index ecx,ecx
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
        call    AWE32REGW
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
        call    AWE32REGW
        push    340ch
        mov     ax,word ptr chorus_table[esi+2]
        push    eax
        call    AWE32REGW
        push    3603h
        mov     ax,word ptr chorus_table[esi+4]
        push    eax
        call    AWE32REGW
        push    1409h
        push    dword ptr chorus_table[esi+8]
        call    AWE32REGDW
        push    140ah
        push    dword ptr chorus_table[esi+12]
        call    AWE32REGDW
        push    140dh
        push    8000h
        call    AWE32REGDW
        push    140eh
        push    0
        call    AWE32REGDW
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
        call    AWE32REGW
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
