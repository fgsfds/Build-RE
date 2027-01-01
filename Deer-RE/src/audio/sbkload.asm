; Creative AWE32 bank and sample loader from AUDIO_WF.LIB member sbkload.c.
; Pascal arguments occupy dword slots. The public calls take a pointer to
; a request. Register helpers use AH for the register bank and AL for
; the voice. DRAM addresses are word indices, bank sizes are byte counts.
        .386p
        .model flat
        .data
loader_data label dword
        extrn   _awe32DramSize:dword, _awe32Scratch:dword
        extrn   _awe32GChannel:word, _awe32NumG:word
        .code
        extrn   AWE32REGRDW:near, AWE32REGW:near
        extrn   ___awe32AllocGChannel:near, AWE32REGDW:near

        include awereg.inc

first_word      equ 200000h
bank_count      equ 64
voice_count     equ 32
unused_voice    equ 0ffffh
stop_voice      equ 807fh
bank_start      equ _awe32Scratch+14h
bank_preset     equ _awe32Scratch+124h
attack_time     equ loader_data+4
decay_time      equ loader_data+104h

        public  ___sbkload_code, AWE32TOTALPATCHRAM, AWE32DEFINEBANKSIZES
        public  AWE32RELEASEBANK, AWE32RELEASEALLBANKS, AWE32SETPRESETS
        public  AWE32STREAMSAMPLE, AWE32SFONTLOADREQUEST
        public  AWE32WPLOADREQUEST, AWE32WPLOADWAVE, AWE32WPSTREAMWAVE
        public  AWE32WPBUILDSFONT, __AWE32NOTEOFF, __AWE32ISPLAYING
        public  ___sbkload_ecode

___sbkload_code:
        nosmart
        lea     eax,loader_data
        smart
        ret
        nop

AWE32TOTALPATCHRAM:
        mov     ecx,_awe32DramSize
        shl     ecx,1
        mov     eax,[esp+4]
        mov     [eax+14h],ecx
        sub     eax,eax
        ret     4

; There are 65 boundaries for 64 banks. The last one is exclusive.
AWE32DEFINEBANKSIZES:
        push    edi
        push    esi
        mov     eax,[esp+12]
        mov     si,[eax+2]
        cmp     si,bank_count
        jle     short first_bank
        mov     ax,1
        jmp     sizes_done
        nop
        nop
        nop
first_bank:
        mov     edx,first_word
        sub     ecx,ecx
        cmp     cx,si
        jge     short empty_banks
        mov_reg esi,ecx
        jmp     short add_bank
next_bank:
        mov_reg edx,ecx
add_bank:
        mov_reg ecx,esi
        movsx   ecx,cx
        mov     bank_start[ecx*4],edx
        mov     edi,[eax+4]
        mov     ecx,[edi+ecx*4]
        sar     ecx,1
        add     ecx,edx
        inc     esi
        cmp     si,[eax+2]
        jl      short next_bank
        mov_reg eax,ecx
        mov_reg ecx,esi
        jmp     short check_capacity
        nop
        nop
        nop
empty_banks:
        mov_reg eax,edx
check_capacity:
        mov     edx,_awe32DramSize
        add     edx,first_word
        cmp     eax,edx
        jbe     short finish_banks
        mov     ax,2
        jmp     short sizes_done

; Fill unused boundaries in groups of three and then the last one or two.
finish_banks:
        cmp     cx,bank_count
        jg      short sizes_ok
        cmp     cx,bank_count-3
        jg      short fill_one
        mov_reg edx,ecx
fill_three:
        rept    3
        movsx   edx,dx
        mov     bank_start[edx*4],eax
        inc     edx
        endm
        add     cx,3
        cmp     cx,bank_count-3
        jle     short fill_three
fill_one:
        movsx   ecx,cx
        mov     bank_start[ecx*4],eax
        inc     ecx
        cmp     cx,bank_count
        jle     short fill_one
sizes_ok:
        sub     eax,eax
sizes_done:
        pop     esi
        pop     edi
        ret     4
        nop
        nop
        nop

; Stop a voice only when its current sample address is inside this bank.
        .errnz  $-___sbkload_code-0dch
AWE32RELEASEBANK:
        push    ebp
        mov_reg ebp,esp
        sub     esp,4
        push    edi
        push    esi
        push    ebx
        mov     ecx,[ebp+8]
        mov     ax,[ecx]
        ax_imm8 cmp,ax,bank_count
        jl      short forget_bank
        mov     ax,1
        jmp     short release_done
        nop
forget_bank:
        cwde
        mov     bank_preset[eax*4],0
        movsx   eax,word ptr [ecx]
        mov     ebx,bank_start[eax*4]
        mov     eax,bank_start[eax*4+4]
        mov     [ebp-4],eax
        sub     esi,esi
release_voice:
        movzx   eax,si
        lea     edi,[eax+eax*4]
        shl     edi,2
        movzx   eax,_awe32GChannel[edi]
        sar     eax,8
        cmp     eax,0ffh
        je      short advance_voice
        mov_reg eax,esi
        or      ah,4
        push    eax
        call    AWE32REGRDW
        cmp     ebx,eax
        ja      short advance_voice
        cmp     eax,[ebp-4]
        jae     short advance_voice
        mov_reg eax,esi
        or      ah,54h
        push    eax
        push    stop_voice
        call    AWE32REGW
        mov     _awe32GChannel[edi],unused_voice
advance_voice:
        inc     esi
        cmp     si,voice_count
        jb      short release_voice
        sub     eax,eax
release_done:
        pop     ebx
        pop     esi
        pop     edi
        leave
        ret     4
        nop
        nop
        nop

AWE32RELEASEALLBANKS:
        push    ebp
        mov_reg ebp,esp
        sub     esp,44
        push    esi
        mov     word ptr [ebp-44],0
        lea     esi,[ebp-44]
release_next_bank:
        push    esi
        call    AWE32RELEASEBANK
        mov     ax,[ebp-44]
        inc     eax
        mov     [ebp-44],ax
        ax_imm8 cmp,ax,bank_count
        jl      short release_next_bank
        sub     eax,eax
        pop     esi
        leave
        ret     4
        .errnz  $-___sbkload_code-1a0h

; The bank converter has the same 34 generator cases as the controller
; converter. Its value at [esp+12] is already in bank units.
convert_generator:
        push    esi
        mov     ax,[esp+8]
        ax_imm8 add,ax,-5
        mov     ecx,[esp+12]
        ax_imm8 cmp,ax,33
        jbe     dispatch_conversion
unscaled:
        mov_reg eax,ecx
        jmp     conversion_done
        nop

; Scale by 1000/725 and subtract the signed word from 8000h.
delay_count:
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

; Scan each descending table in pairs. Attack starts at index one.
attack_rate:
        mov     ax,63
        mov     dx,1
attack_pair:
        movsx   edx,dx
        cmp     cx,word ptr attack_time[edx*2]
        ja      short rate_match
        inc     edx
        movsx   edx,dx
        cmp     cx,word ptr attack_time[edx*2]
        ja      short rate_match
        inc     edx
        dec     ax
        jne     short attack_pair
        mov_reg eax,edx
        cwde
        cmp     cx,word ptr attack_time[eax*2]
        ja      signed_result
maximum_rate:
        mov     ax,127
        jmp     signed_result
        nop
        nop
rate_match:
        mov_reg eax,edx
        jmp     signed_result
        nop

hold_time:
        mov     esi,92
        mov_reg eax,ecx
        cdq
        idiv    esi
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
        mov     ax,63
        sub     edx,edx
rate_pair:
        movsx   edx,dx
        cmp     cx,word ptr decay_time[edx*2]
        ja      rate_match
        inc     edx
        movsx   edx,dx
        cmp     cx,word ptr decay_time[edx*2]
        ja      rate_match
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
        nop
        nop
        nop

sustain_level:
        lea     eax,[ecx+ecx*2]
        lea     eax,[ecx+eax*8]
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
        mov_reg eax,ecx
        shl     eax,1
        jmp     conversion_done
        nop
        nop
        nop
release_rate:
        scan_decay
        jmp     last_rates
        nop

; Truncate signed division by eight toward zero.
eighth_value:
        mov_reg eax,ecx
        sar     eax,2
        shr     eax,29
        add     eax,ecx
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
        dd      offset unscaled, offset sustain_level, offset release_rate
        .errnz  $-conversion_table-34*4

        .errnz  $-after_conversion
pitch_limit:
        cmp     ecx,127
        jle     short lower_pitch
        mov     eax,127
        jmp     short conversion_done
lower_pitch:
        cmp     ecx,-127
        jge     unscaled
        mov     eax,-127
conversion_done:
        pop     esi
        ret     8
        nop
        nop
        .errnz  $-___sbkload_code-3d4h

; Keep the last four source words in scratch. The middle term is
; (6*b - a - c)/4, saturated to a signed sample. A zero run stays
; silent when either outside pair of the five-word window is zero.
filter_sample:
        push    edi
        push    esi
        mov     si,word ptr _awe32Scratch[2]
        mov     dx,[esp+12]
        mov     ax,word ptr _awe32Scratch
        mov     cx,word ptr _awe32Scratch[4]
        and     si,si
        jne     short filter_middle
        and     dx,dx
        jne     short check_old_pair
        and     ax,ax
        je      short silent_sample
check_old_pair:
        and     cx,cx
        jne     short filter_middle
        cmp     word ptr _awe32Scratch[6],0
        jne     short filter_middle
silent_sample:
        sub     edi,edi
        jmp     short shift_window
        nop
        nop
        nop
filter_middle:
        shl     esi,16
        sar     esi,16
        lea     edi,[esi+esi*2]
        shl     edi,1
        cwde
        sub     edi,eax
        movsx   ecx,cx
        sub     edi,ecx
shift_window:
        mov     word ptr _awe32Scratch[6],cx
        mov     word ptr _awe32Scratch[4],si
        mov     word ptr _awe32Scratch[2],ax
        mov     word ptr _awe32Scratch,dx
        cmp     edi,32767*4
        jle     short check_negative
        mov     ax,7fffh
        jmp     short filter_done
check_negative:
        cmp     edi,-32768*4
        jge     short divide_four
        mov     ax,8000h
        jmp     short filter_done
        nop
        nop
divide_four:
        mov_reg eax,edi
        sar     eax,1
        shr     eax,30
        add     eax,edi
        sar     eax,2
        cwde
filter_done:
        pop     esi
        pop     edi
        ret     4
        nop
        nop

; Ten voices are temporarily assigned to DRAM writes. The calling
; routines pass length, offset, destination, sample width and source.
dram_address    equ 1416h
dram_word       equ 141ah
lead_words      equ 48
borrowed_voices equ 10

set_borrowed macro bank,value,writer
        mov_reg eax,ebx
        or      ah,bank
        push    eax
        push    value
        call    writer
        endm

        .errnz  $-___sbkload_code-474h
write_samples:
        push    ebp
        mov_reg ebp,esp
        sub     esp,12
        push    edi
        push    esi
        push    ebx
        mov     edi,40000000h
        sub     esi,esi
borrow_voice:
        push    0ffh
        push    0
        push    0
        call    ___awe32AllocGChannel
        mov_reg ebx,eax
        movzx   eax,si
        mov     [ebp+eax-12],bl
        set_borrowed 54h,80h,AWE32REGW
        set_borrowed 30h,0,AWE32REGDW
        set_borrowed 20h,0,AWE32REGDW
        set_borrowed 60h,0,AWE32REGDW
        set_borrowed 70h,0,AWE32REGDW
        set_borrowed 10h,edi,AWE32REGDW
        push    ebx
        push    edi
        call    AWE32REGDW
        or      bh,4
        push    ebx
        push    6000000h
        call    AWE32REGDW
        inc     esi
        cmp     si,borrowed_voices
        jb      borrow_voice

; At offset zero reset the filter and start with 48 zero words.
        mov     edx,[ebp+20]
        mov     cx,dram_address
        mov     eax,[ebp+16]
        and     edx,edx
        jne     resume_samples
        sub     edx,edx
        mov     word ptr _awe32Scratch,dx
        mov     word ptr _awe32Scratch[2],dx
        mov     word ptr _awe32Scratch[4],dx
        mov     word ptr _awe32Scratch[6],dx
        push    ecx
        push    eax
        call    AWE32REGDW
        mov     di,dram_word
        sub     esi,esi
lead_in:
        push    edi
        push    0
        call    AWE32REGW
        inc     esi
        cmp     si,lead_words
        jb      short lead_in

; Width zero drains two filter outputs and appends a silent tail.
sample_format:
        mov     ax,[ebp+12]
        mov     esi,[ebp+24]
        and     ax,ax
        jne     read_samples
        mov     di,dram_word
        rept    2
        push    edi
        push    0
        call    filter_sample
        push    eax
        call    AWE32REGW
        endm
        sub     ebx,ebx
        cmp     ebx,esi
        jae     short free_voices
sample_tail:
        push    edi
        push    0
        call    AWE32REGW
        inc     ebx
        cmp     ebx,esi
        jb      short sample_tail
free_voices:
        mov     di,stop_voice
        sub     esi,esi
free_borrowed:
        movzx   eax,si
        mov     bl,[ebp+eax-12]
        movzx   ebx,bl
        set_borrowed 4,0,AWE32REGDW
        set_borrowed 54h,edi,AWE32REGW
        movzx   eax,bl
        lea     eax,[eax+eax*4]
        shl     eax,2
        mov     _awe32GChannel[eax],unused_voice
        inc     esi
        cmp     si,borrowed_voices
        jb      short free_borrowed
        pop     ebx
        pop     esi
        pop     edi
        leave
        ret     20
        nop

resume_samples:
        push    ecx
        lea     eax,[edx+eax+lead_words]
        push    eax
        call    AWE32REGDW
        jmp     sample_format

read_samples:
        mov     edi,[ebp+8]
        ax_imm8 cmp,ax,16
        jne     short byte_samples
        sub     eax,eax
        cmp     eax,esi
        jae     short free_voices
        mov_reg ebx,edi
        mov_reg edi,eax
copy_words:
        push    dram_word
        mov     ax,[ebx]
        push    eax
        add     ebx,2
        call    filter_sample
        push    eax
        call    AWE32REGW
        inc     edi
        cmp     edi,esi
        jb      short copy_words
        jmp     free_voices

; Bias unsigned bytes around zero before extending to signed words.
byte_samples:
        sub     ebx,ebx
        cmp     ebx,esi
        jae     free_voices
copy_bytes:
        push    dram_word
        movzx   eax,byte ptr [edi]
        xor     al,80h
        shl     eax,8
        cwde
        push    eax
        call    filter_sample
        push    eax
        call    AWE32REGW
        inc     edi
        inc     ebx
        cmp     ebx,esi
        jb      short copy_bytes
        jmp     free_voices
        nop
        .errnz  $-___sbkload_code-658h

; Compact the preset directory in place. Raw chunks begin with an
; eight-byte header and end with the next input chunk. The compacted
; data ends with seven pointers in the order below.
tag_phdr        equ 72646870h
tag_pbag        equ 67616270h
tag_pmod        equ 646f6d70h
tag_pgen        equ 6e656770h
tag_inst        equ 74736e69h
tag_ibag        equ 67616269h
tag_imod        equ 646f6d69h
tag_igen        equ 6e656769h
tag_shdr        equ 72646873h

phdr            equ -100
pbag            equ -96
pgen            equ -92
inst_table      equ -88
ibag            equ -84
igen            equ -80
shdr            equ -76
chunk_id        equ -72
chunk_size      equ -68
bytes_left      equ -64
saved_pgen      equ -60
saved_inst      equ -56
saved_phdr      equ -52
saved_ibag      equ -48
source_data     equ -44
saved_shdr      equ -40
compact_data    equ -36
result_phdr     equ -32
next_output     equ -28
next_input      equ -24
last_preset     equ -20
igen_count      equ -16
pgen_count      equ -12
saved_pbag      equ -8
saved_igen      equ -4

chunk_records macro shift
        mov     eax,[ebp+chunk_size]
        sar     eax,shift-1
        shr     eax,32-shift
        add     eax,[ebp+chunk_size]
        sar     eax,shift
        endm

; Keep the generator index from a bag or the bag index from an instrument.
index_triple macro from_ptr,to_ptr,field,stride
        mov     bx,[from_ptr+field]
        mov     [to_ptr],bx
        mov     bx,[from_ptr+field+stride]
        mov     [to_ptr+2],bx
        mov     bx,[from_ptr+field+stride*2]
        mov     [to_ptr+4],bx
        add     from_ptr,stride*3
        add     to_ptr,6
        endm

index_single macro from_ptr,to_ptr,field,stride
        mov     di,[from_ptr+field]
        mov     [to_ptr],di
        add     from_ptr,stride
        add     to_ptr,2
        endm

; Store a byte generator number followed by the converted word.
compact_generator macro
        mov     ax,[ebx]
        mov     [esi],al
        movsx   eax,word ptr [ebx+2]
        push    eax
        mov     ax,[ebx]
        push    eax
        call    convert_generator
        mov     [esi+1],ax
        add     ebx,4
        endm

restore_chunks macro
        mov     ebx,[ebp+saved_shdr]
        mov     edx,[ebp+saved_ibag]
        mov     ecx,[ebp+saved_inst]
        mov     esi,[ebp+saved_pgen]
        endm

AWE32SETPRESETS:
        push    ebp
        mov_reg ebp,esp
        sub     esp,100
        push    edi
        push    esi
        push    ebx
        mov     dword ptr [ebp+phdr],0
        sub     esi,esi
        mov     eax,[ebp+8]
        mov     ecx,[eax+10h]
        mov     edi,_awe32Scratch[10h]
        and     edi,edi
        je      no_chunks

; High C carries the other six slots over from the local directory.
; Each valid bank supplies all seven before the final pointer checks.
        mov     edx,[ebp+shdr]
        mov     [ebp+saved_shdr],edx
        mov     edx,[ebp+igen]
        mov     [ebp+saved_igen],edx
        mov     edx,[ebp+ibag]
        mov     [ebp+saved_ibag],edx
        mov     edx,[ebp+inst_table]
        mov     [ebp+saved_inst],edx
        mov     edx,[ebp+pgen]
        mov     [ebp+saved_pgen],edx
        mov     edx,[ebp+pbag]
        mov     [ebp+saved_pbag],edx
        mov     [ebp+saved_phdr],esi
        mov     [ebp+compact_data],ecx
        mov_reg esi,edi
        jmp     short read_chunk

next_chunk:
        mov     [ebp+saved_shdr],ebx
        mov     [ebp+saved_ibag],edx
        mov     [ebp+saved_inst],ecx
        mov     [ebp+saved_pgen],esi
        mov     [ebp+saved_phdr],edi
        mov     ecx,[ebp+next_input]
        mov     eax,[ebp+next_output]
        mov     [ebp+compact_data],eax
        mov     esi,[ebp+bytes_left]
read_chunk:
        mov     edx,[ecx]
        mov     [ebp+chunk_id],edx
        mov     edx,[ecx+4]
        mov     [ebp+chunk_size],edx
        add     ecx,8
        mov     [ebp+source_data],ecx
        mov     eax,[ebp+chunk_size]
        add     eax,8
        sub     esi,eax
        mov     [ebp+bytes_left],esi
        mov     eax,[ebp+chunk_id]
        cmp     eax,tag_pmod
        je      skip_modulators
        cmp     eax,tag_imod
        je      skip_modulators
        cmp     eax,tag_pgen
        jg      check_headers
        je      preset_generators
        cmp     eax,tag_ibag
        jne     check_bag_or_generators

; Four-byte instrument bag records.
        chunk_records 2
        movsx   edx,ax
        sub     esi,esi
        cmp     si,dx
        jae     no_ibags
        lea     edi,[edx-3]
        mov_reg eax,edi
        xor     ax,dx
        jl      few_ibags
        cmp     si,di
        jae     few_ibags
        mov     eax,[ebp+compact_data]
three_ibags:
        index_triple ecx,eax,0,4
        add     si,3
        cmp     si,di
        jb      short three_ibags
one_ibag:
        index_single ecx,eax,0,4
        inc     esi
        cmp     si,dx
        jb      short one_ibag
finish_ibags:
        mov     ebx,[ebp+saved_shdr]
        mov     edx,[ebp+compact_data]
        mov     ecx,[ebp+saved_inst]
        mov     esi,[ebp+saved_pgen]
        jmp     remember_header
        nop
        nop

; Each 38-byte preset header becomes program, adjusted bank and bag
; index. The last header has bank 255 and retains the end index.
preset_headers:
        mov     ecx,38
        mov     eax,[ebp+chunk_size]
        cdq
        idiv    ecx
        sub     ebx,ebx
        movzx   edx,ax
        dec     edx
        sub     eax,eax
        mov     ecx,[ebp+compact_data]
        add     ecx,4
        cmp     eax,edx
        jge     short no_presets
        mov     esi,[ebp+compact_data]
        mov     eax,[ebp+source_data]
        mov     [ebp+last_preset],edx
        mov     edi,[ebp+8]
        jmp     short read_preset
        nop
next_preset:
        mov_reg esi,ecx
        mov_reg ecx,edx
read_preset:
        mov     dx,[eax+22]
        add     dl,[edi]
        mov     [esi+1],dl
        mov     dx,[eax+20]
        mov     [esi],dl
        mov     dx,[eax+24]
        mov     [esi+2],dx
        add     eax,38
        inc     ebx
        movzx   esi,bx
        lea     edx,[ecx+4]
        cmp     esi,[ebp+last_preset]
        jl      short next_preset
        mov     [ebp+8],edi
        mov     [ebp+next_output],edx
        jmp     short last_header
        nop
        nop
no_presets:
        mov     [ebp+next_output],ecx
        mov     ecx,[ebp+compact_data]
        mov     eax,[ebp+source_data]
last_header:
        mov     byte ptr [ecx+1],0ffh
        mov     ax,[eax+24]
        mov     [ecx+2],ax
        restore_chunks
        mov     edi,[ebp+compact_data]
        jmp     finish_chunk
        nop
        nop
        nop

preset_bags:
        chunk_records 2
        movsx   ecx,ax
        sub     edx,edx
        cmp     dx,cx
        jae     short no_pbags
        lea     edi,[ecx-3]
        mov_reg eax,edi
        xor     ax,cx
        jl      short few_pbags
        cmp     dx,di
        jae     short few_pbags
        mov     esi,[ebp+compact_data]
        mov     eax,[ebp+source_data]
three_pbags:
        index_triple eax,esi,0,4
        add     dx,3
        cmp     dx,di
        jb      short three_pbags
one_pbag:
        index_single eax,esi,0,4
        inc     edx
        cmp     dx,cx
        jb      short one_pbag
        mov_reg eax,esi
        jmp     short finish_pbags
few_pbags:
        mov     esi,[ebp+compact_data]
        mov     eax,[ebp+source_data]
        jmp     short one_pbag
no_pbags:
        mov     eax,[ebp+compact_data]
finish_pbags:
        restore_chunks
        mov     edi,[ebp+compact_data]
        mov     [ebp+saved_pbag],edi
        jmp     remember_header
        nop
        nop

preset_generators:
        chunk_records 2
        cwde
        sub     edi,edi
        cmp     di,ax
        jae     short no_pgens
        mov     esi,[ebp+compact_data]
        mov     ebx,[ebp+source_data]
        mov     [ebp+pgen_count],eax
one_pgen:
        compact_generator
        add     esi,3
        inc     edi
        cmp     di,[ebp+pgen_count]
        jb      short one_pgen
        mov_reg eax,esi
        jmp     short finish_pgens
        nop
no_pgens:
        mov     eax,[ebp+compact_data]
finish_pgens:
        mov     ebx,[ebp+saved_shdr]
        mov     edx,[ebp+saved_ibag]
        mov     ecx,[ebp+saved_inst]
        mov     esi,[ebp+compact_data]
        jmp     remember_header

; Instrument headers retain the two-byte index following the name.
instrument_headers:
        mov     ecx,22
        mov     eax,[ebp+chunk_size]
        cdq
        idiv    ecx
        movsx   edx,ax
        sub     esi,esi
        cmp     si,dx
        jae     short no_instruments
        lea     ecx,[edx-3]
        mov_reg eax,ecx
        xor     ax,dx
        jl      short few_instruments
        cmp     si,cx
        jae     short few_instruments
        mov     eax,[ebp+compact_data]
        mov     edi,[ebp+source_data]
three_instruments:
        index_triple edi,eax,20,22
        add     si,3
        cmp     si,cx
        jb      short three_instruments
        mov_reg ecx,edi
        jmp     short one_instrument
few_instruments:
        mov     eax,[ebp+compact_data]
        mov     ecx,[ebp+source_data]
one_instrument:
        index_single ecx,eax,20,22
        inc     esi
        cmp     si,dx
        jb      short one_instrument
finish_instruments:
        mov     ebx,[ebp+saved_shdr]
        mov     edx,[ebp+saved_ibag]
        mov     ecx,[ebp+compact_data]
        mov     esi,[ebp+saved_pgen]
        jmp     short remember_header
        nop
no_instruments:
        mov     eax,[ebp+compact_data]
        jmp     short finish_instruments
        nop
        nop
        nop
few_ibags:
        mov     eax,[ebp+compact_data]
        jmp     one_ibag
no_ibags:
        mov     eax,[ebp+compact_data]
        jmp     finish_ibags

instrument_generators:
        chunk_records 2
        sub     edi,edi
        cmp     di,ax
        jae     short no_igens
        mov     esi,[ebp+compact_data]
        mov     ebx,[ebp+source_data]
        mov     [ebp+igen_count],eax
        jmp     short one_igen
next_igen:
        mov_reg esi,eax
one_igen:
        compact_generator
        lea     eax,[esi+3]
        inc     edi
        cmp     di,[ebp+igen_count]
        jb      short next_igen
finish_igens:
        mov     ebx,[ebp+saved_shdr]
        mov     ecx,[ebp+compact_data]
        mov     [ebp+saved_igen],ecx
        mov     edx,[ebp+saved_ibag]
        mov     ecx,[ebp+saved_inst]
        mov     esi,[ebp+saved_pgen]
remember_header:
        mov     edi,[ebp+saved_phdr]
        jmp     save_output
no_igens:
        mov     eax,[ebp+compact_data]
        jmp     short finish_igens
        nop
        nop
        nop

; A sample header contains four word offsets as dwords. Copy these
; sixteen-byte records before rebasing the DRAM samples.
copy_header macro delta
        mov     edx,[ebx+delta]
        mov     [eax+delta],edx
        mov     edx,[ebx+delta+4]
        mov     [eax+delta+4],edx
        mov     edx,[ebx+delta+8]
        mov     [eax+delta+8],edx
        mov     edx,[ebx+delta+12]
        mov     [eax+delta+12],edx
        endm

sample_headers:
        chunk_records 4
        movsx   esi,ax
        sub     ecx,ecx
        cmp     cx,si
        jae     no_samples
        lea     edi,[esi-3]
        mov_reg eax,edi
        xor     ax,si
        jl      few_samples
        cmp     cx,di
        jae     few_samples
        mov     eax,[ebp+compact_data]
        mov     ebx,[ebp+source_data]
three_samples:
        copy_header 0
        copy_header 16
        copy_header 32
        add     ebx,48
        add     eax,48
        add     cx,3
        cmp     cx,di
        jb      short three_samples
one_sample:
        copy_header 0
        add     ebx,16
        add     eax,16
        inc     ecx
        cmp     cx,si
        jb      short one_sample

; Skip leading ROM samples. The first zero start marks the beginning of
; the block in DRAM, following the 48 lead words and two filter words.
find_dram:
        mov     [ebp+next_output],eax
        sub     ecx,ecx
        cmp     cx,si
        jae     short finish_samples
        lea     edx,[esi-3]
        mov_reg eax,edx
        xor     ax,si
        jl      short few_headers
        cmp     cx,dx
        jae     short few_headers
        sub     edi,edi
        mov     eax,[ebp+compact_data]
test_three:
        rept    3
        mov     ebx,[eax]
        and     ebx,ebx
        je      short starts_here
        inc     ecx
        add     eax,16
        endm
        add     di,3
        cmp     di,dx
        jb      short test_three
        mov_reg ecx,edi
        jmp     short test_one
        nop
        nop
few_headers:
        mov     eax,[ebp+compact_data]
test_one:
        mov     edx,[eax]
        and     edx,edx
        je      short check_sample
        inc     ecx
        add     eax,16
        cmp     cx,si
        jb      short test_one
finish_samples:
        mov     ebx,[ebp+compact_data]
        mov     edx,[ebp+saved_ibag]
        mov     ecx,[ebp+saved_inst]
        mov     esi,[ebp+saved_pgen]
        mov     edi,[ebp+saved_phdr]
        jmp     finish_chunk
        nop
        nop
few_samples:
        mov     eax,[ebp+compact_data]
        mov     ebx,[ebp+source_data]
        jmp     one_sample
        nop
no_samples:
        mov     eax,[ebp+compact_data]
        jmp     find_dram

adjust_word macro delta
        mov     edx,[ebp+8]
        movsx   edx,word ptr [edx]
        mov     edx,bank_start[edx*4]
        mov     edi,[eax+delta]
        lea     edx,[edx+edi+lead_words+2]
        mov     [eax+delta],edx
        endm

starts_here:
        mov_reg edx,ebx
check_sample:
        cmp     cx,si
        jae     short finish_samples
relocate_sample:
        mov     edi,[ebp+8]
        movsx   edi,word ptr [edi]
        mov     edi,bank_start[edi*4]
        lea     edx,[edi+edx+lead_words+2]
        mov     [eax],edx
        adjust_word 4
        adjust_word 8
        adjust_word 12
        add     eax,16
        inc     ecx
        cmp     cx,si
        jae     finish_samples
        mov     edx,[eax]
        jmp     short relocate_sample

check_bag_or_generators:
        cmp     eax,tag_pbag
        je      preset_bags
        cmp     eax,tag_igen
        je      instrument_generators
bad_directory:
        mov     ax,1
        jmp     short presets_done
no_chunks:
        mov_reg edx,ecx

; Install the address of the trailing directory and report total used.
check_directory:
        and     esi,esi
        je      short bad_directory
        irp     entry,<pbag,pgen,inst_table,ibag,igen,shdr>
        cmp     dword ptr [ebp+entry],0
        je      short bad_directory
        endm
        mov_reg edi,edx
        lea     esi,[ebp+phdr]
        cld
        mov     ecx,7
        rep movsd
        movsx   ecx,word ptr [eax]
        mov     bank_preset[ecx*4],edx
        add     edx,7*4
        sub     edx,[eax+10h]
        mov     [eax+26h],edx
        sub     eax,eax
presets_done:
        pop     ebx
        pop     esi
        pop     edi
        leave
        ret     4
        nop

check_headers:
        cmp     eax,tag_phdr
        je      preset_headers
        cmp     eax,tag_shdr
        je      sample_headers
        cmp     eax,tag_inst
        je      instrument_headers
        jmp     short bad_directory
        nop
skip_modulators:
        restore_chunks
        mov     edi,[ebp+saved_phdr]
        mov     eax,[ebp+compact_data]
save_output:
        mov     [ebp+next_output],eax
finish_chunk:
        movzx   eax,word ptr [ebp+chunk_size]
        mov     [ebp+next_input],eax
        mov     eax,[ebp+source_data]
        add     [ebp+next_input],eax
        cmp     dword ptr [ebp+bytes_left],0
        jne     next_chunk

; Materialize the register-held pointers for the final seven-dword copy.
        mov     [ebp+result_phdr],edi
        mov     eax,[ebp+8]
        mov     [ebp+shdr],ebx
        mov     edi,[ebp+saved_igen]
        mov     [ebp+igen],edi
        mov     [ebp+ibag],edx
        mov     [ebp+inst_table],ecx
        mov     [ebp+pgen],esi
        mov     ecx,[ebp+saved_pbag]
        mov     [ebp+pbag],ecx
        mov     esi,[ebp+result_phdr]
        mov     [ebp+phdr],esi
        mov     edx,[ebp+next_output]
        jmp     check_directory
        .errnz  $-___sbkload_code-0c9ch

; Both loaders use an 8 KiB input buffer. Bank samples are words.
; The waveform loader also accepts unsigned bytes.
written         equ _awe32Scratch+8
total_words     equ _awe32Scratch+12
preset_bytes    equ _awe32Scratch+16
word_block      equ 4096
byte_block      equ 8192
trailing_words  equ 10
sample_bias     equ lead_words+2

AWE32STREAMSAMPLE:
        push    ebp
        mov_reg ebp,esp
        push    edi
        push    esi
        mov     edi,written
        mov     eax,total_words
        cmp     edi,eax
        jb      short sample_pending
        mov     ax,1
        jmp     short sample_done
        nop
        nop
sample_pending:
        mov     esi,[ebp+8]
        sub     ecx,ecx
        and     edi,edi
        jne     short sample_remaining
        movsx   edx,word ptr [esi]
        mov     bank_preset[edx*4],ecx
sample_remaining:
        sub     eax,edi
        cmp     eax,word_block
        jbe     short sample_last
        push    word_block
        jmp     short sample_block
        nop
sample_last:
        push    eax
sample_block:
        push    edi
        movsx   eax,word ptr [esi]
        push    bank_start[eax*4]
        push    16
        push    dword ptr [esi+12]
        call    write_samples
        add     written,word_block
        sub     eax,eax
sample_done:
        pop     esi
        pop     edi
        leave
        ret     4

; Locate the sample and preset lists. The loader accepts up to
; 500 bytes of INFO subchunks. The optional ifil record must say 1.0.
tag_riff        equ 46464952h
tag_sfbk_upper  equ 4b424653h
tag_sfbk_lower  equ 6b626673h
tag_list        equ 5453494ch
tag_info        equ 4f464e49h
tag_ifil        equ 6c696669h
tag_snam        equ 6d616e73h

riff_size       equ 12
info_size       equ 16
bank_number     equ 20
font_request    equ 28

        .errnz  $-___sbkload_code-0d04h
AWE32SFONTLOADREQUEST:
        sub     esp,12
        push    edi
        push    esi
        push    ebx
        mov     eax,[esp+font_request]
        mov     ax,[eax]
        mov     [esp+bank_number],eax
        ax_imm8 cmp,ax,bank_count
        jl      short check_riff
        mov     ax,4
        jmp     font_done
check_riff:
        mov     eax,[esp+font_request]
        mov     edx,[eax+12]
        cmp     dword ptr [edx],tag_riff
        jne     bad_font
        mov     eax,[edx+8]
        cmp     eax,tag_sfbk_upper
        je      short check_info
        cmp     eax,tag_sfbk_lower
        jne     bad_font
check_info:
        mov     eax,[edx+4]
        add     eax,8
        mov     [esp+riff_size],eax
        lea     ebx,[edx+24]
        cmp     dword ptr [edx+12],tag_list
        jne     short bad_font
        cmp     dword ptr [edx+20],tag_info
        jne     short bad_font
        mov     eax,[edx+16]
        mov     [esp+info_size],eax
        add     eax,-4
        cmp     eax,500
        ja      short bad_font
        and     eax,eax
        je      short empty_info
        mov_reg esi,eax
        mov_reg eax,ebx
read_info:
        lea     edi,[eax+8]
        mov     ecx,[eax+4]
        cmp     dword ptr [eax],tag_ifil
        jne     short skip_info
        cmp     ecx,4
        jne     short bad_font
        mov     eax,[edi]
        add     edi,4
        movzx   ebx,ax
        cmp     bx,1
        jne     short bad_font
        shr     eax,16
        movzx   eax,ax
        and     ax,ax
        jne     short bad_font
        mov_reg eax,edi
        jmp     short next_info
skip_info:
        lea     eax,[eax+ecx+8]
next_info:
        add     ecx,8
        sub     esi,ecx
        jne     short read_info
check_names:
        lea     ecx,[eax+20]
        cmp     dword ptr [eax+12],tag_snam
        je      short sample_offsets
bad_font:
        mov     ax,2
        jmp     font_done
empty_info:
        mov_reg eax,ebx
        jmp     short check_names

; Return the file position after snam and the following chunk header.
; Count the words left in the list, then check the DRAM bank.
sample_offsets:
        sub     ecx,edx
        mov     edx,[esp+font_request]
        mov     [edx+26],ecx
        mov     edx,[eax+16]
        lea     edx,[edx+ecx+8]
        mov     ecx,[esp+font_request]
        mov     [ecx+26],edx
        mov     ecx,[eax+4]
        add     ecx,-20
        sub     ecx,[eax+16]
        and     ecx,ecx
        jge     short count_words
        sub     ecx,ecx
count_words:
        shr     ecx,1
        movsx   edx,word ptr [esp+bank_number]
        mov     esi,bank_start[edx*4+4]
        sub     esi,bank_start[edx*4]
        lea     edx,[ecx+sample_bias]
        cmp     edx,esi
        jbe     short prepare_stream
        mov     ax,3
        jmp     short font_done
prepare_stream:
        mov     written,0
        mov     total_words,ecx
        add     ecx,word_block-1
        mov_reg edx,ecx
        sar     edx,11
        shr     edx,20
        add     edx,ecx
        sar     edx,12
        mov     ecx,[esp+font_request]
        mov     [ecx+24],dx
        mov     eax,[eax+4]
        mov     ecx,[esp+info_size]
        lea     ecx,[ecx+eax+40]
        mov     eax,[esp+font_request]
        mov     [eax+30],ecx
        mov     eax,[esp+riff_size]
        sub     eax,ecx
        mov     ecx,[esp+font_request]
        mov     [ecx+34],eax
        mov     preset_bytes,eax
        sub     eax,eax
font_done:
        pop     ebx
        pop     esi
        pop     edi
        add     esp,12
        ret     4
        nop
        nop

; Waveform requests accept versions 1.00 and 1.01 and at most one
; channel. The compact directory needs 88 bytes.
wp_v1           equ 100h
wp_v101         equ 101h
wp_bank         equ 10
wp_buffer       equ 12
wp_directory    equ 16
wp_length       equ 20
wp_rate         equ 24
wp_width        equ 28
wp_channels     equ 30
wp_loop         equ 32
wp_start        equ 34
wp_end          equ 38
wp_release      equ 42

        .errnz  $-___sbkload_code-0e7ch
AWE32WPLOADREQUEST:
        mov     edx,[esp+4]
        mov     cx,[edx+wp_bank]
        cmp     cx,bank_count
        jl      short wave_version
        mov     ax,4
        jmp     request_done
        nop
wave_version:
        mov     ax,[edx]
        cmp     ax,wp_v101
        je      short wave_channels
        cmp     ax,wp_v1
        je      short wave_channels
        mov     ax,1
        jmp     short request_done
        nop
        nop
        nop
wave_channels:
        cmp     word ptr [edx+wp_channels],1
        jle     short wave_capacity
        mov     ax,2
        jmp     short request_done
        nop
        nop
        nop
wave_capacity:
        movsx   eax,cx
        mov     ecx,bank_start[eax*4+4]
        sub     ecx,bank_start[eax*4]
        mov     eax,[edx+wp_length]
        add     eax,sample_bias
        cmp     eax,ecx
        jbe     short wave_blocks
        mov     ax,3
        jmp     short request_done
        nop
        nop
        nop
wave_blocks:
        mov     written,0
        mov     eax,[edx+wp_length]
        mov     total_words,eax
        mov     word ptr [edx+2],88
        mov     ecx,total_words
        add     ecx,byte_block-1
        mov_reg eax,ecx
        sar     eax,12
        shr     eax,19
        add     eax,ecx
        sar     eax,13
        mov     [edx+4],ax
        cmp     word ptr [edx+wp_width],16
        jne     short request_ok
        add     ax,ax
        mov     [edx+4],ax
request_ok:
        sub     eax,eax
request_done:
        ret     4

; A non-streaming wave is submitted in one call, then drained.
AWE32WPLOADWAVE:
        push    ebp
        mov_reg ebp,esp
        push    esi
        mov     ecx,total_words
        cmp     written,ecx
        jb      short wave_pending
        mov     ax,1
        jmp     short wave_done
wave_pending:
        mov     esi,[ebp+8]
        movsx   eax,word ptr [esi+wp_bank]
        mov     bank_preset[eax*4],0
        push    ecx
        push    0
        movsx   eax,word ptr [esi+wp_bank]
        push    bank_start[eax*4]
        mov     ax,[esi+wp_width]
        push    eax
        push    dword ptr [esi+wp_buffer]
        call    write_samples
        push    trailing_words
        push    total_words
        movsx   eax,word ptr [esi+wp_bank]
        push    bank_start[eax*4]
        push    0
        push    0
        call    write_samples
        mov     eax,total_words
        mov     written,eax
        sub     eax,eax
wave_done:
        pop     esi
        leave
        ret     4
        nop
        nop

AWE32WPSTREAMWAVE:
        push    ebp
        mov_reg ebp,esp
        push    edi
        push    esi
        push    ebx
        mov     ecx,written
        and     ecx,ecx
        jne     short wave_remaining
        mov     eax,[ebp+8]
        movsx   eax,word ptr [eax+wp_bank]
        mov     bank_preset[eax*4],0
wave_remaining:
        mov     ebx,total_words
        cmp     ecx,ebx
        jb      short wave_format
        mov     ax,1
        jmp     short wave_stream_done
        nop
        nop
wave_format:
        sub     ebx,ecx
        mov     edx,[ebp+8]
        mov     ax,[edx+wp_width]
        ax_imm8 cmp,ax,16
        jne     short wave_bytes
        mov     di,word_block
        jmp     short choose_count
        nop
        nop
        nop
wave_bytes:
        mov     di,byte_block
choose_count:
        movsx   esi,word ptr [edx+wp_bank]
        mov     esi,bank_start[esi*4]
        movzx   edi,di
        cmp     ebx,edi
        jbe     short last_wave_block
        push    edi
        jmp     short wave_block
        nop
        nop
        nop
last_wave_block:
        push    ebx
wave_block:
        push    ecx
        push    esi
        push    eax
        push    dword ptr [edx+wp_buffer]
        call    write_samples
        mov     eax,written
        cmp     ebx,edi
        ja      short more_wave_blocks
        add     ebx,eax
        mov     written,ebx
        push    trailing_words
        push    ebx
        push    esi
        push    0
        push    0
        call    write_samples
        jmp     short wave_stream_ok
more_wave_blocks:
        add     edi,eax
        mov     written,edi
wave_stream_ok:
        sub     eax,eax
wave_stream_done:
        pop     ebx
        pop     esi
        pop     edi
        leave
        ret     4
        nop
        nop
        nop
        .errnz  $-___sbkload_code-1044h

; Build one compact preset with one instrument and one sample. The
; directory uses the same pointer order as AWE32SETPRESETS. Its seven
; instrument generators immediately follow the sample header.
AWE32WPBUILDSFONT:
        push    ebp
        mov_reg ebp,esp
        push    edi
        push    esi
        push    ebx
        mov     ebx,[ebp+8]
        mov     edi,[ebx+wp_directory]
        lea     eax,[edi+28]
        mov     [edi],eax
        lea     eax,[edi+36]
        mov     [edi+4],eax
        lea     eax,[edi+40]
        mov     [edi+8],eax
        lea     eax,[edi+43]
        mov     [edi+12],eax
        lea     eax,[edi+47]
        mov     [edi+16],eax
        lea     esi,[edi+67]
        mov     [edi+20],esi
        lea     eax,[edi+51]
        mov     [edi+24],eax

; Program zero, its end marker and the two bag boundaries.
        mov     byte ptr [edi+28],0
        mov     ax,[ebx+wp_bank]
        mov     [edi+29],al
        mov     word ptr [edi+30],0
        mov     byte ptr [edi+32],0
        mov     byte ptr [edi+33],0ffh
        mov     ax,1
        mov     [edi+34],ax
        mov     word ptr [edi+36],0
        mov     [edi+38],ax
        mov     byte ptr [edi+40],41
        mov     word ptr [edi+41],0
        mov     word ptr [edi+43],0
        mov     [edi+45],ax
        mov     word ptr [edi+47],0
        mov     word ptr [edi+49],7

; Resolve all four addresses relative to the beginning of sample data.
        movsx   eax,word ptr [ebx+wp_bank]
        mov     ecx,bank_start[eax*4]
        lea     eax,[ecx+sample_bias]
        mov     [edi+51],eax
        movsx   eax,word ptr [ebx+wp_bank]
        mov     eax,bank_start[eax*4]
        mov     edx,[ebx+wp_length]
        lea     eax,[edx+eax+sample_bias-1]
        mov     [edi+55],eax
        cmp     word ptr [ebx],wp_v101
        jne     short default_loop
        cmp     word ptr [ebx+wp_loop],0
        je      short default_loop
        mov     eax,[ebx+wp_start]
        lea     eax,[ecx+eax+sample_bias]
        mov     [edi+59],eax
        mov     eax,[ebx+wp_end]
        lea     eax,[ecx+eax+sample_bias]
        jmp     short loop_end
        nop
default_loop:
        movsx   ecx,word ptr [ebx+wp_bank]
        mov     ecx,bank_start[ecx*4]
        add     ecx,sample_bias
        mov     [edi+59],ecx
        add     eax,-3
loop_end:
        mov     [edi+63],eax

; Version 1.01 uses the release field. Version 1.00 retains 127.
        mov     byte ptr [esi],48
        mov     ax,127
        mov     [esi+1],ax
        mov     byte ptr [esi+3],37
        mov     [esi+4],ax
        mov     byte ptr [esi+6],38
        cmp     word ptr [ebx],wp_v101
        jne     short store_release
        movsx   eax,word ptr [ebx+wp_release]
        shl     eax,2
        push    eax
        push    38
        call    convert_generator
store_release:
        mov     [esi+7],ax
        mov     byte ptr [esi+9],36
        mov     word ptr [esi+10],7fffh
        mov     byte ptr [esi+12],55
        mov     eax,[ebx+wp_rate]
        cmp     eax,8000
        jne     short other_rates
        mov     word ptr [esi+13],8955
        jmp     short publish_wave
rate_44100:
        mov     word ptr [esi+13],6000
        jmp     short publish_wave
rate_22050:
        mov     word ptr [esi+13],7200
        jmp     short publish_wave
rate_11025:
        mov     word ptr [esi+13],8400
publish_wave:
        mov     byte ptr [esi+15],54
        mov     ax,[ebx+wp_loop]
        mov     [esi+16],ax
        mov     byte ptr [esi+18],53
        mov     word ptr [esi+19],0
        movsx   eax,word ptr [ebx+wp_bank]
        mov     bank_preset[eax*4],edi
wave_built:
        sub     eax,eax
        pop     ebx
        pop     esi
        pop     edi
        leave
        ret     4

; Unsupported rates return zero without publishing the directory.
other_rates:
        cmp     eax,11025
        je      short rate_11025
        cmp     eax,22050
        je      short rate_22050
        cmp     eax,44100
        je      short rate_44100
        jmp     short wave_built
        nop

; A voice match requires the combined channel and key plus both
; identifying bytes. Release both envelopes of each matching voice.
release_envelope macro bank,field
        mov_reg eax,edi
        or      ah,bank
        push    eax
        mov     ax,_awe32GChannel[ebx+field]
        or      ah,80h
        push    eax
        call    AWE32REGW
        endm

        .errnz  $-___sbkload_code-11cch
__AWE32NOTEOFF:
        push    ebp
        mov_reg ebp,esp
        push    edi
        push    esi
        push    ebx
        movzx   eax,word ptr [ebp+20]
        shl     eax,8
        movzx   esi,word ptr [ebp+8]
        or      esi,eax
        sub     edi,edi
        mov     cx,_awe32NumG
        cmp     di,cx
        jae     short note_off_done
match_note:
        movzx   eax,di
        lea     ebx,[eax+eax*4]
        shl     ebx,2
        cmp     _awe32GChannel[ebx],si
        jne     short next_note
        movzx   eax,byte ptr [ebp+16]
        cmp     byte ptr _awe32GChannel[ebx+2],al
        jne     short next_note
        movzx   eax,byte ptr [ebp+12]
        cmp     byte ptr _awe32GChannel[ebx+3],al
        jne     short next_note
        mov     _awe32GChannel[ebx],unused_voice
        release_envelope 54h,8
        release_envelope 74h,10
        mov     cx,_awe32NumG
next_note:
        inc     edi
        cmp     di,cx
        jb      short match_note
note_off_done:
        sub     eax,eax
        pop     ebx
        pop     esi
        pop     edi
        leave
        ret     16
        nop
        nop

        .errnz  $-___sbkload_code-1264h
__AWE32ISPLAYING:
        push    ebp
        mov_reg ebp,esp
        push    edi
        push    esi
        push    ebx
        movzx   eax,word ptr [ebp+20]
        shl     eax,8
        movzx   ecx,word ptr [ebp+8]
        or      ecx,eax
        sub     esi,esi
        mov     ax,_awe32NumG
        cmp     si,ax
        jae     short not_playing
        mov     bx,[ebp+16]
find_voice:
        movzx   edx,si
        lea     edi,[edx+edx*4]
        shl     edi,2
        cmp     _awe32GChannel[edi],cx
        jne     short next_voice
        movzx   edx,bl
        cmp     byte ptr _awe32GChannel[edi+2],dl
        jne     short next_voice
        movzx   edx,byte ptr [ebp+12]
        cmp     byte ptr _awe32GChannel[edi+3],dl
        je      short voice_found
next_voice:
        inc     esi
        cmp     si,ax
        jb      short find_voice
not_playing:
        sub     eax,eax
        jmp     short playing_done
        nop

; Test the 24-bit current address against the loop. A loop shorter
; than ten words is the silent tail once the address is inside it.
voice_found:
        mov_reg ebx,esi
        mov_reg eax,ebx
        or      ah,4
        push    eax
        call    AWE32REGRDW
        mov_reg edi,eax
        and     edi,0ffffffh
        mov_reg eax,ebx
        or      ah,70h
        push    eax
        call    AWE32REGRDW
        mov_reg esi,eax
        and     esi,0ffffffh
        or      bh,60h
        push    ebx
        call    AWE32REGRDW
        and     eax,0ffffffh
        lea     ecx,[eax+trailing_words]
        cmp     ecx,esi
        jbe     short playing
        cmp     edi,eax
        jb      short playing
        cmp     edi,esi
        jbe     short not_playing
playing:
        mov     ax,1
playing_done:
        pop     ebx
        pop     esi
        pop     edi
        leave
        ret     16

        .errnz  $-___sbkload_code-130ch
___sbkload_ecode:
        nosmart
        lea     eax,loader_data+204h
        smart
        ret
        nop
        .errnz  $-___sbkload_code-1314h
        end
