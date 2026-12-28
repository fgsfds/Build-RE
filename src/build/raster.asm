; "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
; Ken Silverman's official web site: "http://www.advsys.net/ken"
; See the included license file "BUILDLIC.TXT" for license info.
; This file has been modified from Ken Silverman's original release

; NASM port of A_MASM/A.ASM from gamesrc-ver-recreation/build
; at 88ffca1bdb8d93c731f6d02e62ae5119393bc73b, with the April
; 1996 stretchhline path enabled. Follow the Deer-RE port's use of required imports.
; The setup functions write into the instruction stream. Their operands
; and loop bodies must share a writable USE32 segment.

extern _asm1
extern _asm2
extern _asm3
extern _asm4
extern _reciptable
extern _fpuasm
extern _globalx3
extern _globaly3
extern _ylookup

extern _vplce
extern _vince
extern _palookupoffse
extern _bufplce

extern _ebpbak
extern _espbak

; Retain the two original declarations even though no code reads them.
required _pow2char
required _pow2long

segment CODE public use32 class=CODE align=16
bits 32
uppercase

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

; Match the original paragraph padding, including its final odd NOP.
%macro align_code 0
    times ((-($ - $$)) & 15) / 2 xchg ebx, ebx
    times (($ - $$) & 1) nop
%endmacro

align_code
global sethlinesizes_
sethlinesizes_:
    mov byte [machxbits1+2], al
    mov byte [machxbits2+2], al
    mov byte [machxbits3+2], al
    neg al
    mov byte [hxsiz1+2], al
    mov byte [hxsiz2+2], al
    mov byte [hxsiz3+2], al
    mov byte [hxsiz4+2], al
    mov byte [machnegxbits1+2], al

    mov byte [hysiz1+3], bl
    mov byte [hysiz2+3], bl
    mov byte [hysiz3+3], bl
    mov byte [hysiz4+3], bl
    mov byte [hmach3a+2], bl
    mov byte [hmach3b+2], bl
    mov byte [hmach3c+2], bl
    mov byte [hmach3d+2], bl

    mov dword [hoffs1+2], ecx
    mov dword [hoffs2+2], ecx
    mov dword [hoffs3+2], ecx
    mov dword [hoffs4+2], ecx
    mov dword [hoffs5+2], ecx
    mov dword [hoffs6+2], ecx
    mov dword [hoffs7+2], ecx
    mov dword [hoffs8+2], ecx

    mov edx, -1
    rr mov, cl, al
    rr sub, cl, bl
    shr edx, cl
    mov dword [hmach2a+1], edx
    mov dword [hmach2b+1], edx
    mov dword [hmach2c+1], edx
    mov dword [hmach2d+1], edx

    ret

align_code
global setvlinebpl_
setvlinebpl_:
    mov dword [fixchain1a+2], eax
    mov dword [fixchain1b+2], eax
    mov dword [fixchain1m+2], eax
    mov dword [fixchain1t+2], eax
    mov dword [fixchain1s+2], eax
    mov dword [mfixchain1s+2], eax
    mov dword [tfixchain1s+2], eax
    mov dword [fixchain2a+2], eax
    mov dword [fixchain2ma+2], eax
    mov dword [fixchain2mb+2], eax
    mov dword [fixchaint2a+1], eax
    mov dword [fixchaint2b+2], eax
    mov dword [fixchaint2c+2], eax
    mov dword [fixchaint2d+2], eax
    mov dword [fixchaint2e+2], eax
    ret

align_code
global setpalookupaddress_
setpalookupaddress_:
    mov dword [pal1+2], eax
    mov dword [pal2+2], eax
    mov dword [pal3+2], eax
    mov dword [pal4+2], eax
    mov dword [pal5+2], eax
    mov dword [pal6+2], eax
    mov dword [pal7+2], eax
    mov dword [pal8+2], eax
    ret

align_code
global setuphlineasm4_
setuphlineasm4_:
machxbits3: rol eax, 6                     ;xbits
    mov dword [hmach4a+2], eax
    mov dword [hmach4b+2], eax
    rr mov, bl, al
    mov dword [hmach4c+2], eax
    mov dword [hmach4d+2], eax
    mov dword [hmach1a+2], ebx
    mov dword [hmach1b+2], ebx
    mov dword [hmach1c+2], ebx
    mov dword [hmach1d+2], ebx
    ret

    ;Non-256-stuffed ceiling&floor method with NO SHLD!:
    ;yinc&0xffffff00   lea eax, [edx+88888800h]           1     1/2
    ;ybits...xbits     and edx, 88000088h                 1     1/2
    ;ybits             rol edx, 6                         2     1/2
    ;xinc<<xbits       add esi, 88888888h                 1     1/2
    ;xinc>>(32-xbits)  adc al, 88h                        1     1/2
    ;bufplc            mov cl, byte [edx+88888888h]   1     1/2
    ;paloffs&255       mov bl, byte [ecx+88888888h]   1     1/2
align_code
global hlineasm4_
hlineasm4_:
    push ebp

    lea ebp, [eax+1]

    cmp ebp, 8
    jle near shorthline

    test edi, 1
    jnz short skipthe1byte

    rr mov, eax, esi
hxsiz1: shr eax, 26
hysiz1: shld eax, edx, 6
hoffs1: mov cl, byte [eax+88888888h]
pal1: mov bl, byte [ecx+88888888h]
    sub esi, [_asm1]
    sub edx, [_asm2]
    mov byte [edi], bl
    dec edi
    dec ebp

skipthe1byte:
    test edi, 2
    jnz short skipthe2byte

    rr mov, eax, esi
hxsiz2: shr eax, 26
hysiz2: shld eax, edx, 6
hoffs2: mov cl, byte [eax+88888888h]
pal2: mov bh, byte [ecx+88888888h]
    sub esi, [_asm1]
    sub edx, [_asm2]

    rr mov, eax, esi
hxsiz3: shr eax, 26
hysiz3: shld eax, edx, 6
hoffs3: mov cl, byte [eax+88888888h]
pal3: mov bl, byte [ecx+88888888h]
    sub esi, [_asm1]
    sub edx, [_asm2]
    mov word [edi-1], bx
    sub edi, 2
    sub ebp, 2

skipthe2byte:

    rr mov, eax, esi
machxbits1: shl esi, 6                     ;xbits
machnegxbits1: shr eax, 32-6               ;32-xbits
    rr mov, dl, al

    inc edi

    rr add, ebx, ebx
    rr mov, eax, edx
    jc near beginhline64

    mov eax, [_asm1]
machxbits2: rol eax, 6                     ;xbits
    mov dword [hmach4a+2], eax
    mov dword [hmach4b+2], eax
    mov dword [hmach4c+2], eax
    mov dword [hmach4d+2], eax
    rr mov, ebx, eax
    mov eax, [_asm2]
    rr mov, al, bl
    mov dword [hmach1a+2], eax
    mov dword [hmach1b+2], eax
    mov dword [hmach1c+2], eax
    mov dword [hmach1d+2], eax

    rr mov, eax, edx
    jmp short beginhline64
    times 3 nop              ; padding after shortened forward jump
align_code
prebeginhline64:
    mov dword [edi], ebx
beginhline64:

hmach3a: rol eax, 6
hmach2a: and eax, 00008888h
hmach4a: sub esi, 88888888h
hmach1a: sbb edx, 88888888h
    sub edi, 4
hoffs4: mov cl, byte [eax+88888888h]
    rr mov, eax, edx

hmach3b: rol eax, 6
hmach2b: and eax, 00008888h
hmach4b: sub esi, 88888888h
hmach1b: sbb edx, 88888888h
pal4: mov bh, byte [ecx+88888888h]
hoffs5: mov cl, byte [eax+88888888h]
    rr mov, eax, edx

hmach3c: rol eax, 6
pal5: mov bl, byte [ecx+88888888h]
hmach2c: and eax, 00008888h
    shl ebx, 16
hmach4c: sub esi, 88888888h
hmach1c: sbb edx, 88888888h
hoffs6: mov cl, byte [eax+88888888h]

    rr mov, eax, edx
    ;(

hmach3d: rol eax, 6
hmach2d: and eax, 00008888h
hmach4d: sub esi, 88888888h
hmach1d: sbb edx, 88888888h
pal6: mov bh, byte [ecx+88888888h]
hoffs7: mov cl, byte [eax+88888888h]
    rr mov, eax, edx
    sub ebp, 4
    nop
pal7: mov bl, byte [ecx+88888888h]
    jnc prebeginhline64
skipthe4byte:

    test ebp, 2
    jz near skipdrawthe2
    rol ebx, 16
    mov word [edi+2], bx
    sub edi, 2
skipdrawthe2:
    test ebp, 1
    jz near skipdrawthe1
    shr ebx, 24
    mov byte [edi+3], bl
skipdrawthe1:

    pop ebp
    ret

shorthline:
    test ebp, ebp
    jz near endshorthline
begshorthline:
    rr mov, eax, esi
hxsiz4: shr eax, 26
hysiz4: shld eax, edx, 6
hoffs8: mov cl, byte [eax+88888888h]
pal8: mov bl, byte [ecx+88888888h]
    sub esi, [_asm1]
    sub edx, [_asm2]
    mov byte [edi], bl
    dec edi
    dec ebp
    jnz begshorthline
endshorthline:
    pop ebp
    ret

align_code
global setupvlineasm_
setupvlineasm_:
        ;First 2 lines for VLINEASM1, rest for VLINEASM4
    mov byte [premach3a+2], al
    mov byte [mach3a+2], al

    push ecx
    mov byte [machvsh1+2], al      ;32-shy
    mov byte [machvsh3+2], al      ;32-shy
    mov byte [machvsh5+2], al      ;32-shy
    mov byte [machvsh6+2], al      ;32-shy
    rr mov, ah, al
    sub ah, 16
    mov byte [machvsh8+2], ah      ;16-shy
    neg al
    mov byte [machvsh7+2], al      ;shy
    mov byte [machvsh9+2], al      ;shy
    mov byte [machvsh10+2], al     ;shy
    mov byte [machvsh11+2], al     ;shy
    mov byte [machvsh12+2], al     ;shy
    rr mov, cl, al
    mov eax, 1
    shl eax, cl
    dec eax
    mov dword [machvsh2+2], eax    ;(1<<shy)-1
    mov dword [machvsh4+2], eax    ;(1<<shy)-1
    pop ecx
    ret

align_code
global setupmvlineasm_
setupmvlineasm_:
    mov byte [maskmach3a+2], al
    mov byte [machmv13+2], al
    mov byte [machmv14+2], al
    mov byte [machmv15+2], al
    mov byte [machmv16+2], al
    ret

align_code
global setuptvlineasm_
setuptvlineasm_:
    mov byte [transmach3a+2], al
    ret

align_code
global prevlineasm1_
prevlineasm1_:
    test ecx, ecx
    jnz near vlineasm1_

    rr add, eax, edx
premach3a: shr edx, 32
    mov dl, byte [esi+edx]
    mov cl, byte [ebx+edx]
    mov byte [edi], cl
    ret

align_code
global vlineasm1_
vlineasm1_:
    push ebp
    rr mov, ebp, ebx
    inc ecx
fixchain1a: sub edi, 320
beginvline:
    rr mov, ebx, edx
mach3a: shr ebx, 32
fixchain1b: add edi, 320
    mov bl, byte [esi+ebx]
    rr add, edx, eax
    dec ecx
    mov bl, byte [ebp+ebx]
    mov byte [edi], bl
    jnz short beginvline
    pop ebp
    rr mov, eax, edx
    ret

align_code
global mvlineasm1_      ;Masked vline
mvlineasm1_:
    push ebp
    rr mov, ebp, ebx
beginmvline:
    rr mov, ebx, edx
maskmach3a: shr ebx, 32
    mov bl, byte [esi+ebx]
    cmp bl, 255
    je short skipmask1
maskmach3c: mov bl, [ebp+ebx]
    mov byte [edi], bl
skipmask1:
    rr add, edx, eax
fixchain1m: add edi, 320
    sub ecx, 1
    jnc short beginmvline

    pop ebp
    rr mov, eax, edx
    ret

align_code
global fixtransluscence_
fixtransluscence_:
    mov dword [transmach4+2], eax
    mov dword [tmach1+2], eax
    mov dword [tmach2+2], eax
    mov dword [tmach3+2], eax
    mov dword [tmach4+2], eax
    mov dword [tran2traa+2], eax
    mov dword [tran2trab+2], eax
    mov dword [tran2trac+2], eax
    mov dword [tran2trad+2], eax
    ret

align_code
global settransnormal_
settransnormal_:
    mov byte [transrev0+1], 83h
    mov byte [transrev1+1], 27h
    mov byte [transrev2+1], 3fh
    mov byte [transrev3+1], 98h
    mov byte [transrev4+1], 90h
    mov byte [transrev5+1], 37h
    mov byte [transrev6+1], 90h
    mov byte [transrev7+1], 0f3h
    mov byte [transrev8+1], 90h
    mov byte [transrev9+1], 0f7h
    mov byte [transrev10+1], 0a7h
    mov byte [transrev11+1], 81h
    mov byte [transrev12+2], 9fh
    mov byte [transrev13+1], 0e3h
    mov byte [transrev14+1], 81h
    mov byte [transrev15+1], 9ah
    mov byte [transrev16+1], 0a7h
    mov byte [transrev17+1], 82h
    ret

align_code
global settransreverse_
settransreverse_:
    mov byte [transrev0+1], 0a3h
    mov byte [transrev1+1], 7h
    mov byte [transrev2+1], 1fh
    mov byte [transrev3+1], 0b8h
    mov byte [transrev4+1], 0b0h
    mov byte [transrev5+1], 17h
    mov byte [transrev6+1], 0b0h
    mov byte [transrev7+1], 0d3h
    mov byte [transrev8+1], 0b0h
    mov byte [transrev9+1], 0d7h
    mov byte [transrev10+1], 87h
    mov byte [transrev11+1], 0a1h
    mov byte [transrev12+2], 87h
    mov byte [transrev13+1], 0dch
    mov byte [transrev14+1], 0a1h
    mov byte [transrev15+1], 0bah
    mov byte [transrev16+1], 87h
    mov byte [transrev17+1], 0a2h
    ret

align_code
global tvlineasm1_        ;Masked & transluscent vline
tvlineasm1_:
    push ebp
    rr mov, ebp, eax
    rr xor, eax, eax
    inc ecx
    mov dword [transmach3c+2], ebx
    jmp short begintvline
align_code
begintvline:
    rr mov, ebx, edx
transmach3a: shr ebx, 32
    mov bl, byte [esi+ebx]
    cmp bl, 255
    je short skiptrans1
transrev0:
transmach3c: mov al, [ebx+88888888h]
transrev1:
    mov ah, byte [edi]
transmach4: mov al, byte [eax+88888888h]   ;[_transluc+eax]
    mov byte [edi], al
skiptrans1:
    rr add, edx, ebp
fixchain1t: add edi, 320
    dec ecx
    jnz short begintvline

    pop ebp
    rr mov, eax, edx
    ret

    ;eax: -------temp1-------
    ;ebx: -------temp2-------
    ;ecx:  dat  dat  dat  dat
    ;edx: ylo2           ylo4
    ;esi: yhi1           yhi2
    ;edi: ---videoplc/cnt----
    ;ebp: yhi3           yhi4
    ;esp:
align_code
global vlineasm4_
vlineasm4_:
    push ebp

    mov eax, dword [_ylookup+ecx*4]
    rr add, eax, edi
    mov dword [machvline4end+2], eax
    rr sub, edi, eax

    mov eax, dword [_bufplce+0]
    mov ebx, dword [_bufplce+4]
    mov ecx, dword [_bufplce+8]
    mov edx, dword [_bufplce+12]
    mov dword [machvbuf1+2], ecx
    mov dword [machvbuf2+2], edx
    mov dword [machvbuf3+2], eax
    mov dword [machvbuf4+2], ebx

    mov eax, dword [_palookupoffse+0]
    mov ebx, dword [_palookupoffse+4]
    mov ecx, dword [_palookupoffse+8]
    mov edx, dword [_palookupoffse+12]
    mov dword [machvpal1+2], ecx
    mov dword [machvpal2+2], edx
    mov dword [machvpal3+2], eax
    mov dword [machvpal4+2], ebx

        ;     +---------------+---------------+
        ;edx: |v3lo           |v1lo           |
        ;     +---------------+-------+-------+
        ;esi: |v2hi  v2lo             |   v3hi|
        ;     +-----------------------+-------+
        ;ebp: |v0hi  v0lo             |   v1hi|
        ;     +-----------------------+-------+

    mov ebp, dword [_vince+0]
    mov ebx, dword [_vince+4]
    mov esi, dword [_vince+8]
    mov eax, dword [_vince+12]
    and esi, 0fffffe00h
    and ebp, 0fffffe00h
machvsh9: rol eax, 88h                 ;sh
machvsh10: rol ebx, 88h                ;sh
    rr mov, edx, eax
    rr mov, ecx, ebx
    shr ecx, 16
    and edx, 0ffff0000h
    rr add, edx, ecx
    and eax, 000001ffh
    and ebx, 000001ffh
    rr add, esi, eax
    rr add, ebp, ebx
    ;
    rr mov, eax, edx
    and eax, 0ffff0000h
    mov dword [machvinc1+2], eax
    mov dword [machvinc2+2], esi
    mov byte [machvinc3+2], dl
    mov byte [machvinc4+2], dh
    mov dword [machvinc5+2], ebp

    mov ebp, dword [_vplce+0]
    mov ebx, dword [_vplce+4]
    mov esi, dword [_vplce+8]
    mov eax, dword [_vplce+12]
    and esi, 0fffffe00h
    and ebp, 0fffffe00h
machvsh11: rol eax, 88h                ;sh
machvsh12: rol ebx, 88h                ;sh
    rr mov, edx, eax
    rr mov, ecx, ebx
    shr ecx, 16
    and edx, 0ffff0000h
    rr add, edx, ecx
    and eax, 000001ffh
    and ebx, 000001ffh
    rr add, esi, eax
    rr add, ebp, ebx

    rr mov, ecx, esi
    jmp short beginvlineasm4
align_code
    times 3 nop              ; skipped when entering the aligned loop
beginvlineasm4:
machvsh1: shr ecx, 88h          ;32-sh
    rr mov, ebx, esi
machvsh2: and ebx, 00000088h    ;(1<<sh)-1
machvinc1: add edx, 88880000h
machvinc2: adc esi, 88888088h
machvbuf1: mov cl, byte [ecx+88888888h]
machvbuf2: mov bl, byte [ebx+88888888h]
    rr mov, eax, ebp
machvsh3: shr eax, 88h          ;32-sh
machvpal1: mov cl, byte [ecx+88888888h]
machvpal2: mov ch, byte [ebx+88888888h]
    rr mov, ebx, ebp
    shl ecx, 16
machvsh4: and ebx, 00000088h    ;(1<<sh)-1
machvinc3: add dl, 88h
machvbuf3: mov al, byte [eax+88888888h]
machvinc4: adc dh, 88h
machvbuf4: mov bl, byte [ebx+88888888h]
machvinc5: adc ebp, 88888088h
machvpal3: mov cl, byte [eax+88888888h]
machvpal4: mov ch, byte [ebx+88888888h]
machvline4end: mov dword [edi+88888888h], ecx
fixchain2a: add edi, 88888888h
    rr mov, ecx, esi
    jnc short beginvlineasm4

        ;     +---------------+---------------+
        ;edx: |v3lo           |v1lo           |
        ;     +---------------+-------+-------+
        ;esi: |v2hi  v2lo             |   v3hi|
        ;     +-----------------------+-------+
        ;ebp: |v0hi  v0lo             |   v1hi|
        ;     +-----------------------+-------+

    mov dword [_vplce+8], esi
    mov dword [_vplce+0], ebp
        ;vplc2 = (esi<<(32-sh))+(edx>>sh)
        ;vplc3 = (ebp<<(32-sh))+((edx&65535)<<(16-sh))
machvsh5: shl esi, 88h     ;32-sh
    rr mov, eax, edx
machvsh6: shl ebp, 88h     ;32-sh
    and edx, 0000ffffh
machvsh7: shr eax, 88h     ;sh
    rr add, esi, eax
machvsh8: shl edx, 88h     ;16-sh
    rr add, ebp, edx
    mov dword [_vplce+12], esi
    mov dword [_vplce+4], ebp

    pop ebp
    ret

align_code
global mvlineasm4_
mvlineasm4_:
    push ebp

    mov eax, dword [_bufplce+0]
    mov ebx, dword [_bufplce+4]
    mov dword [machmv1+2], eax
    mov dword [machmv4+2], ebx
    mov eax, dword [_bufplce+8]
    mov ebx, dword [_bufplce+12]
    mov dword [machmv7+2], eax
    mov dword [machmv10+2], ebx

    mov eax, dword [_palookupoffse+0]
    mov ebx, dword [_palookupoffse+4]
    mov dword [machmv2+2], eax
    mov dword [machmv5+2], ebx
    mov eax, dword [_palookupoffse+8]
    mov ebx, dword [_palookupoffse+12]
    mov dword [machmv8+2], eax
    mov dword [machmv11+2], ebx

    mov eax, dword [_vince+0]        ;vince
    mov ebx, dword [_vince+4]
    rr xor, al, al
    rr xor, bl, bl
    mov dword [machmv3+2], eax
    mov dword [machmv6+2], ebx
    mov eax, dword [_vince+8]
    mov ebx, dword [_vince+12]
    mov dword [machmv9+2], eax
    mov dword [machmv12+2], ebx

    rr mov, ebx, ecx
    mov ecx, dword [_vplce+0]
    mov edx, dword [_vplce+4]
    mov esi, dword [_vplce+8]
    mov ebp, dword [_vplce+12]
    rr mov, cl, bl
    inc cl
    inc bh
    mov byte [_asm3+0], bh
fixchain2ma: sub edi, 320

    jmp short beginmvlineasm4
align_code
beginmvlineasm4:
    dec cl
    jz near endmvlineasm4
beginmvlineasm42:
    rr mov, eax, ebp
    rr mov, ebx, esi
machmv16: shr eax, 32
machmv15: shr ebx, 32
machmv12: add ebp, 88888888h ;vince[3]
machmv9: add esi, 88888888h ;vince[2]
machmv10: mov al, byte [eax+88888888h] ;bufplce[3]
machmv7: mov bl, byte [ebx+88888888h] ;bufplce[2]
    cmp al, 255
    rr adc, dl, dl
    cmp bl, 255
    rr adc, dl, dl
machmv8: mov bl, byte [ebx+88888888h] ;palookupoffs[2]
machmv11: mov bh, byte [eax+88888888h] ;palookupoffs[3]

    rr mov, eax, edx
machmv14: shr eax, 32
    shl ebx, 16
machmv4: mov al, byte [eax+88888888h] ;bufplce[1]
    cmp al, 255
    rr adc, dl, dl
machmv6: add edx, 88888888h ;vince[1]
machmv5: mov bh, byte [eax+88888888h] ;palookupoffs[1]

    rr mov, eax, ecx
machmv13: shr eax, 32
machmv3: add ecx, 88888888h ;vince[0]
machmv1: mov al, byte [eax+88888888h] ;bufplce[0]
    cmp al, 255
    rr adc, dl, dl
machmv2: mov bl, byte [eax+88888888h] ;palookupoffs[0]

    shl dl, 4
    rr xor, eax, eax
fixchain2mb: add edi, 320
    rr mov, al, dl
    add eax, mvcase0
    jmp eax       ;16 byte cases

align_code
endmvlineasm4:
    dec byte [_asm3+0]
    jnz beginmvlineasm42

    mov dword [_vplce+0], ecx
    mov dword [_vplce+4], edx
    mov dword [_vplce+8], esi
    mov dword [_vplce+12], ebp
    pop ebp
    ret

    ;5,7,8,8,11,13,12,14,11,13,14,14,12,14,15,7
align_code
mvcase0:
    jmp beginmvlineasm4
align_code
mvcase1:
    mov byte [edi], bl
    jmp beginmvlineasm4
align_code
mvcase2:
    mov byte [edi+1], bh
    jmp beginmvlineasm4
align_code
mvcase3:
    mov word [edi], bx
    jmp beginmvlineasm4
align_code
mvcase4:
    shr ebx, 16
    mov byte [edi+2], bl
    jmp beginmvlineasm4
align_code
mvcase5:
    mov byte [edi], bl
    shr ebx, 16
    mov byte [edi+2], bl
    jmp beginmvlineasm4
align_code
    mvcase6:
    shr ebx, 8
    mov word [edi+1], bx
    jmp beginmvlineasm4
align_code
mvcase7:
    mov word [edi], bx
    shr ebx, 16
    mov byte [edi+2], bl
    jmp beginmvlineasm4
align_code
mvcase8:
    shr ebx, 16
    mov byte [edi+3], bh
    jmp beginmvlineasm4
align_code
mvcase9:
    mov byte [edi], bl
    shr ebx, 16
    mov byte [edi+3], bh
    jmp beginmvlineasm4
align_code
mvcase10:
    mov byte [edi+1], bh
    shr ebx, 16
    mov byte [edi+3], bh
    jmp beginmvlineasm4
align_code
mvcase11:
    mov word [edi], bx
    shr ebx, 16
    mov byte [edi+3], bh
    jmp beginmvlineasm4
align_code
mvcase12:
    shr ebx, 16
    mov word [edi+2], bx
    jmp beginmvlineasm4
align_code
mvcase13:
    mov byte [edi], bl
    shr ebx, 16
    mov word [edi+2], bx
    jmp beginmvlineasm4
align_code
mvcase14:
    mov byte [edi+1], bh
    shr ebx, 16
    mov word [edi+2], bx
    jmp beginmvlineasm4
align_code
mvcase15:
    mov dword [edi], ebx
    jmp beginmvlineasm4

align_code
global setupspritevline_
setupspritevline_:
    mov dword [spal+2], eax

    rr mov, eax, esi                      ;xinc's
    shl eax, 16
    mov dword [smach1+2], eax
    mov dword [smach4+2], eax
    rr mov, eax, esi
    sar eax, 16
    rr add, eax, ebx                      ;watch out with ebx - it's passed
    mov dword [smach2+2], eax
    rr add, eax, edx
    mov dword [smach5+2], eax

    mov dword [smach3+2], ecx  ;yinc's
    ret

align_code
global spritevline_
    ;eax = 0, ebx = x, ecx = cnt, edx = y, esi = yplc, edi = p
prestartsvline:
smach1: add ebx, 88888888h              ;xincshl16
    mov al, byte [esi]
smach2: adc esi, 88888888h              ;xincshr16+yalwaysinc

startsvline:
spal: mov al, [eax+88888888h]           ;palookup
    mov byte [edi], al
fixchain1s: add edi, 320

spritevline_:
smach3: add edx, 88888888h              ;dayinc
    dec ecx
    ja short prestartsvline     ;jump if (no carry (add)) and (not zero (dec))!
    jz short endsvline
smach4: add ebx, 88888888h              ;xincshl16
    mov al, byte [esi]
smach5: adc esi, 88888888h              ;xincshr16+yalwaysinc+daydime
    jmp short startsvline
endsvline:
    ret

align_code
global msetupspritevline_
msetupspritevline_:
    mov dword [mspal+2], eax

    rr mov, eax, esi                      ;xinc's
    shl eax, 16
    mov dword [msmach1+2], eax
    mov dword [msmach4+2], eax
    rr mov, eax, esi
    sar eax, 16
    rr add, eax, ebx                      ;watch out with ebx - it's passed
    mov dword [msmach2+2], eax
    rr add, eax, edx
    mov dword [msmach5+2], eax

    mov dword [msmach3+2], ecx  ;yinc's
    ret

align_code
; TekWar and Witchaven A.OBJ call this masked entry SPRITEVLINE_.
; The two back edges include the 32 bytes before the public label.
global mspritevline_
    ;eax = 0, ebx = x, ecx = cnt, edx = y, esi = yplc, edi = p
mprestartsvline:
msmach1: add ebx, 88888888h              ;xincshl16
    mov al, byte [esi]
msmach2: adc esi, 88888888h              ;xincshr16+yalwaysinc

mstartsvline:
    cmp al, 255
    je short mskipsvline
mspal: mov al, [eax+88888888h]           ;palookup
    mov byte [edi], al
mskipsvline:
mfixchain1s: add edi, 320

mspritevline_:
msmach3: add edx, 88888888h              ;dayinc
    dec ecx
    ja short mprestartsvline     ;jump if (no carry (add)) and (not zero (dec))!
    jz short mendsvline
msmach4: add ebx, 88888888h              ;xincshl16
    mov al, byte [esi]
msmach5: adc esi, 88888888h              ;xincshr16+yalwaysinc+daydime
    jmp short mstartsvline
mendsvline:
    ret

align_code
global tsetupspritevline_
tsetupspritevline_:
    mov dword [tspal+2], eax

    rr mov, eax, esi                      ;xinc's
    shl eax, 16
    mov dword [tsmach1+2], eax
    mov dword [tsmach4+2], eax
    rr mov, eax, esi
    sar eax, 16
    rr add, eax, ebx                      ;watch out with ebx - it's passed
    mov dword [tsmach2+2], eax
    rr add, eax, edx
    mov dword [tsmach5+2], eax

    mov dword [tsmach3+2], ecx  ;yinc's
    ret

align_code
global tspritevline_
tspritevline_:
    ;eax = 0, ebx = x, ecx = cnt, edx = y, esi = yplc, edi = p
    push ebp
    rr mov, ebp, ebx
    rr xor, ebx, ebx
    jmp short tenterspritevline
    times 3 nop              ; padding after shortened forward jump
align_code
tprestartsvline:
tsmach1: add ebp, 88888888h              ;xincshl16
    mov al, byte [esi]
tsmach2: adc esi, 88888888h              ;xincshr16+yalwaysinc

tstartsvline:
    cmp al, 255
    je short tskipsvline
transrev2:
    mov bh, byte [edi]
transrev3:
tspal: mov bl, [eax+88888888h]               ;palookup
tmach4: mov al, byte [ebx+88888888h]     ;[_transluc]
    mov byte [edi], al
tskipsvline:
tfixchain1s: add edi, 320

tenterspritevline:
tsmach3: add edx, 88888888h              ;dayinc
    dec ecx
    ja short tprestartsvline     ;jump if (no carry (add)) and (not zero (dec))!
    jz short tendsvline
tsmach4: add ebp, 88888888h              ;xincshl16
    mov al, byte [esi]
tsmach5: adc esi, 88888888h              ;xincshr16+yalwaysinc+daydime
    jmp short tstartsvline
tendsvline:
    pop ebp
    ret

align_code
global msethlineshift_
msethlineshift_:
    neg al
    mov byte [msh1d+2], al
    mov byte [msh2d+3], bl
    mov byte [msh3d+2], al
    mov byte [msh4d+3], bl
    mov byte [msh5d+2], al
    mov byte [msh6d+3], bl
    ret

align_code
global mhline_
mhline_:
    ;[_asm1] = bxinc
    ;[_asm2] = byinc
    ;[_asm3] = shadeoffs
    ;eax = picoffs
    ;ebx = bx
    ;ecx = cnt
    ;edx = ?
    ;esi = by
    ;edi = p

    mov dword [mmach1d+2], eax
    mov dword [mmach5d+2], eax
    mov dword [mmach9d+2], eax
    mov eax, [_asm3]
    mov dword [mmach2d+2], eax
    mov dword [mmach2da+2], eax
    mov dword [mmach2db+2], eax
    mov dword [mmach6d+2], eax
    mov dword [mmach10d+2], eax
    mov eax, [_asm1]
    mov dword [mmach3d+2], eax
    mov dword [mmach7d+2], eax
    mov eax, [_asm2]
    mov dword [mmach4d+2], eax
    mov dword [mmach8d+2], eax
    jmp short mhlineskipmodify_

align_code
global mhlineskipmodify_
mhlineskipmodify_:

    push ebp

    rr xor, eax, eax
    rr mov, ebp, ebx

    test ecx, 00010000h
    jnz short mbeghline

msh1d: shr ebx, 26
msh2d: shld ebx, esi, 6
    add ebp, [_asm1]
mmach9d: mov al, byte [ebx+88888888h]    ;picoffs
    add esi, [_asm2]
    cmp al, 255
    je near mskip5

    mmach10d: mov cl, byte [eax+88888888h]    ;shadeoffs
    mov byte [edi], cl
mskip5:
    inc edi
    sub ecx, 65536
    jc near mendhline
    jmp short mbeghline

align_code
mpreprebeghline:                                            ;1st only
    rr mov, al, cl
mmach2d: mov al, byte [eax+88888888h]    ;shadeoffs
    mov byte [edi], al

mprebeghline:
    add edi, 2
    sub ecx, 131072
    jc short mendhline
mbeghline:
mmach3d: lea ebx, [ebp+88888888h]            ;bxinc
msh3d: shr ebp, 26
msh4d: shld ebp, esi, 6
mmach4d: add esi, 88888888h                  ;byinc
mmach1d: mov cl, byte [ebp+88888888h]    ;picoffs
mmach7d: lea ebp, [ebx+88888888h]            ;bxinc

msh5d: shr ebx, 26
msh6d: shld ebx, esi, 6
mmach8d: add esi, 88888888h                  ;byinc
mmach5d: mov ch, byte [ebx+88888888h]    ;picoffs

    cmp cl, 255
    je short mskip1
    cmp ch, 255
    je short mpreprebeghline

    rr mov, al, cl                                                  ;BOTH
mmach2da: mov bl, byte [eax+88888888h]    ;shadeoffs
    rr mov, al, ch
mmach2db: mov bh, byte [eax+88888888h]    ;shadeoffs
    mov word [edi], bx
    add edi, 2
    sub ecx, 131072
    jnc short mbeghline
    jmp short mendhline
    times 3 nop              ; padding after shortened forward jump
mskip1:                                                     ;2nd only
    cmp ch, 255
    je short mprebeghline

    rr mov, al, ch
mmach6d: mov al, byte [eax+88888888h]    ;shadeoffs
    mov byte [edi+1], al
    add edi, 2
    sub ecx, 131072
    jnc short mbeghline
mendhline:

    pop ebp
    ret

align_code
global tsethlineshift_
tsethlineshift_:
    neg al
    mov byte [tsh1d+2], al
    mov byte [tsh2d+3], bl
    mov byte [tsh3d+2], al
    mov byte [tsh4d+3], bl
    mov byte [tsh5d+2], al
    mov byte [tsh6d+3], bl
    ret

align_code
global thline_
thline_:
    ;[_asm1] = bxinc
    ;[_asm2] = byinc
    ;[_asm3] = shadeoffs
    ;eax = picoffs
    ;ebx = bx
    ;ecx = cnt
    ;edx = ?
    ;esi = by
    ;edi = p

    mov dword [tmach1d+2], eax
    mov dword [tmach5d+2], eax
    mov dword [tmach9d+2], eax
    mov eax, [_asm3]
    mov dword [tmach2d+2], eax
    mov dword [tmach6d+2], eax
    mov dword [tmach10d+2], eax
    mov eax, [_asm1]
    mov dword [tmach3d+2], eax
    mov dword [tmach7d+2], eax
    mov eax, [_asm2]
    mov dword [tmach4d+2], eax
    mov dword [tmach8d+2], eax
    jmp short thlineskipmodify_
    times 3 nop              ; padding after shortened forward jump

align_code
global thlineskipmodify_
thlineskipmodify_:

    push ebp

    rr xor, eax, eax
    rr xor, edx, edx
    rr mov, ebp, ebx

    test ecx, 00010000h
    jnz short tbeghline

tsh1d: shr ebx, 26
tsh2d: shld ebx, esi, 6
    add ebp, [_asm1]
tmach9d: mov al, byte [ebx+88888888h]    ;picoffs
    add esi, [_asm2]
    cmp al, 255
    je near tskip5

transrev4:
tmach10d: mov dl, byte [eax+88888888h]   ;shadeoffs
transrev5:
    mov dh, byte [edi]
tmach1: mov al, byte [edx+88888888h]     ;[_transluc]
    mov byte [edi], al
tskip5:
    inc edi
    sub ecx, 65536
    jc near tendhline
    jmp short tbeghline

align_code
tprebeghline:
    add edi, 2
    sub ecx, 131072
    jc short tendhline
tbeghline:
tmach3d: lea ebx, [ebp+88888888h]            ;bxinc
tsh3d: shr ebp, 26
tsh4d: shld ebp, esi, 6
tmach4d: add esi, 88888888h                  ;byinc
tmach1d: mov cl, byte [ebp+88888888h]    ;picoffs
tmach7d: lea ebp, [ebx+88888888h]            ;bxinc

tsh5d: shr ebx, 26
tsh6d: shld ebx, esi, 6
tmach8d: add esi, 88888888h                  ;byinc
tmach5d: mov ch, byte [ebx+88888888h]    ;picoffs

    cmp cx, -1
    je short tprebeghline

    mov bx, word [edi]

    cmp cl, 255
    je short tskip1
    rr mov, al, cl
transrev6:
tmach2d: mov dl, byte [eax+88888888h]    ;shadeoffs
transrev7:
    rr mov, dh, bl
tmach2: mov al, byte [edx+88888888h]     ;[_transluc]
    mov byte [edi], al

    cmp ch, 255
    je short tskip2
tskip1:
    rr mov, al, ch
transrev8:
tmach6d: mov dl, byte [eax+88888888h]    ;shadeoffs
transrev9:
    rr mov, dh, bh
tmach3: mov al, byte [edx+88888888h]     ;[_transluc]
    mov byte [edi+1], al
tskip2:

    add edi, 2
    sub ecx, 131072
    jnc tbeghline
tendhline:

    pop ebp
    ret


    ;eax=shiftval, ebx=palookup1, ecx=palookup2
align_code
global setuptvlineasm2_
setuptvlineasm2_:
    mov byte [tran2shra+2], al
    mov byte [tran2shrb+2], al
    mov dword [tran2pala+2], ebx
    mov dword [tran2palb+2], ecx
    mov dword [tran2palc+2], ebx
    mov dword [tran2pald+2], ecx
    ret

    ;Pass:   eax=vplc2, ebx=vinc1, ecx=bufplc1, edx=bufplc2, esi=vplc1, edi=p
    ;        [_asm1]=vinc2, [_asm2]=pend
    ;Return: [_asm1]=vplc1, [_asm2]=vplc2
align_code
global tvlineasm2_
tvlineasm2_:
    push ebp

    rr mov, ebp, eax

    mov dword [tran2inca+2], ebx
    mov eax, [_asm1]
    mov dword [tran2incb+2], eax

    mov dword [tran2bufa+2], ecx         ;bufplc1
    mov dword [tran2bufb+2], edx         ;bufplc2

    mov eax, [_asm2]
    rr sub, edi, eax
    mov dword [tran2edia+3], eax
    mov dword [tran2edic+2], eax
    inc eax
    mov dword [tran2edie+2], eax
fixchaint2a: sub eax, 320
    mov dword [tran2edif+2], eax
    dec eax
    mov dword [tran2edib+3], eax
    mov dword [tran2edid+2], eax

    rr xor, ecx, ecx
    rr xor, edx, edx
    jmp short begintvline2

        ;eax 0000000000  temp  temp
        ;ebx 0000000000 odat2 odat1
        ;ecx 0000000000000000 ndat1
        ;edx 0000000000000000 ndat2
        ;esi          vplc1
        ;edi videoplc--------------
        ;ebp          vplc2

align_code
        ;LEFT ONLY
skipdraw2:
transrev10:
tran2edic: mov ah, byte [edi+88888888h]      ;getpixel
transrev11:
tran2palc: mov al, byte [ecx+88888888h]      ;palookup1
fixchaint2d: add edi, 320
tran2trac: mov bl, byte [eax+88888888h]      ;[_transluc]
tran2edid: mov byte [edi+88888888h-320], bl  ;drawpixel
    jnc short begintvline2
    jmp near endtvline2

skipdraw1:
    cmp dl, 255
    jne short skipdraw3
fixchaint2b: add edi, 320
    jc short endtvline2

begintvline2:
    rr mov, eax, esi
tran2shra: shr eax, 88h                      ;globalshift
    rr mov, ebx, ebp
tran2shrb: shr ebx, 88h                      ;globalshift
tran2inca: add esi, 88888888h                ;vinc1
tran2incb: add ebp, 88888888h                ;vinc2
tran2bufa: mov cl, byte [eax+88888888h]  ;bufplc1
    cmp cl, 255
tran2bufb: mov dl, byte [ebx+88888888h]  ;bufplc2
    je short skipdraw1
    cmp dl, 255
    je short skipdraw2

    ;mov ax        The transluscent reverse of both!
    ;mov bl, ah
    ;mov ah
    ;mov bh

        ;BOTH
transrev12:
tran2edia: mov bx, word [edi+88888888h]      ;getpixels
transrev13:
    rr mov, ah, bl
transrev14:
tran2pala: mov al, byte [ecx+88888888h]      ;palookup1
transrev15:
tran2palb: mov bl, byte [edx+88888888h]      ;palookup2
fixchaint2c: add edi, 320
tran2traa: mov al, byte [eax+88888888h]      ;[_transluc]
tran2trab: mov ah, byte [ebx+88888888h]      ;[_transluc]
tran2edib: mov word [edi+88888888h-320], ax  ;drawpixels
    jnc short begintvline2
    jmp short endtvline2

    ;RIGHT ONLY
skipdraw3:
transrev16:
tran2edie: mov ah, byte [edi+88888889h]      ;getpixel
transrev17:
tran2pald: mov al, byte [edx+88888888h]      ;palookup2
fixchaint2e: add edi, 320
tran2trad: mov bl, byte [eax+88888888h]      ;[_transluc]
tran2edif: mov byte [edi+88888889h-320], bl  ;drawpixel
    jnc short begintvline2

endtvline2:
    mov [_asm1], esi
    mov [_asm2], ebp

    pop ebp
    ret


BITSOFPRECISION equ 3
BITSOFPRECISIONPOW equ 8

;Double-texture mapping with palette lookup
;eax:  ylo1------------|----dat|----dat
;ebx:  ylo2--------------------|----cnt
;ecx:  000000000000000000000000|---temp
;edx:  xhi1-xlo1---------------|---yhi1
;esi:  xhi2-xlo2---------------|---yhi2
;edi:  ------------------------videopos
;ebp:  ----------------------------temp

align_code
global setupslopevlin2_
setupslopevlin2_:
    mov dword [slop3+2], edx ;ptr
    mov dword [slop7+2], edx ;ptr
    mov dword [slop4+2], esi ;tptr
    mov dword [slop8+2], esi ;tptr
    mov byte [slop2+2], ah   ;ybits
    mov byte [slop6+2], ah   ;ybits
    mov dword [slop9+2], edi ;pinc

    mov edx, 1
    rr mov, cl, al
    rr add, cl, ah
    shl edx, cl
    dec edx
    rr mov, cl, ah
    ror edx, cl

    mov dword [slop1+2], edx   ;ybits...xbits
    mov dword [slop5+2], edx   ;ybits...xbits

    ret

align_code
global slopevlin2_
slopevlin2_:
    push ebp
    rr xor, ecx, ecx

slopevlin2begin:
    rr mov, ebp, edx
slop1: and ebp, 88000088h                ;ybits...xbits
slop2: rol ebp, 6                        ;ybits
    add eax, [_asm1]                        ;xinc1<<xbits
    adc edx, [_asm2]                        ;(yinc1&0xffffff00)+(xinc1>>(32-xbits))
slop3: mov cl, byte [ebp+88888888h]  ;bufplc

    rr mov, ebp, esi
slop4: mov al, byte [ecx+88888888h]  ;paloffs
slop5: and ebp, 88000088h                ;ybits...xbits
slop6: rol ebp, 6                        ;ybits
    add ebx, [_asm3]                        ;xinc2<<xbits
slop7: mov cl, byte [ebp+88888888h]  ;bufplc
    adc esi, [_asm4]                        ;(yinc2&0xffffff00)+(xinc2>>(32-xbits))
slop8: mov ah, byte [ecx+88888888h]  ;paloffs

    dec bl
    mov word [edi], ax
slop9: lea edi, [edi+88888888h]          ;pinc
    jnz short slopevlin2begin

    pop ebp
    rr mov, eax, edi
    ret


align_code
global setupslopevlin_
setupslopevlin_:
    mov dword [slopmach3+3], ebx    ;ptr
    mov dword [slopmach5+2], ecx    ;pinc
    neg ecx
    mov dword [slopmach6+2], ecx    ;-pinc

    mov edx, 1
    rr mov, cl, al
    shl edx, cl
    dec edx
    rr mov, cl, ah
    shl edx, cl
    mov dword [slopmach7+2], edx

    neg ah
    mov byte [slopmach2+2], ah

    rr sub, ah, al
    mov byte [slopmach1+2], ah

    fild dword [_asm1]
    fstp dword [_asm2]
    ret

align_code
global slopevlin_
slopevlin_:
    mov [_ebpbak], ebp
    mov [_espbak], esp

    rr sub, ecx, esp
    mov dword [slopmach4+3], ecx

    fild dword [_asm3]
slopmach6: lea ebp, [eax+88888888h]
    fadd dword [_asm2]

    mov [_asm1], ebx
    shl ebx, 3

    mov eax, [_globalx3]
    mov ecx, [_globaly3]
    imul eax, ebx
    imul ecx, ebx
    rr add, esi, eax
    rr add, edi, ecx

    rr mov, ebx, edx
    jmp short bigslopeloop
align_code
bigslopeloop:
    fst dword [_fpuasm]

    mov eax, [_fpuasm]
    rr add, eax, eax
    rr sbb, edx, edx
    rr mov, ecx, eax
    shr ecx, 24
    and eax, 00ffe000h
    shr eax, 11
    sub cl, 2
    mov eax, dword [_reciptable+eax]
    shr eax, cl
    rr xor, eax, edx
    mov edx, [_asm1]
    mov ecx, [_globalx3]
    mov [_asm1], eax
    rr sub, eax, edx
    mov edx, [_globaly3]
    imul ecx, eax
    imul eax, edx

    fadd dword [_asm2]

    cmp ebx, BITSOFPRECISIONPOW
    mov [_asm4], ebx
    rr mov, cl, bl
    jl short slopeskipmin
    mov cl, BITSOFPRECISIONPOW
slopeskipmin:

;eax: yinc.............
;ebx:   0   0   0   ?
;ecx: xinc......... cnt
;edx:         ?
;esi: xplc.............
;edi: yplc.............
;ebp:     videopos

    rr mov, ebx, esi
    rr mov, edx, edi

beginnerslopeloop:
slopmach1: shr ebx, 20
    rr add, esi, ecx
slopmach2: shr edx, 26
slopmach7: and ebx, 88888888h
    rr add, edi, eax
slopmach5: add ebp, 88888888h                   ;pinc
slopmach3: mov dl, byte [ebx+edx+88888888h] ;ptr
slopmach4: mov ebx, dword [esp+88888888h]
    sub esp, 4
    dec cl
    mov al, byte [ebx+edx] ;tptr
    rr mov, ebx, esi
    mov [ebp], al
    rr mov, edx, edi
    jnz short beginnerslopeloop

    mov ebx, [_asm4]
    sub ebx, BITSOFPRECISIONPOW
    jg bigslopeloop

    fwait
    ffree st0

    mov esp, [_espbak]
    mov ebp, [_ebpbak]
    ret


align_code
global setuprhlineasm4_
setuprhlineasm4_:
    mov dword [rmach1a+2], eax
    mov dword [rmach1b+2], eax
    mov dword [rmach1c+2], eax
    mov dword [rmach1d+2], eax
    mov dword [rmach1e+2], eax

    mov dword [rmach2a+2], ebx
    mov dword [rmach2b+2], ebx
    mov dword [rmach2c+2], ebx
    mov dword [rmach2d+2], ebx
    mov dword [rmach2e+2], ebx

    mov dword [rmach3a+2], ecx
    mov dword [rmach3b+2], ecx
    mov dword [rmach3c+2], ecx
    mov dword [rmach3d+2], ecx
    mov dword [rmach3e+2], ecx

    mov dword [rmach4a+2], edx
    mov dword [rmach4b+2], edx
    mov dword [rmach4c+2], edx
    mov dword [rmach4d+2], edx
    mov dword [rmach4e+2], edx

    mov dword [rmach5a+2], esi
    mov dword [rmach5b+2], esi
    mov dword [rmach5c+2], esi
    mov dword [rmach5d+2], esi
    mov dword [rmach5e+2], esi
    ret

    ;Non power of 2, non masking, with palookup method #1 (6 clock cycles)
    ;eax: dat dat dat dat
    ;ebx:          bufplc
    ;ecx:  0          dat
    ;edx:  xlo
    ;esi:  ylo
    ;edi:  videopos/cnt
    ;ebp:  tempvar
    ;esp:
align_code
global rhlineasm4_
rhlineasm4_:
    push ebp

    cmp eax, 0
    jle near endrhline

    lea ebp, [edi-4]
    rr sub, ebp, eax
    mov dword [rmach6a+2], ebp
    add ebp, 3
    mov dword [rmach6b+2], ebp
    rr mov, edi, eax
    test edi, 3
    jz short begrhline
    jmp short startrhline1

align_code
startrhline1:
    mov cl, byte [ebx]                      ;bufplc
rmach1e: sub edx, 88888888h                    ;xlo
    rr sbb, ebp, ebp
rmach2e: sub esi, 88888888h                    ;ylo
rmach3e: sbb ebx, 88888888h                    ;xhi*tilesizy + yhi+ycarry
rmach4e: mov al, byte [ecx+88888888h]      ;palookup
rmach5e: and ebp, 88888888h                    ;tilesizy
rmach6b: mov byte [edi+88888888h], al      ;vidcntoffs
    rr sub, ebx, ebp
    dec edi
    test edi, 3
    jnz short startrhline1
    test edi, edi
    jz near endrhline

begrhline:
    mov cl, byte [ebx]                      ;bufplc
rmach1a: sub edx, 88888888h                    ;xlo
    rr sbb, ebp, ebp
rmach2a: sub esi, 88888888h                    ;ylo
rmach3a: sbb ebx, 88888888h                    ;xhi*tilesizy + yhi+ycarry
rmach5a: and ebp, 88888888h                    ;tilesizy
    rr sub, ebx, ebp

rmach1b: sub edx, 88888888h                    ;xlo
    rr sbb, ebp, ebp
rmach4a: mov ah, byte [ecx+88888888h]      ;palookup
    mov cl, byte [ebx]                      ;bufplc
rmach2b: sub esi, 88888888h                    ;ylo
rmach3b: sbb ebx, 88888888h                    ;xhi*tilesizy + yhi+ycarry
rmach5b: and ebp, 88888888h                    ;tilesizy
rmach4b: mov al, byte [ecx+88888888h]      ;palookup
    rr sub, ebx, ebp

    shl eax, 16

    mov cl, byte [ebx]                      ;bufplc
rmach1c: sub edx, 88888888h                    ;xlo
    rr sbb, ebp, ebp
rmach2c: sub esi, 88888888h                    ;ylo
rmach3c: sbb ebx, 88888888h                    ;xhi*tilesizy + yhi+ycarry
rmach5c: and ebp, 88888888h                    ;tilesizy
    rr sub, ebx, ebp

rmach1d: sub edx, 88888888h                    ;xlo
    rr sbb, ebp, ebp
rmach4c: mov ah, byte [ecx+88888888h]      ;palookup
    mov cl, byte [ebx]                      ;bufplc
rmach2d: sub esi, 88888888h                    ;ylo
rmach3d: sbb ebx, 88888888h                    ;xhi*tilesizy + yhi+ycarry
rmach5d: and ebp, 88888888h                    ;tilesizy
rmach4d: mov al, byte [ecx+88888888h]      ;palookup
    rr sub, ebx, ebp

rmach6a: mov dword [edi+88888888h], eax    ;vidcntoffs
    sub edi, 4
    jnz begrhline
endrhline:
    pop ebp
    ret

align_code
global setuprmhlineasm4_
setuprmhlineasm4_:
    mov dword [rmmach1+2], eax
    mov dword [rmmach2+2], ebx
    mov dword [rmmach3+2], ecx
    mov dword [rmmach4+2], edx
    mov dword [rmmach5+2], esi
    ret

align_code
global rmhlineasm4_
rmhlineasm4_:
    push ebp

    cmp eax, 0
    jle short endrmhline

    lea ebp, [edi-1]
    rr sub, ebp, eax
    mov dword [rmmach6+2], ebp
    rr mov, edi, eax
    jmp short begrmhline

align_code
begrmhline:
    mov cl, byte [ebx]                      ;bufplc
rmmach1: sub edx, 88888888h                    ;xlo
    rr sbb, ebp, ebp
rmmach2: sub esi, 88888888h                    ;ylo
rmmach3: sbb ebx, 88888888h                    ;xhi*tilesizy + yhi+ycarry
rmmach5: and ebp, 88888888h                    ;tilesizy
    cmp cl, 255
    je short rmskip
rmmach4: mov al, byte [ecx+88888888h]      ;palookup
rmmach6: mov byte [edi+88888888h], al      ;vidcntoffs
rmskip:
    rr sub, ebx, ebp
    dec edi
    jnz short begrmhline
endrmhline:
    pop ebp
    ret

align_code
global setupqrhlineasm4_
setupqrhlineasm4_:
    mov dword [qrmach2e+2], ebx
    mov dword [qrmach3e+2], ecx
    rr xor, edi, edi
    rr sub, edi, ecx
    mov dword [qrmach7a+2], edi
    mov dword [qrmach7b+2], edi

    rr add, ebx, ebx
    rr adc, ecx, ecx
    mov dword [qrmach2a+2], ebx
    mov dword [qrmach2b+2], ebx
    mov dword [qrmach3a+2], ecx
    mov dword [qrmach3b+2], ecx

    mov dword [qrmach4a+2], edx
    mov dword [qrmach4b+2], edx
    mov dword [qrmach4c+2], edx
    mov dword [qrmach4d+2], edx
    mov dword [qrmach4e+2], edx
    ret

    ;Non power of 2, non masking, with palookup method (FASTER BUT NO SBB'S)
    ;eax: dat dat dat dat
    ;ebx:          bufplc
    ;ecx:  0          dat
    ;edx:  0          dat
    ;esi:  ylo
    ;edi:  videopos/cnt
    ;ebp:  ?
    ;esp:
align_code
global qrhlineasm4_          ;4 pixels in 9 cycles!  2.25 cycles/pixel
qrhlineasm4_:
    push ebp

    cmp eax, 0
    jle near endqrhline

    rr mov, ebp, eax
    test ebp, 3
    jz short skipqrhline1
    jmp short startqrhline1

align_code
startqrhline1:
    mov cl, byte [ebx]                      ;bufplc
    dec edi
qrmach2e: sub esi, 88888888h                   ;ylo
    dec ebp
qrmach3e: sbb ebx, 88888888h                   ;xhi*tilesizy + yhi+ycarry
qrmach4e: mov al, byte [ecx+88888888h]     ;palookup
    mov byte [edi], al                      ;vidcntoffs
    test ebp, 3
    jnz short startqrhline1
    test ebp, ebp
    jz short endqrhline

skipqrhline1:
    mov cl, byte [ebx]                      ;bufplc
    jmp short begqrhline
align_code
begqrhline:
qrmach7a: mov dl, byte [ebx+88888888h]     ;bufplc
qrmach2a: sub esi, 88888888h                   ;ylo
qrmach3a: sbb ebx, 88888888h                   ;xhi*tilesizy + yhi+ycarry
qrmach4a: mov ah, byte [ecx+88888888h]     ;palookup
qrmach4b: mov al, byte [edx+88888888h]     ;palookup
    sub edi, 4
    shl eax, 16
    mov cl, byte [ebx]                      ;bufplc
qrmach7b: mov dl, byte [ebx+88888888h]     ;bufplc
qrmach2b: sub esi, 88888888h                   ;ylo
qrmach3b: sbb ebx, 88888888h                   ;xhi*tilesizy + yhi+ycarry
qrmach4c: mov ah, byte [ecx+88888888h]     ;palookup
qrmach4d: mov al, byte [edx+88888888h]     ;palookup
    mov cl, byte [ebx]                      ;bufplc
    mov dword [edi], eax
    sub ebp, 4
    jnz short begqrhline

endqrhline:
    pop ebp
    ret


global setupdrawslab_
setupdrawslab_:
    mov dword [voxbpl1+2], eax
    mov dword [voxbpl2+2], eax
    mov dword [voxbpl3+2], eax
    mov dword [voxbpl4+2], eax
    mov dword [voxbpl5+2], eax
    mov dword [voxbpl6+2], eax
    mov dword [voxbpl7+2], eax
    mov dword [voxbpl8+2], eax

    mov dword [voxpal1+2], ebx
    mov dword [voxpal2+2], ebx
    mov dword [voxpal3+2], ebx
    mov dword [voxpal4+2], ebx
    mov dword [voxpal5+2], ebx
    mov dword [voxpal6+2], ebx
    mov dword [voxpal7+2], ebx
    mov dword [voxpal8+2], ebx
    ret

align_code
global drawslab_
drawslab_:
    push ebp
    cmp eax, 2
    je near voxbegdraw2
    ja near voxskip2
    rr xor, eax, eax
voxbegdraw1:
    rr mov, ebp, ebx
    shr ebp, 16
    rr add, ebx, edx
    dec ecx
    mov al, byte [esi+ebp]
voxpal1: mov al, byte [eax+88888888h]
    mov byte [edi], al
voxbpl1: lea edi, [edi+88888888h]
    jnz voxbegdraw1
    pop ebp
    ret

voxbegdraw2:
    rr mov, ebp, ebx
    shr ebp, 16
    rr add, ebx, edx
    rr xor, eax, eax
    dec ecx
    mov al, byte [esi+ebp]
voxpal2: mov al, byte [eax+88888888h]
    rr mov, ah, al
    mov word [edi], ax
voxbpl2: lea edi, [edi+88888888h]
    jnz voxbegdraw2
    pop ebp
    ret

voxskip2:
    cmp eax, 4
    jne near voxskip4
    rr xor, eax, eax
voxbegdraw4:
    rr mov, ebp, ebx
    rr add, ebx, edx
    shr ebp, 16
    rr xor, eax, eax
    mov al, byte [esi+ebp]
voxpal3: mov al, byte [eax+88888888h]
    rr mov, ah, al
    shl eax, 8
    rr mov, al, ah
    shl eax, 8
    rr mov, al, ah
    mov dword [edi], eax
voxbpl3: add edi, 88888888h
    dec ecx
    jnz voxbegdraw4
    pop ebp
    ret

voxskip4:
    rr add, eax, edi

    test edi, 1
    jz near voxskipslab1
    rr cmp, edi, eax
    je near voxskipslab1

    push eax
    push ebx
    push ecx
    push edi
voxbegslab1:
    rr mov, ebp, ebx
    rr add, ebx, edx
    shr ebp, 16
    rr xor, eax, eax
    mov al, byte [esi+ebp]
voxpal4: mov al, byte [eax+88888888h]
    mov byte [edi], al
voxbpl4: add edi, 88888888h
    dec ecx
    jnz voxbegslab1
    pop edi
    pop ecx
    pop ebx
    pop eax
    inc edi

voxskipslab1:
    push eax
    test edi, 2
    jz near voxskipslab2
    dec eax
    rr cmp, edi, eax
    jge near voxskipslab2

    push ebx
    push ecx
    push edi
voxbegslab2:
    rr mov, ebp, ebx
    rr add, ebx, edx
    shr ebp, 16
    rr xor, eax, eax
    mov al, byte [esi+ebp]
voxpal5: mov al, byte [eax+88888888h]
    rr mov, ah, al
    mov word [edi], ax
voxbpl5: add edi, 88888888h
    dec ecx
    jnz voxbegslab2
    pop edi
    pop ecx
    pop ebx
    add edi, 2

voxskipslab2:
    mov eax, [esp]

    sub eax, 3
    rr cmp, edi, eax
    jge near voxskipslab3

voxprebegslab3:
    push ebx
    push ecx
    push edi
voxbegslab3:
    rr mov, ebp, ebx
    rr add, ebx, edx
    shr ebp, 16
    rr xor, eax, eax
    mov al, byte [esi+ebp]
voxpal6: mov al, byte [eax+88888888h]
    rr mov, ah, al
    shl eax, 8
    rr mov, al, ah
    shl eax, 8
    rr mov, al, ah
    mov dword [edi], eax
voxbpl6: add edi, 88888888h
    dec ecx
    jnz voxbegslab3
    pop edi
    pop ecx
    pop ebx
    add edi, 4

    mov eax, [esp]

    sub eax, 3
    rr cmp, edi, eax
    jl voxprebegslab3

voxskipslab3:
    mov eax, [esp]

    dec eax
    rr cmp, edi, eax
    jge near voxskipslab4

    push ebx
    push ecx
    push edi
voxbegslab4:
    rr mov, ebp, ebx
    rr add, ebx, edx
    shr ebp, 16
    rr xor, eax, eax
    mov al, byte [esi+ebp]
voxpal7: mov al, byte [eax+88888888h]
    rr mov, ah, al
    mov word [edi], ax
voxbpl7: add edi, 88888888h
    dec ecx
    jnz voxbegslab4
    pop edi
    pop ecx
    pop ebx
    add edi, 2

voxskipslab4:
    pop eax

    rr cmp, edi, eax
    je near voxskipslab5

voxbegslab5:
    rr mov, ebp, ebx
    rr add, ebx, edx
    shr ebp, 16
    rr xor, eax, eax
    mov al, byte [esi+ebp]
voxpal8: mov al, byte [eax+88888888h]
    mov byte [edi], al
voxbpl8: add edi, 88888888h
    dec ecx
    jnz voxbegslab5

voxskipslab5:
    pop ebp
    ret

;modify: loinc
;eax: |  dat   |  dat   |   dat  |   dat  |
;ebx: |      loplc1                       |
;ecx: |      loplc2     |  cnthi |  cntlo |
;edx: |--------|--------|--------| hiplc1 |
;esi: |--------|--------|--------| hiplc2 |
;edi: |--------|--------|--------| vidplc |
;ebp: |--------|--------|--------|  hiinc |

global stretchhline_
stretchhline_:
    push ebp

    rr mov, eax, ebx
    shl ebx, 16
    sar eax, 16
    and ecx, 0000ffffh
    rr or, ecx, ebx

    rr add, esi, eax
    rr mov, eax, edx
    rr mov, edx, esi

    rr mov, ebp, eax
    shl eax, 16
    sar ebp, 16

    rr add, ecx, eax
    rr adc, esi, ebp

    rr add, eax, eax
    rr adc, ebp, ebp
    mov dword [loinc1+2], eax
    mov dword [loinc2+2], eax
    mov dword [loinc3+2], eax
    mov dword [loinc4+2], eax

    inc ch

    jmp short begloop
    times 3 nop              ; padding after shortened forward jump

begloop:
    mov al, [edx]
loinc1: sub ebx, 88888888h
    rr sbb, edx, ebp
    mov ah, [esi]
loinc2: sub ecx, 88888888h
    rr sbb, esi, ebp
    sub edi, 4
    shl eax, 16
loinc3: sub ebx, 88888888h
    mov al, [edx]
    rr sbb, edx, ebp
    mov ah, [esi]
loinc4: sub ecx, 88888888h
    rr sbb, esi, ebp
    mov [edi], eax
    dec cl
    jnz begloop
    dec ch
    jnz begloop

    pop ebp
    ret
