; Watcom SCNF formatted-input runtime.
bits 32
cpu 386
org CODE_ORG
cget_:
    push edx
    mov edx, eax
    call dword [edx]
    pop edx
    ret
uncget_:
    push ebx
    mov ebx, edx
    call dword [ebx + 4]
    pop ebx
    ret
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
scnf_at_002e:
    mov ebx, dword [esp]
    lea ecx, [ebx + 1]
    mov dword [esp], ecx
    mov bl, byte [ebx]
    and ebx, strict dword 0xff
    je near scnf_at_0236
    mov al, bl
    inc al
    and eax, strict dword 0xff
    mov al, byte [eax + __IsTable]
    and al, 2
    and eax, strict dword 0xff
    je short scnf_at_006b
    mov eax, esi
    call scan_white_
    add ebp, eax
    jmp near scnf_at_01f6
scnf_at_006b:
    cmp ebx, 0x25
    je short scnf_at_0095
    mov eax, esi
    call cget_
    cmp eax, ebx
    je near scnf_at_01f5
scnf_at_007f:
    test byte [esi + 0x10], 2
    jne near scnf_at_0236
    mov edx, esi
    call uncget_
    jmp near scnf_at_0236
scnf_at_0095:
    mov edx, esi
    mov eax, ecx
    call get_opt_
    xor ebx, ebx
    mov dword [esp], eax
    mov bl, byte [eax]
    test ebx, ebx
    je short scnf_at_00ad
    inc eax
    mov dword [esp], eax
scnf_at_00ad:
    cmp ebx, 0x65
    jb short scnf_at_0107
    cmp ebx, 0x67
    jbe near scnf_at_0193
    cmp ebx, 0x70
    jb short scnf_at_00ed
    jbe near scnf_at_0187
    cmp ebx, 0x75
    jb short scnf_at_00df
    jbe near scnf_at_017a
    cmp ebx, 0x78
    je near scnf_at_0187
    jmp near scnf_at_01f6
scnf_at_00df:
    cmp ebx, 0x73
    je near scnf_at_019e
    jmp near scnf_at_01f6
scnf_at_00ed:
    cmp ebx, 0x6e
    jb short scnf_at_00fd
    jbe near scnf_at_01d9
    jmp near scnf_at_016e
scnf_at_00fd:
    cmp ebx, 0x69
    je short scnf_at_0161
    jmp near scnf_at_01f6
scnf_at_0107:
    cmp ebx, 0x58
    jb short scnf_at_012d
    jbe near scnf_at_0187
    cmp ebx, 0x63
    jb short scnf_at_011f
    jbe near scnf_at_01b6
    jmp short scnf_at_014c
scnf_at_011f:
    cmp ebx, 0x5b
    je near scnf_at_01a9
    jmp near scnf_at_01f6
scnf_at_012d:
    cmp ebx, 0x45
    jb short scnf_at_013e
    jbe short scnf_at_0193
    cmp ebx, 0x47
    je short scnf_at_0193
    jmp near scnf_at_01f6
scnf_at_013e:
    cmp ebx, 0x25
    je near scnf_at_01e6
    jmp near scnf_at_01f6
scnf_at_014c:
    mov ecx, strict dword 1
    mov ebx, strict dword 0xa
scnf_at_0156:
    mov edx, edi
    mov eax, esi
scnf_at_015a:
    call scan_int_
    jmp short scnf_at_01bf
scnf_at_0161:
    mov ecx, strict dword 1
    mov edx, edi
    mov eax, esi
    xor ebx, ebx
    jmp short scnf_at_015a
scnf_at_016e:
    mov ecx, strict dword 1
    mov ebx, strict dword 8
    jmp short scnf_at_0156
scnf_at_017a:
    mov ebx, strict dword 0xa
    mov edx, edi
    mov eax, esi
    xor ecx, ecx
    jmp short scnf_at_015a
scnf_at_0187:
    mov ecx, strict dword 1
    mov ebx, strict dword 0x10
    jmp short scnf_at_0156
scnf_at_0193:
    mov edx, edi
    mov eax, esi
    call scan_float_
    jmp short scnf_at_01bf
scnf_at_019e:
    mov edx, edi
    mov eax, esi
    call scan_string_
    jmp short scnf_at_01bf
scnf_at_01a9:
    mov ebx, esp
    mov edx, edi
    mov eax, esi
    call scan_arb_
    jmp short scnf_at_01bf
scnf_at_01b6:
    mov edx, edi
    mov eax, esi
    call scan_char_
scnf_at_01bf:
    mov ebx, eax
    test ebx, ebx
    jle near scnf_at_0236
    mov dl, byte [esi + 0x10]
    add ebp, ebx
    test dl, 1
    je short scnf_at_01f6
    inc dword [esp + 4]
    jmp short scnf_at_01f6
scnf_at_01d9:
    mov ebx, ebp
    mov edx, edi
    mov eax, esi
    call report_scan_
    jmp short scnf_at_01f6
scnf_at_01e6:
    mov eax, esi
    call cget_
    cmp eax, ebx
    jne near scnf_at_007f
scnf_at_01f5:
    inc ebp
scnf_at_01f6:
    test byte [esi + 0x10], 2
    je near scnf_at_002e
    mov eax, dword [esp]
    mov al, byte [eax]
    and eax, strict dword 0xff
    cmp eax, 0x25
    jne short scnf_at_0236
    inc dword [esp]
    mov eax, dword [esp]
    mov edx, esi
    call get_opt_
    mov dword [esp], eax
    mov al, byte [eax]
    and eax, strict dword 0xff
    cmp eax, 0x6e
    jne short scnf_at_0236
    mov ebx, ebp
    mov edx, edi
    mov eax, esi
    call report_scan_
scnf_at_0236:
    cmp dword [esp + 4], 0
    jne short scnf_at_024a
    test byte [esi + 0x10], 2
    je short scnf_at_024a
    mov eax, strict dword 0xffffffff
    jmp short scnf_at_024e
scnf_at_024a:
    mov eax, dword [esp + 4]
scnf_at_024e:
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
    mov byte [ebx + 0x10], dl
    mov dh, dl
    mov dword [ebx + 0xc], strict dword 0xffffffff
    and dh, 3
    mov byte [ebx + 0x10], dh
    xor edx, edx
    mov dl, byte [eax]
    cmp edx, 0x2a
    jne short scnf_at_0289
    mov cl, byte [ebx + 0x10]
    and cl, 0xfe
    inc eax
    mov byte [ebx + 0x10], cl
scnf_at_0289:
    xor edx, edx
    mov dl, byte [eax]
    mov dword [esp], edx
    mov dl, byte [esp]
    inc dl
    and edx, strict dword 0xff
    mov dl, byte [edx + __IsTable]
    and dl, 0x20
    and edx, strict dword 0xff
    je short scnf_at_02db
    xor edx, edx
scnf_at_02ae:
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
    mov cl, byte [esi + __IsTable]
    and cl, 0x20
    movzx esi, cl
    test esi, esi
    jne short scnf_at_02ae
    mov dword [ebx + 0xc], edx
scnf_at_02db:
    xor edx, edx
    mov dl, byte [eax]
    lea esi, [eax + 1]
    cmp edx, 0x4e
    jne short scnf_at_02ef
    or byte [ebx + 0x10], 8
    mov eax, esi
    jmp short scnf_at_02ff
scnf_at_02ef:
    cmp edx, 0x46
    jne short scnf_at_02ff
    mov ch, byte [ebx + 0x10]
    or ch, 4
    mov eax, esi
    mov byte [ebx + 0x10], ch
scnf_at_02ff:
    mov dl, byte [eax]
    lea esi, [eax + 1]
    cmp dl, 0x68
    jb short scnf_at_0319
    jbe short scnf_at_0320
    cmp dl, 0x6c
    jb short scnf_at_0344
    jbe short scnf_at_032d
    cmp dl, 0x77
    je short scnf_at_032d
    jmp short scnf_at_0344
scnf_at_0319:
    cmp dl, 0x4c
    je short scnf_at_0339
    jmp short scnf_at_0344
scnf_at_0320:
    mov dh, byte [ebx + 0x10]
    or dh, 0x10
    mov eax, esi
    mov byte [ebx + 0x10], dh
    jmp short scnf_at_0344
scnf_at_032d:
    mov dl, byte [ebx + 0x10]
    or dl, 0x20
    inc eax
    mov byte [ebx + 0x10], dl
    jmp short scnf_at_0344
scnf_at_0339:
    mov cl, byte [ebx + 0x10]
    or cl, 0x40
    mov eax, esi
    mov byte [ebx + 0x10], cl
scnf_at_0344:
    add esp, 4
    pop esi
    pop ecx
    pop ebx
    ret
scan_white_:
    push ebx
    push edx
    push esi
    mov ebx, eax
    xor esi, esi
scnf_at_0352:
    mov eax, ebx
    call cget_
    mov edx, eax
    inc dl
    and edx, strict dword 0xff
    mov dl, byte [edx + __IsTable]
    and dl, 2
    and edx, strict dword 0xff
    je short scnf_at_0377
    inc esi
    jmp short scnf_at_0352
scnf_at_0377:
    test byte [ebx + 0x10], 2
    jne short scnf_at_0384
    mov edx, ebx
    call uncget_
scnf_at_0384:
    mov eax, esi
    pop esi
    pop edx
    pop ebx
    ret
scan_char_:
    push ebx
    push ecx
    push esi
    push edi
    push es
    sub esp, 4
    mov ebx, eax
    test byte [eax + 0x10], 1
    je short scnf_at_03d1
    mov cl, byte [ebx + 0x10]
    test cl, 4
    je short scnf_at_03ae
    mov edi, dword [edx]
    add edi, 8
    mov dword [edx], edi
    les ecx, [edi - 8]
    jmp short scnf_at_03d1
scnf_at_03ae:
    test cl, 8
    je short scnf_at_03c3
    mov esi, dword [edx]
    add esi, 4
    mov eax, ds
    mov dword [edx], esi
    mov es, eax
    mov ecx, dword [esi - 4]
    jmp short scnf_at_03d1
scnf_at_03c3:
    mov ecx, dword [edx]
    add ecx, 4
    mov eax, ds
    mov dword [edx], ecx
    mov es, eax
    mov ecx, dword [ecx - 4]
scnf_at_03d1:
    mov edx, dword [ebx + 0xc]
    xor esi, esi
    cmp edx, -1
    jne short scnf_at_03e0
    mov edx, strict dword 1
scnf_at_03e0:
    test edx, edx
    jle short scnf_at_0414
    mov eax, ebx
    call cget_
    mov dword [esp], eax
    mov al, byte [ebx + 0x10]
    test al, 2
    jne short scnf_at_0414
    inc esi
    dec edx
    test al, 1
    je short scnf_at_03e0
    test al, 0x20
    je short scnf_at_040b
    mov eax, dword [esp]
    mov word [es:ecx], ax
    add ecx, 2
    jmp short scnf_at_03e0
scnf_at_040b:
    mov al, byte [esp]
    mov byte [es:ecx], al
    inc ecx
    jmp short scnf_at_03e0
scnf_at_0414:
    mov eax, esi
    add esp, 4
scnf_at_0419:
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
    sub esp, 8
    mov ebx, eax
    test byte [eax + 0x10], 0x20
    je short scnf_at_0436
    mov byte [esp + 4], 2
    jmp short scnf_at_043f
scnf_at_0436:
    test byte [ebx + 0x10], 0x10
    mov byte [esp + 4], 1
scnf_at_043f:
    mov al, byte [ebx + 0x10]
    test al, 1
    je short scnf_at_0478
    test al, 4
    je short scnf_at_0456
    mov edi, dword [edx]
    add edi, 8
    mov dword [edx], edi
    les ecx, [edi - 8]
    jmp short scnf_at_0478
scnf_at_0456:
    test al, 8
    je short scnf_at_046a
    mov esi, dword [edx]
    add esi, 4
    mov eax, ds
    mov dword [edx], esi
    mov es, eax
    mov ecx, dword [esi - 4]
    jmp short scnf_at_0478
scnf_at_046a:
    mov ecx, dword [edx]
    add ecx, 4
    mov eax, ds
    mov dword [edx], ecx
    mov es, eax
    mov ecx, dword [ecx - 4]
scnf_at_0478:
    xor esi, esi
scnf_at_047a:
    mov eax, ebx
    call cget_
    mov dword [esp], eax
    mov al, byte [esp]
    inc al
    and eax, strict dword 0xff
    mov al, byte [eax + __IsTable]
    and al, 2
    and eax, strict dword 0xff
    je short scnf_at_04a0
    inc esi
    jmp short scnf_at_047a
scnf_at_04a0:
    test byte [ebx + 0x10], 2
    je short scnf_at_04ad
    xor esi, esi
    jmp near scnf_at_0517
scnf_at_04ad:
    mov eax, dword [ebx + 0xc]
    lea edx, [eax - 1]
    mov dword [ebx + 0xc], edx
    test eax, eax
    je short scnf_at_050d
scnf_at_04ba:
    mov ah, byte [ebx + 0x10]
    inc esi
    test ah, 1
    je short scnf_at_04e5
    xor eax, eax
    mov al, byte [esp + 4]
    cmp eax, 1
    jne short scnf_at_04d6
    mov al, byte [esp]
    mov byte [es:ecx], al
    jmp short scnf_at_04dd
scnf_at_04d6:
    mov eax, dword [esp]
    mov word [es:ecx], ax
scnf_at_04dd:
    xor eax, eax
    mov al, byte [esp + 4]
    add ecx, eax
scnf_at_04e5:
    mov eax, ebx
    call cgetw_
    mov dword [esp], eax
    cmp eax, -1
    je short scnf_at_0517
    mov al, byte [esp]
    inc al
    and eax, strict dword 0xff
    mov al, byte [eax + __IsTable]
    and al, 2
    and eax, strict dword 0xff
    je short scnf_at_04ba
scnf_at_050d:
    mov eax, dword [esp]
    mov edx, ebx
    call uncget_
scnf_at_0517:
    test byte [ebx + 0x10], 1
    je short scnf_at_0538
    test esi, esi
    jle short scnf_at_0538
    xor eax, eax
    mov al, byte [esp + 4]
    cmp eax, 1
    jne short scnf_at_0532
    mov byte [es:ecx], 0
    jmp short scnf_at_0538
scnf_at_0532:
    mov word [es:ecx], strict word 0
scnf_at_0538:
    mov eax, esi
    add esp, 8
    jmp near scnf_at_0419
report_scan_:
    push ecx
    push esi
    push edi
    push es
    mov cl, byte [eax + 0x10]
    test cl, 1
    je short scnf_at_059b
    test cl, 4
    je short scnf_at_055f
    mov edi, dword [edx]
    add edi, 8
    mov dword [edx], edi
    les edx, [edi - 8]
    jmp short scnf_at_0584
scnf_at_055f:
    test cl, 8
    je short scnf_at_0574
    mov esi, dword [edx]
    add esi, 4
    mov ecx, ds
    mov dword [edx], esi
    mov es, ecx
    mov edx, dword [esi - 4]
    jmp short scnf_at_0584
scnf_at_0574:
    mov ecx, dword [edx]
    add ecx, 4
    mov dword [edx], ecx
    mov edx, ecx
    mov ecx, ds
    mov es, ecx
    mov edx, dword [edx - 4]
scnf_at_0584:
    mov ch, byte [eax + 0x10]
    test ch, 0x10
    je short scnf_at_0595
    mov word [es:edx], bx
    pop es
    pop edi
    pop esi
    pop ecx
    ret
scnf_at_0595:
    test ch, 0x20
    mov dword [es:edx], ebx
scnf_at_059b:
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
    mov eax, esi
    xor edx, edx
    call memset_
    xor eax, eax
    mov al, byte [ecx]
    inc ecx
    test eax, eax
    je short scnf_at_05dd
scnf_at_05be:
    mov edx, eax
    and eax, 7
    sar edx, 3
    mov al, byte [eax + _lst_mask]
    or byte [edx + esi], al
    xor eax, eax
    mov al, byte [ecx]
    test eax, eax
    je short scnf_at_05dd
    inc ecx
    cmp eax, 0x5d
    jne short scnf_at_05be
scnf_at_05dd:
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
    sub esp, 0x2c
    mov ecx, eax
    mov edi, edx
    mov eax, dword [ebx]
    xor edx, edx
    mov dl, byte [eax]
    cmp edx, 0x5e
    sete dl
    and edx, strict dword 0xff
    mov dword [esp + 0x24], edx
    je short scnf_at_060a
    inc eax
    mov dword [ebx], eax
scnf_at_060a:
    mov edx, esp
    mov eax, dword [ebx]
    call makelist_
    mov dword [ebx], eax
    mov ah, byte [ecx + 0x10]
    test ah, 1
    je short scnf_at_0651
    test ah, 4
    je short scnf_at_062e
    mov esi, dword [edi]
    add esi, 8
    mov dword [edi], esi
    les esi, [esi - 8]
    jmp short scnf_at_0651
scnf_at_062e:
    test ah, 8
    je short scnf_at_0643
    mov ebx, dword [edi]
    add ebx, 4
    mov eax, ds
    mov dword [edi], ebx
    mov es, eax
    mov esi, dword [ebx - 4]
    jmp short scnf_at_0651
scnf_at_0643:
    mov edx, dword [edi]
    add edx, 4
    mov eax, ds
    mov dword [edi], edx
    mov es, eax
    mov esi, dword [edx - 4]
scnf_at_0651:
    mov edx, dword [ecx + 0xc]
    xor edi, edi
scnf_at_0656:
    test edx, edx
    jbe short scnf_at_06c4
    mov eax, ecx
    call cget_
    mov bl, byte [ecx + 0x10]
    mov dword [esp + 0x28], eax
    test bl, 2
    jne short scnf_at_06c4
    mov ebx, eax
    sar ebx, 3
    mov bl, byte [esp + ebx]
    and ebx, strict dword 0xff
    mov dword [esp + 0x20], ebx
    mov ebx, eax
    and ebx, 7
    mov bl, byte [ebx + _lst_mask]
    mov ebp, dword [esp + 0x20]
    and ebx, strict dword 0xff
    test ebx, ebp
    sete bl
    mov ebp, dword [esp + 0x24]
    and ebx, strict dword 0xff
    cmp ebx, ebp
    je short scnf_at_06b0
    mov edx, ecx
    call uncget_
    jmp short scnf_at_06c4
scnf_at_06b0:
    inc edi
    mov bh, byte [ecx + 0x10]
    dec edx
    test bh, 1
    je short scnf_at_0656
    mov al, byte [esp + 0x28]
    mov byte [es:esi], al
    inc esi
    jmp short scnf_at_0656
scnf_at_06c4:
    test byte [ecx + 0x10], 1
    je short scnf_at_06d2
    test edi, edi
    jle short scnf_at_06d2
    mov byte [es:esi], 0
scnf_at_06d2:
    mov eax, edi
    add esp, 0x2c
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
    sub esp, 0x6c
    mov esi, eax
    mov dword [esp + 0x5c], edx
    xor edi, edi
    mov ebx, esp
    mov dword [esp + 0x60], edi
scnf_at_06f4:
    mov eax, esi
    call cget_
    mov dl, al
    inc dl
    movzx ebp, dl
    mov dl, byte [ebp + __IsTable]
    mov ecx, eax
    and dl, 2
    and edx, strict dword 0xff
    je short scnf_at_071b
    inc dword [esp + 0x60]
    jmp short scnf_at_06f4
scnf_at_071b:
    test byte [esi + 0x10], 2
    jne near scnf_at_092e
    mov edx, dword [esi + 0xc]
    lea ebp, [edx - 1]
    mov dword [esi + 0xc], ebp
    test edx, edx
    je near scnf_at_0925
    cmp eax, 0x2b
    je short scnf_at_0740
    cmp eax, 0x2d
    jne short scnf_at_075e
scnf_at_0740:
    mov ebp, dword [esp + 0x60]
    mov eax, esi
    mov byte [ebx], cl
    call cgetw_
    inc ebx
    inc ebp
    mov ecx, eax
    mov dword [esp + 0x60], ebp
    cmp eax, -1
    je near scnf_at_092e
scnf_at_075e:
    mov al, cl
    inc al
    and eax, strict dword 0xff
    mov al, byte [eax + __IsTable]
    and al, 0x20
    and eax, strict dword 0xff
    jne short scnf_at_077f
    cmp ecx, 0x2e
    jne near scnf_at_0925
scnf_at_077f:
    xor eax, eax
    mov dword [esp + 0x68], eax
    mov al, cl
    xor ebp, ebp
    inc al
    and eax, strict dword 0xff
    mov al, byte [eax + __IsTable]
    and al, 0x20
    and eax, strict dword 0xff
    je short scnf_at_07e7
    mov ebp, strict dword 1
scnf_at_07a4:
    mov byte [ebx], cl
    mov dh, byte [esi + 0x10]
    inc ebx
    test dh, 0x10
    je short scnf_at_07be
    imul eax, dword [esp + 0x6a], 0xa
    add ecx, eax
    sub ecx, 0x30
    mov word [esp + 0x6a], cx
scnf_at_07be:
    mov eax, esi
    inc edi
    call cgetw_
    mov ecx, eax
    cmp eax, -1
    je near scnf_at_092e
    inc al
    and eax, strict dword 0xff
    mov al, byte [eax + __IsTable]
    and al, 0x20
    and eax, strict dword 0xff
    jne short scnf_at_07a4
scnf_at_07e7:
    cmp ecx, 0x2e
    jne near scnf_at_0897
    mov eax, esi
    mov byte [ebx], cl
    call cgetw_
    inc ebx
    mov ecx, eax
    cmp eax, -1
    je near scnf_at_092e
    test ebp, ebp
    jne short scnf_at_0823
    inc al
    and eax, strict dword 0xff
    mov al, byte [eax + __IsTable]
    and al, 0x20
    and eax, strict dword 0xff
    je near scnf_at_0925
scnf_at_0823:
    inc edi
scnf_at_0824:
    mov al, cl
    inc al
    and eax, strict dword 0xff
    mov al, byte [eax + __IsTable]
    and al, 0x20
    and eax, strict dword 0xff
    je short scnf_at_084e
    inc edi
    mov eax, esi
    mov byte [ebx], cl
    call cgetw_
    inc ebx
    mov ecx, eax
    cmp eax, -1
    jne short scnf_at_0824
scnf_at_084e:
    test byte [esi + 0x10], 0x10
    je short scnf_at_088e
    xor edx, edx
    mov ebp, ebx
    mov dword [esp + 0x58], edx
scnf_at_085c:
    dec ebp
    xor eax, eax
    mov al, byte [byte ebp]
    cmp eax, 0x2e
    je short scnf_at_0885
    sub al, 0x30
    mov dword [esp + 0x64], strict dword 0xa
    mov byte [esp + 0x5a], al
    xor edx, edx
    mov eax, dword [esp + 0x58]
    div dword [esp + 0x64]
    mov dword [esp + 0x58], eax
    jmp short scnf_at_085c
scnf_at_0885:
    mov eax, dword [esp + 0x58]
    mov word [esp + 0x68], ax
scnf_at_088e:
    cmp ecx, -1
    je near scnf_at_092e
scnf_at_0897:
    test byte [esi + 0x10], 0x10
    jne near scnf_at_0925
    cmp ecx, 0x65
    je short scnf_at_08af
    cmp ecx, 0x45
    jne near scnf_at_0925
scnf_at_08af:
    inc edi
    mov eax, esi
    mov byte [ebx], cl
    call cgetw_
    inc ebx
    mov ecx, eax
    cmp eax, -1
    je near scnf_at_092e
    cmp eax, 0x2b
    je short scnf_at_08cf
    cmp eax, 0x2d
    jne short scnf_at_08e1
scnf_at_08cf:
    inc edi
    mov eax, esi
    mov byte [ebx], cl
    call cgetw_
    inc ebx
    mov ecx, eax
    cmp eax, -1
    je short scnf_at_092e
scnf_at_08e1:
    mov al, cl
    inc al
    and eax, strict dword 0xff
    mov al, byte [eax + __IsTable]
    and al, 0x20
    and eax, strict dword 0xff
    jne short scnf_at_08fd
    xor edi, edi
    jmp short scnf_at_0925
scnf_at_08fd:
    inc edi
    mov eax, esi
    mov byte [ebx], cl
    call cgetw_
    inc ebx
    mov ecx, eax
    cmp eax, -1
    je short scnf_at_092e
    inc al
    and eax, strict dword 0xff
    mov al, byte [eax + __IsTable]
    and al, 0x20
    and eax, strict dword 0xff
    jne short scnf_at_08fd
scnf_at_0925:
    mov edx, esi
    mov eax, ecx
    call uncget_
scnf_at_092e:
    test edi, edi
    jle near scnf_at_09e9
    mov ecx, dword [esp + 0x60]
    mov dl, byte [esi + 0x10]
    add edi, ecx
    test dl, 1
    je near scnf_at_09e9
    mov byte [ebx], 0
    test byte [esi + 0x10], 0x10
    je short scnf_at_0961
    xor eax, eax
    mov al, byte [esp]
    cmp eax, 0x2d
    jne short scnf_at_096d
    neg dword [esp + 0x68]
    jmp short scnf_at_096d
scnf_at_0961:
    lea edx, [esp + 0x50]
    mov eax, esp
    call dword [___EFG_scanf]
scnf_at_096d:
    mov bl, byte [esi + 0x10]
    test bl, 4
    je short scnf_at_0985
    mov eax, dword [esp + 0x5c]
    mov ecx, dword [eax]
    add ecx, 8
    mov dword [eax], ecx
    les ebx, [ecx - 8]
    jmp short scnf_at_09b0
scnf_at_0985:
    test bl, 8
    je short scnf_at_099e
    mov eax, dword [esp + 0x5c]
    mov ebx, dword [eax]
    add ebx, 4
    mov dword [eax], ebx
    mov eax, ds
    mov es, eax
    mov ebx, dword [ebx - 4]
    jmp short scnf_at_09b0
scnf_at_099e:
    mov eax, dword [esp + 0x5c]
    mov edx, dword [eax]
    add edx, 4
    mov dword [eax], edx
    mov eax, ds
    mov es, eax
    mov ebx, dword [edx - 4]
scnf_at_09b0:
    mov cl, byte [esi + 0x10]
    test cl, 0x10
    je short scnf_at_09be
    mov eax, dword [esp + 0x68]
    jmp short scnf_at_09e6
scnf_at_09be:
    test cl, 0x20
    jne short scnf_at_09c8
    test cl, 0x40
    je short scnf_at_09d9
scnf_at_09c8:
    mov eax, dword [esp + 0x50]
    mov dword [es:ebx], eax
    mov eax, dword [esp + 0x54]
    mov dword [es:ebx + 4], eax
    jmp short scnf_at_09e9
scnf_at_09d9:
    mov eax, dword [esp + 0x50]
    mov edx, dword [esp + 0x54]
    call __FDFS
scnf_at_09e6:
    mov dword [es:ebx], eax
scnf_at_09e9:
    mov eax, edi
    add esp, 0x6c
    pop ebp
    jmp near scnf_at_0419
scan_int_:
    push esi
    push edi
    push es
    push ebp
    sub esp, 0x10
    mov esi, eax
    mov dword [esp + 0xc], edx
    mov dword [esp + 4], ecx
    mov edx, ebx
    xor edi, edi
    xor ecx, ecx
    mov dword [esp], edi
scnf_at_0a0e:
    mov eax, esi
    call cget_
    mov ebx, eax
    inc al
    movzx ebp, al
    mov al, byte [ebp + __IsTable]
    and al, 2
    and eax, strict dword 0xff
    je short scnf_at_0a30
    inc dword [esp]
    jmp short scnf_at_0a0e
scnf_at_0a30:
    test byte [esi + 0x10], 2
    jne near scnf_at_0b6c
    mov eax, dword [esi + 0xc]
    lea ebp, [eax - 1]
    mov dword [esi + 0xc], ebp
    test eax, eax
    je near scnf_at_0b63
    mov eax, strict dword 0x2b
    mov ebp, dword [esp + 4]
    mov dword [esp + 8], eax
    test ebp, ebp
    je short scnf_at_0a7f
    cmp ebx, 0x2b
    je short scnf_at_0a66
    cmp ebx, 0x2d
    jne short scnf_at_0a7f
scnf_at_0a66:
    inc dword [esp]
    mov eax, esi
    mov dword [esp + 8], ebx
    call cgetw_
    mov ebx, eax
    cmp eax, -1
    je near scnf_at_0b6c
scnf_at_0a7f:
    test edx, edx
    jne short scnf_at_0adb
    cmp ebx, 0x30
    jne short scnf_at_0ad4
    mov eax, esi
    mov ecx, strict dword 1
    call cgetw_
    mov ebx, eax
    cmp eax, -1
    je near scnf_at_0b6c
    cmp eax, 0x78
    je short scnf_at_0aa9
    cmp eax, 0x58
    jne short scnf_at_0acd
scnf_at_0aa9:
    mov eax, esi
    mov ebp, dword [esp]
    call cgetw_
    xor ecx, ecx
    add ebp, 2
    mov ebx, eax
    mov dword [esp], ebp
    cmp eax, -1
    je near scnf_at_0b6c
    mov edx, strict dword 0x10
    jmp short scnf_at_0b1f
scnf_at_0acd:
    mov edx, strict dword 8
    jmp short scnf_at_0b1f
scnf_at_0ad4:
    mov edx, strict dword 0xa
    jmp short scnf_at_0b1f
scnf_at_0adb:
    cmp edx, 0x10
    jne short scnf_at_0b1f
    cmp ebx, 0x30
    jne short scnf_at_0b1f
    mov eax, esi
    mov ecx, strict dword 1
    call cgetw_
    mov ebx, eax
    cmp eax, -1
    je near scnf_at_0b6c
    cmp eax, 0x78
    je short scnf_at_0b06
    cmp eax, 0x58
    jne short scnf_at_0b1f
scnf_at_0b06:
    mov eax, esi
    mov ebx, dword [esp]
    call cgetw_
    add ebx, 2
    xor ecx, ecx
    mov dword [esp], ebx
scnf_at_0b18:
    mov ebx, eax
    cmp eax, -1
    je short scnf_at_0b6c
scnf_at_0b1f:
    mov eax, ebx
    call radix_value_
    cmp eax, edx
    jge short scnf_at_0b39
    imul edi, edx
    add edi, eax
    mov eax, esi
    inc ecx
    call cgetw_
    jmp short scnf_at_0b18
scnf_at_0b39:
    cmp ebx, 0x3a
    jne short scnf_at_0b63
    test byte [esi + 0x10], 0x80
    je short scnf_at_0b63
scnf_at_0b44:
    mov eax, esi
    inc ecx
    call cgetw_
    mov ebx, eax
    cmp eax, -1
    je short scnf_at_0b6c
    call radix_value_
    cmp eax, edx
    jge short scnf_at_0b63
    imul edi, edx
    add edi, eax
    jmp short scnf_at_0b44
scnf_at_0b63:
    mov edx, esi
    mov eax, ebx
    call uncget_
scnf_at_0b6c:
    cmp dword [esp + 8], 0x2d
    jne short scnf_at_0b75
    neg edi
scnf_at_0b75:
    test ecx, ecx
    jle short scnf_at_0bda
    mov edx, dword [esp]
    mov ah, byte [esi + 0x10]
    add ecx, edx
    test ah, 1
    je short scnf_at_0bda
    test ah, 4
    je short scnf_at_0b9b
    mov eax, dword [esp + 0xc]
    mov edx, dword [eax]
    add edx, 8
    mov dword [eax], edx
    les eax, [edx - 8]
    jmp short scnf_at_0bc6
scnf_at_0b9b:
    test ah, 8
    je short scnf_at_0bb4
    mov eax, dword [esp + 0xc]
    mov ebp, dword [eax]
    add ebp, 4
    mov edx, ds
    mov dword [eax], ebp
    mov es, edx
    mov eax, dword [ebp - 4]
    jmp short scnf_at_0bc6
scnf_at_0bb4:
    mov eax, dword [esp + 0xc]
    mov ebx, dword [eax]
    add ebx, 4
    mov edx, ds
    mov dword [eax], ebx
    mov es, edx
    mov eax, dword [ebx - 4]
scnf_at_0bc6:
    mov bl, byte [esi + 0x10]
    test bl, 0x10
    je short scnf_at_0bd4
    mov word [es:eax], di
    jmp short scnf_at_0bda
scnf_at_0bd4:
    test bl, 0x20
    mov dword [es:eax], edi
scnf_at_0bda:
    mov eax, ecx
    add esp, 0x10
    pop ebp
    pop es
    pop edi
    pop esi
    ret
radix_value_:
    cmp eax, 0x30
    jl short scnf_at_0bf2
    cmp eax, 0x39
    jg short scnf_at_0bf2
    sub eax, 0x30
    ret
scnf_at_0bf2:
    call _tolower_
    cmp eax, 0x61
    jl short scnf_at_0c05
    cmp eax, 0x66
    jg short scnf_at_0c05
    sub eax, 0x57
    ret
scnf_at_0c05:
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
    je short scnf_at_0c29
    mov eax, edx
    call cget_
    test byte [edx + 0x10], 2
    je short scnf_at_0c2e
scnf_at_0c29:
    mov eax, strict dword 0xffffffff
scnf_at_0c2e:
    pop edx
    pop ebx
    ret
