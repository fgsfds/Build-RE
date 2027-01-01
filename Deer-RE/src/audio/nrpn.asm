; Creative AWE32 nonregistered parameters from AUDIO_WF.LIB member nrpn.c.
; Pascal arguments occupy dword slots. A MIDI channel keeps 32 packed
; generator/value pairs. The first generator 58 terminates the list.
        .386p
        .model flat
        .data
nrpn_data label dword
        extrn   _awe32Scratch:dword, _awe32NRPNChannel:byte
        extrn   _awe32SFont:dword, _awe32MIDIChannel:byte
        extrn   _awe32NumG:word, _awe32GChannel:word
        .code
        extrn   AWE32REGW:near, AWE32REGRW:near

        include awereg.inc

; High C uses a near Jcc at the short-branch boundary. TASM shortens
; a forward conditional and leaves four NOPs even with NEAR PTR.
; Use a symbolic relative operand measured from the instruction end.
near_if macro condition,destination
        local   cc,after_branch
        ifidni  <condition>,<jae>
cc      equ     3
        endif
        ifidni  <condition>,<jne>
cc      equ     5
        endif
        ifndef  cc
        .err
        endif
        db      0fh,80h+cc
        dd      destination-after_branch
after_branch:
        endm

generator_id    equ nrpn_data+4
attack_time     equ nrpn_data+40h
decay_time      equ nrpn_data+140h
nrpn_end        equ 58
nrpn_center     equ 2000h

        public  ___nrpn_code, AWE32INITNRPN, ___nrpn_ecode
___nrpn_code:
        nosmart
        lea     eax,nrpn_data
        smart
        ret
        nop

; Define each forward address before the store so TASM emits both
; operands together. Check the three destinations at their definitions.
entry_callback  equ ___nrpn_code+308h
low_callback    equ ___nrpn_code+0a54h
high_callback   equ ___nrpn_code+0aa4h

AWE32INITNRPN:
        mov     _awe32Scratch[118h],offset entry_callback
        mov     _awe32Scratch[11ch],offset low_callback
        mov     _awe32Scratch[120h],offset high_callback
        mov     ecx,5
        sub     eax,eax
clear_three:
        mov     _awe32NRPNChannel[eax],nrpn_end
        mov     _awe32NRPNChannel[eax+96],nrpn_end
        mov     _awe32NRPNChannel[eax+192],nrpn_end
        add     eax,288
        dec     ecx
        jne     short clear_three
        mov     _awe32NRPNChannel[eax],nrpn_end
        sub     eax,eax
        ret

; Convert the centered data value at [ebp+12] using the generator at
; [ebp+8]. The scale at [ebp+16] is four on both update paths.
convert_generator:
        push    ebp
        mov_reg ebp,esp
        mov     ax,[ebp+8]
        ax_imm8 add,ax,-5
        mov     edx,[ebp+12]
        ax_imm8 cmp,ax,33
        jbe     dispatch_conversion
unscaled:
        mov_reg eax,edx
        jmp     conversion_done
        nop

; The delay register counts down from 8000h. Scale by 1000/725,
; truncate to a signed word and subtract from that starting count.
delay_count:
        movsx   ecx,word ptr [ebp+16]
        imul    ecx,edx
        mov_reg eax,ecx
        shl     eax,5
        sub     eax,ecx
        lea     eax,[ecx+eax*4]
        shl     eax,3
        mov     ecx,725
        cdq
        idiv    ecx
        movsx   ecx,ax
        mov     eax,8000h
        sub     eax,ecx
        jmp     conversion_done
        nop

; Scan each descending table in pairs. Attack starts at index one.
attack_rate:
        mov     ax,63
        mov     cx,1
attack_pair:
        movsx   ecx,cx
        cmp     dx,word ptr attack_time[ecx*2]
        ja      short found_attack
        inc     ecx
        movsx   ecx,cx
        cmp     dx,word ptr attack_time[ecx*2]
        ja      short found_attack
        inc     ecx
        dec     ax
        jne     short attack_pair
        mov_reg eax,ecx
        cwde
        cmp     dx,word ptr attack_time[eax*2]
        ja      signed_result
maximum_rate:
        mov     ax,127
        jmp     signed_result
        nop
        nop
found_attack:
        mov_reg eax,ecx
        jmp     signed_result
        nop

hold_time:
        mov     ecx,92
        mov_reg eax,edx
        cdq
        idiv    ecx
        mov     ecx,127
        sub     cx,ax
        cmp     cx,127
        jle     short hold_minimum
        mov     cx,127
        jmp     short hold_result
        nop
        nop
hold_minimum:
        and     cx,cx
        jge     short hold_result
        sub     ecx,ecx
hold_result:
        movsx   eax,cx
        jmp     conversion_done
        nop

; Decay and release have identical searches and share the final pair.
scan_decay macro
        local   rate_pair
        movsx   ecx,word ptr [ebp+16]
        imul    ecx,edx
        mov     ax,63
        sub     edx,edx
rate_pair:
        movsx   edx,dx
        cmp     cx,word ptr decay_time[edx*2]
        ja      short found_decay
        inc     edx
        movsx   edx,dx
        cmp     cx,word ptr decay_time[edx*2]
        ja      short found_decay
        inc     edx
        dec     ax
        jne     short rate_pair
        endm

decay_rate:
        scan_decay
last_rates:
        mov_reg eax,edx
        cwde
        cmp     cx,word ptr decay_time[eax*2]
        ja      short signed_result
        inc     eax
        cwde
        cmp     cx,word ptr decay_time[eax*2]
        jbe     maximum_rate
        jmp     short signed_result
found_decay:
        mov_reg eax,edx
        jmp     short signed_result
scaled_hold:
        movsx   eax,word ptr [ebp+16]
        imul    eax,edx
        jmp     conversion_done

sustain_level:
        lea     eax,[edx+edx*2]
        lea     eax,[edx+eax*8]
        shl     eax,2
        mov     ecx,75
        cdq
        idiv    ecx
        ax_imm8 cmp,ax,127
        jg      maximum_rate
        and     ax,ax
        jge     short signed_result
        sub     eax,eax
signed_result:
        cwde
        jmp     conversion_done

double_value:
        mov_reg eax,edx
        shl     eax,1
        jmp     conversion_done
        nop
        nop
        nop
release_rate:
        scan_decay
        jmp     last_rates
        nop
        nop

; Truncate signed division by eight toward zero.
eighth_value:
        mov_reg eax,edx
        sar     eax,2
        shr     eax,29
        add     eax,edx
        sar     eax,3
        jmp     short signed_result
        nop

dispatch_conversion:
        movzx   eax,ax
conversion_table equ $+9
        jmp     dword ptr cs:conversion_table[eax*4]
        nop
        .errnz  $-conversion_table
after_conversion equ conversion_table+34*4
        rept    3
        dd      offset after_conversion
        endm
        dd      offset double_value, offset eighth_value
        dd      offset double_value, offset double_value, offset unscaled
        dd      offset double_value, offset eighth_value
        rept    6
        dd      offset unscaled
        endm
        dd      offset delay_count, offset double_value
        dd      offset delay_count, offset double_value
        dd      offset delay_count, offset attack_rate, offset hold_time
        dd      offset decay_rate, offset sustain_level, offset release_rate
        dd      offset unscaled, offset unscaled
        dd      offset delay_count, offset attack_rate, offset unscaled
        dd      offset scaled_hold, offset sustain_level, offset release_rate
        .errnz  $-conversion_table-34*4

        .errnz  $-after_conversion
pitch_limit:
        cmp     edx,127
        jle     short lower_pitch
        mov     eax,127
        jmp     short conversion_done
lower_pitch:
        cmp     edx,-127
        jge     unscaled
        mov     eax,-127
conversion_done:
        leave
        ret     12
        nop
        nop

; A voice template has four dword offsets followed by word generators.
; Accumulate the first five values, assign subsequent ones directly.
apply_generator:
        push    esi
        mov     cx,[esp+12]
        mov     eax,[esp+16]
        movzx   esi,word ptr [esp+8]
        mov_reg edx,esi
        shl     edx,5
        sub     edx,esi
        shl     edx,2
        and     cx,cx
        jne     short choose_field
add_offset:
        movzx   ecx,cx
        lea     ecx,[edx+ecx*4]
        add     _awe32SFont[ecx],eax
        jmp     short applied
add_pitch:
        add     word ptr _awe32SFont[edx+16],ax
        jmp     short applied
        nop
        nop
        nop
choose_field:
        cmp     cx,1
        je      short add_offset
        cmp     cx,2
        je      short add_offset
        cmp     cx,3
        je      short add_offset
        cmp     cx,4
        je      short add_pitch
        movzx   ecx,cx
        lea     ecx,[edx+ecx*2]
        mov     word ptr _awe32SFont[ecx+8],ax
applied:
        pop     esi
        ret     12
        nop
        nop
        nop

; The high bit selects template replay. Otherwise update one packed
; entry using the active NRPN selection and data entry on this channel.
        .errnz  $-entry_callback
data_entry:
        push    ebp
        mov_reg ebp,esp
        sub     esp,8
        push    edi
        push    esi
        push    ebx
        mov     dx,[ebp+8]
        mov_reg eax,edx
        and     eax,15
        lea     ecx,[eax+eax*2]
        shl     ecx,5
        lea     edi,_awe32NRPNChannel[ecx]
        test    dh,80h
        je      short store_parameter
        sub     ebx,ebx
        mov_reg esi,eax
replay:
        mov     al,[edi]
        cmp     al,nrpn_end
        je      short update_ok
        push    4
        movsx   ecx,word ptr [edi+1]
        add     ecx,-nrpn_center
        push    ecx
        movzx   eax,al
        push    eax
        call    convert_generator
        push    eax
        movzx   eax,byte ptr [edi]
        push    eax
        push    esi
        call    apply_generator
        inc     ebx
        add     edi,3
        cmp     bx,32
        jb      short replay
update_ok:
        sub     eax,eax
        jmp     update_done
        nop

store_parameter:
        movzx   ecx,word ptr [ebp+8]
        mov_reg eax,ecx
        shl     eax,4
        mov     [ebp-4],eax
        sub     [ebp-4],ecx
        mov     eax,[ebp-4]
        shl     eax,1
        mov     [ebp-4],eax
        mov     ax,word ptr _awe32MIDIChannel[eax+26]
        movzx   ecx,ax
        sar     ecx,8
        cmp     ecx,127
        near_if jne,update_error
        ax_imm8 and,ax,127
        cmp     al,nrpn_end
        jae     short update_error
        movzx   eax,ax
        movzx   edx,byte ptr generator_id[eax]
        mov     eax,[ebp-4]
        mov     ax,word ptr _awe32MIDIChannel[eax+28]
        mov     [ebp-8],eax

; Find the selected generator or the terminator. Preserve the separate
; final pair because a completely full list has no spare terminator.
        mov     si,15
        mov_reg eax,edi
        sub     edi,edi
find_pair:
        mov     bl,[eax]
        cmp     bl,nrpn_end
        je      short check_count
        movzx   ecx,dl
        cmp     bl,cl
        je      short check_count
        inc     edi
        lea     ebx,[eax+3]
        mov     al,[ebx]
        cmp     al,nrpn_end
        je      short use_second
        cmp     al,cl
        je      short use_second
        inc     edi
        lea     eax,[ebx+3]
        dec     si
        jne     short find_pair
        mov_reg ebx,ecx
        mov     cl,[eax]
        cmp     cl,nrpn_end
        je      short check_count
        cmp     cl,bl
        je      short check_count
        inc     edi
        lea     ecx,[eax+3]
        mov     al,[ecx]
        cmp     al,nrpn_end
        je      short use_last
        cmp     al,bl
        je      short use_last
        inc     edi
        lea     eax,[ecx+3]
        jmp     short check_count
        nop
        nop
        nop
use_second:
        mov_reg eax,ebx
        jmp     short check_count
use_last:
        mov_reg eax,ecx
check_count:
        cmp     di,32
        jne     short put_value
update_error:
        mov     ax,1
update_done:
        pop     ebx
        pop     esi
        pop     edi
        leave
        ret     4
        nop
put_value:
        cmp     byte ptr [eax],nrpn_end
        jne     short replace_value
        mov     [eax],dl
        mov     ecx,[ebp-8]
        mov     [eax+1],cx
        movzx   ecx,di
        inc     ecx
        cmp     ecx,32
        jge     short update_voices
        mov     byte ptr [eax+3],nrpn_end
        jmp     short update_voices
        nop
        nop
        nop
replace_value:
        mov     ecx,[ebp-8]
        mov     [eax+1],cx

; Generators 4 through 24 can affect sounding voices. Skip unused
; generators here, retaining their stored values for the next note.
update_voices:
        mov     cx,[ebp-8]
        add     cx,-nrpn_center
        lea     eax,[edx-4]
        ax_imm8 cmp,ax,20
        ja      update_ok
        movzx   eax,ax
live_table      equ $+8
        jmp     dword ptr cs:live_table[eax*4]
        .errnz  $-live_table
; Name the forward cases before DD to preserve High C relocation order.
pitch_case            equ live_table+21*4
modulation_case       equ pitch_case+132
vibrato_case          equ modulation_case+140
envelope_case         equ vibrato_case+120
cutoff_case           equ envelope_case+120
mod_filter_case       equ cutoff_case+120
env_filter_case       equ mod_filter_case+120
mod_volume_case       equ env_filter_case+120
mod_frequency_case    equ mod_volume_case+120
vib_frequency_case    equ mod_frequency_case+120
        dd      offset pitch_case, offset modulation_case, offset vibrato_case
        dd      offset envelope_case, offset cutoff_case, offset update_ok
        dd      offset mod_filter_case, offset env_filter_case, offset update_ok
        dd      offset mod_volume_case
        rept    8
        dd      offset update_ok
        endm
        dd      offset mod_frequency_case, offset update_ok, offset vib_frequency_case
        .errnz  $-live_table-21*4

        .errnz  $-pitch_case
pitch:
        movsx   eax,cx
        shl     eax,12
        mov     ecx,1200
        cdq
        idiv    ecx
        sub     esi,esi
        mov     cx,_awe32NumG
        cmp     si,cx
        jae     update_ok
        mov     di,[ebp+8]
        mov_reg ebx,eax
pitch_voice:
        movzx   eax,si
        lea     eax,[eax+eax*4]
        shl     eax,2
        movzx   edx,_awe32GChannel[eax]
        sar     edx,8
        cmp     dx,0ffh
        je      short next_pitch
        and     dx,15
        cmp     dx,di
        jne     short next_pitch
        movzx   eax,_awe32GChannel[eax+12]
        movsx   ecx,bx
        add     eax,ecx
        cmp     eax,0ffffh
        jle     short write_pitch
        mov     eax,0ffffh
write_pitch:
        mov_reg ecx,esi
        or      ch,8
        push    ecx
        movzx   eax,ax
        push    eax
        call    AWE32REGW
        mov     cx,_awe32NumG
next_pitch:
        inc     esi
        cmp     si,cx
        jb      short pitch_voice
        jmp     update_ok
        nop
        nop

centered_value macro
        push    4
        movsx   eax,cx
        push    eax
        push    edx
        call    convert_generator
        endm

; Include the channel's modulation and pressure before replacing the
; high byte of FMMOD. Leave the low byte of each voice unchanged.
        .errnz  $-modulation_case
modulation:
        centered_value
        mov     ecx,[ebp-4]
        mov     si,word ptr _awe32MIDIChannel[ecx+8]
        add     si,word ptr _awe32MIDIChannel[ecx+10]
        add     si,ax
        shl     esi,8
        sub     edi,edi
        mov     cx,_awe32NumG
        cmp     di,cx
        jae     update_ok
mod_voice:
        movzx   eax,di
        lea     eax,[eax+eax*4]
        shl     eax,2
        movzx   eax,_awe32GChannel[eax]
        sar     eax,8
        cmp     ax,0ffh
        je      short next_mod
        ax_imm8 and,ax,15
        cmp     ax,[ebp+8]
        jne     short next_mod
        and     si,0ff00h
        mov_reg ebx,edi
        or      bh,38h
        push    ebx
        call    AWE32REGRW
        push    ebx
        movzx   ebx,al
        or      bx,si
        push    ebx
        call    AWE32REGW
        mov     cx,_awe32NumG
        mov_reg esi,ebx
next_mod:
        inc     edi
        cmp     di,cx
        jb      short mod_voice
        jmp     update_ok
        nop
        nop
        nop

; Update one byte of a register for each occupied voice on this channel.
; High C alternates EAX and ECX for the running value and uses the other
; word register to reload the voice count after a write.
voice_byte macro selector,upper,running,lo_reg,count_reg
        local   this_voice,next_voice
        centered_value
        ifidni  <running>,<ecx>
        mov_reg ecx,eax
        endif
        if      upper
        shl     running,8
        endif
        sub     esi,esi
        mov     count_reg,_awe32NumG
        cmp     si,count_reg
        jae     update_ok
this_voice:
        movzx   edx,si
        lea     edx,[edx+edx*4]
        shl     edx,2
        movzx   edx,_awe32GChannel[edx]
        sar     edx,8
        cmp     dx,0ffh
        je      short next_voice
        and     dx,15
        cmp     dx,[ebp+8]
        jne     short next_voice
        if      upper
        mov_reg edi,running
        and     di,0ff00h
        else
        movzx   edi,lo_reg
        endif
        mov_reg ebx,esi
        or      bh,selector
        push    ebx
        call    AWE32REGRW
        push    ebx
        if      upper
        movzx   ebx,al
        else
        mov_reg ebx,eax
        and     bx,0ff00h
        endif
        or      bx,di
        push    ebx
        call    AWE32REGW
        mov     count_reg,_awe32NumG
        mov_reg running,ebx
next_voice:
        inc     esi
        cmp     si,count_reg
        jb      short this_voice
        jmp     update_ok
        if      upper eq 0
        nop
        nop
        nop
        endif
        endm

        .errnz  $-vibrato_case
vibrato:
        voice_byte 58h,1,eax,al,cx
        .errnz  $-envelope_case
envelope:
        voice_byte 28h,1,eax,al,cx
        .errnz  $-cutoff_case
cutoff:
        voice_byte 18h,1,ecx,cl,ax
        .errnz  $-mod_filter_case
mod_filter:
        voice_byte 38h,0,ecx,cl,ax
        .errnz  $-env_filter_case
env_filter:
        voice_byte 28h,0,eax,al,cx
        .errnz  $-mod_volume_case
mod_volume:
        voice_byte 48h,1,eax,al,cx
        .errnz  $-mod_frequency_case
mod_frequency:
        voice_byte 48h,0,eax,al,cx
        .errnz  $-vib_frequency_case
vib_frequency:
        voice_byte 58h,0,ecx,cl,ax

; Select a stored 14-bit value. A zero bank clears the packed list.
; Only bank 127 and indices below 58 produce a new data entry value.
select_generator:
        push    edi
        push    esi
        push    ebx
        mov     ax,[esp+20]
        movzx   ecx,ax
        shr     ecx,8
        movzx   edx,cl
        and     dl,dl
        jne     short check_bank
        movzx   ecx,word ptr [esp+16]
        lea     ecx,[ecx+ecx*2]
        shl     ecx,5
        mov     _awe32NRPNChannel[ecx],nrpn_end
check_bank:
        cmp     dl,127
        jne     select_error
        ax_imm8 and,ax,127
        cmp     al,nrpn_end
        near_if jae,select_error
        movzx   eax,ax
        mov     cl,byte ptr generator_id[eax]
        movzx   esi,word ptr [esp+16]
        lea     eax,[esi+esi*2]
        shl     eax,5
        lea     ebx,_awe32NRPNChannel[eax]
        mov     di,15
select_pair:
        mov     dl,[ebx]
        cmp     dl,nrpn_end
        je      short select_default
        movzx   eax,cl
        cmp     dl,al
        je      short found_in_pair
        add     ebx,3
        mov     dl,[ebx]
        cmp     dl,nrpn_end
        je      short select_default
        cmp     dl,al
        je      short found_in_pair
        add     ebx,3
        dec     di
        jne     short select_pair
        mov_reg ecx,ebx
        mov     dl,[ecx]
        cmp     dl,nrpn_end
        je      short select_default
        cmp     dl,al
        jne     short final_slot
        jmp     short read_value
compare_last:
        cmp     dl,al
        jne     short select_default
        jmp     short read_value
        nop
        nop
found_in_pair:
        mov_reg ecx,ebx
read_value:
        mov     ax,[ecx+1]
        jmp     short selected
select_default:
        mov     ax,nrpn_center
selected:
        mov_reg ecx,esi
        shl     ecx,4
        sub     ecx,esi
        shl     ecx,1
        mov     word ptr _awe32MIDIChannel[ecx+28],ax
        sub     eax,eax
        jmp     short select_done
select_error:
        mov     ax,1
select_done:
        pop     ebx
        pop     esi
        pop     edi
        ret     8
        nop
        nop
final_slot:
        add     ecx,3
        mov     dl,[ecx]
        cmp     dl,nrpn_end
        jne     short compare_last
        jmp     short select_default

; Controllers 98 and 99 each select NRPN mode and replace one byte.
; Keep the mode and partial selector stores in the original order.
selector_byte macro high_part
        push    ebp
        mov_reg ebp,esp
        push    esi
        mov     si,[ebp+12]
        and     si,15
        movzx   eax,si
        mov_reg edx,eax
        shl     edx,4
        sub     edx,eax
        shl     edx,1
        mov     word ptr _awe32MIDIChannel[edx+22],200h
        if      high_part
        movzx   eax,_awe32MIDIChannel[edx+26]
        else
        mov     ax,word ptr _awe32MIDIChannel[edx+26]
        and     ax,7f00h
        endif
        mov     word ptr _awe32MIDIChannel[edx+26],ax
        if      high_part
        mov     cx,[ebp+8]
        shl     ecx,8
        else
        movzx   ecx,byte ptr [ebp+8]
        endif
        or      cx,ax
        mov     word ptr _awe32MIDIChannel[edx+26],cx
        push    ecx
        push    esi
        call    select_generator
        pop     esi
        leave
        ret     8
        endm

        .errnz  $-low_callback
select_low:
        selector_byte 0
        nop
        nop
        nop
        .errnz  $-high_callback
select_high:
        selector_byte 1

___nrpn_ecode:
        nosmart
        lea     eax,nrpn_data+240h
        smart
        ret
        nop
        .errnz  $-___nrpn_code-0af8h
        end
