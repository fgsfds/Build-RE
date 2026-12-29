# Reconstructed profile.c module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
_hmiINIOpen:
    push esi
    push edi
    push ebp
    mov ebp, esp
    {noimm8s} sub esp, 8
    mov edx, dword ptr [ebp + 0x14]
    mov eax, dword ptr [ebp + 0x10]
    add eax, 4
    call strcpy_
    {noimm8s} push 0x200
    mov eax, dword ptr [ebp + 0x14]
    push eax
    call open_
    add esp, 8
    mov dword ptr [ebp - 4], eax
    cmp dword ptr [ebp - 4], -1
    jne profile_at_003f
    {noimm8s} mov dword ptr [ebp - 8], 0
    {disp32} jmp profile_at_0165
profile_at_003f:
    {noimm8s} mov ebx, 2
    xor edx, edx
    mov eax, dword ptr [ebp - 4]
    call _lseek_
    mov edx, eax
    mov eax, dword ptr [ebp + 0x10]
    mov dword ptr [eax + 0x88], edx
    mov eax, dword ptr [ebp + 0x10]
    mov eax, dword ptr [eax + 0x88]
    {noimm8s} add eax, 0x400
    mov edx, dword ptr [ebp + 0x10]
    mov dword ptr [edx + 0x8c], eax
    xor ebx, ebx
    xor edx, edx
    mov eax, dword ptr [ebp - 4]
    call _lseek_
    mov eax, dword ptr [ebp + 0x10]
    mov eax, dword ptr [eax + 0x8c]
    call _nmalloc_
    mov edx, eax
    mov eax, dword ptr [ebp + 0x10]
    mov dword ptr [eax + 0x84], edx
    mov eax, dword ptr [ebp + 0x10]
    mov eax, dword ptr [eax + 0x84]
    test eax, eax
    jne profile_at_00b6
    mov eax, dword ptr [ebp - 4]
    call close_
    {noimm8s} mov dword ptr [ebp - 8], 0
    {disp32} jmp profile_at_0165
profile_at_00b6:
    mov eax, dword ptr [ebp + 0x10]
    mov ebx, dword ptr [eax + 0x88]
    mov eax, dword ptr [ebp + 0x10]
    mov edx, dword ptr [eax + 0x84]
    mov eax, dword ptr [ebp - 4]
    call read_
    mov edx, eax
    mov eax, dword ptr [ebp + 0x10]
    cmp edx, dword ptr [eax + 0x88]
    je profile_at_00fc
    mov eax, dword ptr [ebp - 4]
    call close_
    mov eax, dword ptr [ebp + 0x10]
    mov eax, dword ptr [eax + 0x84]
    call _nfree_
    {noimm8s} mov dword ptr [ebp - 8], 0
    jmp profile_at_0165
profile_at_00fc:
    mov eax, dword ptr [ebp - 4]
    call close_
    mov eax, dword ptr [ebp + 0x10]
    mov edx, dword ptr [eax + 0x84]
    mov eax, dword ptr [ebp + 0x10]
    mov dword ptr [eax + 0x90], edx
    mov eax, dword ptr [ebp + 0x10]
    {noimm8s} mov dword ptr [eax + 0x94], 0
    mov eax, dword ptr [ebp + 0x10]
    {noimm8s} mov dword ptr [eax + 0xa0], 0
    mov eax, dword ptr [ebp + 0x10]
    {noimm8s} mov dword ptr [eax + 0xa4], 0
    mov eax, dword ptr [ebp + 0x10]
    {noimm8s} mov dword ptr [eax + 0x9c], 0
    mov eax, dword ptr [ebp + 0x10]
    {noimm8s} mov dword ptr [eax + 0xa8], 0
    mov eax, dword ptr [ebp + 0x10]
    and byte ptr [eax + 1], 0x7f
    {noimm8s} mov dword ptr [ebp - 8], 1
profile_at_0165:
    mov eax, dword ptr [ebp - 8]
    mov esp, ebp
    pop ebp
    pop edi
    pop esi
    ret
_hmiINIClose:
    push esi
    push edi
    push ebp
    mov ebp, esp
    {noimm8s} sub esp, 8
    mov eax, dword ptr [ebp + 0x10]
    test byte ptr [eax + 1], 0x80
    je profile_at_01da
    push 0
    {noimm8s} push 0x262
    mov eax, dword ptr [ebp + 0x10]
    add eax, 4
    push eax
    call open_
    add esp, 0xc
    mov dword ptr [ebp - 4], eax
    cmp dword ptr [ebp - 4], -1
    jne profile_at_01b8
    mov eax, dword ptr [ebp + 0x10]
    mov eax, dword ptr [eax + 0x84]
    call _nfree_
    {noimm8s} mov dword ptr [ebp - 8], 0
    jmp profile_at_01ef
profile_at_01b8:
    mov eax, dword ptr [ebp + 0x10]
    mov ebx, dword ptr [eax + 0x88]
    mov eax, dword ptr [ebp + 0x10]
    mov edx, dword ptr [eax + 0x84]
    mov eax, dword ptr [ebp - 4]
    call write_
    mov eax, dword ptr [ebp - 4]
    call close_
profile_at_01da:
    mov eax, dword ptr [ebp + 0x10]
    mov eax, dword ptr [eax + 0x84]
    call _nfree_
    {noimm8s} mov dword ptr [ebp - 8], 1
profile_at_01ef:
    mov eax, dword ptr [ebp - 8]
    mov esp, ebp
    pop ebp
    pop edi
    pop esi
    ret
_hmiINILocateSection:
    push esi
    push edi
    push ebp
    mov ebp, esp
    {noimm8s} sub esp, 0x18
    {noimm8s} mov dword ptr [ebp - 0x14], 0
    mov eax, dword ptr [ebp + 0x10]
    mov eax, dword ptr [eax + 0x84]
    mov dword ptr [ebp - 4], eax
    {noimm8s} mov dword ptr [ebp - 0x10], 0
profile_at_021d:
    mov eax, dword ptr [ebp - 4]
    cmp byte ptr [eax], 0x5b
    {disp32} jne profile_at_02ca
    mov eax, dword ptr [ebp - 4]
    mov dword ptr [ebp - 8], eax
    mov eax, dword ptr [ebp - 4]
    inc dword ptr [ebp - 4]
    mov eax, dword ptr [ebp + 0x14]
    mov dword ptr [ebp - 0xc], eax
profile_at_023b:
    mov eax, dword ptr [ebp - 4]
    mov dl, byte ptr [eax]
    mov eax, dword ptr [ebp - 0xc]
    cmp dl, byte ptr [eax]
    jne profile_at_0255
    mov eax, dword ptr [ebp - 0x10]
    mov edx, dword ptr [ebp + 0x10]
    cmp eax, dword ptr [edx + 0x88]
    jb profile_at_0257
profile_at_0255:
    jmp profile_at_026b
profile_at_0257:
    mov eax, dword ptr [ebp - 0xc]
    inc dword ptr [ebp - 0xc]
    mov eax, dword ptr [ebp - 4]
    inc dword ptr [ebp - 4]
    mov eax, dword ptr [ebp - 0x10]
    inc dword ptr [ebp - 0x10]
    jmp profile_at_023b
profile_at_026b:
    mov eax, dword ptr [ebp - 4]
    cmp byte ptr [eax], 0x5d
    jne profile_at_027b
    mov eax, dword ptr [ebp - 0xc]
    cmp byte ptr [eax], 0
    je profile_at_027d
profile_at_027b:
    jmp profile_at_02ca
profile_at_027d:
    {noimm8s} mov dword ptr [ebp - 0x14], 1
profile_at_0284:
    mov eax, dword ptr [ebp - 4]
    cmp byte ptr [eax], 0xa
    je profile_at_0294
    mov eax, dword ptr [ebp - 4]
    inc dword ptr [ebp - 4]
    jmp profile_at_0284
profile_at_0294:
    mov eax, dword ptr [ebp - 4]
    inc dword ptr [ebp - 4]
    mov eax, dword ptr [ebp - 4]
    mov edx, dword ptr [ebp + 0x10]
    mov dword ptr [edx + 0xa8], eax
    mov eax, dword ptr [ebp - 4]
    mov edx, dword ptr [ebp + 0x10]
    mov dword ptr [edx + 0x90], eax
    mov eax, dword ptr [ebp - 0x10]
    mov edx, dword ptr [ebp + 0x10]
    mov dword ptr [edx + 0x94], eax
    mov eax, dword ptr [ebp - 8]
    mov edx, dword ptr [ebp + 0x10]
    mov dword ptr [edx + 0x98], eax
profile_at_02ca:
    mov eax, dword ptr [ebp - 4]
    inc dword ptr [ebp - 4]
    mov eax, dword ptr [ebp - 0x10]
    inc dword ptr [ebp - 0x10]
    cmp dword ptr [ebp - 0x14], 0
    jne profile_at_02ee
    mov eax, dword ptr [ebp - 0x10]
    mov edx, dword ptr [ebp + 0x10]
    cmp eax, dword ptr [edx + 0x88]
    {disp32} jb profile_at_021d
profile_at_02ee:
    mov eax, dword ptr [ebp - 0x14]
    mov dword ptr [ebp - 0x18], eax
    mov eax, dword ptr [ebp - 0x18]
    mov esp, ebp
    pop ebp
    pop edi
    pop esi
    ret
_hmiINILocateItem:
    push esi
    push edi
    push ebp
    mov ebp, esp
    {noimm8s} sub esp, 0x18
    {noimm8s} mov dword ptr [ebp - 0x14], 0
    mov eax, dword ptr [ebp + 0x10]
    mov eax, dword ptr [eax + 0x90]
    mov dword ptr [ebp - 4], eax
    mov eax, dword ptr [ebp + 0x10]
    mov eax, dword ptr [eax + 0x94]
    mov dword ptr [ebp - 0x10], eax
profile_at_0327:
    mov eax, dword ptr [ebp + 0x14]
    mov dword ptr [ebp - 0xc], eax
    mov eax, dword ptr [ebp - 4]
    mov dl, byte ptr [eax]
    mov eax, dword ptr [ebp - 0xc]
    cmp dl, byte ptr [eax]
    {disp32} jne profile_at_0400
    mov eax, dword ptr [ebp - 4]
    mov dword ptr [ebp - 8], eax
    mov eax, dword ptr [ebp - 4]
    inc dword ptr [ebp - 4]
    mov eax, dword ptr [ebp - 0xc]
    inc dword ptr [ebp - 0xc]
    mov eax, dword ptr [ebp - 0x10]
    inc dword ptr [ebp - 0x10]
profile_at_0355:
    mov eax, dword ptr [ebp - 4]
    mov dl, byte ptr [eax]
    mov eax, dword ptr [ebp - 0xc]
    cmp dl, byte ptr [eax]
    jne profile_at_036f
    mov eax, dword ptr [ebp - 0x10]
    mov edx, dword ptr [ebp + 0x10]
    cmp eax, dword ptr [edx + 0x88]
    jb profile_at_0371
profile_at_036f:
    jmp profile_at_0385
profile_at_0371:
    mov eax, dword ptr [ebp - 4]
    inc dword ptr [ebp - 4]
    mov eax, dword ptr [ebp - 0xc]
    inc dword ptr [ebp - 0xc]
    mov eax, dword ptr [ebp - 0x10]
    inc dword ptr [ebp - 0x10]
    jmp profile_at_0355
profile_at_0385:
    mov eax, dword ptr [ebp - 0xc]
    cmp byte ptr [eax], 0
    {disp32} jne profile_at_0400
profile_at_0391:
    mov eax, dword ptr [ebp - 4]
    cmp byte ptr [eax], 0x3d
    je profile_at_03a1
    mov eax, dword ptr [ebp - 4]
    cmp byte ptr [eax], 0xd
    jne profile_at_03a3
profile_at_03a1:
    jmp profile_at_03b1
profile_at_03a3:
    mov eax, dword ptr [ebp - 4]
    inc dword ptr [ebp - 4]
    mov eax, dword ptr [ebp - 0x10]
    inc dword ptr [ebp - 0x10]
    jmp profile_at_0391
profile_at_03b1:
    mov eax, dword ptr [ebp - 4]
    cmp byte ptr [eax], 0x3d
    jne profile_at_03d3
    mov eax, dword ptr [ebp - 4]
    inc dword ptr [ebp - 4]
    mov eax, dword ptr [ebp - 0x10]
    inc dword ptr [ebp - 0x10]
    mov eax, dword ptr [ebp - 4]
    mov edx, dword ptr [ebp + 0x10]
    mov dword ptr [edx + 0xa0], eax
    jmp profile_at_03e0
profile_at_03d3:
    mov eax, dword ptr [ebp + 0x10]
    {noimm8s} mov dword ptr [eax + 0xa0], 0
profile_at_03e0:
    mov eax, dword ptr [ebp - 8]
    mov edx, dword ptr [ebp + 0x10]
    mov dword ptr [edx + 0x9c], eax
    mov eax, dword ptr [ebp + 0x10]
    {noimm8s} mov dword ptr [eax + 0xa4], 0
    {noimm8s} mov dword ptr [ebp - 0x14], 1
profile_at_0400:
    mov eax, dword ptr [ebp - 4]
    inc dword ptr [ebp - 4]
    mov eax, dword ptr [ebp - 0x10]
    inc dword ptr [ebp - 0x10]
    cmp dword ptr [ebp - 0x14], 0
    jne profile_at_0420
    mov eax, dword ptr [ebp - 0x10]
    mov edx, dword ptr [ebp + 0x10]
    cmp eax, dword ptr [edx + 0x88]
    jb profile_at_0422
profile_at_0420:
    jmp profile_at_042e
profile_at_0422:
    mov eax, dword ptr [ebp - 4]
    cmp byte ptr [eax], 0x5b
    {disp32} jne profile_at_0327
profile_at_042e:
    mov eax, dword ptr [ebp - 0x14]
    mov dword ptr [ebp - 0x18], eax
    mov eax, dword ptr [ebp - 0x18]
    mov esp, ebp
    pop ebp
    pop edi
    pop esi
    ret
_hmiINIGetDecimal:
    push esi
    push edi
    push ebp
    mov ebp, esp
    {noimm8s} sub esp, 0x30
    mov eax, dword ptr [ebp + 0x10]
    cmp dword ptr [eax + 0xa4], 0
    je profile_at_0462
    mov eax, dword ptr [ebp + 0x10]
    mov eax, dword ptr [eax + 0xa4]
    mov dword ptr [ebp - 4], eax
    jmp profile_at_046e
profile_at_0462:
    mov eax, dword ptr [ebp + 0x10]
    mov eax, dword ptr [eax + 0xa0]
    mov dword ptr [ebp - 4], eax
profile_at_046e:
    cmp dword ptr [ebp - 4], 0
    jne profile_at_0480
    {noimm8s} mov dword ptr [ebp - 0x10], 0
    {disp32} jmp profile_at_0554
profile_at_0480:
    mov eax, dword ptr [ebp - 4]
    cmp byte ptr [eax], 0x20
    jne profile_at_0490
    mov eax, dword ptr [ebp - 4]
    inc dword ptr [ebp - 4]
    jmp profile_at_0480
profile_at_0490:
    mov eax, dword ptr [ebp - 4]
    cmp byte ptr [eax], 0xd
    jne profile_at_04a4
    {noimm8s} mov dword ptr [ebp - 0x10], 0
    {disp32} jmp profile_at_0554
profile_at_04a4:
    {noimm8s} mov dword ptr [ebp - 0xc], 0
profile_at_04ab:
    mov eax, dword ptr [ebp - 4]
    cmp byte ptr [eax], 0xd
    je profile_at_04bb
    mov eax, dword ptr [ebp - 4]
    cmp byte ptr [eax], 0x2c
    jne profile_at_04bd
profile_at_04bb:
    jmp profile_at_04c5
profile_at_04bd:
    mov eax, dword ptr [ebp - 4]
    cmp byte ptr [eax], 0x20
    jne profile_at_04c7
profile_at_04c5:
    jmp profile_at_04db
profile_at_04c7:
    mov eax, dword ptr [ebp - 4]
    inc dword ptr [ebp - 4]
    mov edx, dword ptr [ebp - 0xc]
    inc dword ptr [ebp - 0xc]
    mov al, byte ptr [eax]
    mov byte ptr [edx + ebp - 0x30], al
    jmp profile_at_04ab
profile_at_04db:
    mov eax, dword ptr [ebp - 0xc]
    mov byte ptr [eax + ebp - 0x30], 0
    cmp dword ptr [ebp - 0xc], 0
    jne profile_at_04f2
    {noimm8s} mov dword ptr [ebp - 0x10], 0
    jmp profile_at_0554
profile_at_04f2:
    mov eax, dword ptr [ebp - 4]
    cmp byte ptr [eax], 0x20
    jne profile_at_0502
    mov eax, dword ptr [ebp - 4]
    inc dword ptr [ebp - 4]
    jmp profile_at_04f2
profile_at_0502:
    mov eax, dword ptr [ebp - 4]
    cmp byte ptr [eax], 0x2c
    jne profile_at_051b
    inc dword ptr [ebp - 4]
    mov eax, dword ptr [ebp - 4]
    mov edx, dword ptr [ebp + 0x10]
    mov dword ptr [edx + 0xa4], eax
    jmp profile_at_0527
profile_at_051b:
    mov eax, dword ptr [ebp - 4]
    mov edx, dword ptr [ebp + 0x10]
    mov dword ptr [edx + 0xa4], eax
profile_at_0527:
    cmp byte ptr [ebp - 0x2f], 0x78
    jne profile_at_053a
    lea eax, [ebp - 0x2e]
    call hmiINIHex2Decimal_
    mov dword ptr [ebp - 8], eax
    jmp profile_at_0545
profile_at_053a:
    lea eax, [ebp - 0x30]
    call atoi_
    mov dword ptr [ebp - 8], eax
profile_at_0545:
    mov eax, dword ptr [ebp - 8]
    mov edx, dword ptr [ebp + 0x14]
    mov dword ptr [edx], eax
    {noimm8s} mov dword ptr [ebp - 0x10], 1
profile_at_0554:
    mov eax, dword ptr [ebp - 0x10]
    mov esp, ebp
    pop ebp
    pop edi
    pop esi
    ret
_hmiINIGetString:
    push esi
    push edi
    push ebp
    mov ebp, esp
    {noimm8s} sub esp, 0xc
    mov eax, dword ptr [ebp + 0x10]
    cmp dword ptr [eax + 0xa4], 0
    je profile_at_0582
    mov eax, dword ptr [ebp + 0x10]
    mov eax, dword ptr [eax + 0xa4]
    mov dword ptr [ebp - 4], eax
    jmp profile_at_058e
profile_at_0582:
    mov eax, dword ptr [ebp + 0x10]
    mov eax, dword ptr [eax + 0xa0]
    mov dword ptr [ebp - 4], eax
profile_at_058e:
    cmp dword ptr [ebp - 4], 0
    jne profile_at_05a0
    {noimm8s} mov dword ptr [ebp - 0xc], 0
    {disp32} jmp profile_at_0641
profile_at_05a0:
    {noimm8s} mov dword ptr [ebp - 8], 0
profile_at_05a7:
    mov eax, dword ptr [ebp - 4]
    cmp byte ptr [eax], 0x20
    jne profile_at_05b7
    mov eax, dword ptr [ebp - 4]
    inc dword ptr [ebp - 4]
    jmp profile_at_05a7
profile_at_05b7:
    mov eax, dword ptr [ebp - 4]
    cmp byte ptr [eax], 0xd
    je profile_at_05c7
    mov eax, dword ptr [ebp - 4]
    cmp byte ptr [eax], 0x2c
    jne profile_at_05c9
profile_at_05c7:
    jmp profile_at_05d2
profile_at_05c9:
    mov eax, dword ptr [ebp + 0x18]
    dec eax
    cmp eax, dword ptr [ebp - 8]
    ja profile_at_05d4
profile_at_05d2:
    jmp profile_at_05e9
profile_at_05d4:
    mov eax, dword ptr [ebp - 4]
    inc dword ptr [ebp - 4]
    mov edx, dword ptr [ebp - 8]
    inc dword ptr [ebp - 8]
    add edx, dword ptr [ebp + 0x14]
    mov al, byte ptr [eax]
    mov byte ptr [edx], al
    jmp profile_at_05b7
profile_at_05e9:
    mov eax, dword ptr [ebp + 0x14]
    add eax, dword ptr [ebp - 8]
    mov byte ptr [eax], 0
    mov eax, dword ptr [ebp + 0x18]
    dec eax
    cmp eax, dword ptr [ebp - 8]
    jne profile_at_0615
profile_at_05fb:
    mov eax, dword ptr [ebp - 4]
    cmp byte ptr [eax], 0xd
    je profile_at_060b
    mov eax, dword ptr [ebp - 4]
    cmp byte ptr [eax], 0x2c
    jne profile_at_060d
profile_at_060b:
    jmp profile_at_0615
profile_at_060d:
    mov eax, dword ptr [ebp - 4]
    inc dword ptr [ebp - 4]
    jmp profile_at_05fb
profile_at_0615:
    mov eax, dword ptr [ebp - 4]
    cmp byte ptr [eax], 0x2c
    jne profile_at_062e
    inc dword ptr [ebp - 4]
    mov eax, dword ptr [ebp - 4]
    mov edx, dword ptr [ebp + 0x10]
    mov dword ptr [edx + 0xa4], eax
    jmp profile_at_063a
profile_at_062e:
    mov eax, dword ptr [ebp - 4]
    mov edx, dword ptr [ebp + 0x10]
    mov dword ptr [edx + 0xa4], eax
profile_at_063a:
    {noimm8s} mov dword ptr [ebp - 0xc], 1
profile_at_0641:
    mov eax, dword ptr [ebp - 0xc]
    mov esp, ebp
    pop ebp
    pop edi
    pop esi
    ret
_hmiINIGetRawString:
    push esi
    push edi
    push ebp
    mov ebp, esp
    {noimm8s} sub esp, 0x10
    mov eax, dword ptr [ebp + 0x10]
    mov eax, dword ptr [eax + 0xa8]
    mov dword ptr [ebp - 4], eax
    cmp dword ptr [ebp - 4], 0
    je profile_at_066f
    mov eax, dword ptr [ebp - 4]
    cmp byte ptr [eax], 0x5b
    jne profile_at_0671
profile_at_066f:
    jmp profile_at_0679
profile_at_0671:
    mov eax, dword ptr [ebp - 4]
    cmp byte ptr [eax], 0xd
    jne profile_at_0685
profile_at_0679:
    {noimm8s} mov dword ptr [ebp - 0x10], 0
    {disp32} jmp profile_at_0712
profile_at_0685:
    mov eax, dword ptr [ebp + 0x10]
    mov edx, dword ptr [eax + 0x84]
    mov eax, dword ptr [ebp + 0x10]
    mov eax, dword ptr [eax + 0x88]
    add eax, edx
    mov dword ptr [ebp - 8], eax
    {noimm8s} mov dword ptr [ebp - 0xc], 0
profile_at_06a3:
    mov eax, dword ptr [ebp - 4]
    cmp byte ptr [eax], 0x20
    jne profile_at_06b3
    mov eax, dword ptr [ebp - 4]
    inc dword ptr [ebp - 4]
    jmp profile_at_06a3
profile_at_06b3:
    mov eax, dword ptr [ebp - 4]
    cmp byte ptr [eax], 0xd
    je profile_at_06c4
    mov eax, dword ptr [ebp + 0x18]
    dec eax
    cmp eax, dword ptr [ebp - 0xc]
    ja profile_at_06c6
profile_at_06c4:
    jmp profile_at_06db
profile_at_06c6:
    mov eax, dword ptr [ebp - 4]
    inc dword ptr [ebp - 4]
    mov edx, dword ptr [ebp - 0xc]
    inc dword ptr [ebp - 0xc]
    add edx, dword ptr [ebp + 0x14]
    mov al, byte ptr [eax]
    mov byte ptr [edx], al
    jmp profile_at_06b3
profile_at_06db:
    mov eax, dword ptr [ebp + 0x14]
    add eax, dword ptr [ebp - 0xc]
    mov byte ptr [eax], 0
    add dword ptr [ebp - 4], 2
    mov eax, dword ptr [ebp - 4]
    cmp eax, dword ptr [ebp - 8]
    jb profile_at_06ff
    mov eax, dword ptr [ebp + 0x10]
    {noimm8s} mov dword ptr [eax + 0xa8], 0
    jmp profile_at_070b
profile_at_06ff:
    mov eax, dword ptr [ebp - 4]
    mov edx, dword ptr [ebp + 0x10]
    mov dword ptr [edx + 0xa8], eax
profile_at_070b:
    {noimm8s} mov dword ptr [ebp - 0x10], 1
profile_at_0712:
    mov eax, dword ptr [ebp - 0x10]
    mov esp, ebp
    pop ebp
    pop edi
    pop esi
    ret
_hmiINIWriteDecimal:
    push esi
    push edi
    push ebp
    mov ebp, esp
    {noimm8s} sub esp, 0x3c
    mov eax, dword ptr [ebp + 0x10]
    cmp dword ptr [eax + 0xa0], 0
    jne profile_at_073e
    {noimm8s} mov dword ptr [ebp - 0x1c], 0
    {disp32} jmp profile_at_08ac
profile_at_073e:
    mov eax, dword ptr [ebp + 0x10]
    mov eax, dword ptr [eax + 0xa0]
    mov dword ptr [ebp - 4], eax
profile_at_074a:
    mov eax, dword ptr [ebp - 4]
    cmp byte ptr [eax], 0x20
    jne profile_at_075a
    mov eax, dword ptr [ebp - 4]
    inc dword ptr [ebp - 4]
    jmp profile_at_074a
profile_at_075a:
    mov eax, dword ptr [ebp - 4]
    mov dword ptr [ebp - 8], eax
    {noimm8s} mov dword ptr [ebp - 0x10], 0
profile_at_0767:
    mov eax, dword ptr [ebp - 4]
    cmp byte ptr [eax], 0xd
    je profile_at_0783
    mov eax, dword ptr [ebp - 4]
    inc dword ptr [ebp - 4]
    mov edx, dword ptr [ebp - 0x10]
    inc dword ptr [ebp - 0x10]
    mov al, byte ptr [eax]
    mov byte ptr [edx + ebp - 0x3c], al
    jmp profile_at_0767
profile_at_0783:
    mov eax, dword ptr [ebp - 0x10]
    mov byte ptr [eax + ebp - 0x3c], 0
    cmp byte ptr [ebp - 0x3b], 0x78
    jne profile_at_07a3
    {noimm8s} mov ebx, 0x10
    lea edx, [ebp - 0x3a]
    mov eax, dword ptr [ebp + 0x14]
    call _itoa_
    jmp profile_at_07b3
profile_at_07a3:
    {noimm8s} mov ebx, 0xa
    lea edx, [ebp - 0x3c]
    mov eax, dword ptr [ebp + 0x14]
    call _itoa_
profile_at_07b3:
    lea eax, [ebp - 0x3c]
    call strlen_
    mov dword ptr [ebp - 0x14], eax
    mov eax, dword ptr [ebp - 0x14]
    cmp eax, dword ptr [ebp - 0x10]
    jae profile_at_080b
    mov eax, dword ptr [ebp + 0x10]
    mov edx, dword ptr [eax + 0x84]
    mov eax, dword ptr [ebp + 0x10]
    add edx, dword ptr [eax + 0x88]
    sub edx, dword ptr [ebp - 8]
    mov eax, dword ptr [ebp - 0x10]
    sub eax, dword ptr [ebp - 0x14]
    sub edx, eax
    mov dword ptr [ebp - 0x18], edx
    mov ebx, dword ptr [ebp - 0x18]
    mov edx, dword ptr [ebp - 0x10]
    sub edx, dword ptr [ebp - 0x14]
    add edx, dword ptr [ebp - 8]
    mov eax, dword ptr [ebp - 8]
    call memmove_
    mov edx, dword ptr [ebp - 0x10]
    sub edx, dword ptr [ebp - 0x14]
    mov eax, dword ptr [ebp + 0x10]
    sub dword ptr [eax + 0x88], edx
    jmp profile_at_0879
profile_at_080b:
    mov eax, dword ptr [ebp - 0x14]
    cmp eax, dword ptr [ebp - 0x10]
    jbe profile_at_0879
    mov edx, dword ptr [ebp - 0x14]
    sub edx, dword ptr [ebp - 0x10]
    mov eax, dword ptr [ebp + 0x10]
    add edx, dword ptr [eax + 0x88]
    mov eax, dword ptr [ebp + 0x10]
    cmp edx, dword ptr [eax + 0x8c]
    jbe profile_at_0836
    {noimm8s} mov dword ptr [ebp - 0x1c], 0
    jmp profile_at_08ac
profile_at_0836:
    mov eax, dword ptr [ebp + 0x10]
    mov edx, dword ptr [eax + 0x84]
    mov eax, dword ptr [ebp + 0x10]
    add edx, dword ptr [eax + 0x88]
    sub edx, dword ptr [ebp - 8]
    mov eax, dword ptr [ebp - 0x14]
    sub eax, dword ptr [ebp - 0x10]
    add edx, eax
    mov dword ptr [ebp - 0x18], edx
    mov ebx, dword ptr [ebp - 0x18]
    mov edx, dword ptr [ebp - 8]
    mov eax, dword ptr [ebp - 0x14]
    sub eax, dword ptr [ebp - 0x10]
    add eax, dword ptr [ebp - 8]
    call memmove_
    mov edx, dword ptr [ebp - 0x14]
    sub edx, dword ptr [ebp - 0x10]
    mov eax, dword ptr [ebp + 0x10]
    add dword ptr [eax + 0x88], edx
profile_at_0879:
    {noimm8s} mov dword ptr [ebp - 0xc], 0
profile_at_0880:
    mov eax, dword ptr [ebp - 0xc]
    cmp byte ptr [eax + ebp - 0x3c], 0
    je profile_at_089e
    mov eax, dword ptr [ebp - 0xc]
    inc dword ptr [ebp - 0xc]
    mov edx, dword ptr [ebp - 8]
    inc dword ptr [ebp - 8]
    mov al, byte ptr [eax + ebp - 0x3c]
    mov byte ptr [edx], al
    jmp profile_at_0880
profile_at_089e:
    mov eax, dword ptr [ebp + 0x10]
    or byte ptr [eax + 1], 0x80
    {noimm8s} mov dword ptr [ebp - 0x1c], 1
profile_at_08ac:
    mov eax, dword ptr [ebp - 0x1c]
    mov esp, ebp
    pop ebp
    pop edi
    pop esi
    ret
_hmiINIWriteString:
    push esi
    push edi
    push ebp
    mov ebp, esp
    {noimm8s} sub esp, 0x18
    mov eax, dword ptr [ebp + 0x10]
    mov eax, dword ptr [eax + 0xa0]
    mov dword ptr [ebp - 4], eax
    cmp dword ptr [ebp - 4], 0
    jne profile_at_08de
    {noimm8s} mov dword ptr [ebp - 0x18], 0
    {disp32} jmp profile_at_09fc
profile_at_08de:
    {noimm8s} mov dword ptr [ebp - 0x14], 0
profile_at_08e5:
    mov eax, dword ptr [ebp - 4]
    cmp byte ptr [eax], 0x20
    jne profile_at_08f5
    mov eax, dword ptr [ebp - 4]
    inc dword ptr [ebp - 4]
    jmp profile_at_08e5
profile_at_08f5:
    mov eax, dword ptr [ebp - 4]
    mov dword ptr [ebp - 8], eax
profile_at_08fb:
    mov eax, dword ptr [ebp - 4]
    inc dword ptr [ebp - 4]
    cmp byte ptr [eax], 0xd
    je profile_at_090e
    mov eax, dword ptr [ebp - 0x14]
    inc dword ptr [ebp - 0x14]
    jmp profile_at_08fb
profile_at_090e:
    mov eax, dword ptr [ebp + 0x14]
    call strlen_
    mov dword ptr [ebp - 0x10], eax
    mov eax, dword ptr [ebp - 0x10]
    cmp eax, dword ptr [ebp - 0x14]
    jae profile_at_0966
    mov eax, dword ptr [ebp + 0x10]
    mov edx, dword ptr [eax + 0x84]
    mov eax, dword ptr [ebp + 0x10]
    add edx, dword ptr [eax + 0x88]
    sub edx, dword ptr [ebp - 8]
    mov eax, dword ptr [ebp - 0x14]
    sub eax, dword ptr [ebp - 0x10]
    sub edx, eax
    mov dword ptr [ebp - 0xc], edx
    mov ebx, dword ptr [ebp - 0xc]
    mov edx, dword ptr [ebp - 0x14]
    sub edx, dword ptr [ebp - 0x10]
    add edx, dword ptr [ebp - 8]
    mov eax, dword ptr [ebp - 8]
    call memmove_
    mov edx, dword ptr [ebp - 0x14]
    sub edx, dword ptr [ebp - 0x10]
    mov eax, dword ptr [ebp + 0x10]
    sub dword ptr [eax + 0x88], edx
    jmp profile_at_09d4
profile_at_0966:
    mov eax, dword ptr [ebp - 0x10]
    cmp eax, dword ptr [ebp - 0x14]
    jbe profile_at_09d4
    mov edx, dword ptr [ebp - 0x10]
    sub edx, dword ptr [ebp - 0x14]
    mov eax, dword ptr [ebp + 0x10]
    add edx, dword ptr [eax + 0x88]
    mov eax, dword ptr [ebp + 0x10]
    cmp edx, dword ptr [eax + 0x8c]
    jbe profile_at_0991
    {noimm8s} mov dword ptr [ebp - 0x18], 0
    jmp profile_at_09fc
profile_at_0991:
    mov eax, dword ptr [ebp + 0x10]
    mov edx, dword ptr [eax + 0x84]
    mov eax, dword ptr [ebp + 0x10]
    add edx, dword ptr [eax + 0x88]
    sub edx, dword ptr [ebp - 8]
    mov eax, dword ptr [ebp - 0x10]
    sub eax, dword ptr [ebp - 0x14]
    add edx, eax
    mov dword ptr [ebp - 0xc], edx
    mov ebx, dword ptr [ebp - 0xc]
    mov edx, dword ptr [ebp - 8]
    mov eax, dword ptr [ebp - 0x10]
    sub eax, dword ptr [ebp - 0x14]
    add eax, dword ptr [ebp - 8]
    call memmove_
    mov edx, dword ptr [ebp - 0x10]
    sub edx, dword ptr [ebp - 0x14]
    mov eax, dword ptr [ebp + 0x10]
    add dword ptr [eax + 0x88], edx
profile_at_09d4:
    mov eax, dword ptr [ebp + 0x14]
    cmp byte ptr [eax], 0
    je profile_at_09ee
    mov eax, dword ptr [ebp + 0x14]
    inc dword ptr [ebp + 0x14]
    mov edx, dword ptr [ebp - 8]
    inc dword ptr [ebp - 8]
    mov al, byte ptr [eax]
    mov byte ptr [edx], al
    jmp profile_at_09d4
profile_at_09ee:
    mov eax, dword ptr [ebp + 0x10]
    or byte ptr [eax + 1], 0x80
    {noimm8s} mov dword ptr [ebp - 0x18], 1
profile_at_09fc:
    mov eax, dword ptr [ebp - 0x18]
    mov esp, ebp
    pop ebp
    pop edi
    pop esi
    ret
_hmiINIGetQuery:
    push esi
    push edi
    push ebp
    mov ebp, esp
    {noimm8s} sub esp, 0x24
    mov eax, dword ptr [ebp + 0x14]
    push eax
    mov eax, dword ptr [ebp + 0x10]
    push eax
    call _hmiINILocateItem
    add esp, 8
    test eax, eax
    jne profile_at_0a2d
    {noimm8s} mov dword ptr [ebp - 4], 0
    jmp profile_at_0a6d
profile_at_0a2d:
    push 0x20
    lea eax, [ebp - 0x24]
    push eax
    mov eax, dword ptr [ebp + 0x10]
    push eax
    call _hmiINIGetString
    add esp, 0xc
    test eax, eax
    jne profile_at_0a4c
    {noimm8s} mov dword ptr [ebp - 4], 0
    jmp profile_at_0a6d
profile_at_0a4c:
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 25453
    lea eax, [ebp - 0x24]
    call _stricmp_
    test eax, eax
    jne profile_at_0a66
    {noimm8s} mov dword ptr [ebp - 4], 1
    jmp profile_at_0a6d
profile_at_0a66:
    {noimm8s} mov dword ptr [ebp - 4], 0
profile_at_0a6d:
    mov eax, dword ptr [ebp - 4]
    mov esp, ebp
    pop ebp
    pop edi
    pop esi
    ret
_hmiINIGetItemDecimal:
    push esi
    push edi
    push ebp
    mov ebp, esp
    {noimm8s} sub esp, 4
    mov eax, dword ptr [ebp + 0x14]
    push eax
    mov eax, dword ptr [ebp + 0x10]
    push eax
    call _hmiINILocateItem
    add esp, 8
    test eax, eax
    jne profile_at_0a9e
    {noimm8s} mov dword ptr [ebp - 4], 0
    jmp profile_at_0ac2
profile_at_0a9e:
    mov eax, dword ptr [ebp + 0x18]
    push eax
    mov eax, dword ptr [ebp + 0x10]
    push eax
    call _hmiINIGetDecimal
    add esp, 8
    test eax, eax
    jne profile_at_0abb
    {noimm8s} mov dword ptr [ebp - 4], 0
    jmp profile_at_0ac2
profile_at_0abb:
    {noimm8s} mov dword ptr [ebp - 4], 1
profile_at_0ac2:
    mov eax, dword ptr [ebp - 4]
    mov esp, ebp
    pop ebp
    pop edi
    pop esi
    ret
_hmiINIGetItemString:
    push esi
    push edi
    push ebp
    mov ebp, esp
    {noimm8s} sub esp, 4
    mov eax, dword ptr [ebp + 0x14]
    push eax
    mov eax, dword ptr [ebp + 0x10]
    push eax
    call _hmiINILocateItem
    add esp, 8
    test eax, eax
    jne profile_at_0af3
    {noimm8s} mov dword ptr [ebp - 4], 0
    jmp profile_at_0b1b
profile_at_0af3:
    mov eax, dword ptr [ebp + 0x1c]
    push eax
    mov eax, dword ptr [ebp + 0x18]
    push eax
    mov eax, dword ptr [ebp + 0x10]
    push eax
    call _hmiINIGetString
    add esp, 0xc
    test eax, eax
    jne profile_at_0b14
    {noimm8s} mov dword ptr [ebp - 4], 0
    jmp profile_at_0b1b
profile_at_0b14:
    {noimm8s} mov dword ptr [ebp - 4], 1
profile_at_0b1b:
    mov eax, dword ptr [ebp - 4]
    mov esp, ebp
    pop ebp
    pop edi
    pop esi
    ret
_hmiINIWriteQuery:
    push esi
    push edi
    push ebp
    mov ebp, esp
    {noimm8s} sub esp, 4
    mov eax, dword ptr [ebp + 0x14]
    push eax
    mov eax, dword ptr [ebp + 0x10]
    push eax
    call _hmiINILocateItem
    add esp, 8
    test eax, eax
    jne profile_at_0b4c
    {noimm8s} mov dword ptr [ebp - 4], 0
    jmp profile_at_0b99
profile_at_0b4c:
    cmp dword ptr [ebp + 0x18], 0
    je profile_at_0b73
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 25457
    push eax
    mov eax, dword ptr [ebp + 0x10]
    push eax
    call _hmiINIWriteString
    add esp, 8
    test eax, eax
    jne profile_at_0b71
    {noimm8s} mov dword ptr [ebp - 4], 0
    jmp profile_at_0b99
profile_at_0b71:
    jmp profile_at_0b92
profile_at_0b73:
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 25461
    push eax
    mov eax, dword ptr [ebp + 0x10]
    push eax
    call _hmiINIWriteString
    add esp, 8
    test eax, eax
    jne profile_at_0b92
    {noimm8s} mov dword ptr [ebp - 4], 0
    jmp profile_at_0b99
profile_at_0b92:
    {noimm8s} mov dword ptr [ebp - 4], 1
profile_at_0b99:
    mov eax, dword ptr [ebp - 4]
    mov esp, ebp
    pop ebp
    pop edi
    pop esi
    ret
_hmiINIDeleteItem:
    push esi
    push edi
    push ebp
    mov ebp, esp
    {noimm8s} sub esp, 0xc
    {noimm8s} mov dword ptr [ebp - 8], 0
    mov eax, dword ptr [ebp + 0x14]
    push eax
    mov eax, dword ptr [ebp + 0x10]
    push eax
    call _hmiINILocateItem
    add esp, 8
    test eax, eax
    jne profile_at_0bd1
    {noimm8s} mov dword ptr [ebp - 0xc], 0
    jmp profile_at_0c3c
profile_at_0bd1:
    mov eax, dword ptr [ebp + 0x10]
    mov eax, dword ptr [eax + 0x9c]
    mov dword ptr [ebp - 4], eax
profile_at_0bdd:
    mov eax, dword ptr [ebp - 4]
    add eax, dword ptr [ebp - 8]
    cmp byte ptr [eax], 0xa
    je profile_at_0bf0
    mov eax, dword ptr [ebp - 8]
    inc dword ptr [ebp - 8]
    jmp profile_at_0bdd
profile_at_0bf0:
    mov eax, dword ptr [ebp - 8]
    inc dword ptr [ebp - 8]
    mov eax, dword ptr [ebp + 0x10]
    mov edx, dword ptr [eax + 0x84]
    mov eax, dword ptr [ebp + 0x10]
    mov eax, dword ptr [eax + 0x88]
    add eax, edx
    mov ebx, dword ptr [ebp - 4]
    add ebx, dword ptr [ebp - 8]
    sub eax, ebx
    mov ebx, eax
    mov edx, dword ptr [ebp - 4]
    add edx, dword ptr [ebp - 8]
    mov eax, dword ptr [ebp - 4]
    call memmove_
    mov eax, dword ptr [ebp - 8]
    mov edx, dword ptr [ebp + 0x10]
    sub dword ptr [edx + 0x88], eax
    mov eax, dword ptr [ebp + 0x10]
    or byte ptr [eax + 1], 0x80
    {noimm8s} mov dword ptr [ebp - 0xc], 1
profile_at_0c3c:
    mov eax, dword ptr [ebp - 0xc]
    mov esp, ebp
    pop ebp
    pop edi
    pop esi
    ret
_hmiINIDeleteSection:
    push esi
    push edi
    push ebp
    mov ebp, esp
    {noimm8s} sub esp, 0x10
    mov eax, dword ptr [ebp + 0x14]
    push eax
    mov eax, dword ptr [ebp + 0x10]
    push eax
    call _hmiINILocateSection
    add esp, 8
    test eax, eax
    jne profile_at_0c70
    {noimm8s} mov dword ptr [ebp - 0x10], 0
    {disp32} jmp profile_at_0cef
profile_at_0c70:
    mov eax, dword ptr [ebp + 0x10]
    mov eax, dword ptr [eax + 0x98]
    mov dword ptr [ebp - 4], eax
    mov eax, dword ptr [ebp + 0x10]
    mov edx, dword ptr [eax + 0x84]
    mov eax, dword ptr [ebp + 0x10]
    mov eax, dword ptr [eax + 0x88]
    add eax, edx
    mov dword ptr [ebp - 8], eax
    {noimm8s} mov dword ptr [ebp - 0xc], 1
profile_at_0c9a:
    mov eax, dword ptr [ebp - 4]
    add eax, dword ptr [ebp - 0xc]
    cmp byte ptr [eax], 0x5b
    je profile_at_0cb0
    mov eax, dword ptr [ebp - 4]
    add eax, dword ptr [ebp - 0xc]
    cmp eax, dword ptr [ebp - 8]
    jb profile_at_0cb2
profile_at_0cb0:
    jmp profile_at_0cba
profile_at_0cb2:
    mov eax, dword ptr [ebp - 0xc]
    inc dword ptr [ebp - 0xc]
    jmp profile_at_0c9a
profile_at_0cba:
    mov ebx, dword ptr [ebp - 4]
    add ebx, dword ptr [ebp - 0xc]
    mov eax, dword ptr [ebp - 8]
    sub eax, ebx
    mov ebx, eax
    mov edx, dword ptr [ebp - 4]
    add edx, dword ptr [ebp - 0xc]
    mov eax, dword ptr [ebp - 4]
    call memmove_
    mov eax, dword ptr [ebp - 0xc]
    mov edx, dword ptr [ebp + 0x10]
    sub dword ptr [edx + 0x88], eax
    mov eax, dword ptr [ebp + 0x10]
    or byte ptr [eax + 1], 0x80
    {noimm8s} mov dword ptr [ebp - 0x10], 1
profile_at_0cef:
    mov eax, dword ptr [ebp - 0x10]
    mov esp, ebp
    pop ebp
    pop edi
    pop esi
    ret
_hmiINIAddSection:
    push esi
    push edi
    push ebp
    mov ebp, esp
    {noimm8s} sub esp, 0xc
    mov eax, dword ptr [ebp + 0x14]
    push eax
    mov eax, dword ptr [ebp + 0x10]
    push eax
    call _hmiINILocateSection
    add esp, 8
    test eax, eax
    je profile_at_0d23
    {noimm8s} mov dword ptr [ebp - 0xc], 0
    {disp32} jmp profile_at_0df9
profile_at_0d23:
    mov eax, dword ptr [ebp + 0x10]
    mov edx, dword ptr [eax + 0x84]
    mov eax, dword ptr [ebp + 0x10]
    mov eax, dword ptr [eax + 0x88]
    add eax, edx
    mov dword ptr [ebp - 4], eax
    mov eax, dword ptr [ebp + 0x14]
    call strlen_
    add eax, 6
    mov dword ptr [ebp - 8], eax
    mov eax, dword ptr [ebp + 0x10]
    mov edx, dword ptr [eax + 0x88]
    add edx, dword ptr [ebp - 8]
    mov eax, dword ptr [ebp + 0x10]
    cmp edx, dword ptr [eax + 0x8c]
    jbe profile_at_0d6b
    {noimm8s} mov dword ptr [ebp - 0xc], 0
    {disp32} jmp profile_at_0df9
profile_at_0d6b:
    mov eax, dword ptr [ebp - 4]
    inc dword ptr [ebp - 4]
    mov byte ptr [eax], 0xd
    mov eax, dword ptr [ebp - 4]
    inc dword ptr [ebp - 4]
    mov byte ptr [eax], 0xa
    mov eax, dword ptr [ebp - 4]
    mov edx, dword ptr [ebp + 0x10]
    mov dword ptr [edx + 0x98], eax
    mov eax, dword ptr [ebp - 4]
    inc dword ptr [ebp - 4]
    mov byte ptr [eax], 0x5b
profile_at_0d92:
    mov eax, dword ptr [ebp + 0x14]
    cmp byte ptr [eax], 0
    je profile_at_0dac
    mov eax, dword ptr [ebp + 0x14]
    inc dword ptr [ebp + 0x14]
    mov edx, dword ptr [ebp - 4]
    inc dword ptr [ebp - 4]
    mov al, byte ptr [eax]
    mov byte ptr [edx], al
    jmp profile_at_0d92
profile_at_0dac:
    mov eax, dword ptr [ebp - 4]
    inc dword ptr [ebp - 4]
    mov byte ptr [eax], 0x5d
    mov eax, dword ptr [ebp - 4]
    inc dword ptr [ebp - 4]
    mov byte ptr [eax], 0xd
    mov eax, dword ptr [ebp - 4]
    inc dword ptr [ebp - 4]
    mov byte ptr [eax], 0xa
    mov eax, dword ptr [ebp - 4]
    mov edx, dword ptr [ebp + 0x10]
    mov dword ptr [edx + 0xa8], eax
    mov eax, dword ptr [ebp - 4]
    mov edx, dword ptr [ebp + 0x10]
    mov dword ptr [edx + 0x90], eax
    mov eax, dword ptr [ebp - 8]
    mov edx, dword ptr [ebp + 0x10]
    add dword ptr [edx + 0x88], eax
    mov eax, dword ptr [ebp + 0x10]
    or byte ptr [eax + 1], 0x80
    {noimm8s} mov dword ptr [ebp - 0xc], 1
profile_at_0df9:
    mov eax, dword ptr [ebp - 0xc]
    mov esp, ebp
    pop ebp
    pop edi
    pop esi
    ret
_hmiINIAddItemString:
    push esi
    push edi
    push ebp
    mov ebp, esp
    {noimm8s} sub esp, 0xc
    mov eax, dword ptr [ebp + 0x14]
    push eax
    mov eax, dword ptr [ebp + 0x10]
    push eax
    call _hmiINILocateItem
    add esp, 8
    test eax, eax
    je profile_at_0e3d
    mov eax, dword ptr [ebp + 0x18]
    push eax
    mov eax, dword ptr [ebp + 0x10]
    push eax
    call _hmiINIWriteString
    add esp, 8
    {noimm8s} mov dword ptr [ebp - 0xc], 1
    {disp32} jmp profile_at_0f31
profile_at_0e3d:
    mov eax, dword ptr [ebp + 0x10]
    mov eax, dword ptr [eax + 0x90]
    mov dword ptr [ebp - 4], eax
    mov eax, dword ptr [ebp + 0x18]
    call strlen_
    mov edx, dword ptr [ebp + 0x1c]
    add edx, 4
    add edx, eax
    mov dword ptr [ebp - 8], edx
    mov eax, dword ptr [ebp + 0x10]
    mov edx, dword ptr [eax + 0x88]
    add edx, dword ptr [ebp - 8]
    mov eax, dword ptr [ebp + 0x10]
    cmp edx, dword ptr [eax + 0x8c]
    jbe profile_at_0e7f
    {noimm8s} mov dword ptr [ebp - 0xc], 0
    {disp32} jmp profile_at_0f31
profile_at_0e7f:
    mov eax, dword ptr [ebp + 0x10]
    mov edx, dword ptr [eax + 0x84]
    mov eax, dword ptr [ebp + 0x10]
    add edx, dword ptr [eax + 0x88]
    sub edx, dword ptr [ebp - 4]
    mov ebx, edx
    mov edx, dword ptr [ebp - 4]
    mov eax, dword ptr [ebp - 4]
    add eax, dword ptr [ebp - 8]
    call memmove_
profile_at_0ea4:
    mov eax, dword ptr [ebp + 0x14]
    cmp byte ptr [eax], 0
    je profile_at_0ec4
    mov edx, dword ptr [ebp + 0x14]
    inc dword ptr [ebp + 0x14]
    mov eax, dword ptr [ebp - 4]
    inc dword ptr [ebp - 4]
    mov dl, byte ptr [edx]
    mov byte ptr [eax], dl
    mov eax, dword ptr [ebp + 0x1c]
    dec dword ptr [ebp + 0x1c]
    jmp profile_at_0ea4
profile_at_0ec4:
    mov eax, dword ptr [ebp + 0x1c]
    dec dword ptr [ebp + 0x1c]
    test eax, eax
    je profile_at_0ed9
    mov eax, dword ptr [ebp - 4]
    inc dword ptr [ebp - 4]
    mov byte ptr [eax], 0x20
    jmp profile_at_0ec4
profile_at_0ed9:
    mov eax, dword ptr [ebp - 4]
    inc dword ptr [ebp - 4]
    mov byte ptr [eax], 0x3d
    mov eax, dword ptr [ebp - 4]
    inc dword ptr [ebp - 4]
    mov byte ptr [eax], 0x20
profile_at_0eeb:
    mov eax, dword ptr [ebp + 0x18]
    cmp byte ptr [eax], 0
    je profile_at_0f05
    mov eax, dword ptr [ebp + 0x18]
    inc dword ptr [ebp + 0x18]
    mov edx, dword ptr [ebp - 4]
    inc dword ptr [ebp - 4]
    mov al, byte ptr [eax]
    mov byte ptr [edx], al
    jmp profile_at_0eeb
profile_at_0f05:
    mov eax, dword ptr [ebp - 4]
    inc dword ptr [ebp - 4]
    mov byte ptr [eax], 0xd
    mov eax, dword ptr [ebp - 4]
    inc dword ptr [ebp - 4]
    mov byte ptr [eax], 0xa
    mov eax, dword ptr [ebp - 8]
    mov edx, dword ptr [ebp + 0x10]
    add dword ptr [edx + 0x88], eax
    mov eax, dword ptr [ebp + 0x10]
    or byte ptr [eax + 1], 0x80
    {noimm8s} mov dword ptr [ebp - 0xc], 1
profile_at_0f31:
    mov eax, dword ptr [ebp - 0xc]
    mov esp, ebp
    pop ebp
    pop edi
    pop esi
    ret
_hmiINIAddItemDecimal:
    push esi
    push edi
    push ebp
    mov ebp, esp
    {noimm8s} sub esp, 0x30
    mov eax, dword ptr [ebp + 0x14]
    push eax
    mov eax, dword ptr [ebp + 0x10]
    push eax
    call _hmiINILocateItem
    add esp, 8
    test eax, eax
    je profile_at_0f75
    mov eax, dword ptr [ebp + 0x18]
    push eax
    mov eax, dword ptr [ebp + 0x10]
    push eax
    call _hmiINIWriteDecimal
    add esp, 8
    {noimm8s} mov dword ptr [ebp - 0x10], 1
    {disp32} jmp profile_at_10a4
profile_at_0f75:
    cmp dword ptr [ebp + 0x20], 0x10
    jne profile_at_0f95
    mov byte ptr [ebp - 0x30], 0x30
    mov byte ptr [ebp - 0x2f], 0x78
    {noimm8s} mov ebx, 0x10
    lea edx, [ebp - 0x2e]
    mov eax, dword ptr [ebp + 0x18]
    call _itoa_
    jmp profile_at_0fa5
profile_at_0f95:
    {noimm8s} mov ebx, 0xa
    lea edx, [ebp - 0x30]
    mov eax, dword ptr [ebp + 0x18]
    call _itoa_
profile_at_0fa5:
    mov eax, dword ptr [ebp + 0x10]
    mov eax, dword ptr [eax + 0x90]
    mov dword ptr [ebp - 4], eax
    lea eax, [ebp - 0x30]
    call strlen_
    mov edx, dword ptr [ebp + 0x1c]
    add edx, 4
    add edx, eax
    mov dword ptr [ebp - 8], edx
    mov eax, dword ptr [ebp + 0x10]
    mov edx, dword ptr [eax + 0x88]
    add edx, dword ptr [ebp - 8]
    mov eax, dword ptr [ebp + 0x10]
    cmp edx, dword ptr [eax + 0x8c]
    jbe profile_at_0fe7
    {noimm8s} mov dword ptr [ebp - 0x10], 0
    {disp32} jmp profile_at_10a4
profile_at_0fe7:
    mov eax, dword ptr [ebp + 0x10]
    mov edx, dword ptr [eax + 0x84]
    mov eax, dword ptr [ebp + 0x10]
    add edx, dword ptr [eax + 0x88]
    sub edx, dword ptr [ebp - 4]
    mov ebx, edx
    mov edx, dword ptr [ebp - 4]
    mov eax, dword ptr [ebp - 4]
    add eax, dword ptr [ebp - 8]
    call memmove_
profile_at_100c:
    mov eax, dword ptr [ebp + 0x14]
    cmp byte ptr [eax], 0
    je profile_at_102c
    mov edx, dword ptr [ebp + 0x14]
    inc dword ptr [ebp + 0x14]
    mov eax, dword ptr [ebp - 4]
    inc dword ptr [ebp - 4]
    mov dl, byte ptr [edx]
    mov byte ptr [eax], dl
    mov eax, dword ptr [ebp + 0x1c]
    dec dword ptr [ebp + 0x1c]
    jmp profile_at_100c
profile_at_102c:
    mov eax, dword ptr [ebp + 0x1c]
    dec dword ptr [ebp + 0x1c]
    test eax, eax
    je profile_at_1041
    mov eax, dword ptr [ebp - 4]
    inc dword ptr [ebp - 4]
    mov byte ptr [eax], 0x20
    jmp profile_at_102c
profile_at_1041:
    mov eax, dword ptr [ebp - 4]
    inc dword ptr [ebp - 4]
    mov byte ptr [eax], 0x3d
    mov eax, dword ptr [ebp - 4]
    inc dword ptr [ebp - 4]
    mov byte ptr [eax], 0x20
    {noimm8s} mov dword ptr [ebp - 0xc], 0
profile_at_105a:
    mov eax, dword ptr [ebp - 0xc]
    cmp byte ptr [eax + ebp - 0x30], 0
    je profile_at_1078
    mov eax, dword ptr [ebp - 0xc]
    inc dword ptr [ebp - 0xc]
    mov edx, dword ptr [ebp - 4]
    inc dword ptr [ebp - 4]
    mov al, byte ptr [eax + ebp - 0x30]
    mov byte ptr [edx], al
    jmp profile_at_105a
profile_at_1078:
    mov eax, dword ptr [ebp - 4]
    inc dword ptr [ebp - 4]
    mov byte ptr [eax], 0xd
    mov eax, dword ptr [ebp - 4]
    inc dword ptr [ebp - 4]
    mov byte ptr [eax], 0xa
    mov eax, dword ptr [ebp - 8]
    mov edx, dword ptr [ebp + 0x10]
    add dword ptr [edx + 0x88], eax
    mov eax, dword ptr [ebp + 0x10]
    or byte ptr [eax + 1], 0x80
    {noimm8s} mov dword ptr [ebp - 0x10], 1
profile_at_10a4:
    mov eax, dword ptr [ebp - 0x10]
    mov esp, ebp
    pop ebp
    pop edi
    pop esi
    ret
hmiINIHex2Decimal_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    mov ebp, esp
    {noimm8s} sub esp, 0x18
    mov dword ptr [ebp - 0x18], eax
    {noimm8s} mov dword ptr [ebp - 4], 0
    mov eax, dword ptr [ebp - 0x18]
    call strlen_
    mov dword ptr [ebp - 8], eax
    {noimm8s} mov dword ptr [ebp - 0x10], 0
profile_at_10d7:
    mov edx, dword ptr [ebp - 8]
    shl edx, 2
    mov eax, dword ptr [ebp - 0x10]
    inc dword ptr [ebp - 0x10]
    add eax, dword ptr [ebp - 0x18]
    mov al, byte ptr [eax]
    {noimm8s} and eax, 0xff
    call hmiINIGetHexIndex_
    imul eax, dword ptr [edx + _szHexNumbers]
    add dword ptr [ebp - 4], eax
    mov eax, dword ptr [ebp - 8]
    dec dword ptr [ebp - 8]
    cmp dword ptr [ebp - 8], 0
    ja profile_at_10d7
    mov eax, dword ptr [ebp - 4]
    mov dword ptr [ebp - 0x14], eax
    mov eax, dword ptr [ebp - 0x14]
    mov esp, ebp
    pop ebp
    pop edi
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
hmiINIGetHexIndex_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    mov ebp, esp
    {noimm8s} sub esp, 0xc
    mov byte ptr [ebp - 4], al
    {noimm8s} mov dword ptr [ebp - 8], 0
profile_at_1132:
    cmp dword ptr [ebp - 8], 0x10
    jb profile_at_1142
    jmp profile_at_1166
profile_at_113a:
    mov eax, dword ptr [ebp - 8]
    inc dword ptr [ebp - 8]
    jmp profile_at_1132
profile_at_1142:
    mov eax, dword ptr [_szHexNumbers]
    add eax, dword ptr [ebp - 8]
    xor edx, edx
    mov dl, byte ptr [eax]
    xor eax, eax
    mov al, byte ptr [ebp - 4]
    call _toupper_
    cmp edx, eax
    jne profile_at_1164
    mov eax, dword ptr [ebp - 8]
    mov dword ptr [ebp - 0xc], eax
    jmp profile_at_116d
profile_at_1164:
    jmp profile_at_113a
profile_at_1166:
    {noimm8s} mov dword ptr [ebp - 0xc], 0xffffffff
profile_at_116d:
    mov eax, dword ptr [ebp - 0xc]
    mov esp, ebp
    pop ebp
    pop edi
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
ps_module_end:
