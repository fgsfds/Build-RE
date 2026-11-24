; Watcom SCNF formatted-input runtime.
bits 32
cpu 386
org CODE_ORG
__scnf_:
    push ecx
    push esi
    push edi
    push ebp
    sub esp, 8
    mov esi, eax
    mov dword [esp], edx
    mov edi, ebx
    mov ah, byte [eax + 0x10]
    xor edx, edx
    xor ebp, ebp
    and ah, 0xfd
    mov dword [esp + 4], edx
    mov byte [esi + 0x10], ah
scnf_at_001f:
    mov ebx, dword [esp]
    lea ecx, [ebx + 1]
    mov dword [esp], ecx
    mov bl, byte [ebx]
    and ebx, strict dword 0xff
    je near scnf_at_0201
    mov al, bl
    inc al
    and eax, strict dword 0xff
    test byte [eax + __IsTable], 2
    je short scnf_at_0056
    mov eax, esi
    call scan_white_
    add ebp, eax
    jmp near scnf_at_01cd
scnf_at_0056:
    cmp ebx, 0x25
    je short scnf_at_007b
    mov eax, esi
    call dword [esi]
    cmp eax, ebx
    je near scnf_at_01cc
scnf_at_0067:
    test byte [esi + 0x10], 2
    jne near scnf_at_0201
    mov edx, esi
    call dword [esi + 4]
    jmp near scnf_at_0201
scnf_at_007b:
    mov eax, ecx
    mov edx, esi
    call get_opt_
    xor ebx, ebx
    mov dword [esp], eax
    mov bl, byte [eax]
    mov edx, eax
    test ebx, ebx
    je short scnf_at_0097
    lea edx, [eax + 1]
    mov dword [esp], edx
scnf_at_0097:
    cmp ebx, 0x65
    jb short scnf_at_00f1
    cmp ebx, 0x67
    jbe near scnf_at_0173
    cmp ebx, 0x70
    jb short scnf_at_00d7
    jbe near scnf_at_016c
    cmp ebx, 0x75
    jb short scnf_at_00c9
    jbe near scnf_at_015f
    cmp ebx, 0x78
    je near scnf_at_016c
    jmp near scnf_at_01cd
scnf_at_00c9:
    cmp ebx, 0x73
    je near scnf_at_017e
    jmp near scnf_at_01cd
scnf_at_00d7:
    cmp ebx, 0x6e
    jb short scnf_at_00e7
    jbe near scnf_at_01b3
    jmp near scnf_at_0158
scnf_at_00e7:
    cmp ebx, 0x69
    je short scnf_at_014b
    jmp near scnf_at_01cd
scnf_at_00f1:
    cmp ebx, 0x58
    jb short scnf_at_0117
    jbe near scnf_at_016c
    cmp ebx, 0x63
    jb short scnf_at_0109
    jbe near scnf_at_0196
    jmp short scnf_at_0136
scnf_at_0109:
    cmp ebx, 0x5b
    je near scnf_at_0189
    jmp near scnf_at_01cd
scnf_at_0117:
    cmp ebx, 0x45
    jb short scnf_at_0128
    jbe short scnf_at_0173
    cmp ebx, 0x47
    je short scnf_at_0173
    jmp near scnf_at_01cd
scnf_at_0128:
    cmp ebx, 0x25
    je near scnf_at_01c0
    jmp near scnf_at_01cd
scnf_at_0136:
    mov ebx, strict dword 0xa
scnf_at_013b:
    mov ecx, strict dword 1
    mov eax, esi
    mov edx, edi
scnf_at_0144:
    call scan_int_
    jmp short scnf_at_019f
scnf_at_014b:
    mov ecx, strict dword 1
    mov eax, esi
    mov edx, edi
    xor ebx, ebx
    jmp short scnf_at_0144
scnf_at_0158:
    mov ebx, strict dword 8
    jmp short scnf_at_013b
scnf_at_015f:
    mov ebx, strict dword 0xa
    mov eax, esi
    mov edx, edi
    xor ecx, ecx
    jmp short scnf_at_0144
scnf_at_016c:
    mov ebx, strict dword 0x10
    jmp short scnf_at_013b
scnf_at_0173:
    mov eax, esi
    mov edx, edi
    call scan_float_
    jmp short scnf_at_019f
scnf_at_017e:
    mov eax, esi
    mov edx, edi
    call scan_string_
    jmp short scnf_at_019f
scnf_at_0189:
    mov ebx, esp
    mov eax, esi
    mov edx, edi
    call scan_arb_
    jmp short scnf_at_019f
scnf_at_0196:
    mov eax, esi
    mov edx, edi
    call scan_char_
scnf_at_019f:
    test eax, eax
    jle short scnf_at_0201
    mov dh, byte [esi + 0x10]
    add ebp, eax
    test dh, 1
    je short scnf_at_01cd
    inc dword [esp + 4]
    jmp short scnf_at_01cd
scnf_at_01b3:
    mov eax, esi
    mov edx, edi
    mov ebx, ebp
    call report_scan_
    jmp short scnf_at_01cd
scnf_at_01c0:
    mov eax, esi
    call dword [esi]
    cmp eax, ebx
    jne near scnf_at_0067
scnf_at_01cc:
    inc ebp
scnf_at_01cd:
    test byte [esi + 0x10], 2
    je near scnf_at_001f
    mov eax, dword [esp]
    cmp byte [eax], 0x25
    jne short scnf_at_0201
    lea edx, [eax + 1]
    mov dword [esp], edx
    mov eax, edx
    mov edx, esi
    call get_opt_
    mov dword [esp], eax
    cmp byte [eax], 0x6e
    jne short scnf_at_0201
    mov eax, esi
    mov edx, edi
    mov ebx, ebp
    call report_scan_
scnf_at_0201:
    cmp dword [esp + 4], 0
    jne short scnf_at_0215
    test byte [esi + 0x10], 2
    je short scnf_at_0215
    mov eax, strict dword 0xffffffff
    jmp short scnf_at_0219
scnf_at_0215:
    mov eax, dword [esp + 4]
scnf_at_0219:
    add esp, 8
    pop ebp
    pop edi
    pop esi
    pop ecx
    ret
get_opt_:
    push ebx
    push ecx
    push esi
    sub esp, 4
    mov ebx, edx
    mov dl, byte [edx + 0x10]
    or dl, 1
    mov dword [ebx + 0xc], strict dword 0xffffffff
    mov dh, dl
    mov byte [ebx + 0x10], dl
    and dh, 3
    mov byte [ebx + 0x10], dh
    cmp byte [eax], 0x2a
    jne short scnf_at_0250
    mov ch, byte [ebx + 0x10]
    and ch, 0xfe
    inc eax
    mov byte [ebx + 0x10], ch
scnf_at_0250:
    xor edx, edx
    mov dl, byte [eax]
    mov dword [esp], edx
    mov dl, byte [esp]
    inc dl
    and edx, strict dword 0xff
    test byte [edx + __IsTable], 0x20
    je short scnf_at_0293
    xor edx, edx
scnf_at_026d:
    imul edx, edx, 0xa
    mov esi, dword [esp]
    sub esi, 0x30
    inc eax
    add edx, esi
    movzx esi, byte [eax]
    mov dword [esp], esi
    mov cl, byte [esp]
    inc cl
    movzx esi, cl
    test byte [esi + __IsTable], 0x20
    jne short scnf_at_026d
    mov dword [ebx + 0xc], edx
scnf_at_0293:
    mov cl, byte [eax]
    lea edx, [eax + 1]
    cmp cl, 0x4e
    jne short scnf_at_02a3
    or byte [ebx + 0x10], 8
    jmp short scnf_at_02ac
scnf_at_02a3:
    cmp cl, 0x46
    jne short scnf_at_02ae
    or byte [ebx + 0x10], 4
scnf_at_02ac:
    mov eax, edx
scnf_at_02ae:
    mov cl, byte [eax]
    lea edx, [eax + 1]
    cmp cl, 0x68
    jb short scnf_at_02c8
    jbe short scnf_at_02cf
    cmp cl, 0x6c
    jb short scnf_at_02f3
    jbe short scnf_at_02dc
    cmp cl, 0x77
    je short scnf_at_02dc
    jmp short scnf_at_02f3
scnf_at_02c8:
    cmp cl, 0x4c
    je short scnf_at_02e8
    jmp short scnf_at_02f3
scnf_at_02cf:
    mov cl, byte [ebx + 0x10]
    or cl, 0x10
    mov eax, edx
    mov byte [ebx + 0x10], cl
    jmp short scnf_at_02f3
scnf_at_02dc:
    mov dl, byte [ebx + 0x10]
    or dl, 0x20
    inc eax
    mov byte [ebx + 0x10], dl
    jmp short scnf_at_02f3
scnf_at_02e8:
    mov ch, byte [ebx + 0x10]
    or ch, 0x40
    mov eax, edx
    mov byte [ebx + 0x10], ch
scnf_at_02f3:
    add esp, 4
    pop esi
    pop ecx
    pop ebx
    ret
scan_white_:
    push ebx
    push ecx
    push edx
    push esi
    mov ebx, eax
    xor ecx, ecx
scnf_at_0302:
    mov eax, ebx
    call dword [ebx]
    mov esi, eax
    inc al
    and eax, strict dword 0xff
    test byte [eax + __IsTable], 2
    je short scnf_at_031b
    inc ecx
    jmp short scnf_at_0302
scnf_at_031b:
    test byte [ebx + 0x10], 2
    jne short scnf_at_0328
    mov eax, esi
    mov edx, ebx
    call dword [ebx + 4]
scnf_at_0328:
    mov eax, ecx
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
scan_char_:
    push ebx
    push ecx
    push esi
    push edi
    push es
    mov ebx, eax
    test byte [eax + 0x10], 1
    je short scnf_at_0373
    mov cl, byte [ebx + 0x10]
    test cl, 4
    je short scnf_at_0350
    mov edi, dword [edx]
    add edi, 8
    mov dword [edx], edi
    les ecx, [edi - 8]
    jmp short scnf_at_0373
scnf_at_0350:
    test cl, 8
    je short scnf_at_0365
    mov esi, dword [edx]
    add esi, 4
    mov eax, ds
    mov dword [edx], esi
    mov es, eax
    mov ecx, dword [esi - 4]
    jmp short scnf_at_0373
scnf_at_0365:
    mov ecx, dword [edx]
    add ecx, 4
    mov eax, ds
    mov dword [edx], ecx
    mov es, eax
    mov ecx, dword [ecx - 4]
scnf_at_0373:
    mov edx, dword [ebx + 0xc]
    xor esi, esi
    cmp edx, -1
    jne short scnf_at_0382
    mov edx, strict dword 1
scnf_at_0382:
    test edx, edx
    jle short scnf_at_03ad
    mov eax, ebx
    call dword [ebx]
    test byte [ebx + 0x10], 2
    jne short scnf_at_03ad
    inc esi
    dec edx
    test byte [ebx + 0x10], 1
    je short scnf_at_0382
    test byte [ebx + 0x10], 0x20
    je short scnf_at_03a7
    mov word [es:ecx], ax
    add ecx, 2
    jmp short scnf_at_0382
scnf_at_03a7:
    mov byte [es:ecx], al
    inc ecx
    jmp short scnf_at_0382
scnf_at_03ad:
    mov eax, esi
scnf_at_03af:
    pop es
    pop edi
    pop esi
    pop ecx
    pop ebx
    ret
scan_string_:
    push ebx
    push ecx
    push esi
    push edi
    push es
    sub esp, 4
    mov ebx, eax
    test byte [eax + 0x10], 0x20
    je short scnf_at_03cb
    mov byte [esp], 2
    jmp short scnf_at_03d3
scnf_at_03cb:
    test byte [ebx + 0x10], 0x10
    mov byte [esp], 1
scnf_at_03d3:
    mov al, byte [ebx + 0x10]
    test al, 1
    je short scnf_at_040c
    test al, 4
    je short scnf_at_03ea
    mov edi, dword [edx]
    add edi, 8
    mov dword [edx], edi
    les ecx, [edi - 8]
    jmp short scnf_at_040c
scnf_at_03ea:
    test al, 8
    je short scnf_at_03fe
    mov esi, dword [edx]
    add esi, 4
    mov dword [edx], esi
    mov edx, ds
    mov es, edx
    mov ecx, dword [esi - 4]
    jmp short scnf_at_040c
scnf_at_03fe:
    mov ecx, dword [edx]
    add ecx, 4
    mov dword [edx], ecx
    mov edx, ds
    mov es, edx
    mov ecx, dword [ecx - 4]
scnf_at_040c:
    xor esi, esi
scnf_at_040e:
    mov eax, ebx
    call dword [ebx]
    mov edx, eax
    inc al
    movzx edi, al
    test byte [edi + __IsTable], 2
    je short scnf_at_0425
    inc esi
    jmp short scnf_at_040e
scnf_at_0425:
    test byte [ebx + 0x10], 2
    je short scnf_at_042f
    xor esi, esi
    jmp short scnf_at_047d
scnf_at_042f:
    mov edi, dword [ebx + 0xc]
    lea eax, [edi - 1]
    mov dword [ebx + 0xc], eax
    test edi, edi
    je short scnf_at_0476
scnf_at_043c:
    mov al, byte [ebx + 0x10]
    inc esi
    test al, 1
    je short scnf_at_045a
    cmp byte [esp], 1
    jne short scnf_at_044f
    mov byte [es:ecx], dl
    jmp short scnf_at_0453
scnf_at_044f:
    mov word [es:ecx], dx
scnf_at_0453:
    xor edx, edx
    mov dl, byte [esp]
    add ecx, edx
scnf_at_045a:
    mov eax, ebx
    call cgetw_
    mov edx, eax
    cmp eax, -1
    je short scnf_at_047d
    inc al
    movzx edi, al
    test byte [edi + __IsTable], 2
    je short scnf_at_043c
scnf_at_0476:
    mov eax, edx
    mov edx, ebx
    call dword [ebx + 4]
scnf_at_047d:
    test byte [ebx + 0x10], 1
    je short scnf_at_0499
    test esi, esi
    jle short scnf_at_0499
    cmp byte [esp], 1
    jne short scnf_at_0493
    mov byte [es:ecx], 0
    jmp short scnf_at_0499
scnf_at_0493:
    mov word [es:ecx], strict word 0
scnf_at_0499:
    mov eax, esi
    add esp, 4
    jmp near scnf_at_03af
report_scan_:
    push ecx
    push esi
    push edi
    push es
    mov cl, byte [eax + 0x10]
    test cl, 1
    je short scnf_at_04fc
    test cl, 4
    je short scnf_at_04c0
    mov edi, dword [edx]
    add edi, 8
    mov dword [edx], edi
    les edx, [edi - 8]
    jmp short scnf_at_04e5
scnf_at_04c0:
    test cl, 8
    je short scnf_at_04d5
    mov esi, dword [edx]
    add esi, 4
    mov ecx, ds
    mov dword [edx], esi
    mov es, ecx
    mov edx, dword [esi - 4]
    jmp short scnf_at_04e5
scnf_at_04d5:
    mov ecx, dword [edx]
    add ecx, 4
    mov dword [edx], ecx
    mov edx, ecx
    mov ecx, ds
    mov es, ecx
    mov edx, dword [edx - 4]
scnf_at_04e5:
    mov ch, byte [eax + 0x10]
    test ch, 0x10
    je short scnf_at_04f6
    mov word [es:edx], bx
    pop es
    pop edi
    pop esi
    pop ecx
    ret
scnf_at_04f6:
    test ch, 0x20
    mov dword [es:edx], ebx
scnf_at_04fc:
    pop es
    pop edi
    pop esi
    pop ecx
    ret
makelist_:
    push ebx
    push ecx
    push esi
    mov ecx, eax
    mov esi, edx
    mov ebx, strict dword 0x20
    mov eax, edx
    xor edx, edx
    call memset_
    xor eax, eax
    mov al, byte [ecx]
    inc ecx
    test eax, eax
    je short scnf_at_053e
scnf_at_051f:
    mov edx, eax
    and eax, 7
    sar edx, 3
    mov al, byte [eax + _lst_mask]
    or byte [edx + esi], al
    xor eax, eax
    mov al, byte [ecx]
    test eax, eax
    je short scnf_at_053e
    inc ecx
    cmp eax, 0x5d
    jne short scnf_at_051f
scnf_at_053e:
    mov eax, ecx
    pop esi
    pop ecx
    pop ebx
    ret
scan_arb_:
    push ecx
    push esi
    push edi
    push es
    push ebp
    sub esp, 0x28
    mov ecx, eax
    mov edi, edx
    mov eax, dword [ebx]
    cmp byte [eax], 0x5e
    sete dl
    and edx, strict dword 0xff
    mov dword [esp + 0x20], edx
    je short scnf_at_0567
    inc eax
    mov dword [ebx], eax
scnf_at_0567:
    mov edx, esp
    mov eax, dword [ebx]
    call makelist_
    mov dword [ebx], eax
    mov bl, byte [ecx + 0x10]
    test bl, 1
    je short scnf_at_05ae
    test bl, 4
    je short scnf_at_058b
    mov esi, dword [edi]
    add esi, 8
    mov dword [edi], esi
    les esi, [esi - 8]
    jmp short scnf_at_05ae
scnf_at_058b:
    test bl, 8
    je short scnf_at_05a0
    mov ebx, dword [edi]
    add ebx, 4
    mov eax, ds
    mov dword [edi], ebx
    mov es, eax
    mov esi, dword [ebx - 4]
    jmp short scnf_at_05ae
scnf_at_05a0:
    mov edx, dword [edi]
    add edx, 4
    mov eax, ds
    mov dword [edi], edx
    mov es, eax
    mov esi, dword [edx - 4]
scnf_at_05ae:
    mov ebp, dword [esp + 0x20]
    xor edi, edi
    mov ebx, dword [ecx + 0xc]
    mov dword [esp + 0x24], edi
scnf_at_05bb:
    test ebx, ebx
    jbe short scnf_at_060c
    mov eax, ecx
    call dword [ecx]
    mov edx, eax
    test byte [ecx + 0x10], 2
    jne short scnf_at_060c
    mov edi, eax
    and edx, 7
    sar edi, 3
    mov dl, byte [edx + _lst_mask]
    movzx edi, byte [esp + edi]
    and edx, strict dword 0xff
    test edi, edx
    sete dl
    and edx, strict dword 0xff
    cmp edx, ebp
    je short scnf_at_05f9
    mov edx, ecx
    call dword [ecx + 4]
    jmp short scnf_at_060c
scnf_at_05f9:
    inc dword [esp + 0x24]
    mov dl, byte [ecx + 0x10]
    dec ebx
    test dl, 1
    je short scnf_at_05bb
    mov byte [es:esi], al
    inc esi
    jmp short scnf_at_05bb
scnf_at_060c:
    test byte [ecx + 0x10], 1
    je short scnf_at_061d
    cmp dword [esp + 0x24], 0
    jle short scnf_at_061d
    mov byte [es:esi], 0
scnf_at_061d:
    mov eax, dword [esp + 0x24]
    add esp, 0x28
    pop ebp
    pop es
    pop edi
    pop esi
    pop ecx
    ret
scan_float_:
    push ebx
    push ecx
    push esi
    push edi
    push es
    push ebp
    sub esp, 0x70
    mov ecx, eax
    mov dword [esp + 0x58], edx
    xor edi, edi
    mov esi, esp
    mov dword [esp + 0x6c], edi
scnf_at_0641:
    mov eax, ecx
    call dword [ecx]
    mov ebp, eax
    mov ebx, eax
    inc al
    and eax, strict dword 0xff
    test byte [eax + __IsTable], 2
    je short scnf_at_065f
    inc dword [esp + 0x6c]
    jmp short scnf_at_0641
scnf_at_065f:
    test byte [ecx + 0x10], 2
    jne near scnf_at_084a
    mov eax, dword [ecx + 0xc]
    lea edx, [eax - 1]
    mov dword [ecx + 0xc], edx
    test eax, eax
    je near scnf_at_0843
    cmp ebp, 0x2b
    je short scnf_at_0684
    cmp ebp, 0x2d
    jne short scnf_at_06a2
scnf_at_0684:
    mov ebp, dword [esp + 0x6c]
    mov eax, ecx
    mov byte [esi], bl
    call cgetw_
    inc esi
    inc ebp
    mov ebx, eax
    mov dword [esp + 0x6c], ebp
    cmp eax, -1
    je near scnf_at_084a
scnf_at_06a2:
    mov al, bl
    inc al
    and eax, strict dword 0xff
    test byte [eax + __IsTable], 0x20
    jne short scnf_at_06bd
    cmp ebx, 0x2e
    jne near scnf_at_0843
scnf_at_06bd:
    xor eax, eax
    mov dword [esp + 0x68], eax
    mov dword [esp + 0x5c], eax
    mov al, bl
    inc al
    and eax, strict dword 0xff
    test byte [eax + __IsTable], 0x20
    je short scnf_at_071d
    mov dword [esp + 0x5c], strict dword 1
scnf_at_06e1:
    mov byte [esi], bl
    mov al, byte [ecx + 0x10]
    inc esi
    test al, 0x10
    je short scnf_at_06fa
    imul eax, dword [esp + 0x6a], 0xa
    add ebx, eax
    sub ebx, 0x30
    mov word [esp + 0x6a], bx
scnf_at_06fa:
    mov eax, ecx
    inc edi
    call cgetw_
    mov ebx, eax
    cmp eax, -1
    je near scnf_at_084a
    inc al
    and eax, strict dword 0xff
    test byte [eax + __IsTable], 0x20
    jne short scnf_at_06e1
scnf_at_071d:
    cmp ebx, 0x2e
    jne near scnf_at_07c3
    mov eax, ecx
    mov byte [esi], bl
    call cgetw_
    inc esi
    mov ebx, eax
    cmp eax, -1
    je near scnf_at_084a
    cmp dword [esp + 0x5c], 0
    jne short scnf_at_0758
    mov al, bl
    inc al
    and eax, strict dword 0xff
    test byte [eax + __IsTable], 0x20
    je near scnf_at_0843
scnf_at_0758:
    inc edi
scnf_at_0759:
    mov al, bl
    inc al
    and eax, strict dword 0xff
    test byte [eax + __IsTable], 0x20
    je short scnf_at_077d
    inc edi
    mov eax, ecx
    mov byte [esi], bl
    call cgetw_
    inc esi
    mov ebx, eax
    cmp eax, -1
    jne short scnf_at_0759
scnf_at_077d:
    test byte [ecx + 0x10], 0x10
    je short scnf_at_07ba
    xor edx, edx
    mov ebp, esi
    mov dword [esp + 0x64], edx
scnf_at_078b:
    dec ebp
    mov al, byte [byte ebp]
    cmp al, 0x2e
    je short scnf_at_07b1
    sub al, 0x30
    mov dword [esp + 0x60], strict dword 0xa
    mov byte [esp + 0x66], al
    xor edx, edx
    mov eax, dword [esp + 0x64]
    div dword [esp + 0x60]
    mov dword [esp + 0x64], eax
    jmp short scnf_at_078b
scnf_at_07b1:
    mov eax, dword [esp + 0x64]
    mov word [esp + 0x68], ax
scnf_at_07ba:
    cmp ebx, -1
    je near scnf_at_084a
scnf_at_07c3:
    test byte [ecx + 0x10], 0x10
    jne near scnf_at_0843
    cmp ebx, 0x65
    je short scnf_at_07db
    cmp ebx, 0x45
    jne near scnf_at_0843
scnf_at_07db:
    inc edi
    mov eax, ecx
    mov byte [esi], bl
    call cgetw_
    inc esi
    mov ebp, eax
    mov ebx, eax
    cmp eax, -1
    je short scnf_at_084a
    cmp eax, 0x2b
    je short scnf_at_07f9
    cmp eax, 0x2d
    jne short scnf_at_080b
scnf_at_07f9:
    inc edi
    mov eax, ecx
    mov byte [esi], bl
    call cgetw_
    inc esi
    mov ebx, eax
    cmp eax, -1
    je short scnf_at_084a
scnf_at_080b:
    mov al, bl
    inc al
    and eax, strict dword 0xff
    test byte [eax + __IsTable], 0x20
    jne short scnf_at_0821
    xor edi, edi
    jmp short scnf_at_0843
scnf_at_0821:
    inc edi
    mov eax, ecx
    mov byte [esi], bl
    call cgetw_
    inc esi
    mov ebx, eax
    cmp eax, -1
    je short scnf_at_084a
    inc al
    and eax, strict dword 0xff
    test byte [eax + __IsTable], 0x20
    jne short scnf_at_0821
scnf_at_0843:
    mov eax, ebx
    mov edx, ecx
    call dword [ecx + 4]
scnf_at_084a:
    test edi, edi
    jle near scnf_at_08fd
    add edi, dword [esp + 0x6c]
    test byte [ecx + 0x10], 1
    je near scnf_at_08fd
    mov byte [esi], 0
    test byte [ecx + 0x10], 0x10
    je short scnf_at_0875
    cmp byte [esp], 0x2d
    jne short scnf_at_0881
    neg dword [esp + 0x68]
    jmp short scnf_at_0881
scnf_at_0875:
    mov eax, esp
    lea edx, [esp + 0x50]
    call dword [___EFG_scanf]
scnf_at_0881:
    mov ah, byte [ecx + 0x10]
    test ah, 4
    je short scnf_at_0899
    mov eax, dword [esp + 0x58]
    mov ebx, dword [eax]
    add ebx, 8
    mov dword [eax], ebx
    les ebx, [ebx - 8]
    jmp short scnf_at_08c4
scnf_at_0899:
    test ah, 8
    je short scnf_at_08b2
    mov eax, dword [esp + 0x58]
    mov edx, dword [eax]
    add edx, 4
    mov dword [eax], edx
    mov eax, ds
    mov es, eax
    mov ebx, dword [edx - 4]
    jmp short scnf_at_08c4
scnf_at_08b2:
    mov eax, dword [esp + 0x58]
    mov ebp, dword [eax]
    add ebp, 4
    mov dword [eax], ebp
    mov eax, ds
    mov es, eax
    mov ebx, dword [ebp - 4]
scnf_at_08c4:
    mov dh, byte [ecx + 0x10]
    test dh, 0x10
    je short scnf_at_08d2
    mov eax, dword [esp + 0x68]
    jmp short scnf_at_08fa
scnf_at_08d2:
    test dh, 0x20
    jne short scnf_at_08dc
    test dh, 0x40
    je short scnf_at_08ed
scnf_at_08dc:
    mov eax, dword [esp + 0x50]
    mov dword [es:ebx], eax
    mov eax, dword [esp + 0x54]
    mov dword [es:ebx + 4], eax
    jmp short scnf_at_08fd
scnf_at_08ed:
    mov eax, dword [esp + 0x50]
    mov edx, dword [esp + 0x54]
    call __FDFS
scnf_at_08fa:
    mov dword [es:ebx], eax
scnf_at_08fd:
    mov eax, edi
    add esp, 0x70
    pop ebp
    jmp near scnf_at_03af
scan_int_:
    push esi
    push edi
    push es
    push ebp
    sub esp, 0x10
    mov esi, eax
    mov dword [esp + 0xc], edx
    mov edi, ebx
    mov dword [esp + 4], ecx
    xor edx, edx
    xor ebx, ebx
    xor ebp, ebp
    mov dword [esp + 8], edx
scnf_at_0925:
    mov eax, esi
    call dword [esi]
    mov edx, eax
    inc al
    and eax, strict dword 0xff
    test byte [eax + __IsTable], 2
    je short scnf_at_093e
    inc ebp
    jmp short scnf_at_0925
scnf_at_093e:
    test byte [esi + 0x10], 2
    jne near scnf_at_0a7e
    mov eax, dword [esi + 0xc]
    lea ecx, [eax - 1]
    mov dword [esi + 0xc], ecx
    test eax, eax
    je near scnf_at_0a77
    mov ecx, strict dword 0x2b
    mov eax, dword [esp + 4]
    mov dword [esp], ecx
    test eax, eax
    je short scnf_at_0989
    cmp edx, 0x2b
    je short scnf_at_0973
    cmp edx, 0x2d
    jne short scnf_at_0989
scnf_at_0973:
    mov dword [esp], edx
    mov eax, esi
    inc ebp
    call cgetw_
    mov edx, eax
    cmp eax, -1
    je near scnf_at_0a7e
scnf_at_0989:
    test edi, edi
    jne short scnf_at_09e1
    cmp edx, 0x30
    jne short scnf_at_09da
    mov eax, esi
    mov ebx, strict dword 1
    call cgetw_
    mov ecx, eax
    mov edx, eax
    cmp eax, -1
    je near scnf_at_0a7e
    cmp eax, 0x78
    je short scnf_at_09b5
    cmp eax, 0x58
    jne short scnf_at_09d3
scnf_at_09b5:
    mov eax, esi
    add ebp, 2
    call cgetw_
    xor ebx, ebx
    mov edx, eax
    cmp eax, -1
    je near scnf_at_0a7e
    mov edi, strict dword 0x10
    jmp short scnf_at_0a21
scnf_at_09d3:
    mov edi, strict dword 8
    jmp short scnf_at_0a21
scnf_at_09da:
    mov edi, strict dword 0xa
    jmp short scnf_at_0a21
scnf_at_09e1:
    cmp edi, 0x10
    jne short scnf_at_0a21
    cmp edx, 0x30
    jne short scnf_at_0a21
    mov eax, esi
    mov ebx, strict dword 1
    call cgetw_
    mov ecx, eax
    mov edx, eax
    cmp eax, -1
    je near scnf_at_0a7e
    cmp eax, 0x78
    je short scnf_at_0a0e
    cmp eax, 0x58
    jne short scnf_at_0a21
scnf_at_0a0e:
    mov eax, esi
    add ebp, 2
    call cgetw_
    xor ebx, ebx
scnf_at_0a1a:
    mov edx, eax
    cmp eax, -1
    je short scnf_at_0a7e
scnf_at_0a21:
    mov eax, edx
    call radix_value_
    cmp eax, edi
    jge short scnf_at_0a43
    mov edx, dword [esp + 8]
    imul edx, edi
    inc ebx
    add edx, eax
    mov eax, esi
    mov dword [esp + 8], edx
    call cgetw_
    jmp short scnf_at_0a1a
scnf_at_0a43:
    cmp edx, 0x3a
    jne short scnf_at_0a77
    test byte [esi + 0x10], 0x80
    je short scnf_at_0a77
scnf_at_0a4e:
    mov eax, esi
    inc ebx
    call cgetw_
    mov ecx, eax
    mov edx, eax
    cmp eax, -1
    je short scnf_at_0a7e
    call radix_value_
    cmp eax, edi
    jge short scnf_at_0a77
    mov edx, dword [esp + 8]
    imul edx, edi
    add edx, eax
    mov dword [esp + 8], edx
    jmp short scnf_at_0a4e
scnf_at_0a77:
    mov eax, edx
    mov edx, esi
    call dword [esi + 4]
scnf_at_0a7e:
    cmp dword [esp], 0x2d
    jne short scnf_at_0a88
    neg dword [esp + 8]
scnf_at_0a88:
    test ebx, ebx
    jle near scnf_at_0af6
    mov ah, byte [esi + 0x10]
    add ebx, ebp
    test ah, 1
    je short scnf_at_0af6
    test ah, 4
    je short scnf_at_0aaf
    mov eax, dword [esp + 0xc]
    mov edx, dword [eax]
    add edx, 8
    mov dword [eax], edx
    les eax, [edx - 8]
    jmp short scnf_at_0ada
scnf_at_0aaf:
    test ah, 8
    je short scnf_at_0ac8
    mov eax, dword [esp + 0xc]
    mov ebp, dword [eax]
    add ebp, 4
    mov edx, ds
    mov dword [eax], ebp
    mov es, edx
    mov eax, dword [ebp - 4]
    jmp short scnf_at_0ada
scnf_at_0ac8:
    mov eax, dword [esp + 0xc]
    mov edi, dword [eax]
    add edi, 4
    mov edx, ds
    mov dword [eax], edi
    mov es, edx
    mov eax, dword [edi - 4]
scnf_at_0ada:
    mov cl, byte [esi + 0x10]
    test cl, 0x10
    je short scnf_at_0aec
    mov edx, dword [esp + 8]
    mov word [es:eax], dx
    jmp short scnf_at_0af6
scnf_at_0aec:
    test cl, 0x20
    mov edx, dword [esp + 8]
    mov dword [es:eax], edx
scnf_at_0af6:
    mov eax, ebx
    add esp, 0x10
    pop ebp
    pop es
    pop edi
    pop esi
    ret
radix_value_:
    cmp eax, 0x30
    jl short scnf_at_0b0e
    cmp eax, 0x39
    jg short scnf_at_0b0e
    sub eax, 0x30
    ret
scnf_at_0b0e:
    call _tolower_
    cmp eax, 0x61
    jl short scnf_at_0b21
    cmp eax, 0x66
    jg short scnf_at_0b21
    sub eax, 0x57
    ret
scnf_at_0b21:
    mov eax, strict dword 0x10
    ret
cgetw_:
    push ebx
    push edx
    mov edx, eax
    mov eax, dword [eax + 0xc]
    lea ebx, [eax - 1]
    mov dword [edx + 0xc], ebx
    test eax, eax
    je short scnf_at_0b42
    mov eax, edx
    call dword [edx]
    test byte [edx + 0x10], 2
    je short scnf_at_0b47
scnf_at_0b42:
    mov eax, strict dword 0xffffffff
scnf_at_0b47:
    pop edx
    pop ebx
    ret
    ; Linker alignment to the next word boundary.
    times (-(CODE_ORG + ($ - $$))) & 1 db 0
