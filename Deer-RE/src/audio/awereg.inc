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
        if      (value) lt -80h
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
