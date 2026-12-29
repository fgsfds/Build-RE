# Build Engine & Tools Copyright (c) 1993-1997 Ken Silverman. See BUILDLIC.TXT.
# Includes fixed-stride mvlineasm4 pixel-write tails and self-modifying operands.
# Reconstructed a.asm module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
sethlinesizes_:
    mov byte ptr [hlineasm64_ + 133], al
    mov byte ptr [hlineasm64_ + 193], al
    neg al
    mov byte ptr [hlineasm64_ + 13], al
    mov byte ptr [hlineasm64_ + 53], al
    mov byte ptr [hlineasm64_ + 86], al
    mov byte ptr [hlineasm64_ + 142], al
    mov byte ptr [hlineasm64_ + 17], bl
    mov byte ptr [hlineasm64_ + 57], bl
    mov byte ptr [hlineasm64_ + 90], bl
    mov byte ptr [hlineasm64_ + 253], bl
    mov byte ptr [hlineasm64_ + 287], bl
    mov byte ptr [hlineasm64_ + 323], bl
    mov byte ptr [hlineasm64_ + 360], bl
    mov dword ptr [hlineasm64_ + 20], ecx
    mov dword ptr [hlineasm64_ + 60], ecx
    mov dword ptr [hlineasm64_ + 93], ecx
    mov dword ptr [hlineasm64_ + 264], ecx
    mov dword ptr [hlineasm64_ + 299], ecx
    mov dword ptr [hlineasm64_ + 337], ecx
    mov dword ptr [hlineasm64_ + 372], ecx
    {noimm8s} mov edx, 0xffffffff
    {load} mov cl, al
    {load} sub cl, bl
    shl edx, cl
    {load} mov cl, al
    ror edx, cl
    mov dword ptr [hlineasm64_ + 247], edx
    mov dword ptr [hlineasm64_ + 275], edx
    mov dword ptr [hlineasm64_ + 311], edx
    mov dword ptr [hlineasm64_ + 348], edx
    ret
setpalookupaddress_:
    mov dword ptr [hlineasm64_ + 26], eax
    mov dword ptr [hlineasm64_ + 66], eax
    mov dword ptr [hlineasm64_ + 99], eax
    mov dword ptr [hlineasm64_ + 281], eax
    mov dword ptr [hlineasm64_ + 317], eax
    mov dword ptr [hlineasm64_ + 354], eax
    mov dword ptr [hlineasm64_ + 381], eax
    ret
hlineasm64_:
    push ebp
    {load} mov ebp, eax
    {load} mov ch, cl
    shr ebp, 1
    jae a_at_00ed
    {load} mov eax, esi
    shr eax, 0x1a
    shld eax, edx, 6
    mov cl, byte ptr [eax - 0x77777778]
    mov bl, byte ptr [ecx - 0x77777778]
    add esi, dword ptr [_asm1]
    add edx, dword ptr [_asm2]
    mov byte ptr [edi], bl
    inc edi
a_at_00ed:
    shr ebp, 1
    jae a_at_0139
    {load} mov eax, esi
    shr eax, 0x1a
    shld eax, edx, 6
    mov cl, byte ptr [eax - 0x77777778]
    mov bl, byte ptr [ecx - 0x77777778]
    add esi, dword ptr [_asm1]
    add edx, dword ptr [_asm2]
    {load} mov eax, esi
    shr eax, 0x1a
    shld eax, edx, 6
    mov cl, byte ptr [eax - 0x77777778]
    mov bh, byte ptr [ecx - 0x77777778]
    add esi, dword ptr [_asm1]
    add edx, dword ptr [_asm2]
    mov word ptr [edi], bx
    add edi, 2
a_at_0139:
    test ebp, ebp
    {disp32} je a_at_024d
    {load} mov eax, esi
    shl esi, 6
    {noimm8s} and edx, 0xffffff00
    shr eax, 0x1a
    {load} add dl, al
    sub edi, 4
    {load} add ebx, ebx
    {disp32} jb a_at_01af
    mov eax, dword ptr [_asm2]
    {noimm8s} and eax, 0xffffff00
    mov dword ptr [hlineasm64_ + 241], eax
    mov dword ptr [hlineasm64_ + 270], eax
    mov dword ptr [hlineasm64_ + 305], eax
    mov dword ptr [hlineasm64_ + 343], eax
    mov eax, dword ptr [_asm1]
    rol eax, 6
    mov dword ptr [hlineasm64_ + 256], eax
    mov dword ptr [hlineasm64_ + 290], eax
    mov dword ptr [hlineasm64_ + 326], eax
    mov dword ptr [hlineasm64_ + 363], eax
    mov byte ptr [hlineasm64_ + 261], al
    mov byte ptr [hlineasm64_ + 296], al
    mov byte ptr [hlineasm64_ + 331], al
    mov byte ptr [hlineasm64_ + 369], al
    jmp a_at_01af
    nop
    nop
    nop
a_at_01af:
    lea eax, [edx - 0x77777800]
    {noimm8s} and edx, 0x88000088
    rol edx, 6
    {noimm8s} add esi, 0x88888888
    adc al, 0x88
    mov cl, byte ptr [edx - 0x77777778]
    lea edx, [eax - 0x77777800]
    {noimm8s} and eax, 0x88000088
    mov bl, byte ptr [ecx - 0x77777778]
    rol eax, 6
    {noimm8s} add esi, 0x88888888
    adc dl, 0x88
    mov cl, byte ptr [eax - 0x77777778]
    lea eax, [edx - 0x77777800]
    {noimm8s} and edx, 0x88000088
    mov bh, byte ptr [ecx - 0x77777778]
    rol edx, 6
    {noimm8s} add esi, 0x88888888
    adc al, 0x88
    shl ebx, 0x10
    mov cl, byte ptr [edx - 0x77777778]
    lea edx, [eax - 0x77777800]
    {noimm8s} and eax, 0x88000088
    mov bl, byte ptr [ecx - 0x77777778]
    rol eax, 6
    {noimm8s} add esi, 0x88888888
    adc dl, 0x88
    mov cl, byte ptr [eax - 0x77777778]
    add edi, 4
    mov bh, byte ptr [ecx - 0x77777778]
    rol ebx, 0x10
    dec ebp
    mov dword ptr [edi], ebx
    {disp32} jne a_at_01af
a_at_024d:
    pop ebp
    ret
setvlinebpl_:
    mov dword ptr [vlineasm1_ + 23], eax
    mov dword ptr [vlineasm1_ + 36], eax
    mov dword ptr [mvlineasm1_ + 46], eax
    mov dword ptr [tvlineasm1_ + 56], eax
    mov dword ptr [setupspritevline_ + 74], eax
    mov dword ptr [tspritevline_ + 46], eax
    mov dword ptr [vlineasm4_ + 215], eax
    mov dword ptr [mvlineasm4_ + 292], eax
    mov dword ptr [tvlineasm2_ + 55], eax
    mov dword ptr [tvlineasm2_ + 125], eax
    mov dword ptr [tvlineasm2_ + 198], eax
    mov dword ptr [tvlineasm2_ + 95], eax
    mov dword ptr [tvlineasm2_ + 239], eax
    neg eax
    mov dword ptr [vlineasm4_ + 278], eax
    mov dword ptr [mvlineasm4_ + 374], eax
    mov dword ptr [mvlineasm4_ + 439], eax
    mov dword ptr [mvlineasm4_ + 502], eax
    mov dword ptr [mvlineasm4_ + 567], eax
    mov dword ptr [mvlineasm4_ + 630], eax
    mov dword ptr [mvlineasm4_ + 695], eax
    mov dword ptr [mvlineasm4_ + 758], eax
    mov dword ptr [mvlineasm4_ + 822], eax
    inc eax
    mov dword ptr [mvlineasm4_ + 406], eax
    mov dword ptr [mvlineasm4_ + 538], eax
    mov dword ptr [mvlineasm4_ + 662], eax
    mov dword ptr [mvlineasm4_ + 790], eax
    inc eax
    mov dword ptr [mvlineasm4_ + 473], eax
    mov dword ptr [mvlineasm4_ + 511], eax
    mov dword ptr [mvlineasm4_ + 576], eax
    mov dword ptr [mvlineasm4_ + 730], eax
    mov dword ptr [mvlineasm4_ + 768], eax
    mov dword ptr [mvlineasm4_ + 800], eax
    inc eax
    mov dword ptr [mvlineasm4_ + 601], eax
    mov dword ptr [mvlineasm4_ + 639], eax
    mov dword ptr [mvlineasm4_ + 671], eax
    mov dword ptr [mvlineasm4_ + 704], eax
    ret
prevlineasm1_:
    {noimm8s} cmp ecx, 0x100
    {disp32} jae vlineasm1_
    {load} add eax, edx
    shr edx, cl
    mov dl, byte ptr [esi + edx]
    mov cl, byte ptr [ebx + edx]
    mov byte ptr [edi], cl
    ret
vlineasm1_:
    mov byte ptr [vlineasm1_ + 33], cl
    mov dword ptr [vlineasm1_ + 45], eax
    mov dword ptr [vlineasm1_ + 52], ebx
    shr ecx, 8
    inc ecx
    {noimm8s} sub edi, 0x140
    jmp a_at_033f
a_at_033f:
    {load} mov ebx, edx
    shr ebx, 0x20
    {noimm8s} add edi, 0x140
    mov bl, byte ptr [esi + ebx]
    {noimm8s} add edx, 0x88888888
    dec ecx
    mov al, byte ptr [ebx - 0x77777778]
    mov byte ptr [edi], al
    jne a_at_033f
    {load} mov eax, edx
    ret
mvlineasm1_:
    push ebp
    {load} mov ebp, eax
    mov byte ptr [mvlineasm1_ + 25], cl
    shr ecx, 8
    inc ecx
    mov dword ptr [mvlineasm1_ + 36], ebx
    jmp a_at_0376
a_at_0376:
    {load} mov ebx, edx
    shr ebx, 0x20
    mov bl, byte ptr [esi + ebx]
    cmp bl, 0xff
    je a_at_038b
    mov al, byte ptr [ebx - 0x77777778]
    mov byte ptr [edi], al
a_at_038b:
    {load} add edx, ebp
    {noimm8s} add edi, 0x140
    dec ecx
    jne a_at_0376
    pop ebp
    {load} mov eax, edx
    ret
fixtransluscence_:
    mov dword ptr [tvlineasm1_ + 46], eax
    mov dword ptr [thlineskipmodify_ + 58], eax
    mov dword ptr [thlineskipmodify_ + 166], eax
    mov dword ptr [thlineskipmodify_ + 189], eax
    mov dword ptr [tspritevline_ + 38], eax
    mov dword ptr [tvlineasm2_ + 204], eax
    mov dword ptr [tvlineasm2_ + 210], eax
    mov dword ptr [tvlineasm2_ + 101], eax
    mov dword ptr [tvlineasm2_ + 245], eax
    ret
tvlineasm1_:
    push ebp
    {load} mov ebp, eax
    {load} xor eax, eax
    mov byte ptr [tvlineasm1_ + 27], cl
    shr ecx, 8
    inc ecx
    mov dword ptr [tvlineasm1_ + 38], ebx
    jmp a_at_03df
a_at_03df:
    {load} mov ebx, edx
    shr ebx, 0x20
    mov bl, byte ptr [esi + ebx]
    cmp bl, 0xff
    je a_at_03fc
    mov al, byte ptr [ebx - 0x77777778]
    mov ah, byte ptr [edi]
    mov al, byte ptr [eax - 0x77777778]
    mov byte ptr [edi], al
a_at_03fc:
    {load} add edx, ebp
    {noimm8s} add edi, 0x140
    dec ecx
    jne a_at_03df
    pop ebp
    {load} mov eax, edx
    ret
vlineasm4_:
    push ebp
    mov byte ptr [vlineasm4_ + 200], cl
    mov byte ptr [vlineasm4_ + 177], cl
    mov byte ptr [vlineasm4_ + 255], cl
    mov byte ptr [vlineasm4_ + 229], cl
    mov ebp, dword ptr [edx]
    mov dword ptr [vlineasm4_ + 264], ebp
    mov ebp, dword ptr [edx + 4]
    mov dword ptr [vlineasm4_ + 235], ebp
    mov ebp, dword ptr [edx + 8]
    mov dword ptr [vlineasm4_ + 209], ebp
    mov ebp, dword ptr [edx + 0xc]
    mov dword ptr [vlineasm4_ + 186], ebp
    mov ebp, dword ptr [esi]
    mov dword ptr [vlineasm4_ + 272], ebp
    mov ebp, dword ptr [esi + 4]
    mov dword ptr [vlineasm4_ + 247], ebp
    mov ebp, dword ptr [esi + 8]
    mov dword ptr [vlineasm4_ + 221], ebp
    mov ebp, dword ptr [esi + 0xc]
    mov dword ptr [vlineasm4_ + 192], ebp
    mov ebp, dword ptr [ebx]
    {noimm8s} and ebp, 0xffffff00
    mov dword ptr [vlineasm4_ + 258], ebp
    mov ebp, dword ptr [ebx + 4]
    mov dword ptr [vlineasm4_ + 241], ebp
    mov ebp, dword ptr [ebx + 8]
    mov dword ptr [vlineasm4_ + 203], ebp
    mov ebp, dword ptr [ebx + 0xc]
    {noimm8s} and ebp, 0xffffff00
    mov dword ptr [vlineasm4_ + 180], ebp
    {load} mov ebx, ecx
    shr ebx, 8
    mov dword ptr [_asm2], eax
    mov edx, dword ptr [eax]
    mov esi, dword ptr [eax + 4]
    mov ebp, dword ptr [eax + 8]
    mov ecx, dword ptr [eax + 0xc]
    {load} mov cl, bl
    {load} mov dl, bh
    inc cl
    inc dl
    jmp a_at_04b8
a_at_04b8:
    {load} mov eax, ecx
    shr eax, 0x20
    {noimm8s} add ecx, 0x88888888
    mov al, byte ptr [eax - 0x77777778]
    mov bh, byte ptr [eax - 0x77777778]
    {load} mov eax, ebp
    shr eax, 0x20
    {noimm8s} add ebp, 0x88888888
    mov al, byte ptr [eax - 0x77777778]
    {noimm8s} add edi, 0x140
    mov bl, byte ptr [eax - 0x77777778]
    {load} mov eax, esi
    shr eax, 0x20
    shl ebx, 0x10
    mov al, byte ptr [eax - 0x77777778]
    {noimm8s} add esi, 0x88888888
    mov bh, byte ptr [eax - 0x77777778]
    {load} mov eax, edx
    shr eax, 0x20
    {noimm8s} add edx, 0x88888888
    mov al, byte ptr [eax - 0x77777778]
    dec cl
    mov bl, byte ptr [eax - 0x77777778]
    mov dword ptr [edi - 0x140], ebx
    jne a_at_04b8
    dec dl
    jne a_at_04b8
    mov eax, dword ptr [_asm2]
    mov dword ptr [eax], edx
    mov dword ptr [eax + 4], esi
    mov dword ptr [eax + 8], ebp
    mov dword ptr [eax + 0xc], ecx
    {load} mov eax, edi
    pop ebp
    ret
mvlineasm4_:
    push ebp
    mov byte ptr [mvlineasm4_ + 267], cl
    mov byte ptr [mvlineasm4_ + 237], cl
    mov byte ptr [mvlineasm4_ + 210], cl
    mov byte ptr [mvlineasm4_ + 183], cl
    mov ebp, dword ptr [edx]
    mov dword ptr [mvlineasm4_ + 276], ebp
    mov ebp, dword ptr [edx + 4]
    mov dword ptr [mvlineasm4_ + 243], ebp
    mov ebp, dword ptr [edx + 8]
    mov dword ptr [mvlineasm4_ + 219], ebp
    mov ebp, dword ptr [edx + 0xc]
    mov dword ptr [mvlineasm4_ + 192], ebp
    mov ebp, dword ptr [esi]
    mov dword ptr [mvlineasm4_ + 286], ebp
    mov ebp, dword ptr [esi + 4]
    mov dword ptr [mvlineasm4_ + 259], ebp
    mov ebp, dword ptr [esi + 8]
    mov dword ptr [mvlineasm4_ + 229], ebp
    mov ebp, dword ptr [esi + 0xc]
    mov dword ptr [mvlineasm4_ + 202], ebp
    mov ebp, dword ptr [ebx]
    {noimm8s} and ebp, 0xffffff00
    mov dword ptr [mvlineasm4_ + 270], ebp
    mov ebp, dword ptr [ebx + 4]
    mov dword ptr [mvlineasm4_ + 253], ebp
    mov ebp, dword ptr [ebx + 8]
    mov dword ptr [mvlineasm4_ + 213], ebp
    mov ebp, dword ptr [ebx + 0xc]
    {noimm8s} and ebp, 0xffffff00
    mov dword ptr [mvlineasm4_ + 186], ebp
    {load} mov ebx, ecx
    shr ebx, 8
    mov dword ptr [_asm2], eax
    mov edx, dword ptr [eax]
    mov esi, dword ptr [eax + 4]
    mov ebp, dword ptr [eax + 8]
    mov ecx, dword ptr [eax + 0xc]
    {load} mov cl, bl
    inc cl
    inc bh
    mov byte ptr [_asm3], bh
    jmp a_at_05f0
a_at_05f0:
    {load} xor dl, dl
    {load} mov eax, ecx
    shr eax, 0x20
    {noimm8s} add ecx, 0x88888888
    mov al, byte ptr [eax - 0x77777778]
    cmp al, 0xff
    {load} adc dl, dl
    mov bh, byte ptr [eax - 0x77777778]
    {load} mov eax, ebp
    shr eax, 0x20
    {noimm8s} add ebp, 0x88888888
    mov al, byte ptr [eax - 0x77777778]
    cmp al, 0xff
    {load} adc dl, dl
    mov bl, byte ptr [eax - 0x77777778]
    {load} mov eax, esi
    shr eax, 0x20
    shl ebx, 0x10
    mov al, byte ptr [eax - 0x77777778]
    cmp al, 0xff
    {load} adc dl, dl
    {noimm8s} add esi, 0x88888888
    mov bh, byte ptr [eax - 0x77777778]
    {load} mov eax, edx
    shr eax, 0x20
    {noimm8s} add edx, 0x88888888
    mov al, byte ptr [eax - 0x77777778]
    cmp al, 0xff
    {load} adc dl, dl
    mov bl, byte ptr [eax - 0x77777778]
    {noimm8s} add edi, 0x140
    {load} mov al, dl
    shl eax, 5
    {noimm8s} add eax, OFFSET FLAT:a_at_0693
    jmp eax
a_at_0673:
    dec byte ptr [_asm3]
    {disp32} jne a_at_05f0
    mov eax, dword ptr [_asm2]
    mov dword ptr [eax], edx
    mov dword ptr [eax + 4], esi
    mov dword ptr [eax + 8], ebp
    mov dword ptr [eax + 0xc], ecx
    {load} mov eax, edi
    pop ebp
    ret
a_at_0693:
    dec cl
    {disp32} jne a_at_05f0
    jmp a_at_0673
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    mov byte ptr [edi - 0x140], bl
    dec cl
    {disp32} jne a_at_05f0
    jmp a_at_0673
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    mov byte ptr [edi - 0x13f], bh
    dec cl
    {disp32} jne a_at_05f0
    jmp a_at_0673
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    mov word ptr [edi - 0x140], bx
    dec cl
    {disp32} jne a_at_05f0
    {disp32} jmp a_at_0673
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    shr ebx, 0x10
    mov byte ptr [edi - 0x13e], bl
    dec cl
    {disp32} jne a_at_05f0
    {disp32} jmp a_at_0673
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    mov byte ptr [edi - 0x140], bl
    shr ebx, 0x10
    mov byte ptr [edi - 0x13e], bl
    dec cl
    {disp32} jne a_at_05f0
    {disp32} jmp a_at_0673
    nop
    nop
    nop
    nop
    shr ebx, 8
    mov word ptr [edi - 0x13f], bx
    dec cl
    {disp32} jne a_at_05f0
    {disp32} jmp a_at_0673
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    mov word ptr [edi - 0x140], bx
    shr ebx, 0x10
    mov byte ptr [edi - 0x13e], bl
    dec cl
    {disp32} jne a_at_05f0
    {disp32} jmp a_at_0673
    nop
    nop
    nop
    shr ebx, 0x10
    mov byte ptr [edi - 0x13d], bh
    dec cl
    {disp32} jne a_at_05f0
    {disp32} jmp a_at_0673
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    mov byte ptr [edi - 0x140], bl
    shr ebx, 0x10
    mov byte ptr [edi - 0x13d], bh
    dec cl
    {disp32} jne a_at_05f0
    {disp32} jmp a_at_0673
    nop
    nop
    nop
    nop
    mov byte ptr [edi - 0x13f], bh
    shr ebx, 0x10
    mov byte ptr [edi - 0x13d], bh
    dec cl
    {disp32} jne a_at_05f0
    {disp32} jmp a_at_0673
    nop
    nop
    nop
    nop
    mov word ptr [edi - 0x140], bx
    shr ebx, 0x10
    mov byte ptr [edi - 0x13d], bh
    dec cl
    {disp32} jne a_at_05f0
    {disp32} jmp a_at_0673
    nop
    nop
    nop
    shr ebx, 0x10
    mov word ptr [edi - 0x13e], bx
    dec cl
    {disp32} jne a_at_05f0
    {disp32} jmp a_at_0673
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    nop
    mov byte ptr [edi - 0x140], bl
    shr ebx, 0x10
    mov word ptr [edi - 0x13e], bx
    dec cl
    {disp32} jne a_at_05f0
    {disp32} jmp a_at_0673
    nop
    nop
    nop
    mov byte ptr [edi - 0x13f], bh
    shr ebx, 0x10
    mov word ptr [edi - 0x13e], bx
    dec cl
    {disp32} jne a_at_05f0
    {disp32} jmp a_at_0673
    nop
    nop
    nop
    mov dword ptr [edi - 0x140], ebx
    dec cl
    {disp32} jne a_at_05f0
    {disp32} jmp a_at_0673
setupspritevline_:
    mov dword ptr [setupspritevline_ + 66], eax
    {load} mov eax, esi
    shl eax, 0x10
    mov dword ptr [setupspritevline_ + 48], eax
    mov dword ptr [spritevline_ + 13], eax
    {load} mov eax, esi
    sar eax, 0x10
    {load} add eax, ebx
    mov dword ptr [setupspritevline_ + 56], eax
    {load} add eax, edx
    mov dword ptr [spritevline_ + 21], eax
    mov dword ptr [spritevline_ + 2], ecx
    ret
a_at_08b4:
    {noimm8s} add ebx, 0x88888888
    mov al, byte ptr [esi]
    {noimm8s} adc esi, 0x88888888
a_at_08c2:
    cmp al, 0xff
    je a_at_08ce
    mov al, byte ptr [eax - 0x77777778]
    mov byte ptr [edi], al
a_at_08ce:
    {noimm8s} add edi, 0x140
spritevline_:
    {noimm8s} add edx, 0x88888888
    dec ecx
    ja a_at_08b4
    je a_at_08ef
    {noimm8s} add ebx, 0x88888888
    mov al, byte ptr [esi]
    {noimm8s} adc esi, 0x88888888
    jmp a_at_08c2
a_at_08ef:
    ret
tsetupspritevline_:
    mov dword ptr [tspritevline_ + 32], eax
    {load} mov eax, esi
    shl eax, 0x10
    mov dword ptr [tspritevline_ + 12], eax
    mov dword ptr [tspritevline_ + 63], eax
    {load} mov eax, esi
    sar eax, 0x10
    {load} add eax, ebx
    mov dword ptr [tspritevline_ + 20], eax
    {load} add eax, edx
    mov dword ptr [tspritevline_ + 71], eax
    mov dword ptr [tspritevline_ + 52], ecx
    ret
tspritevline_:
    push ebp
    {load} mov ebp, ebx
    {load} xor ebx, ebx
    jmp a_at_0950
    nop
    nop
    nop
a_at_0928:
    {noimm8s} add ebp, 0x88888888
    mov al, byte ptr [esi]
    {noimm8s} adc esi, 0x88888888
a_at_0936:
    cmp al, 0xff
    je a_at_094a
    mov bh, byte ptr [edi]
    mov bl, byte ptr [eax - 0x77777778]
    mov al, byte ptr [ebx - 0x77777778]
    mov byte ptr [edi], al
a_at_094a:
    {noimm8s} add edi, 0x140
a_at_0950:
    {noimm8s} add edx, 0x88888888
    dec ecx
    ja a_at_0928
    je a_at_096b
    {noimm8s} add ebp, 0x88888888
    mov al, byte ptr [esi]
    {noimm8s} adc esi, 0x88888888
    jmp a_at_0936
a_at_096b:
    pop ebp
    ret
msethlineshift_:
    neg al
    mov byte ptr [mhlineskipmodify_ + 15], al
    mov byte ptr [mhlineskipmodify_ + 19], bl
    mov byte ptr [mhlineskipmodify_ + 98], al
    mov byte ptr [mhlineskipmodify_ + 102], bl
    mov byte ptr [mhlineskipmodify_ + 123], al
    mov byte ptr [mhlineskipmodify_ + 127], bl
    ret
mhline_:
    mov dword ptr [mhlineskipmodify_ + 111], eax
    mov dword ptr [mhlineskipmodify_ + 136], eax
    mov dword ptr [mhlineskipmodify_ + 28], eax
    mov eax, dword ptr [_asm3]
    mov dword ptr [mhlineskipmodify_ + 73], eax
    mov dword ptr [mhlineskipmodify_ + 154], eax
    mov dword ptr [mhlineskipmodify_ + 162], eax
    mov dword ptr [mhlineskipmodify_ + 194], eax
    mov dword ptr [mhlineskipmodify_ + 48], eax
    mov eax, dword ptr [_asm1]
    mov dword ptr [mhlineskipmodify_ + 92], eax
    mov dword ptr [mhlineskipmodify_ + 117], eax
    mov eax, dword ptr [_asm2]
    mov dword ptr [mhlineskipmodify_ + 105], eax
    mov dword ptr [mhlineskipmodify_ + 130], eax
    jmp mhlineskipmodify_
mhlineskipmodify_:
    push ebp
    {load} xor eax, eax
    {load} mov ebp, ebx
    {noimm8s} test ecx, 0x10000
    jne a_at_0a38
    shr ebx, 0x1a
    shld ebx, esi, 6
    add ebp, dword ptr [_asm1]
    mov al, byte ptr [ebx - 0x77777778]
    add esi, dword ptr [_asm2]
    cmp al, 0xff
    {disp32} je a_at_0a14
    mov cl, byte ptr [eax - 0x77777778]
    mov byte ptr [edi], cl
a_at_0a14:
    inc edi
    {noimm8s} sub ecx, 0x10000
    {disp32} jb a_at_0ab2
    jmp a_at_0a38
a_at_0a23:
    {load} mov al, cl
    mov al, byte ptr [eax - 0x77777778]
    mov byte ptr [edi], al
a_at_0a2d:
    add edi, 2
    {noimm8s} sub ecx, 0x20000
    jb a_at_0ab2
a_at_0a38:
    lea ebx, [ebp - 0x77777778]
    shr ebp, 0x1a
    shld ebp, esi, 6
    {noimm8s} add esi, 0x88888888
    mov cl, byte ptr [ebp - 0x77777778]
    lea ebp, [ebx - 0x77777778]
    shr ebx, 0x1a
    shld ebx, esi, 6
    {noimm8s} add esi, 0x88888888
    mov ch, byte ptr [ebx - 0x77777778]
    cmp cl, 0xff
    je a_at_0a97
    cmp ch, 0xff
    je a_at_0a23
    {load} mov al, cl
    mov bl, byte ptr [eax - 0x77777778]
    {load} mov al, ch
    mov bh, byte ptr [eax - 0x77777778]
    mov word ptr [edi], bx
    add edi, 2
    {noimm8s} sub ecx, 0x20000
    jae a_at_0a38
    jmp a_at_0ab2
    nop
    nop
    nop
a_at_0a97:
    cmp ch, 0xff
    je a_at_0a2d
    {load} mov al, ch
    mov al, byte ptr [eax - 0x77777778]
    mov byte ptr [edi + 1], al
    add edi, 2
    {noimm8s} sub ecx, 0x20000
    jae a_at_0a38
a_at_0ab2:
    pop ebp
    ret
tsethlineshift_:
    neg al
    mov byte ptr [thlineskipmodify_ + 17], al
    mov byte ptr [thlineskipmodify_ + 21], bl
    mov byte ptr [thlineskipmodify_ + 98], al
    mov byte ptr [thlineskipmodify_ + 102], bl
    mov byte ptr [thlineskipmodify_ + 123], al
    mov byte ptr [thlineskipmodify_ + 127], bl
    ret
thline_:
    mov dword ptr [thlineskipmodify_ + 111], eax
    mov dword ptr [thlineskipmodify_ + 136], eax
    mov dword ptr [thlineskipmodify_ + 30], eax
    mov eax, dword ptr [_asm3]
    mov dword ptr [thlineskipmodify_ + 158], eax
    mov dword ptr [thlineskipmodify_ + 181], eax
    mov dword ptr [thlineskipmodify_ + 50], eax
    mov eax, dword ptr [_asm1]
    mov dword ptr [thlineskipmodify_ + 92], eax
    mov dword ptr [thlineskipmodify_ + 117], eax
    mov eax, dword ptr [_asm2]
    mov dword ptr [thlineskipmodify_ + 105], eax
    mov dword ptr [thlineskipmodify_ + 130], eax
    jmp thlineskipmodify_
    nop
    nop
    nop
thlineskipmodify_:
    push ebp
    {load} xor eax, eax
    {load} xor edx, edx
    {load} mov ebp, ebx
    {noimm8s} test ecx, 0x10000
    jne a_at_0b78
    shr ebx, 0x1a
    shld ebx, esi, 6
    add ebp, dword ptr [_asm1]
    mov al, byte ptr [ebx - 0x77777778]
    add esi, dword ptr [_asm2]
    cmp al, 0xff
    {disp32} je a_at_0b5e
    mov dl, byte ptr [eax - 0x77777778]
    mov dh, byte ptr [edi]
    mov al, byte ptr [edx - 0x77777778]
    mov byte ptr [edi], al
a_at_0b5e:
    inc edi
    {noimm8s} sub ecx, 0x10000
    {disp32} jb a_at_0bed
    jmp a_at_0b78
a_at_0b6d:
    add edi, 2
    {noimm8s} sub ecx, 0x20000
    jb a_at_0bed
a_at_0b78:
    lea ebx, [ebp - 0x77777778]
    shr ebp, 0x1a
    shld ebp, esi, 6
    {noimm8s} add esi, 0x88888888
    mov cl, byte ptr [ebp - 0x77777778]
    lea ebp, [ebx - 0x77777778]
    shr ebx, 0x1a
    shld ebx, esi, 6
    {noimm8s} add esi, 0x88888888
    mov ch, byte ptr [ebx - 0x77777778]
    cmp cx, -1
    je a_at_0b6d
    mov bx, word ptr [edi]
    cmp cl, 0xff
    je a_at_0bcf
    {load} mov al, cl
    mov dl, byte ptr [eax - 0x77777778]
    {load} mov dh, bl
    mov al, byte ptr [edx - 0x77777778]
    mov byte ptr [edi], al
    cmp ch, 0xff
    je a_at_0be2
a_at_0bcf:
    {load} mov al, ch
    mov dl, byte ptr [eax - 0x77777778]
    {load} mov dh, bh
    mov al, byte ptr [edx - 0x77777778]
    mov byte ptr [edi + 1], al
a_at_0be2:
    add edi, 2
    {noimm8s} sub ecx, 0x20000
    jae a_at_0b78
a_at_0bed:
    pop ebp
    ret
setuptvlineasm2_:
    mov byte ptr [tvlineasm2_ + 137], al
    mov byte ptr [tvlineasm2_ + 146], al
    mov dword ptr [tvlineasm2_ + 184], ebx
    mov dword ptr [tvlineasm2_ + 192], ecx
    mov dword ptr [tvlineasm2_ + 89], ebx
    mov dword ptr [tvlineasm2_ + 233], ecx
    ret
tvlineasm2_:
    push ebp
    {load} mov ebp, eax
    mov dword ptr [tvlineasm2_ + 140], ebx
    mov eax, dword ptr [_asm1]
    mov dword ptr [tvlineasm2_ + 149], eax
    mov dword ptr [tvlineasm2_ + 155], ecx
    mov dword ptr [tvlineasm2_ + 161], edx
    mov eax, dword ptr [_asm2]
    {load} sub edi, eax
    mov dword ptr [tvlineasm2_ + 178], eax
    mov dword ptr [tvlineasm2_ + 83], eax
    inc eax
    mov dword ptr [tvlineasm2_ + 227], eax
    {noimm8s} sub eax, 0x140
    mov dword ptr [tvlineasm2_ + 251], eax
    dec eax
    mov dword ptr [tvlineasm2_ + 217], eax
    mov dword ptr [tvlineasm2_ + 107], eax
    {load} xor ecx, ecx
    {load} xor edx, edx
    jmp a_at_0c95
a_at_0c63:
    mov ah, byte ptr [edi - 0x77777778]
    mov al, byte ptr [ecx - 0x77777778]
    {noimm8s} add edi, 0x140
    mov bl, byte ptr [eax - 0x77777778]
    mov byte ptr [edi - 0x777778b8], bl
    jae a_at_0c95
    {disp32} jmp a_at_0d13
a_at_0c88:
    cmp dl, 0xff
    jne a_at_0cf3
    {noimm8s} add edi, 0x140
    jb a_at_0d13
a_at_0c95:
    {load} mov eax, esi
    {load} mov ebx, ebp
    shr eax, 0x88
    {noimm8s} add esi, 0x88888888
    shr ebx, 0x88
    {noimm8s} add ebp, 0x88888888
    mov cl, byte ptr [eax - 0x77777778]
    mov dl, byte ptr [ebx - 0x77777778]
    cmp cl, 0xff
    je a_at_0c88
    cmp dl, 0xff
    je a_at_0c63
    mov bx, word ptr [edi - 0x77777778]
    mov al, byte ptr [ecx - 0x77777778]
    {load} mov ah, bl
    mov bl, byte ptr [edx - 0x77777778]
    {noimm8s} add edi, 0x140
    mov al, byte ptr [eax - 0x77777778]
    mov ah, byte ptr [ebx - 0x77777778]
    mov word ptr [edi - 0x777778b8], ax
    jae a_at_0c95
    jmp a_at_0d13
a_at_0cf3:
    mov ah, byte ptr [edi - 0x77777777]
    mov al, byte ptr [edx - 0x77777778]
    {noimm8s} add edi, 0x140
    mov bl, byte ptr [eax - 0x77777778]
    mov byte ptr [edi - 0x777778b7], bl
    jae a_at_0c95
a_at_0d13:
    mov dword ptr [_asm1], esi
    mov dword ptr [_asm2], ebp
    pop ebp
    ret
setupslopevlin_:
    mov byte ptr [slopevlin_ + 9], al
    mov byte ptr [slopevlin_ + 14], ah
    mov dword ptr [slopevlin_ + 17], ebx
    mov dword ptr [slopevlin_ + 24], edx
    mov dword ptr [slopevlin_ + 40], esi
    mov dword ptr [slopevlin_ + 50], edi
    ret
slopevlin_:
    push ebp
    {load} xor cl, cl
    {load} mov esi, ebx
    {load} mov ebp, edx
a_at_0d4c:
    shr esi, 0x88
    {load} add ebx, ecx
    shr ebp, 0x88
    {noimm8s} and esi, 0x88888888
    mov al, byte ptr [esi + ebp - 0x77777778]
    add edx, dword ptr [_asm1]
    {load} mov esi, ebx
    {load} mov ebp, edx
    mov al, byte ptr [eax - 0x77777778]
    dec bl
    mov byte ptr [edi], al
    lea edi, [edi - 0x77777778]
    jne a_at_0d4c
    pop ebp
    {load} mov eax, edi
    ret
ps_module_end:
