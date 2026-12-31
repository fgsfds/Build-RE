; Creative AWE32 hardware detection and initialization.
; The register routines in midieng.asm use Pascal arguments in dword slots.
        .386p
        .model flat
        .data
        extrn   _awe32BaseAddx:word
        extrn   _awe32DramSize:dword, _awe32NumG:word
        extrn   _awe32GChannel:word, _awe32Scratch:dword
        ; Offsets in the original HARDWARE data segment. The two
        ; 128-word initialization tables follow a four-byte marker.
data_start label word
first_bank equ data_start+4
second_bank equ first_bank+128*2
        .code
        extrn   AWE32REGW:near, AWE32REGDW:near, AWE32REGRW:near
        include awereg.inc
        public  ___hardware_code, ___hardware_ecode
        public  AWE32DETECT, AWE32INITHARDWARE, AWE32TERMINATE

; Keep both data markers as LEA, without substituting MOV immediate.
        nosmart
___hardware_code:
        lea     eax,data_start
        smart
        ret
        nop

; A Blaster base below 300h needs the AWE port displacement. A larger
; address may already include it. Restore the previous base on failure.
AWE32DETECT:
        push    ebp
        mov_reg ebp,esp
        push    esi
        mov     si,_awe32BaseAddx
        mov     ax,[ebp+8]
        mov     _awe32BaseAddx,ax
        cmp     ax,300h
        jb      short add_base
        call    probe
        and     ax,ax
        jz      short found
        mov     ax,_awe32BaseAddx
add_base:
        add     ax,400h
        mov     _awe32BaseAddx,ax
        call    probe
        and     ax,ax
        jnz     short restore_base
found:
        sub     eax,eax
        jmp     short detected
        nop
restore_base:
        mov     _awe32BaseAddx,si
        mov     ax,1
detected:
        pop     esi
        leave
        ret     4

; TASM selects the accumulator form with a word immediate. High C
; uses the shorter Group 1 opcode 83h with a sign-extended byte.
; The only operations here are ADD /0, AND /4 and CMP /7 on AX.
ax_imm8 macro operation,dest,value,trailing
        local   selector
        ifb     <value>
        .err
        endif
        ifnb    <trailing>
        .err
        endif
        ifdifi  <dest>,<ax>
        .err
        endif
        if      (value) lt 0
        .err
        endif
        if      (value) gt 7fh
        .err
        endif
        ifidni  <operation>,<add>
selector equ 0
        endif
        ifidni  <operation>,<and>
selector equ 4
        endif
        ifidni  <operation>,<cmp>
selector equ 7
        endif
        ifndef  selector
        .err
        endif
        db      66h,83h,0c0h+(selector shl 3)+reg_eax,value
        endm

; Reject a floating bus before matching the hardware signature. The last
; three checks each sample the register again.
probe:
        push    edi
        push    esi
        push    ebx
        mov     di,7800h
        push    edi
        call    AWE32REGRW
        cmp     ax,0ffffh
        je      short absent
        mov     si,141dh
        push    esi
        call    AWE32REGRW
        cmp     ax,0ffffh
        je      short absent
        mov     bx,141eh
        push    ebx
        call    AWE32REGRW
        cmp     ax,0ffffh
        je      short absent
        push    141fh
        call    AWE32REGRW
        cmp     ax,0ffffh
        je      short absent
        push    edi
        call    AWE32REGRW
        ax_imm8 and,ax,0ch
        cmp     al,0ch
        jne     short absent
        push    esi
        call    AWE32REGRW
        ax_imm8 and,ax,58h
        cmp     al,58h
        jne     short absent
        push    ebx
        call    AWE32REGRW
        ax_imm8 and,ax,3
        cmp     al,3
        jne     short absent
        sub     eax,eax
        jmp     short probed
        nop
        nop
        nop
absent:
        mov     ax,1
probed:
        pop     ebx
        pop     esi
        pop     edi
        ret

; Wait for the 16-bit sample counter to reach its target. The carry from
; CMP survives LEA, limiting the loop to 65536 reads even on a stalled card.
wait_samples:
        push    ebp
        mov_reg ebp,esp
        push    edi
        push    esi
        push    ebx
        mov     si,161bh
        push    esi
        call    AWE32REGRW
        mov_reg ebx,eax
        add     bx,[ebp+8]
        sub     edi,edi
sample:
        push    esi
        call    AWE32REGRW
        cmp     ax,bx
        je      short waited
        cmp     edi,0ffffh
        lea     edi,[edi+1]
        jb      short sample
waited:
        pop     ebx
        pop     esi
        pop     edi
        leave
        ret     4
        nop
        nop
        nop

; The index carries the voice number in the low five bits of each selector.
voice_reg macro index_reg,high_byte,value,writer
        mov_reg eax,index_reg
        or      ah,high_byte
        push    eax
        push    value
        call    writer
        endm

reset_words:
        push    edi
        push    esi
        push    ebx
        mov     bx,80h
        mov     di,0ff00h
        sub     esi,esi
next_word_voice:
        voice_reg esi,54h,ebx,AWE32REGW
        voice_reg esi,66h,0,AWE32REGW
        voice_reg esi,74h,0,AWE32REGW
        voice_reg esi,08h,0,AWE32REGW
        voice_reg esi,18h,edi,AWE32REGW
        voice_reg esi,28h,0,AWE32REGW
        voice_reg esi,38h,0,AWE32REGW
        voice_reg esi,48h,18h,AWE32REGW
        voice_reg esi,58h,18h,AWE32REGW
        voice_reg esi,68h,0,AWE32REGW
        voice_reg esi,76h,0,AWE32REGW
        voice_reg esi,56h,0,AWE32REGW
        voice_reg esi,46h,0,AWE32REGW
        voice_reg esi,44h,0,AWE32REGW
        voice_reg esi,64h,0,AWE32REGW
        inc     esi
        cmp     si,32
        jb      next_word_voice
        pop     ebx
        pop     esi
        pop     edi
        ret
        nop
        nop
        nop

reset_dwords:
        push    edi
        push    esi
        push    2
        call    wait_samples
        mov     edi,0ffffh
        sub     esi,esi
next_dword_voice:
        voice_reg esi,10h,0,AWE32REGDW
        voice_reg esi,30h,edi,AWE32REGDW
        voice_reg esi,60h,0,AWE32REGDW
        voice_reg esi,70h,0,AWE32REGDW
        push    esi
        push    0
        call    AWE32REGDW
        voice_reg esi,20h,edi,AWE32REGDW
        voice_reg esi,04h,0,AWE32REGDW
        voice_reg esi,50h,0,AWE32REGDW
        voice_reg esi,40h,0,AWE32REGDW
        inc     esi
        cmp     si,32
        jb      short next_dword_voice
        pop     esi
        pop     edi
        ret

write_pair macro code,value
        push    code
        push    value
        call    AWE32REGDW
        endm

; Four selectors take 32 words apiece. DI advances through the table.
init_bank macro command,offsets
        local   send
        sub     esi,esi
send:
        mov_reg eax,esi
        or      ah,command
        push    eax
        movzx   eax,di
        mov     ax,offsets[eax*2]
        push    eax
        inc     edi
        call    AWE32REGW
        inc     esi
        cmp     si,32
        jb      short send
        endm

; On the two middle passes, set bit 15 for odd voices. SI is the word
; index across all four selectors, BX the index in this one bank.
init_alternate macro command,offsets,padding
        local   send,even_voice,merge
        sub     ebx,ebx
send:
        mov_reg eax,ebx
        or      ah,command
        push    eax
        test    bl,1
        jz      short even_voice
        mov     ax,8000h
        jmp     short merge
        if      padding
        nop
        nop
        endif
even_voice:
        sub     eax,eax
merge:
        movzx   ecx,si
        or      ax,offsets[ecx*2]
        push    eax
        inc     esi
        call    AWE32REGW
        inc     ebx
        cmp     bx,32
        jb      short send
        endm

write_word macro code,value
        push    code
        push    value
        call    AWE32REGW
        endm

load_tables:
        push    edi
        push    esi
        push    ebx
        write_word 1414h,0
        mov     si,1415h
        write_word esi,0
        write_word 1416h,0
        write_word esi,0

        sub     edi,edi
        init_bank 24h,first_bank
        init_bank 26h,first_bank
        init_bank 34h,first_bank
        init_bank 36h,first_bank
        push    400h
        call    wait_samples
        sub     esi,esi
        init_alternate 24h,first_bank,0
        init_alternate 26h,first_bank,1
        init_alternate 34h,first_bank,1
        init_alternate 36h,first_bank,1
        sub     esi,esi
clear_bank:
        voice_reg esi,14h,0,AWE32REGDW
        inc     esi
        cmp     si,20
        jb      short clear_bank
        sub     esi,esi
        init_alternate 24h,second_bank,1
        init_alternate 26h,second_bank,1
        init_alternate 34h,second_bank,1
        init_alternate 36h,second_bank,1
        write_pair 1409h,0
        write_pair 140ah,83h
        write_pair 140dh,8000h
        write_pair 140eh,0
        sub     edi,edi
        init_bank 24h,second_bank
        init_bank 26h,second_bank
        init_bank 34h,second_bank
        init_bank 36h,second_bank
        pop     ebx
        pop     esi
        pop     edi
        ret
        nop

; Program voices 30 and 31 during initialization and shutdown.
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

; Configure voices 0..29 for sample memory transfers. The two paths
; alternate the transfer direction by voice parity.
ram_start equ 200000h
ram_step  equ 8000h

read_sample macro
        push    esi
        call    AWE32REGRW
        endm

measure_dram:
        push    edi
        push    esi
        push    ebx
        write_word 141eh,20h
        mov     di,80h
        mov     esi,40000000h
        sub     ebx,ebx
next_transfer:
        voice_reg ebx,54h,edi,AWE32REGW
        voice_reg ebx,30h,0,AWE32REGDW
        voice_reg ebx,20h,0,AWE32REGDW
        voice_reg ebx,60h,0,AWE32REGDW
        voice_reg ebx,70h,0,AWE32REGDW
        voice_reg ebx,10h,esi,AWE32REGDW
        write_pair ebx,esi
        mov_reg eax,ebx
        or      ah,04h
        test    bl,1
        jz      short even_transfer
        push    eax
        push    6000000h
        jmp     short set_transfer
        nop
even_transfer:
        push    eax
        push    4000000h
set_transfer:
        call    AWE32REGDW
        inc     ebx
        cmp     bx,30
        jb      short next_transfer

; Test the base address first. Each change of the read address needs
; one priming read before the first word can be compared.
        push    1416h
        mov     edi,ram_start
        push    edi
        call    AWE32REGDW
        mov     si,141ah
        write_word esi,0ffffh
        write_word esi,0aaaah
        write_word esi,5555h
        write_word esi,0ddddh
        push    2
        call    wait_samples
        write_pair 1414h,edi
        read_sample
        read_sample
        cmp     ax,0ffffh
        jne     no_ram
        read_sample
        cmp     ax,0aaaah
        jne     no_ram
        read_sample
        cmp     ax,5555h
        jne     no_ram

; Walk the sample address space in 32K-word steps. Stop on a failed
; readback or when the new write aliases the base address.
        mov     bx,1234h
        mov     eax,ram_start
        jmp     short check_ram
        nop
        nop
        nop
advance_ram:
        mov_reg eax,edi
check_ram:
        lea     edi,[eax+ram_step]
        write_pair 1416h,edi
        write_word esi,ebx
        write_word esi,ebx
        write_word esi,ebx
        push    2
        call    wait_samples
        write_pair 1414h,ram_start
        read_sample
        read_sample
        cmp     ax,0ffffh
        jne     short limit_found
        write_pair 1414h,edi
        read_sample
        read_sample
        cmp     ax,1234h
        jne     short limit_found
        read_sample
        cmp     ax,1234h
        jne     short limit_found
        read_sample
        cmp     ax,1234h
        jne     short limit_found
        cmp     edi,1000000h-ram_step
        jbe     advance_ram
limit_found:
        mov_reg eax,edi
        jmp     short save_size
        nop
        nop
        nop
no_ram:
        mov     eax,ram_start
save_size:
        add     eax,-ram_start
        mov     _awe32DramSize,eax
        sub     esi,esi
stop_transfers:
        voice_reg esi,04h,0,AWE32REGDW
        inc     esi
        cmp     si,30
        jb      short stop_transfers
        pop     ebx
        pop     esi
        pop     edi
        ret
        nop
        nop
        nop

; Each channel occupies 20 bytes. Reset the first word and the word
; at offset 14. High C unrolled both clearing loops three times.
clear_channel macro index_reg,index_word,slot
        movzx   index_reg,index_word
        lea     slot,[index_reg+index_reg*4]
        shl     slot,2
        mov     _awe32GChannel[slot],bx
        mov     _awe32GChannel[slot+14],si
        inc     index_reg
        endm

clear_scratch macro zero
        local   next_group
        mov     ax,21
        sub     ecx,ecx
next_group:
        rept 3
        movzx   ecx,cx
        mov     _awe32Scratch[ecx*4+124h],zero
        inc     ecx
        endm
        dec     ax
        jnz     short next_group
        movzx   eax,cx
        mov     _awe32Scratch[eax*4+124h],zero
        endm

AWE32INITHARDWARE:
        push    ebp
        push    edi
        push    esi
        push    ebx
        push    7800h
        call    AWE32REGRW
        ax_imm8 cmp,ax,0ch
        jne     short init_done
        write_word 141dh,59h
        mov     di,141eh
        write_word edi,20h
        mov     si,141fh
        write_word esi,0
        call    reset_words
        call    reset_dwords
        call    load_tables
        cmp     _awe32NumG,30
        ja      short size_memory
        call    setup_voices
size_memory:
        call    measure_dram
        write_word esi,4
        push    edi
        call    AWE32REGRW
        sub     esi,esi
        test    al,40h
        jnz     short reset_channels
init_done:
        sub     eax,eax
        pop     ebx
        pop     esi
        pop     edi
        pop     ebp
        ret
        nop
        nop
reset_channels:
        sub     eax,eax
        mov     cx,_awe32NumG
        cmp     ax,cx
        jae     clear_init_data
        mov     bx,0ffffh
        lea     edx,[ecx-3]
        mov_reg edi,edx
        xor     di,cx
        jl      short last_channels
        cmp     ax,dx
        jae     short last_channels
        mov_reg edi,eax
channel_group:
        clear_channel edi,di,ebp
        clear_channel edi,di,ebp
        clear_channel edi,di,ebp
        ax_imm8 add,ax,3
        cmp     ax,dx
        jb      short channel_group
last_channels:
        clear_channel eax,ax,edx
        cmp     ax,cx
        jb      short last_channels
clear_init_data:
        clear_scratch esi
        jmp     init_done
        nop

AWE32TERMINATE:
        push    edi
        push    esi
        sub     edx,edx
        clear_scratch edx
        mov     di,807fh
        mov     si,31
stop_voice:
        voice_reg esi,54h,edi,AWE32REGW
        and     si,si
        lea     esi,[esi-1]
        jnz     short stop_voice
        push    80h
        call    wait_samples
        call    setup_voices
        sub     eax,eax
        pop     esi
        pop     edi
        ret
        nop
        nop
        nop

        nosmart
___hardware_ecode:
        lea     eax,second_bank+128*2
        ret
        nop
        end
