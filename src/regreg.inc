; Shared 386 register encodings for NASM ports of TASM sources.
; The period assembler uses the register-destination (D=1) form
; even when either direction would encode the same two registers.
; NASM normally chooses D=0. Keep mnemonic and register operands at
; each use, and let NASM compute the ModR/M byte. Only the byte and
; dword general registers occur in these forms.
%macro regset 9
    %assign %%width %1
    %rotate 1
    %assign %%id 0
    %rep 8
        %assign id_%1 %%id
        %assign wide_%1 %%width
        %assign %%id %%id + 1
        %rotate 1
    %endrep
%endmacro

regset 0, al, cl, dl, bl, ah, ch, dh, bh
regset 1, eax, ecx, edx, ebx, esp, ebp, esi, edi

%define op_add 02h
%define op_or  0ah
%define op_adc 12h
%define op_sbb 1ah
%define op_sub 2ah
%define op_xor 32h
%define op_cmp 3ah
%define op_mov 8ah

%macro rr 3
    %if wide_%2 != wide_%3
        %error "expected two registers of the same width"
    %endif
    db (op_%1) + (wide_%2), 0c0h + (id_%2) * 8 + (id_%3)
%endmacro
