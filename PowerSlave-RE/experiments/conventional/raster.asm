; "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
; Ken Silverman's official web site: "http://www.advsys.net/ken"
; See BUILDLIC.TXT in the repository for license information.
; This file has been modified from Ken Silverman's original release.
; PowerSlave rasterizer. The same routines are in src/a.s for the exact build.
; DS aliases code in the flat DOS/4G address space. Setup stores address
; the immediate or displacement inside each named instruction. The initial
; 88h values are placeholders in the original self-modifying code.
; See docs/HISTORICAL-PORT-REVIEW.md for the LameDuke comparison.
.386P
; Declare scratch globals in a 32-bit data frame. EXTRN outside a
; USE32 segment narrows the operands. Inside _TEXT it directs WLINK
; to the code object instead of the data object.
_DATA segment dword public use32 'DATA'
extrn _asm1:dword, _asm2:dword, _asm3:dword
_DATA ends
DGROUP group _DATA

_TEXT segment byte public use32 'CODE'
assume cs:_TEXT

; TASM 3.1 shortens even NEAR PTR for a close conditional target.
; Keep the 386 near form at four forward edges. These differences
; within _TEXT are constants, so no loader fixup is needed.
jb32 macro dest
    db 0fh, 82h
    dd dest - ($ + 4)
endm
jae32 macro dest
    db 0fh, 83h
    dd dest - ($ + 4)
endm
je32 macro dest
    db 0fh, 84h
    dd dest - ($ + 4)
endm

; Horizontal spans. The first one, two or three pixels use the unpacked steps.
; The main loop combines the coordinates and advances four pixels at a time.
public sethlinesizes_
sethlinesizes_:
    mov byte ptr ds:[hlWidth+2], al
    mov byte ptr ds:[hlRot+2], al
    neg al
    mov byte ptr ds:[hlU0+2], al
    mov byte ptr ds:[hlU1+2], al
    mov byte ptr ds:[hlU2+2], al
    mov byte ptr ds:[hlU3+2], al
    mov byte ptr ds:[hlV0+3], bl
    mov byte ptr ds:[hlV1+3], bl
    mov byte ptr ds:[hlV2+3], bl
    mov byte ptr ds:[hlV3+2], bl
    mov byte ptr ds:[hlV4+2], bl
    mov byte ptr ds:[hlV5+2], bl
    mov byte ptr ds:[hlV6+2], bl
    mov dword ptr ds:[hlTex0+2], ecx
    mov dword ptr ds:[hlTex1+2], ecx
    mov dword ptr ds:[hlTex2+2], ecx
    mov dword ptr ds:[hlTex3+2], ecx
    mov dword ptr ds:[hlTex4+2], ecx
    mov dword ptr ds:[hlTex5+2], ecx
    mov dword ptr ds:[hlTex6+2], ecx
    mov edx, 0ffffffffh
    mov cl, al
    sub cl, bl
    shl edx, cl
    mov cl, al
    ror edx, cl
    mov dword ptr ds:[hlMask0+2], edx
    mov dword ptr ds:[hlMask1+1], edx
    mov dword ptr ds:[hlMask2+2], edx
    mov dword ptr ds:[hlMask3+1], edx
    ret

public setpalookupaddress_
setpalookupaddress_:
    mov dword ptr ds:[hlPal0+2], eax
    mov dword ptr ds:[hlPal1+2], eax
    mov dword ptr ds:[hlPal2+2], eax
    mov dword ptr ds:[hlPal3+2], eax
    mov dword ptr ds:[hlPal4+2], eax
    mov dword ptr ds:[hlPal5+2], eax
    mov dword ptr ds:[hlPal6+2], eax
    ret

public hlineasm64_
hlineasm64_:
    push ebp
    mov ebp, eax
    mov ch, cl
    shr ebp, 1
    jae short hlPair
    mov eax, esi
hlU0:           shr eax, 26
hlV0:           shld eax, edx, 6
hlTex0:         mov cl, byte ptr [eax + 088888888h]
hlPal0:         mov bl, byte ptr [ecx + 088888888h]
    add esi, dword ptr ds:[_asm1]
    add edx, dword ptr ds:[_asm2]
    mov byte ptr [edi], bl
    inc edi
hlPair:
    shr ebp, 1
    jae short hlQuads
    mov eax, esi
hlU1:           shr eax, 26
hlV1:           shld eax, edx, 6
hlTex1:         mov cl, byte ptr [eax + 088888888h]
hlPal1:         mov bl, byte ptr [ecx + 088888888h]
    add esi, dword ptr ds:[_asm1]
    add edx, dword ptr ds:[_asm2]
    mov eax, esi
hlU2:           shr eax, 26
hlV2:           shld eax, edx, 6
hlTex2:         mov cl, byte ptr [eax + 088888888h]
hlPal2:         mov bh, byte ptr [ecx + 088888888h]
    add esi, dword ptr ds:[_asm1]
    add edx, dword ptr ds:[_asm2]
    mov word ptr [edi], bx
    add edi, 2
hlQuads:
    test ebp, ebp
    je near ptr hlDone
    mov eax, esi
hlWidth:        shl esi, 6
    and edx, 0ffffff00h
hlU3:           shr eax, 26
    add dl, al
    sub edi, 4
    add ebx, ebx
    jb32 hlLoop
    mov eax, dword ptr ds:[_asm2]
    and eax, 0ffffff00h
    mov dword ptr ds:[hlStepY0+2], eax
    mov dword ptr ds:[hlStepY1+2], eax
    mov dword ptr ds:[hlStepY2+2], eax
    mov dword ptr ds:[hlStepY3+2], eax
    mov eax, dword ptr ds:[_asm1]
hlRot:          rol eax, 6
    mov dword ptr ds:[hlStepX0+2], eax
    mov dword ptr ds:[hlStepX1+2], eax
    mov dword ptr ds:[hlStepX2+2], eax
    mov dword ptr ds:[hlStepX3+2], eax
    mov byte ptr ds:[hlCarry0+1], al
    mov byte ptr ds:[hlCarry1+2], al
    mov byte ptr ds:[hlCarry2+1], al
    mov byte ptr ds:[hlCarry3+2], al
    jmp short hlLoop
    rept 3
        nop
    endm
hlLoop:
hlStepY0:       lea eax, [edx + 088888800h]
hlMask0:        and edx, 088000088h
hlV3:           rol edx, 6
hlStepX0:       add esi, 088888888h
hlCarry0:       adc al, 088h
hlTex3:         mov cl, byte ptr [edx + 088888888h]
hlStepY1:       lea edx, [eax + 088888800h]
hlMask1:        and eax, 088000088h
hlPal3:         mov bl, byte ptr [ecx + 088888888h]
hlV4:           rol eax, 6
hlStepX1:       add esi, 088888888h
hlCarry1:       adc dl, 088h
hlTex4:         mov cl, byte ptr [eax + 088888888h]
hlStepY2:       lea eax, [edx + 088888800h]
hlMask2:        and edx, 088000088h
hlPal4:         mov bh, byte ptr [ecx + 088888888h]
hlV5:           rol edx, 6
hlStepX2:       add esi, 088888888h
hlCarry2:       adc al, 088h
    shl ebx, 16
hlTex5:         mov cl, byte ptr [edx + 088888888h]
hlStepY3:       lea edx, [eax + 088888800h]
hlMask3:        and eax, 088000088h
hlPal5:         mov bl, byte ptr [ecx + 088888888h]
hlV6:           rol eax, 6
hlStepX3:       add esi, 088888888h
hlCarry3:       adc dl, 088h
hlTex6:         mov cl, byte ptr [eax + 088888888h]
    add edi, 4
hlPal6:         mov bh, byte ptr [ecx + 088888888h]
    rol ebx, 16
    dec ebp
    mov dword ptr [edi], ebx
    jne near ptr hlLoop
hlDone:
    pop ebp
    ret

; Set the row pitch and the sixteen masked store paths. EDI already
; points one row past the output when these stores execute.
public setvlinebpl_
setvlinebpl_:
    mov dword ptr ds:[vlStart+2], eax
    mov dword ptr ds:[vlPitch+2], eax
    mov dword ptr ds:[mvPitch+2], eax
    mov dword ptr ds:[tvPitch+2], eax
    mov dword ptr ds:[svPitch+2], eax
    mov dword ptr ds:[tsvPitch+2], eax
    mov dword ptr ds:[v4Pitch+2], eax
    mov dword ptr ds:[m4Pitch+2], eax
    mov dword ptr ds:[t2Start+1], eax
    mov dword ptr ds:[t2PitchSkip+2], eax
    mov dword ptr ds:[t2PitchPair+2], eax
    mov dword ptr ds:[t2PitchL+2], eax
    mov dword ptr ds:[t2PitchR+2], eax
    neg eax
    mov dword ptr ds:[v4Store+2], eax
    mov dword ptr ds:[m4Out1+2], eax
    mov dword ptr ds:[m4Out3+3], eax
    mov dword ptr ds:[m4Out5A+2], eax
    mov dword ptr ds:[m4Out7A+3], eax
    mov dword ptr ds:[m4Out9A+2], eax
    mov dword ptr ds:[m4Out11A+3], eax
    mov dword ptr ds:[m4Out13A+2], eax
    mov dword ptr ds:[m4Out15+2], eax
    inc eax
    mov dword ptr ds:[m4Out2+2], eax
    mov dword ptr ds:[m4Out6+3], eax
    mov dword ptr ds:[m4Out10A+2], eax
    mov dword ptr ds:[m4Out14A+2], eax
    inc eax
    mov dword ptr ds:[m4Out4+2], eax
    mov dword ptr ds:[m4Out5B+2], eax
    mov dword ptr ds:[m4Out7B+2], eax
    mov dword ptr ds:[m4Out12+3], eax
    mov dword ptr ds:[m4Out13B+3], eax
    mov dword ptr ds:[m4Out14B+3], eax
    inc eax
    mov dword ptr ds:[m4Out8+2], eax
    mov dword ptr ds:[m4Out9B+2], eax
    mov dword ptr ds:[m4Out10B+2], eax
    mov dword ptr ds:[m4Out11B+2], eax
    ret

; Single columns. CL holds the texture shift, ECX >> 8 the count minus one.
public prevlineasm1_
prevlineasm1_:
    cmp ecx, 0100h
    jae32 vlineasm1_
    add eax, edx
    shr edx, cl
    mov dl, byte ptr [esi + edx]
    mov cl, byte ptr [ebx + edx]
    mov byte ptr [edi], cl
    ret

public vlineasm1_
vlineasm1_:
    mov byte ptr ds:[vlShift+2], cl
    mov dword ptr ds:[vlInc+2], eax
    mov dword ptr ds:[vlPal+2], ebx
    shr ecx, 8
    inc ecx
vlStart:        sub edi, 320
    jmp short vlLoop
vlLoop:
    mov ebx, edx
vlShift:        shr ebx, 32
vlPitch:        add edi, 320
    mov bl, byte ptr [esi + ebx]
vlInc:          add edx, 088888888h
    dec ecx
vlPal:          mov al, byte ptr [ebx + 088888888h]
    mov byte ptr [edi], al
    jne short vlLoop
    mov eax, edx
    ret

public mvlineasm1_
mvlineasm1_:
    push ebp
    mov ebp, eax
    mov byte ptr ds:[mvShift+2], cl
    shr ecx, 8
    inc ecx
    mov dword ptr ds:[mvPal+2], ebx
    jmp short mvLoop
mvLoop:
    mov ebx, edx
mvShift:        shr ebx, 32
    mov bl, byte ptr [esi + ebx]
    cmp bl, 0ffh
    je short mvNext
mvPal:          mov al, byte ptr [ebx + 088888888h]
    mov byte ptr [edi], al
mvNext:
    add edx, ebp
mvPitch:        add edi, 320
    dec ecx
    jne short mvLoop
    pop ebp
    mov eax, edx
    ret

; Blend table indexed by (background << 8) | shaded texel.
public fixtransluscence_
fixtransluscence_:
    mov dword ptr ds:[tvBlend+2], eax
    mov dword ptr ds:[thBlend0+2], eax
    mov dword ptr ds:[thBlend1+2], eax
    mov dword ptr ds:[thBlend2+2], eax
    mov dword ptr ds:[tsvBlend+2], eax
    mov dword ptr ds:[t2Blend0+2], eax
    mov dword ptr ds:[t2Blend1+2], eax
    mov dword ptr ds:[t2BlendL+2], eax
    mov dword ptr ds:[t2BlendR+2], eax
    ret

public tvlineasm1_
tvlineasm1_:
    push ebp
    mov ebp, eax
    xor eax, eax
    mov byte ptr ds:[tvShift+2], cl
    shr ecx, 8
    inc ecx
    mov dword ptr ds:[tvPal+2], ebx
    jmp short tvLoop
tvLoop:
    mov ebx, edx
tvShift:        shr ebx, 32
    mov bl, byte ptr [esi + ebx]
    cmp bl, 0ffh
    je short tvNext
tvPal:          mov al, byte ptr [ebx + 088888888h]
    mov ah, byte ptr [edi]
tvBlend:        mov al, byte ptr [eax + 088888888h]
    mov byte ptr [edi], al
tvNext:
    add edx, ebp
tvPitch:        add edi, 320
    dec ecx
    jne short tvLoop
    pop ebp
    mov eax, edx
    ret

; Four adjacent columns. EAX points at the texture positions, EBX at
; increments, EDX at texture bases and ESI at the four palette rows.
public vlineasm4_
vlineasm4_:
    push ebp
    mov byte ptr ds:[v4Shift2+2], cl
    mov byte ptr ds:[v4Shift3+2], cl
    mov byte ptr ds:[v4Shift0+2], cl
    mov byte ptr ds:[v4Shift1+2], cl
    mov ebp, dword ptr [edx]
    mov dword ptr ds:[v4Tex0+2], ebp
    mov ebp, dword ptr [edx + 4]
    mov dword ptr ds:[v4Tex1+2], ebp
    mov ebp, dword ptr [edx + 8]
    mov dword ptr ds:[v4Tex2+2], ebp
    mov ebp, dword ptr [edx + 0ch]
    mov dword ptr ds:[v4Tex3+2], ebp
    mov ebp, dword ptr [esi]
    mov dword ptr ds:[v4Pal0+2], ebp
    mov ebp, dword ptr [esi + 4]
    mov dword ptr ds:[v4Pal1+2], ebp
    mov ebp, dword ptr [esi + 8]
    mov dword ptr ds:[v4Pal2+2], ebp
    mov ebp, dword ptr [esi + 0ch]
    mov dword ptr ds:[v4Pal3+2], ebp
    mov ebp, dword ptr [ebx]
    and ebp, 0ffffff00h
    mov dword ptr ds:[v4Inc0+2], ebp
    mov ebp, dword ptr [ebx + 4]
    mov dword ptr ds:[v4Inc1+2], ebp
    mov ebp, dword ptr [ebx + 8]
    mov dword ptr ds:[v4Inc2+2], ebp
    mov ebp, dword ptr [ebx + 0ch]
    and ebp, 0ffffff00h
    mov dword ptr ds:[v4Inc3+2], ebp
    mov ebx, ecx
    shr ebx, 8
    mov dword ptr ds:[_asm2], eax
    mov edx, dword ptr [eax]
    mov esi, dword ptr [eax + 4]
    mov ebp, dword ptr [eax + 8]
    mov ecx, dword ptr [eax + 0ch]
    mov cl, bl
    mov dl, bh
    inc cl
    inc dl
    jmp short v4Loop
v4Loop:
    mov eax, ecx
v4Shift3:       shr eax, 32
v4Inc3:         add ecx, 088888888h
v4Tex3:         mov al, byte ptr [eax + 088888888h]
v4Pal3:         mov bh, byte ptr [eax + 088888888h]
    mov eax, ebp
v4Shift2:       shr eax, 32
v4Inc2:         add ebp, 088888888h
v4Tex2:         mov al, byte ptr [eax + 088888888h]
v4Pitch:        add edi, 320
v4Pal2:         mov bl, byte ptr [eax + 088888888h]
    mov eax, esi
v4Shift1:       shr eax, 32
    shl ebx, 16
v4Tex1:         mov al, byte ptr [eax + 088888888h]
v4Inc1:         add esi, 088888888h
v4Pal1:         mov bh, byte ptr [eax + 088888888h]
    mov eax, edx
v4Shift0:       shr eax, 32
v4Inc0:         add edx, 088888888h
v4Tex0:         mov al, byte ptr [eax + 088888888h]
    dec cl
v4Pal0:         mov bl, byte ptr [eax + 088888888h]
v4Store:        mov dword ptr [edi - 320], ebx
    jne short v4Loop
    dec dl
    jne short v4Loop
    mov eax, dword ptr ds:[_asm2]
    mov dword ptr [eax], edx
    mov dword ptr [eax + 4], esi
    mov dword ptr [eax + 8], ebp
    mov dword ptr [eax + 0ch], ecx
    mov eax, edi
    pop ebp
    ret

; Build a four-bit write mask in DL. A transparent texel (255) clears
; its bit. The low-order bit selects the leftmost column.
public mvlineasm4_
mvlineasm4_:
    push ebp
    mov byte ptr ds:[m4Shift0+2], cl
    mov byte ptr ds:[m4Shift1+2], cl
    mov byte ptr ds:[m4Shift2+2], cl
    mov byte ptr ds:[m4Shift3+2], cl
    mov ebp, dword ptr [edx]
    mov dword ptr ds:[m4Tex0+2], ebp
    mov ebp, dword ptr [edx + 4]
    mov dword ptr ds:[m4Tex1+2], ebp
    mov ebp, dword ptr [edx + 8]
    mov dword ptr ds:[m4Tex2+2], ebp
    mov ebp, dword ptr [edx + 0ch]
    mov dword ptr ds:[m4Tex3+2], ebp
    mov ebp, dword ptr [esi]
    mov dword ptr ds:[m4Pal0+2], ebp
    mov ebp, dword ptr [esi + 4]
    mov dword ptr ds:[m4Pal1+2], ebp
    mov ebp, dword ptr [esi + 8]
    mov dword ptr ds:[m4Pal2+2], ebp
    mov ebp, dword ptr [esi + 0ch]
    mov dword ptr ds:[m4Pal3+2], ebp
    mov ebp, dword ptr [ebx]
    and ebp, 0ffffff00h
    mov dword ptr ds:[m4Inc0+2], ebp
    mov ebp, dword ptr [ebx + 4]
    mov dword ptr ds:[m4Inc1+2], ebp
    mov ebp, dword ptr [ebx + 8]
    mov dword ptr ds:[m4Inc2+2], ebp
    mov ebp, dword ptr [ebx + 0ch]
    and ebp, 0ffffff00h
    mov dword ptr ds:[m4Inc3+2], ebp
    mov ebx, ecx
    shr ebx, 8
    mov dword ptr ds:[_asm2], eax
    mov edx, dword ptr [eax]
    mov esi, dword ptr [eax + 4]
    mov ebp, dword ptr [eax + 8]
    mov ecx, dword ptr [eax + 0ch]
    mov cl, bl
    inc cl
    inc bh
    mov byte ptr ds:[_asm3], bh
    jmp short m4Loop
m4Loop:
    xor dl, dl
    mov eax, ecx
m4Shift3:       shr eax, 32
m4Inc3:         add ecx, 088888888h
m4Tex3:         mov al, byte ptr [eax + 088888888h]
    cmp al, 0ffh
    adc dl, dl
m4Pal3:         mov bh, byte ptr [eax + 088888888h]
    mov eax, ebp
m4Shift2:       shr eax, 32
m4Inc2:         add ebp, 088888888h
m4Tex2:         mov al, byte ptr [eax + 088888888h]
    cmp al, 0ffh
    adc dl, dl
m4Pal2:         mov bl, byte ptr [eax + 088888888h]
    mov eax, esi
m4Shift1:       shr eax, 32
    shl ebx, 16
m4Tex1:         mov al, byte ptr [eax + 088888888h]
    cmp al, 0ffh
    adc dl, dl
m4Inc1:         add esi, 088888888h
m4Pal1:         mov bh, byte ptr [eax + 088888888h]
    mov eax, edx
m4Shift0:       shr eax, 32
m4Inc0:         add edx, 088888888h
m4Tex0:         mov al, byte ptr [eax + 088888888h]
    cmp al, 0ffh
    adc dl, dl
m4Pal0:         mov bl, byte ptr [eax + 088888888h]
m4Pitch:        add edi, 320
    mov al, dl
    shl eax, 5
    add eax, offset m4Stores
    jmp eax
m4Next:
    dec byte ptr ds:[_asm3]
    jne near ptr m4Loop
    mov eax, dword ptr ds:[_asm2]
    mov dword ptr [eax], edx
    mov dword ptr [eax + 4], esi
    mov dword ptr [eax + 8], ebp
    mov dword ptr [eax + 0ch], ecx
    mov eax, edi
    pop ebp
    ret

; Each mask selects a 32-byte slot relative to m4Stores. No following
; slot needs to be aligned after mask 15.
finishMask macro bits
    dec cl
    jne near ptr m4Loop
    jmp m4Next
    if bits lt 15
        rept 32 * (bits + 1) - ($ - m4Stores)
            nop
        endm
    endif
endm

m4Stores:
    finishMask 0

m4Out1:         mov byte ptr [edi - 320], bl
    finishMask 1

m4Out2:         mov byte ptr [edi - 320 + 1], bh
    finishMask 2

m4Out3:         mov word ptr [edi - 320], bx
    finishMask 3

    shr ebx, 16
m4Out4:         mov byte ptr [edi - 320 + 2], bl
    finishMask 4

m4Out5A:        mov byte ptr [edi - 320], bl
    shr ebx, 16
m4Out5B:        mov byte ptr [edi - 320 + 2], bl
    finishMask 5

    shr ebx, 8
m4Out6:         mov word ptr [edi - 320 + 1], bx
    finishMask 6

m4Out7A:        mov word ptr [edi - 320], bx
    shr ebx, 16
m4Out7B:        mov byte ptr [edi - 320 + 2], bl
    finishMask 7

    shr ebx, 16
m4Out8:         mov byte ptr [edi - 320 + 3], bh
    finishMask 8

m4Out9A:        mov byte ptr [edi - 320], bl
    shr ebx, 16
m4Out9B:        mov byte ptr [edi - 320 + 3], bh
    finishMask 9

m4Out10A:       mov byte ptr [edi - 320 + 1], bh
    shr ebx, 16
m4Out10B:       mov byte ptr [edi - 320 + 3], bh
    finishMask 10

m4Out11A:       mov word ptr [edi - 320], bx
    shr ebx, 16
m4Out11B:       mov byte ptr [edi - 320 + 3], bh
    finishMask 11

    shr ebx, 16
m4Out12:        mov word ptr [edi - 320 + 2], bx
    finishMask 12

m4Out13A:       mov byte ptr [edi - 320], bl
    shr ebx, 16
m4Out13B:       mov word ptr [edi - 320 + 2], bx
    finishMask 13

m4Out14A:       mov byte ptr [edi - 320 + 1], bh
    shr ebx, 16
m4Out14B:       mov word ptr [edi - 320 + 2], bx
    finishMask 14

m4Out15:        mov dword ptr [edi - 320], ebx
    finishMask 15

; Sprite columns. Carry selects the alternate source step.
public setupspritevline_
setupspritevline_:
    mov dword ptr ds:[svPal+2], eax
    mov eax, esi
    shl eax, 16
    mov dword ptr ds:[svFrac0+2], eax
    mov dword ptr ds:[svFrac1+2], eax
    mov eax, esi
    sar eax, 16
    add eax, ebx
    mov dword ptr ds:[svStep0+2], eax
    add eax, edx
    mov dword ptr ds:[svStep1+2], eax
    mov dword ptr ds:[svInc+2], ecx
    ret
svLoop:
svFrac0:        add ebx, 088888888h
    mov al, byte ptr [esi]
svStep0:        adc esi, 088888888h
svPixel:
    cmp al, 0ffh
    je short svNext
svPal:          mov al, byte ptr [eax + 088888888h]
    mov byte ptr [edi], al
svNext:
svPitch:        add edi, 320

public spritevline_
spritevline_:
svInc:          add edx, 088888888h
    dec ecx
    ja short svLoop
    je short svDone
svFrac1:        add ebx, 088888888h
    mov al, byte ptr [esi]
svStep1:        adc esi, 088888888h
    jmp short svPixel
svDone:
    ret

public tsetupspritevline_
tsetupspritevline_:
    mov dword ptr ds:[tsvPal+2], eax
    mov eax, esi
    shl eax, 16
    mov dword ptr ds:[tsvFrac0+2], eax
    mov dword ptr ds:[tsvFrac1+2], eax
    mov eax, esi
    sar eax, 16
    add eax, ebx
    mov dword ptr ds:[tsvStep0+2], eax
    add eax, edx
    mov dword ptr ds:[tsvStep1+2], eax
    mov dword ptr ds:[tsvInc+2], ecx
    ret

public tspritevline_
tspritevline_:
    push ebp
    mov ebp, ebx
    xor ebx, ebx
    jmp short tsvCheck
    rept 3
        nop
    endm
tsvLoop:
tsvFrac0:       add ebp, 088888888h
    mov al, byte ptr [esi]
tsvStep0:       adc esi, 088888888h
tsvPixel:
    cmp al, 0ffh
    je short tsvNext
    mov bh, byte ptr [edi]
tsvPal:         mov bl, byte ptr [eax + 088888888h]
tsvBlend:       mov al, byte ptr [ebx + 088888888h]
    mov byte ptr [edi], al
tsvNext:
tsvPitch:       add edi, 320
tsvCheck:
tsvInc:         add edx, 088888888h
    dec ecx
    ja short tsvLoop
    je short tsvDone
tsvFrac1:       add ebp, 088888888h
    mov al, byte ptr [esi]
tsvStep1:       adc esi, 088888888h
    jmp short tsvPixel
tsvDone:
    pop ebp
    ret

; Masked horizontal pairs, with a separate path for an odd first pixel.
public msethlineshift_
msethlineshift_:
    neg al
    mov byte ptr ds:[mhU0+2], al
    mov byte ptr ds:[mhV0+3], bl
    mov byte ptr ds:[mhU1+2], al
    mov byte ptr ds:[mhV1+3], bl
    mov byte ptr ds:[mhU2+2], al
    mov byte ptr ds:[mhV2+3], bl
    ret

public mhline_
mhline_:
    mov dword ptr ds:[mhTex1+2], eax
    mov dword ptr ds:[mhTex2+2], eax
    mov dword ptr ds:[mhTex0+2], eax
    mov eax, dword ptr ds:[_asm3]
    mov dword ptr ds:[mhPalLeft+2], eax
    mov dword ptr ds:[mhPal1+2], eax
    mov dword ptr ds:[mhPal2+2], eax
    mov dword ptr ds:[mhPalRight+2], eax
    mov dword ptr ds:[mhPal0+2], eax
    mov eax, dword ptr ds:[_asm1]
    mov dword ptr ds:[mhStepX1+2], eax
    mov dword ptr ds:[mhStepX2+2], eax
    mov eax, dword ptr ds:[_asm2]
    mov dword ptr ds:[mhStepY1+2], eax
    mov dword ptr ds:[mhStepY2+2], eax
    jmp short mhlineskipmodify_

public mhlineskipmodify_
mhlineskipmodify_:
    push ebp
    xor eax, eax
    mov ebp, ebx
    test ecx, 010000h
    jne short mhLoop
mhU0:           shr ebx, 26
mhV0:           shld ebx, esi, 6
    add ebp, dword ptr ds:[_asm1]
mhTex0:         mov al, byte ptr [ebx + 088888888h]
    add esi, dword ptr ds:[_asm2]
    cmp al, 0ffh
    je32 mhFirstDone
mhPal0:         mov cl, byte ptr [eax + 088888888h]
    mov byte ptr [edi], cl
mhFirstDone:
    inc edi
    sub ecx, 010000h
    jb near ptr mhDone
    jmp short mhLoop
mhLeft:
    mov al, cl
mhPalLeft:      mov al, byte ptr [eax + 088888888h]
    mov byte ptr [edi], al
mhSkip:
    add edi, 2
    sub ecx, 020000h
    jb short mhDone
mhLoop:
mhStepX1:       lea ebx, [ebp + 088888888h]
mhU1:           shr ebp, 26
mhV1:           shld ebp, esi, 6
mhStepY1:       add esi, 088888888h
mhTex1:         mov cl, byte ptr [ebp + 088888888h]
mhStepX2:       lea ebp, [ebx + 088888888h]
mhU2:           shr ebx, 26
mhV2:           shld ebx, esi, 6
mhStepY2:       add esi, 088888888h
mhTex2:         mov ch, byte ptr [ebx + 088888888h]
    cmp cl, 0ffh
    je short mhRight
    cmp ch, 0ffh
    je short mhLeft
    mov al, cl
mhPal1:         mov bl, byte ptr [eax + 088888888h]
    mov al, ch
mhPal2:         mov bh, byte ptr [eax + 088888888h]
    mov word ptr [edi], bx
    add edi, 2
    sub ecx, 020000h
    jae short mhLoop
    jmp short mhDone
    rept 3
        nop
    endm
mhRight:
    cmp ch, 0ffh
    je short mhSkip
    mov al, ch
mhPalRight:     mov al, byte ptr [eax + 088888888h]
    mov byte ptr [edi + 1], al
    add edi, 2
    sub ecx, 020000h
    jae short mhLoop
mhDone:
    pop ebp
    ret

; Translucent horizontal pairs. Reuse the patched steps on subsequent spans.
public tsethlineshift_
tsethlineshift_:
    neg al
    mov byte ptr ds:[thU0+2], al
    mov byte ptr ds:[thV0+3], bl
    mov byte ptr ds:[thU1+2], al
    mov byte ptr ds:[thV1+3], bl
    mov byte ptr ds:[thU2+2], al
    mov byte ptr ds:[thV2+3], bl
    ret

public thline_
thline_:
    mov dword ptr ds:[thTex1+2], eax
    mov dword ptr ds:[thTex2+2], eax
    mov dword ptr ds:[thTex0+2], eax
    mov eax, dword ptr ds:[_asm3]
    mov dword ptr ds:[thPal1+2], eax
    mov dword ptr ds:[thPal2+2], eax
    mov dword ptr ds:[thPal0+2], eax
    mov eax, dword ptr ds:[_asm1]
    mov dword ptr ds:[thStepX1+2], eax
    mov dword ptr ds:[thStepX2+2], eax
    mov eax, dword ptr ds:[_asm2]
    mov dword ptr ds:[thStepY1+2], eax
    mov dword ptr ds:[thStepY2+2], eax
    jmp short thlineskipmodify_
    rept 3
        nop
    endm

public thlineskipmodify_
thlineskipmodify_:
    push ebp
    xor eax, eax
    xor edx, edx
    mov ebp, ebx
    test ecx, 010000h
    jne short thLoop
thU0:           shr ebx, 26
thV0:           shld ebx, esi, 6
    add ebp, dword ptr ds:[_asm1]
thTex0:         mov al, byte ptr [ebx + 088888888h]
    add esi, dword ptr ds:[_asm2]
    cmp al, 0ffh
    je32 thFirstDone
thPal0:         mov dl, byte ptr [eax + 088888888h]
    mov dh, byte ptr [edi]
thBlend0:       mov al, byte ptr [edx + 088888888h]
    mov byte ptr [edi], al
thFirstDone:
    inc edi
    sub ecx, 010000h
    jb near ptr thDone
    jmp short thLoop
thSkip:
    add edi, 2
    sub ecx, 020000h
    jb short thDone
thLoop:
thStepX1:       lea ebx, [ebp + 088888888h]
thU1:           shr ebp, 26
thV1:           shld ebp, esi, 6
thStepY1:       add esi, 088888888h
thTex1:         mov cl, byte ptr [ebp + 088888888h]
thStepX2:       lea ebp, [ebx + 088888888h]
thU2:           shr ebx, 26
thV2:           shld ebx, esi, 6
thStepY2:       add esi, 088888888h
thTex2:         mov ch, byte ptr [ebx + 088888888h]
    cmp cx, -1
    je short thSkip
    mov bx, word ptr [edi]
    cmp cl, 0ffh
    je short thRight
    mov al, cl
thPal1:         mov dl, byte ptr [eax + 088888888h]
    mov dh, bl
thBlend1:       mov al, byte ptr [edx + 088888888h]
    mov byte ptr [edi], al
    cmp ch, 0ffh
    je short thNext
thRight:
    mov al, ch
thPal2:         mov dl, byte ptr [eax + 088888888h]
    mov dh, bh
thBlend2:       mov al, byte ptr [edx + 088888888h]
    mov byte ptr [edi + 1], al
thNext:
    add edi, 2
    sub ecx, 020000h
    jae short thLoop
thDone:
    pop ebp
    ret

; Two translucent columns. Compare against the end pointer by using
; negative offsets and checking for carry as EDI advances.
public setuptvlineasm2_
setuptvlineasm2_:
    mov byte ptr ds:[t2Shift0+2], al
    mov byte ptr ds:[t2Shift1+2], al
    mov dword ptr ds:[t2Pal0+2], ebx
    mov dword ptr ds:[t2Pal1+2], ecx
    mov dword ptr ds:[t2PalL+2], ebx
    mov dword ptr ds:[t2PalR+2], ecx
    ret

public tvlineasm2_
tvlineasm2_:
    push ebp
    mov ebp, eax
    mov dword ptr ds:[t2Inc0+2], ebx
    mov eax, dword ptr ds:[_asm1]
    mov dword ptr ds:[t2Inc1+2], eax
    mov dword ptr ds:[t2Tex0+2], ecx
    mov dword ptr ds:[t2Tex1+2], edx
    mov eax, dword ptr ds:[_asm2]
    sub edi, eax
    mov dword ptr ds:[t2ReadPair+3], eax
    mov dword ptr ds:[t2ReadL+2], eax
    inc eax
    mov dword ptr ds:[t2ReadR+2], eax
t2Start:        sub eax, 320
    mov dword ptr ds:[t2OutR+2], eax
    dec eax
    mov dword ptr ds:[t2OutPair+3], eax
    mov dword ptr ds:[t2OutL+2], eax
    xor ecx, ecx
    xor edx, edx
    jmp short t2Loop
t2Left:
t2ReadL:        mov ah, byte ptr [edi + 088888888h]
t2PalL:         mov al, byte ptr [ecx + 088888888h]
t2PitchL:       add edi, 320
t2BlendL:       mov bl, byte ptr [eax + 088888888h]
t2OutL:         mov byte ptr [edi + 088888888h - 320], bl
    jae short t2Loop
    jmp near ptr t2Done
t2TestRight:
    cmp dl, 0ffh
    jne short t2Right
t2PitchSkip:    add edi, 320
    jb short t2Done
t2Loop:
    mov eax, esi
    mov ebx, ebp
t2Shift0:       shr eax, 088h
t2Inc0:         add esi, 088888888h
t2Shift1:       shr ebx, 088h
t2Inc1:         add ebp, 088888888h
t2Tex0:         mov cl, byte ptr [eax + 088888888h]
t2Tex1:         mov dl, byte ptr [ebx + 088888888h]
    cmp cl, 0ffh
    je short t2TestRight
    cmp dl, 0ffh
    je short t2Left
t2ReadPair:     mov bx, word ptr [edi + 088888888h]
t2Pal0:         mov al, byte ptr [ecx + 088888888h]
    mov ah, bl
t2Pal1:         mov bl, byte ptr [edx + 088888888h]
t2PitchPair:    add edi, 320
t2Blend0:       mov al, byte ptr [eax + 088888888h]
t2Blend1:       mov ah, byte ptr [ebx + 088888888h]
t2OutPair:      mov word ptr [edi + 088888888h - 320], ax
    jae short t2Loop
    jmp short t2Done
t2Right:
t2ReadR:        mov ah, byte ptr [edi + 088888889h]
t2PalR:         mov al, byte ptr [edx + 088888888h]
t2PitchR:       add edi, 320
t2BlendR:       mov bl, byte ptr [eax + 088888888h]
t2OutR:         mov byte ptr [edi + 088888889h - 320], bl
    jae short t2Loop
t2Done:
    mov dword ptr ds:[_asm1], esi
    mov dword ptr ds:[_asm2], ebp
    pop ebp
    ret

; Slope column. AL and AH specify the two coordinate shifts.
public setupslopevlin_
setupslopevlin_:
    mov byte ptr ds:[slU+2], al
    mov byte ptr ds:[slV+2], ah
    mov dword ptr ds:[slMask+2], ebx
    mov dword ptr ds:[slTex+3], edx
    mov dword ptr ds:[slPal+2], esi
    mov dword ptr ds:[slPitch+2], edi
    ret

public slopevlin_
slopevlin_:
    push ebp
    xor cl, cl
    mov esi, ebx
    mov ebp, edx
slLoop:
slU:            shr esi, 088h
    add ebx, ecx
slV:            shr ebp, 088h
slMask:         and esi, 088888888h
slTex:          mov al, byte ptr [esi + ebp + 088888888h]
    add edx, dword ptr ds:[_asm1]
    mov esi, ebx
    mov ebp, edx
slPal:          mov al, byte ptr [eax + 088888888h]
    dec bl
    mov byte ptr [edi], al
slPitch:        lea edi, [edi + 088888888h]
    jne short slLoop
    pop ebp
    mov eax, edi
    ret
_TEXT ends
end
