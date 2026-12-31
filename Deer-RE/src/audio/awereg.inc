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
