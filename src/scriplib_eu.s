# Reconstructed scriplib.c module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
ResetScript_:
    push ebx
    push edx
    {noimm8s} mov edx, 1
    mov eax, dword ptr [_scriptbuffer]
    xor ebx, ebx
    mov dword ptr [_script_p], eax
    mov dword ptr [_scriptline], edx
    mov dword ptr [_tokenready], ebx
scriplib_at_001f:
    pop edx
    pop ebx
    ret
    {load} mov eax, eax
FreeScriptSection_:
    push ebx
    push ecx
    push edx
    push esi
    mov esi, eax
    mov eax, dword ptr [eax + 4]
    mov edx, dword ptr [eax + 8]
    cmp edx, eax
    je scriplib_at_005a
scriplib_at_0034:
    mov eax, edx
    mov ecx, dword ptr [eax + 0xc]
    mov ebx, dword ptr [eax + 8]
    mov edx, dword ptr [edx + 8]
    mov dword ptr [ecx + 8], ebx
    mov ecx, ebx
    mov ebx, dword ptr [eax + 0xc]
    mov dword ptr [ecx + 0xc], ebx
    mov dword ptr [eax + 8], eax
    mov dword ptr [eax + 0xc], eax
    call SafeFree_
    cmp edx, dword ptr [esi + 4]
    jne scriplib_at_0034
scriplib_at_005a:
    mov eax, dword ptr [esi + 4]
    call SafeFree_
    {noimm8s} mov dword ptr [esi + 4], 0
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
    {load} mov eax, eax
FreeScript_:
    push ebx
    push ecx
    push edx
    push esi
    cmp dword ptr [_ScriptGrabbed], 0
    je scriplib_at_00d5
    mov eax, dword ptr [_script]
    mov ebx, dword ptr [eax + 8]
    cmp ebx, eax
    je scriplib_at_00b9
scriplib_at_0089:
    mov edx, ebx
    mov eax, edx
    mov ebx, dword ptr [ebx + 8]
    call FreeScriptSection_
    mov eax, dword ptr [edx + 0xc]
    mov ecx, dword ptr [edx + 8]
    mov dword ptr [eax + 8], ecx
    mov eax, dword ptr [edx + 0xc]
    mov dword ptr [ecx + 0xc], eax
    mov dword ptr [edx + 8], edx
    mov eax, edx
    mov dword ptr [edx + 0xc], edx
    call SafeFree_
    cmp ebx, dword ptr [_script]
    jne scriplib_at_0089
scriplib_at_00b9:
    mov eax, dword ptr [_script]
    call SafeFree_
    mov eax, dword ptr [_scriptbuffer]
    xor esi, esi
    call SafeFree_
    mov dword ptr [_ScriptGrabbed], esi
scriplib_at_00d5:
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
    {load} mov eax, eax
InitScript_:
    push ebx
    push ecx
    cmp dword ptr [_ScriptGrabbed], 1
    jne scriplib_at_00ec
    call FreeScript_
scriplib_at_00ec:
    {noimm8s} mov eax, 0x10
    {noimm8s} mov ecx, 1
    call _nmalloc_
    xor ebx, ebx
    mov dword ptr [_script], eax
    mov dword ptr [_currentsection], ebx
    mov dword ptr [eax + 0xc], eax
    mov dword ptr [_ScriptGrabbed], ecx
    mov dword ptr [eax + 8], eax
    pop ecx
    pop ebx
    ret
    nop
SectionExists_:
    push ebx
    push ecx
    push edx
    mov ecx, eax
    mov eax, dword ptr [_script]
    mov ebx, dword ptr [eax + 8]
    cmp ebx, eax
    je scriplib_at_0149
scriplib_at_0129:
    mov eax, ecx
    mov edx, dword ptr [ebx]
    call _stricmp_
    test eax, eax
    jne scriplib_at_013c
    mov eax, ebx
    pop edx
    pop ecx
    pop ebx
    ret
scriplib_at_013c:
    mov edx, dword ptr [_script]
    mov ebx, dword ptr [ebx + 8]
    cmp ebx, edx
    jne scriplib_at_0129
scriplib_at_0149:
    xor eax, eax
    pop edx
    pop ecx
    pop ebx
    ret
    nop
AddScriptSection_:
    push ebx
    push ecx
    push edx
    push esi
    mov esi, eax
    mov ecx, eax
    mov eax, dword ptr [_script]
    mov ebx, dword ptr [eax + 8]
    cmp ebx, eax
    je scriplib_at_0182
scriplib_at_0164:
    mov eax, ecx
    mov edx, dword ptr [ebx]
    call _stricmp_
    test eax, eax
    jne scriplib_at_0175
    mov eax, ebx
    jmp scriplib_at_0184
scriplib_at_0175:
    mov edx, dword ptr [_script]
    mov ebx, dword ptr [ebx + 8]
    cmp ebx, edx
    jne scriplib_at_0164
scriplib_at_0182:
    xor eax, eax
scriplib_at_0184:
    test eax, eax
    jne scriplib_at_01bd
    {noimm8s} mov eax, 0x10
    call SafeMalloc_
    mov edx, eax
    mov eax, dword ptr [_script]
    mov dword ptr [edx + 8], eax
    mov ebx, dword ptr [eax + 0xc]
    mov dword ptr [edx + 0xc], ebx
    mov dword ptr [ebx + 8], edx
    mov dword ptr [eax + 0xc], edx
    {noimm8s} mov eax, 0x10
    mov dword ptr [edx], esi
    call _nmalloc_
    mov dword ptr [edx + 4], eax
    mov dword ptr [eax + 0xc], eax
    mov dword ptr [eax + 8], eax
scriplib_at_01bd:
    mov eax, dword ptr [_script]
    mov ebx, dword ptr [eax + 8]
    mov ecx, esi
    cmp ebx, eax
    je scriplib_at_01e9
scriplib_at_01cb:
    mov eax, ecx
    mov edx, dword ptr [ebx]
    call _stricmp_
    test eax, eax
    jne scriplib_at_01dc
    mov eax, ebx
    jmp scriplib_at_01eb
scriplib_at_01dc:
    mov esi, dword ptr [_script]
    mov ebx, dword ptr [ebx + 8]
    cmp ebx, esi
    jne scriplib_at_01cb
scriplib_at_01e9:
    xor eax, eax
scriplib_at_01eb:
    mov dword ptr [_currentsection], eax
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
    {disp8} lea eax, [eax]
EntryExists_:
    push ebx
    push ecx
    push esi
    mov esi, eax
    mov ecx, edx
    mov eax, dword ptr [eax + 4]
    mov ebx, dword ptr [eax + 8]
    cmp ebx, eax
    je scriplib_at_0224
scriplib_at_0209:
    mov eax, ecx
    mov edx, dword ptr [ebx]
    call _stricmp_
    test eax, eax
    jne scriplib_at_021c
    mov eax, ebx
    pop esi
    pop ecx
    pop ebx
    ret
scriplib_at_021c:
    mov ebx, dword ptr [ebx + 8]
    cmp ebx, dword ptr [esi + 4]
    jne scriplib_at_0209
scriplib_at_0224:
    xor eax, eax
    pop esi
    pop ecx
    pop ebx
    ret
    {load} mov eax, eax
AddScriptEntry_:
    push ebx
    push ecx
    push esi
    push edi
    push ebp
    mov edi, eax
    mov ebp, edx
    cmp dword ptr [_currentsection], 0
    jne scriplib_at_024c
    push eax
    {noimm8s} push OFFSET FLAT:__nullarea + 16936
    call Error_
    add esp, 8
scriplib_at_024c:
    mov eax, dword ptr [_currentsection]
    mov esi, eax
    mov eax, dword ptr [eax + 4]
    mov ebx, dword ptr [eax + 8]
    mov ecx, edi
    cmp ebx, eax
    je scriplib_at_0278
scriplib_at_025f:
    mov eax, ecx
    mov edx, dword ptr [ebx]
    call _stricmp_
    test eax, eax
    jne scriplib_at_0270
    mov eax, ebx
    jmp scriplib_at_027a
scriplib_at_0270:
    mov ebx, dword ptr [ebx + 8]
    cmp ebx, dword ptr [esi + 4]
    jne scriplib_at_025f
scriplib_at_0278:
    xor eax, eax
scriplib_at_027a:
    test eax, eax
    jne scriplib_at_02ad
    {noimm8s} mov eax, 0x10
    call SafeMalloc_
    mov edx, dword ptr [_currentsection]
    mov ecx, dword ptr [edx + 4]
    mov dword ptr [eax + 8], ecx
    mov ecx, dword ptr [ecx + 0xc]
    mov dword ptr [eax + 0xc], ecx
    mov ecx, dword ptr [edx + 4]
    mov ecx, dword ptr [ecx + 0xc]
    mov dword ptr [ecx + 8], eax
    mov edx, dword ptr [edx + 4]
    mov ebx, eax
    mov dword ptr [edx + 0xc], eax
    jmp scriplib_at_02dd
scriplib_at_02ad:
    mov eax, dword ptr [_currentsection]
    mov esi, eax
    mov eax, dword ptr [eax + 4]
    mov ebx, dword ptr [eax + 8]
    mov ecx, edi
    cmp ebx, eax
    je scriplib_at_02d9
scriplib_at_02c0:
    mov eax, ecx
    mov edx, dword ptr [ebx]
    call _stricmp_
    test eax, eax
    jne scriplib_at_02d1
    mov eax, ebx
    jmp scriplib_at_02db
scriplib_at_02d1:
    mov ebx, dword ptr [ebx + 8]
    cmp ebx, dword ptr [esi + 4]
    jne scriplib_at_02c0
scriplib_at_02d9:
    xor eax, eax
scriplib_at_02db:
    mov ebx, eax
scriplib_at_02dd:
    mov dword ptr [ebx], edi
    mov dword ptr [ebx + 4], ebp
    pop ebp
    pop edi
    pop esi
    pop ecx
    pop ebx
    ret
SkipToEOL_:
    push ebx
    push ecx
    push edx
    mov ecx, dword ptr [_scriptend_p]
    mov edx, eax
scriplib_at_02f3:
    mov eax, dword ptr [edx]
    xor ebx, ebx
    mov bl, byte ptr [eax]
    cmp ebx, 0xa
    je scriplib_at_030e
    cmp eax, ecx
    jb scriplib_at_0309
    {noimm8s} mov eax, 1
    jmp scriplib_at_0310
scriplib_at_0309:
    inc eax
    mov dword ptr [edx], eax
    jmp scriplib_at_02f3
scriplib_at_030e:
    xor eax, eax
scriplib_at_0310:
    mov dword ptr [_scriptend_p], ecx
    pop edx
    pop ecx
    pop ebx
    ret
    {load} mov eax, eax
CheckParseOverflow_:
    mov eax, dword ptr [_script_p]
    cmp eax, dword ptr [_scriptend_p]
    jb scriplib_at_0336
    {noimm8s} push OFFSET FLAT:__nullarea + 16968
    call Error_
    add esp, 4
scriplib_at_0336:
    ret
    nop
SkipWhiteSpace_:
    push ebx
    push ecx
    push edx
    push edi
    mov ecx, eax
    {noimm8s} mov edi, OFFSET FLAT:_scriptfilename
scriplib_at_0343:
    call CheckParseOverflow_
    mov edx, dword ptr [_script_p]
    xor eax, eax
    mov al, byte ptr [edx]
    cmp eax, 0x20
    jg scriplib_at_0384
    inc edx
    mov dword ptr [_script_p], edx
    cmp eax, 0xa
    jne scriplib_at_0343
    test ecx, ecx
    jne scriplib_at_037c
    push edi
    mov edx, dword ptr [_scriptline]
    push edx
    {noimm8s} push OFFSET FLAT:__nullarea + 17004
    call Error_
    add esp, 0xc
scriplib_at_037c:
    inc dword ptr [_scriptline]
    jmp scriplib_at_0343
scriplib_at_0384:
    cmp eax, 0x3b
    jne scriplib_at_03a6
    {noimm8s} mov edx, OFFSET FLAT:_script_p
scriplib_at_038e:
    mov eax, dword ptr [edx]
    xor ebx, ebx
    mov bl, byte ptr [eax]
    cmp ebx, 0xa
    je scriplib_at_0343
    cmp eax, dword ptr [_scriptend_p]
    jae scriplib_at_0343
    inc eax
    mov dword ptr [edx], eax
    jmp scriplib_at_038e
scriplib_at_03a6:
    pop edi
    pop edx
    pop ecx
    pop ebx
    ret
    nop
UnGetToken_:
    {noimm8s} mov dword ptr [_tokenready], 1
    ret
    nop
GetToken_:
    push ebx
    push ecx
    push esi
    push edi
    cmp dword ptr [_tokenready], 0
    je scriplib_at_03d2
    xor ecx, ecx
    mov dword ptr [_tokenready], ecx
    pop edi
    pop esi
    pop ecx
    pop ebx
    ret
scriplib_at_03d2:
    call SkipWhiteSpace_
    test edx, edx
    {disp32} je scriplib_at_0465
    {noimm8s} mov ebx, OFFSET FLAT:_script_p
    mov esi, dword ptr [_script_p]
scriplib_at_03ea:
    mov eax, dword ptr [ebx]
    xor edx, edx
    mov dl, byte ptr [eax]
    cmp edx, 0xa
    je scriplib_at_0409
    cmp eax, dword ptr [_scriptend_p]
    jb scriplib_at_0404
    {noimm8s} mov eax, 1
    jmp scriplib_at_040b
scriplib_at_0404:
    inc eax
    mov dword ptr [ebx], eax
    jmp scriplib_at_03ea
scriplib_at_0409:
    xor eax, eax
scriplib_at_040b:
    test eax, eax
    {disp32} jne scriplib_at_04bc
    mov edx, dword ptr [_script_p]
    sub edx, esi
    dec edx
    {noimm8s} cmp edx, 0x80
    jge scriplib_at_0448
    {noimm8s} mov edi, OFFSET FLAT:_token
    mov ecx, edx
    push edi
    mov eax, ecx
    shr ecx, 2
    repne movsd
    {load} mov cl, al
    and cl, 3
    repne movsb
    pop edi
    xor ah, ah
    mov byte ptr [edx + _token], ah
    pop edi
    pop esi
    pop ecx
    pop ebx
    ret
scriplib_at_0448:
    {noimm8s} push OFFSET FLAT:_scriptfilename
    mov eax, dword ptr [_scriptline]
    push eax
    {noimm8s} push OFFSET FLAT:__nullarea + 17040
    call Error_
    add esp, 0xc
    pop edi
    pop esi
    pop ecx
    pop ebx
    ret
scriplib_at_0465:
    {noimm8s} mov edx, OFFSET FLAT:_token
scriplib_at_046a:
    mov eax, dword ptr [_script_p]
    xor ebx, ebx
    mov bl, byte ptr [eax]
    cmp ebx, 0x20
    jle scriplib_at_04b9
    cmp ebx, 0x3b
    je scriplib_at_04b9
    mov esi, dword ptr [_scriptend_p]
    lea ebx, [eax + 1]
    inc edx
    mov al, byte ptr [eax]
    mov dword ptr [_script_p], ebx
    mov byte ptr [edx - 1], al
    cmp ebx, esi
    je scriplib_at_04b9
    {noimm8s} cmp edx, OFFSET FLAT:_script_p
    jne scriplib_at_046a
    {noimm8s} push OFFSET FLAT:_scriptfilename
    mov edi, dword ptr [_scriptline]
    push edi
    {noimm8s} push OFFSET FLAT:__nullarea + 17080
    call Error_
    add esp, 0xc
    jmp scriplib_at_046a
scriplib_at_04b9:
    mov byte ptr [edx], 0
scriplib_at_04bc:
    pop edi
    pop esi
    pop ecx
    pop ebx
    ret
    {disp8} lea eax, [eax]
DecodeToken_:
    push ebx
    push edx
    mov eax, dword ptr [_script_p]
    xor edx, edx
    mov dl, byte ptr [eax]
    cmp edx, 0x5b
    jne scriplib_at_053a
    inc eax
    mov dword ptr [_script_p], eax
    mov ebx, eax
scriplib_at_04dc:
    mov edx, dword ptr [_script_p]
    xor eax, eax
    mov al, byte ptr [edx]
    cmp eax, 0x5d
    je scriplib_at_050b
    cmp eax, 0xa
    jne scriplib_at_04fe
    push ebx
    {noimm8s} push OFFSET FLAT:__nullarea + 17120
    call Error_
    add esp, 8
scriplib_at_04fe:
    inc dword ptr [_script_p]
    call CheckParseOverflow_
    jmp scriplib_at_04dc
scriplib_at_050b:
    mov eax, ebx
    mov byte ptr [edx], 0
    call AddScriptSection_
    {noimm8s} mov edx, OFFSET FLAT:_script_p
scriplib_at_051a:
    mov eax, dword ptr [edx]
    xor ebx, ebx
    mov bl, byte ptr [eax]
    cmp ebx, 0xa
    {disp32} je scriplib_at_001f
    cmp eax, dword ptr [_scriptend_p]
    {disp32} jae scriplib_at_001f
    inc eax
    mov dword ptr [edx], eax
    jmp scriplib_at_051a
scriplib_at_053a:
    mov ebx, eax
scriplib_at_053c:
    mov edx, dword ptr [_script_p]
    xor eax, eax
    mov al, byte ptr [edx]
    cmp eax, 0x20
    jle scriplib_at_055e
    cmp eax, 0x3d
    je scriplib_at_055e
    inc edx
    mov dword ptr [_script_p], edx
    call CheckParseOverflow_
    jmp scriplib_at_053c
scriplib_at_055e:
    mov eax, dword ptr [_script_p]
    xor edx, edx
    mov dl, byte ptr [eax]
    cmp edx, 0x3d
    je scriplib_at_059d
    mov byte ptr [eax], 0
    {noimm8s} mov eax, 1
    call SkipWhiteSpace_
    mov eax, dword ptr [_script_p]
    mov al, byte ptr [eax]
    {noimm8s} and eax, 0xff
    cmp eax, 0x3d
    je scriplib_at_0598
    push ebx
    {noimm8s} push OFFSET FLAT:__nullarea + 17164
    call Error_
    add esp, 8
scriplib_at_0598:
    mov eax, dword ptr [_script_p]
scriplib_at_059d:
    mov byte ptr [eax], 0
    {noimm8s} mov eax, 1
    call SkipWhiteSpace_
    mov edx, dword ptr [_script_p]
    mov eax, ebx
    call AddScriptEntry_
    {noimm8s} mov edx, OFFSET FLAT:_script_p
scriplib_at_05bc:
    mov eax, dword ptr [edx]
    xor ebx, ebx
    mov bl, byte ptr [eax]
    cmp ebx, 0xa
    {disp32} je scriplib_at_001f
    cmp eax, dword ptr [_scriptend_p]
    {disp32} jae scriplib_at_001f
    inc eax
    mov dword ptr [edx], eax
    jmp scriplib_at_05bc
TokenAvailable_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    sub esp, 4
    mov ecx, eax
    mov eax, dword ptr [_script_p]
    mov edx, dword ptr [_scriptend_p]
    mov dword ptr [esp], eax
    cmp eax, edx
    jb scriplib_at_05ff
    xor eax, eax
    {disp32} jmp scriplib_at_0689
scriplib_at_05ff:
    mov eax, dword ptr [esp]
    mov al, byte ptr [eax]
    {noimm8s} and eax, 0xff
    cmp eax, 0x20
    jg scriplib_at_064c
    cmp eax, 0xa
    jne scriplib_at_0630
    test ecx, ecx
    jne scriplib_at_0630
    {noimm8s} push OFFSET FLAT:_scriptfilename
    mov ebx, dword ptr [_scriptline]
    push ebx
    {noimm8s} push OFFSET FLAT:__nullarea + 17200
    call Error_
    add esp, 0xc
scriplib_at_0630:
    mov esi, dword ptr [esp]
    inc esi
    mov edi, dword ptr [_scriptend_p]
    mov dword ptr [esp], esi
    cmp esi, edi
    jb scriplib_at_05ff
    xor eax, eax
    add esp, 4
    pop edi
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
scriplib_at_064c:
    cmp eax, 0x3b
    jne scriplib_at_0684
    mov edx, esp
scriplib_at_0653:
    mov eax, dword ptr [edx]
    xor ebx, ebx
    mov bl, byte ptr [eax]
    cmp ebx, 0xa
    je scriplib_at_0672
    cmp eax, dword ptr [_scriptend_p]
    jb scriplib_at_066d
    {noimm8s} mov eax, 1
    jmp scriplib_at_0674
scriplib_at_066d:
    inc eax
    mov dword ptr [edx], eax
    jmp scriplib_at_0653
scriplib_at_0672:
    xor eax, eax
scriplib_at_0674:
    cmp eax, 1
    jne scriplib_at_05ff
    xor eax, eax
    add esp, 4
    pop edi
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
scriplib_at_0684:
    {noimm8s} mov eax, 1
scriplib_at_0689:
    add esp, 4
    pop edi
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
    {load} mov eax, eax
NumberOfScriptSections_:
    push ebx
    push edx
    mov ebx, dword ptr [_script]
    mov eax, dword ptr [ebx + 8]
    xor edx, edx
    cmp eax, ebx
    je scriplib_at_06ad
scriplib_at_06a5:
    mov eax, dword ptr [eax + 8]
    inc edx
    cmp eax, ebx
    jne scriplib_at_06a5
scriplib_at_06ad:
    mov eax, edx
    mov dword ptr [_script], ebx
    pop edx
    pop ebx
    ret
ScriptSection_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    mov ecx, eax
    mov ebx, dword ptr [_script]
    mov edx, dword ptr [ebx + 8]
    xor eax, eax
    cmp edx, ebx
    je scriplib_at_06e0
    mov ebx, dword ptr [_script]
scriplib_at_06d4:
    cmp eax, ecx
    je scriplib_at_06e0
    mov edx, dword ptr [edx + 8]
    inc eax
    cmp edx, ebx
    jne scriplib_at_06d4
scriplib_at_06e0:
    mov esi, dword ptr [_script]
    cmp edx, esi
    jne scriplib_at_0710
    mov eax, dword ptr [esi + 8]
    xor ebx, ebx
    cmp eax, esi
    je scriplib_at_0701
    mov edi, dword ptr [_script]
scriplib_at_06f9:
    mov eax, dword ptr [eax + 8]
    inc ebx
    cmp eax, edi
    jne scriplib_at_06f9
scriplib_at_0701:
    push ecx
    push ebx
    {noimm8s} push OFFSET FLAT:__nullarea + 17236
    call Error_
    add esp, 0xc
scriplib_at_0710:
    mov eax, dword ptr [edx]
    pop edi
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
NumberOfScriptEntries_:
    push ebx
    push ecx
    push edx
    push esi
    mov esi, eax
    mov eax, dword ptr [_script]
    mov ebx, dword ptr [eax + 8]
    xor ecx, ecx
    cmp ebx, eax
    je scriplib_at_074a
scriplib_at_072c:
    mov eax, esi
    mov edx, dword ptr [ebx]
    call _stricmp_
    test eax, eax
    jne scriplib_at_073d
    mov edx, ebx
    jmp scriplib_at_074c
scriplib_at_073d:
    mov edx, dword ptr [_script]
    mov ebx, dword ptr [ebx + 8]
    cmp ebx, edx
    jne scriplib_at_072c
scriplib_at_074a:
    xor edx, edx
scriplib_at_074c:
    mov eax, edx
    test edx, edx
    je scriplib_at_0767
    mov edx, dword ptr [edx + 4]
    mov ebx, dword ptr [edx + 8]
    cmp ebx, edx
    je scriplib_at_0767
scriplib_at_075c:
    mov ebx, dword ptr [ebx + 8]
    mov esi, dword ptr [eax + 4]
    inc ecx
    cmp ebx, esi
    jne scriplib_at_075c
scriplib_at_0767:
    mov eax, ecx
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
    {load} mov eax, eax
ScriptEntry_:
    push ebx
    push ecx
    push esi
    push edi
    push ebp
    mov ebp, eax
    mov edi, edx
    mov esi, eax
    mov eax, dword ptr [_script]
    mov ebx, dword ptr [eax + 8]
    xor ecx, ecx
    cmp ebx, eax
    je scriplib_at_07a3
scriplib_at_0789:
    mov eax, esi
    mov edx, dword ptr [ebx]
    call _stricmp_
    test eax, eax
    je scriplib_at_07a5
    mov edx, dword ptr [_script]
    mov ebx, dword ptr [ebx + 8]
    cmp ebx, edx
    jne scriplib_at_0789
scriplib_at_07a3:
    xor ebx, ebx
scriplib_at_07a5:
    mov edx, dword ptr [ebx + 4]
    mov eax, ebx
    mov ebx, dword ptr [edx + 8]
    cmp ebx, edx
    je scriplib_at_07c0
scriplib_at_07b1:
    cmp ecx, edi
    je scriplib_at_07c0
    mov ebx, dword ptr [ebx + 8]
    mov esi, dword ptr [eax + 4]
    inc ecx
    cmp ebx, esi
    jne scriplib_at_07b1
scriplib_at_07c0:
    cmp ebx, dword ptr [eax + 4]
    jne scriplib_at_07f9
    mov eax, ebp
    call SectionExists_
    xor edx, edx
    mov ecx, eax
    test eax, eax
    je scriplib_at_07e9
    mov esi, dword ptr [eax + 4]
    mov eax, dword ptr [esi + 8]
    cmp eax, esi
    je scriplib_at_07e9
scriplib_at_07de:
    mov eax, dword ptr [eax + 8]
    mov esi, dword ptr [ecx + 4]
    inc edx
    cmp eax, esi
    jne scriplib_at_07de
scriplib_at_07e9:
    push edi
    push ebp
    push edx
    {noimm8s} push OFFSET FLAT:__nullarea + 17296
    call Error_
    add esp, 0x10
scriplib_at_07f9:
    mov eax, dword ptr [ebx]
scriplib_at_07fb:
    pop ebp
    pop edi
    pop esi
    pop ecx
    pop ebx
    ret
    {disp8} lea eax, [eax]
LoadScript_:
    push ebx
    push ecx
    push esi
    push edi
    push ebp
    mov esi, eax
    mov ebx, edx
    cmp dword ptr [_ScriptGrabbed], 1
    jne scriplib_at_081b
    call FreeScript_
scriplib_at_081b:
    {noimm8s} mov eax, 0x10
    {noimm8s} mov edi, 1
    {noimm8s} mov edx, OFFSET FLAT:_scriptbuffer
    {noimm8s} mov ebp, 1
    call _nmalloc_
    xor ecx, ecx
    mov dword ptr [_script], eax
    mov dword ptr [_currentsection], ecx
    mov dword ptr [eax + 0xc], eax
    mov dword ptr [_ScriptGrabbed], edi
    mov dword ptr [eax + 8], eax
    mov eax, esi
    {noimm8s} mov edi, OFFSET FLAT:_scriptfilename
    call LoadFile_
    mov edx, eax
    push edi
scriplib_at_085c:
    mov al, byte ptr [esi]
    mov byte ptr [edi], al
    cmp al, 0
    je scriplib_at_0874
    mov al, byte ptr [esi + 1]
    add esi, 2
    mov byte ptr [edi + 1], al
    add edi, 2
    cmp al, 0
    jne scriplib_at_085c
scriplib_at_0874:
    pop edi
    mov eax, dword ptr [_scriptbuffer]
    mov dword ptr [_scriptline], ebp
    mov dword ptr [_script_p], eax
    add eax, edx
    mov dword ptr [_tokenready], ecx
    mov dword ptr [_scriptend_p], eax
    xor edx, edx
    test ebx, ebx
    {disp32} jne scriplib_at_07fb
    mov ebx, ebp
scriplib_at_089e:
    test edx, edx
    {disp32} jne scriplib_at_07fb
    mov eax, ebx
    call TokenAvailable_
    test eax, eax
    jne scriplib_at_08b5
    mov edx, ebx
    jmp scriplib_at_089e
scriplib_at_08b5:
    mov eax, ebx
    call SkipWhiteSpace_
    call DecodeToken_
    jmp scriplib_at_089e
    nop
ReadScriptRaw_:
    push ebx
    push ecx
    push esi
    push edi
    push ebp
    mov ecx, eax
    mov ebp, edx
    cmp dword ptr [_ScriptGrabbed], 0
    jne scriplib_at_08e3
    {noimm8s} push OFFSET FLAT:__nullarea + 17368
    call Error_
    add esp, 4
scriplib_at_08e3:
    mov eax, dword ptr [_script]
    mov ebx, dword ptr [eax + 8]
    xor edi, edi
    cmp ebx, eax
    je scriplib_at_090f
scriplib_at_08f1:
    mov eax, ecx
    mov edx, dword ptr [ebx]
    call _stricmp_
    test eax, eax
    jne scriplib_at_0902
    mov eax, ebx
    jmp scriplib_at_0911
scriplib_at_0902:
    mov esi, dword ptr [_script]
    mov ebx, dword ptr [ebx + 8]
    cmp ebx, esi
    jne scriplib_at_08f1
scriplib_at_090f:
    xor eax, eax
scriplib_at_0911:
    test eax, eax
    je scriplib_at_0945
    mov esi, eax
    mov eax, dword ptr [eax + 4]
    mov ebx, dword ptr [eax + 8]
    mov ecx, ebp
    cmp ebx, eax
    je scriplib_at_093c
scriplib_at_0923:
    mov eax, ecx
    mov edx, dword ptr [ebx]
    call _stricmp_
    test eax, eax
    jne scriplib_at_0934
    mov eax, ebx
    jmp scriplib_at_093e
scriplib_at_0934:
    mov ebx, dword ptr [ebx + 8]
    cmp ebx, dword ptr [esi + 4]
    jne scriplib_at_0923
scriplib_at_093c:
    xor eax, eax
scriplib_at_093e:
    test eax, eax
    je scriplib_at_0945
    mov edi, dword ptr [eax + 4]
scriplib_at_0945:
    mov eax, edi
    pop ebp
    pop edi
    pop esi
    pop ecx
    pop ebx
    ret
    {disp8} lea eax, [eax]
ReadScriptString_:
    push esi
    push edi
    call ReadScriptRaw_
    mov edx, eax
    test eax, eax
    je scriplib_at_09c6
    mov esi, eax
    mov al, byte ptr [eax]
    {noimm8s} and eax, 0xff
    cmp eax, 0x22
    je scriplib_at_097a
    push 0x22
    {noimm8s} push OFFSET FLAT:__nullarea + 17416
    call Error_
    add esp, 8
scriplib_at_097a:
    mov eax, edx
    inc esi
    neg eax
    lea edi, [esi + eax]
scriplib_at_0982:
    xor eax, eax
    mov al, byte ptr [esi]
    cmp eax, 0x22
    je scriplib_at_09a4
    inc edi
    inc esi
    cmp edi, 0x50
    jle scriplib_at_0982
    push edx
    push 0x22
    {noimm8s} push OFFSET FLAT:__nullarea + 17448
    call Error_
    add esp, 0xc
    jmp scriplib_at_0982
scriplib_at_09a4:
    mov edi, ebx
    mov byte ptr [esi], 0
    lea esi, [edx + 1]
    push edi
scriplib_at_09ad:
    mov al, byte ptr [esi]
    mov byte ptr [edi], al
    cmp al, 0
    je scriplib_at_09c5
    mov al, byte ptr [esi + 1]
    add esi, 2
    mov byte ptr [edi + 1], al
    add edi, 2
    cmp al, 0
    jne scriplib_at_09ad
scriplib_at_09c5:
    pop edi
scriplib_at_09c6:
    pop edi
    pop esi
    ret
    {disp8} lea eax, [eax]
ReadScriptDoubleString_:
    push esi
    push edi
    push ebp
    mov edi, ebx
    mov ebp, ecx
    call ReadScriptRaw_
    mov ebx, eax
    test eax, eax
    {disp32} je scriplib_at_0aca
    mov edx, eax
    mov al, byte ptr [eax]
    {noimm8s} and eax, 0xff
    cmp eax, 0x22
    je scriplib_at_09ff
    push 0x22
    {noimm8s} push OFFSET FLAT:__nullarea + 17500
    call Error_
    add esp, 8
scriplib_at_09ff:
    mov esi, ebx
    inc edx
    neg esi
    add esi, edx
    {noimm8s} mov ecx, 0x22
scriplib_at_0a0b:
    xor eax, eax
    mov al, byte ptr [edx]
    cmp eax, 0x22
    je scriplib_at_0a2c
    inc esi
    inc edx
    cmp esi, 0x50
    jle scriplib_at_0a0b
    push ebx
    push ecx
    {noimm8s} push OFFSET FLAT:__nullarea + 17532
    call Error_
    add esp, 0xc
    jmp scriplib_at_0a0b
scriplib_at_0a2c:
    inc ebx
    mov esi, ebx
    mov byte ptr [edx], 0
    push edi
scriplib_at_0a33:
    mov al, byte ptr [esi]
    mov byte ptr [edi], al
    cmp al, 0
    je scriplib_at_0a4b
    mov al, byte ptr [esi + 1]
    add esi, 2
    mov byte ptr [edi + 1], al
    add edi, 2
    cmp al, 0
    jne scriplib_at_0a33
scriplib_at_0a4b:
    pop edi
    mov esi, ebx
    neg esi
    add esi, edx
    {noimm8s} mov edi, 0x22
scriplib_at_0a57:
    xor ecx, ecx
    mov cl, byte ptr [edx]
    lea eax, [edx + 1]
    cmp ecx, 0x22
    je scriplib_at_0a7c
    inc esi
    mov edx, eax
    cmp esi, 0x50
    jle scriplib_at_0a57
    push ebx
    push edi
    {noimm8s} push OFFSET FLAT:__nullarea + 17588
    call Error_
    add esp, 0xc
    jmp scriplib_at_0a57
scriplib_at_0a7c:
    mov esi, eax
    mov edx, eax
    neg esi
    mov ebx, eax
    add esi, eax
    mov edi, ecx
scriplib_at_0a88:
    xor eax, eax
    mov al, byte ptr [edx]
    cmp eax, 0x22
    je scriplib_at_0aa9
    inc esi
    inc edx
    cmp esi, 0x50
    jle scriplib_at_0a88
    push ebx
    push edi
    {noimm8s} push OFFSET FLAT:__nullarea + 17648
    call Error_
    add esp, 0xc
    jmp scriplib_at_0a88
scriplib_at_0aa9:
    mov esi, ebx
    mov edi, ebp
    mov byte ptr [edx], 0
    push edi
scriplib_at_0ab1:
    mov al, byte ptr [esi]
    mov byte ptr [edi], al
    cmp al, 0
    je scriplib_at_0ac9
    mov al, byte ptr [esi + 1]
    add esi, 2
    mov byte ptr [edi + 1], al
    add edi, 2
    cmp al, 0
    jne scriplib_at_0ab1
scriplib_at_0ac9:
    pop edi
scriplib_at_0aca:
    pop ebp
    pop edi
    pop esi
    ret
    {load} mov eax, eax
ReadScriptNumber_:
    push ecx
    call ReadScriptRaw_
    mov ecx, eax
    test eax, eax
    je scriplib_at_0b16
    xor edx, edx
    mov dl, byte ptr [eax]
    cmp edx, 0x7e
    jne scriplib_at_0aec
    {noimm8s} mov eax, 1
    pop ecx
    ret
scriplib_at_0aec:
    cmp edx, 0x30
    jne scriplib_at_0b07
    xor edx, edx
    mov dl, byte ptr [eax + 1]
    cmp edx, 0x78
    jne scriplib_at_0b07
    push ebx
    {noimm8s} push OFFSET FLAT:__nullarea + 17708
    add eax, 2
    push eax
    jmp scriplib_at_0b0e
scriplib_at_0b07:
    push ebx
    {noimm8s} push OFFSET FLAT:__nullarea + 17712
    push ecx
scriplib_at_0b0e:
    call sscanf_
    add esp, 0xc
scriplib_at_0b16:
    xor eax, eax
    pop ecx
    ret
    {load} mov eax, eax
OpenSaveScript_:
    push ebx
    push ecx
    push edx
    mov ebx, eax
    cmp dword ptr [_scriptsaveactive], 0
    je scriplib_at_0b37
    {noimm8s} push OFFSET FLAT:__nullarea + 17716
    call Error_
    add esp, 4
scriplib_at_0b37:
    {noimm8s} mov ecx, 1
    mov eax, ebx
    mov edx, ecx
    mov dword ptr [_scriptsaveactive], ecx
    call SafeOpenWrite_
    mov dword ptr [_scripthandle], eax
    pop edx
    pop ecx
    pop ebx
    ret
CloseSaveScript_:
    push ebx
    cmp dword ptr [_scriptsaveactive], 0
    je scriplib_at_0b70
    xor ebx, ebx
    mov eax, dword ptr [_scripthandle]
    mov dword ptr [_scriptsaveactive], ebx
    call SafeClose_
scriplib_at_0b70:
    pop ebx
    ret
    {load} mov eax, eax
SafeWriteString_:
    push ebx
    push ecx
    push esi
    push edi
    mov esi, eax
    mov edi, edx
    sub ecx, ecx
    dec ecx
    xor eax, eax
    repne scasb al, byte ptr es:[edi]
    not ecx
    dec ecx
    mov ebx, ecx
    mov eax, esi
    call SafeWrite_
    pop edi
    pop esi
    pop ecx
    pop ebx
    ret
WriteScriptComment_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    sub esp, 0xc
    mov esi, eax
    mov dl, 0x3b
    mov edi, esp
    xor ah, ah
    mov ebp, dword ptr [_scripthandle]
    mov byte ptr [esp + 1], ah
    mov byte ptr [esp], dl
    sub ecx, ecx
    dec ecx
    xor eax, eax
    repne scasb al, byte ptr es:[edi]
    not ecx
    dec ecx
    mov edx, esp
    mov ebx, ecx
    mov eax, ebp
    call SafeWrite_
    mov edi, esi
    mov ebp, dword ptr [_scripthandle]
    sub ecx, ecx
    dec ecx
    xor eax, eax
    repne scasb al, byte ptr es:[edi]
    not ecx
    dec ecx
    mov edx, esi
    mov ebx, ecx
    mov eax, ebp
    mov edi, esp
    call SafeWrite_
    mov dh, 0xa
    mov esi, dword ptr [_scripthandle]
    mov byte ptr [esp], dh
    sub ecx, ecx
    dec ecx
    xor eax, eax
    repne scasb al, byte ptr es:[edi]
    not ecx
    dec ecx
    mov edx, esp
    mov ebx, ecx
    mov eax, esi
    call SafeWrite_
    add esp, 0xc
    pop ebp
    pop edi
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
WriteScriptMultiComment_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    {noimm8s} sub esp, 0xd8
    lea eax, [esp + 0xf4]
    lea ebx, [esp + 0xd4]
    mov edx, dword ptr [esp + 0xf0]
    mov dword ptr [esp + 0xd4], eax
    mov eax, esp
    lea edi, [esp + 0xc8]
    call vsprintf_
    mov esi, dword ptr [_scripthandle]
    xor edx, edx
    xor ah, ah
    mov dword ptr [esp + 0xd4], edx
    mov dl, 0x3b
    mov byte ptr [esp + 0xc9], ah
    mov byte ptr [esp + 0xc8], dl
    sub ecx, ecx
    dec ecx
    xor eax, eax
    repne scasb al, byte ptr es:[edi]
    not ecx
    dec ecx
    lea edx, [esp + 0xc8]
    mov ebx, ecx
    mov eax, esi
    mov edi, esp
    call SafeWrite_
    mov edx, esp
    mov esi, dword ptr [_scripthandle]
    sub ecx, ecx
    dec ecx
    xor eax, eax
    repne scasb al, byte ptr es:[edi]
    not ecx
    dec ecx
    mov ebx, ecx
    mov eax, esi
    mov edi, esp
    call SafeWrite_
    sub ecx, ecx
    dec ecx
    xor eax, eax
    repne scasb al, byte ptr es:[edi]
    not ecx
    dec ecx
    xor eax, eax
    mov al, byte ptr [esp + ecx - 1]
    cmp eax, 0xa
    je scriplib_at_0ce4
    mov dh, 0xa
    lea edi, [esp + 0xc8]
    mov esi, dword ptr [_scripthandle]
    mov byte ptr [esp + 0xc8], dh
    sub ecx, ecx
    dec ecx
    xor eax, eax
    repne scasb al, byte ptr es:[edi]
    not ecx
    dec ecx
    lea edx, [esp + 0xc8]
    mov ebx, ecx
    mov eax, esi
    call SafeWrite_
scriplib_at_0ce4:
    {noimm8s} add esp, 0xd8
    pop edi
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
WriteScriptEOL_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    sub esp, 0xc
    mov dl, 0xa
    mov edi, esp
    xor ah, ah
    mov esi, dword ptr [_scripthandle]
    mov byte ptr [esp + 1], ah
    mov byte ptr [esp], dl
    sub ecx, ecx
    dec ecx
    xor eax, eax
    repne scasb al, byte ptr es:[edi]
    not ecx
    dec ecx
    mov edx, esp
    mov ebx, ecx
    mov eax, esi
    call SafeWrite_
    add esp, 0xc
    pop edi
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
    {disp8} lea eax, [eax]
WriteScriptSectionHeader_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    sub esp, 0xc
    mov esi, eax
    mov dl, 0x5b
    mov edi, esp
    xor ah, ah
    mov ebp, dword ptr [_scripthandle]
    mov byte ptr [esp + 1], ah
    mov byte ptr [esp], dl
    sub ecx, ecx
    dec ecx
    xor eax, eax
    repne scasb al, byte ptr es:[edi]
    not ecx
    dec ecx
    mov edx, esp
    mov ebx, ecx
    mov eax, ebp
    call SafeWrite_
    mov edi, esi
    mov ebp, dword ptr [_scripthandle]
    sub ecx, ecx
    dec ecx
    xor eax, eax
    repne scasb al, byte ptr es:[edi]
    not ecx
    dec ecx
    mov edx, esi
    mov ebx, ecx
    mov eax, ebp
    mov edi, esp
    call SafeWrite_
    mov dh, 0x5d
    mov esi, dword ptr [_scripthandle]
    mov byte ptr [esp], dh
    sub ecx, ecx
    dec ecx
    xor eax, eax
    repne scasb al, byte ptr es:[edi]
    not ecx
    dec ecx
    mov edx, esp
    mov ebx, ecx
    mov eax, esi
    mov edi, esp
    call SafeWrite_
    mov bl, 0xa
    mov edx, esp
    mov esi, dword ptr [_scripthandle]
    mov byte ptr [esp], bl
    sub ecx, ecx
    dec ecx
    xor eax, eax
    repne scasb al, byte ptr es:[edi]
    not ecx
    dec ecx
    mov ebx, ecx
    mov eax, esi
    call SafeWrite_
    add esp, 0xc
    pop ebp
    pop edi
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
    {load} mov eax, eax
WriteScript_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    mov edx, eax
    mov edi, eax
    mov esi, dword ptr [_scripthandle]
    sub ecx, ecx
    dec ecx
    xor eax, eax
    repne scasb al, byte ptr es:[edi]
    not ecx
    dec ecx
    mov ebx, ecx
    mov eax, esi
    call SafeWrite_
    pop edi
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
WriteScriptRaw_:
    push ebx
    push ecx
    push esi
    push edi
    push ebp
    sub esp, 0x10
    mov esi, eax
    mov ebp, edx
    mov edx, dword ptr [_scripthandle]
    xor ah, ah
    mov edi, esi
    mov byte ptr [esp + 1], ah
    mov dword ptr [esp + 0xc], edx
    sub ecx, ecx
    dec ecx
    xor eax, eax
    repne scasb al, byte ptr es:[edi]
    not ecx
    dec ecx
    mov eax, dword ptr [esp + 0xc]
    mov ebx, ecx
    mov edx, esi
    mov edi, esp
    call SafeWrite_
    mov dl, 0x20
    mov esi, dword ptr [_scripthandle]
    xor bh, bh
    mov byte ptr [esp], dl
    mov dh, 0x3d
    mov byte ptr [esp + 3], bh
    mov byte ptr [esp + 1], dh
    mov byte ptr [esp + 2], dl
    sub ecx, ecx
    dec ecx
    xor eax, eax
    repne scasb al, byte ptr es:[edi]
    not ecx
    dec ecx
    mov edx, esp
    mov ebx, ecx
    mov eax, esi
    call SafeWrite_
    mov edi, ebp
    mov esi, dword ptr [_scripthandle]
    sub ecx, ecx
    dec ecx
    xor eax, eax
    repne scasb al, byte ptr es:[edi]
    not ecx
    dec ecx
    mov edx, ebp
    mov ebx, ecx
    mov eax, esi
    mov edi, esp
    call SafeWrite_
    mov cl, 0xa
    mov edx, esp
    mov byte ptr [esp], cl
    xor ch, ch
    mov esi, dword ptr [_scripthandle]
    mov byte ptr [esp + 1], ch
    sub ecx, ecx
    dec ecx
    xor eax, eax
    repne scasb al, byte ptr es:[edi]
    not ecx
    dec ecx
    mov ebx, ecx
    mov eax, esi
    call SafeWrite_
    add esp, 0x10
    pop ebp
    pop edi
    pop esi
    pop ecx
    pop ebx
    ret
    {disp8} lea eax, [eax]
WriteScriptString_:
    push ebx
    push ecx
    push esi
    push edi
    sub esp, 0x5c
    mov ebx, eax
    mov ah, 0x22
    lea esi, [esp + 0x50]
    mov edi, esp
    xor cl, cl
    mov byte ptr [esp + 0x50], ah
    mov byte ptr [esp + 0x51], cl
    push edi
scriplib_at_0ec8:
    mov al, byte ptr [esi]
    mov byte ptr [edi], al
    cmp al, 0
    je scriplib_at_0ee0
    mov al, byte ptr [esi + 1]
    add esi, 2
    mov byte ptr [edi + 1], al
    add edi, 2
    cmp al, 0
    jne scriplib_at_0ec8
scriplib_at_0ee0:
    pop edi
    test edx, edx
    je scriplib_at_0f0b
    mov edi, esp
    mov esi, edx
    push edi
    {load} sub ecx, ecx
    dec ecx
    mov al, 0
    repne scasb al, byte ptr es:[edi]
    dec edi
scriplib_at_0ef2:
    mov al, byte ptr [esi]
    mov byte ptr [edi], al
    cmp al, 0
    je scriplib_at_0f0a
    mov al, byte ptr [esi + 1]
    add esi, 2
    mov byte ptr [edi + 1], al
    add edi, 2
    cmp al, 0
    jne scriplib_at_0ef2
scriplib_at_0f0a:
    pop edi
scriplib_at_0f0b:
    lea esi, [esp + 0x50]
    mov edi, esp
    mov edx, esp
    push edi
    {load} sub ecx, ecx
    dec ecx
    mov al, 0
    repne scasb al, byte ptr es:[edi]
    dec edi
scriplib_at_0f1c:
    mov al, byte ptr [esi]
    mov byte ptr [edi], al
    cmp al, 0
    je scriplib_at_0f34
    mov al, byte ptr [esi + 1]
    add esi, 2
    mov byte ptr [edi + 1], al
    add edi, 2
    cmp al, 0
    jne scriplib_at_0f1c
scriplib_at_0f34:
    pop edi
    mov eax, ebx
    call WriteScriptRaw_
    add esp, 0x5c
    pop edi
    pop esi
    pop ecx
    pop ebx
    ret
WriteScriptDoubleString_:
    push ecx
    push esi
    push edi
    push ebp
    sub esp, 0x5c
    mov ebp, eax
    mov ah, 0x22
    lea esi, [esp + 0x50]
    mov edi, esp
    xor cl, cl
    mov byte ptr [esp + 0x50], ah
    mov byte ptr [esp + 0x51], cl
    push edi
scriplib_at_0f60:
    mov al, byte ptr [esi]
    mov byte ptr [edi], al
    cmp al, 0
    je scriplib_at_0f78
    mov al, byte ptr [esi + 1]
    add esi, 2
    mov byte ptr [edi + 1], al
    add edi, 2
    cmp al, 0
    jne scriplib_at_0f60
scriplib_at_0f78:
    pop edi
    test edx, edx
    je scriplib_at_0fa3
    mov edi, esp
    mov esi, edx
    push edi
    {load} sub ecx, ecx
    dec ecx
    mov al, 0
    repne scasb al, byte ptr es:[edi]
    dec edi
scriplib_at_0f8a:
    mov al, byte ptr [esi]
    mov byte ptr [edi], al
    cmp al, 0
    je scriplib_at_0fa2
    mov al, byte ptr [esi + 1]
    add esi, 2
    mov byte ptr [edi + 1], al
    add edi, 2
    cmp al, 0
    jne scriplib_at_0f8a
scriplib_at_0fa2:
    pop edi
scriplib_at_0fa3:
    lea esi, [esp + 0x50]
    mov edi, esp
    push edi
    {load} sub ecx, ecx
    dec ecx
    mov al, 0
    repne scasb al, byte ptr es:[edi]
    dec edi
scriplib_at_0fb2:
    mov al, byte ptr [esi]
    mov byte ptr [edi], al
    cmp al, 0
    je scriplib_at_0fca
    mov al, byte ptr [esi + 1]
    add esi, 2
    mov byte ptr [edi + 1], al
    add edi, 2
    cmp al, 0
    jne scriplib_at_0fb2
scriplib_at_0fca:
    pop edi
    {noimm8s} mov esi, OFFSET FLAT:__nullarea + 17776
    mov edi, esp
    push edi
    {load} sub ecx, ecx
    dec ecx
    mov al, 0
    repne scasb al, byte ptr es:[edi]
    dec edi
scriplib_at_0fdb:
    mov al, byte ptr [esi]
    mov byte ptr [edi], al
    cmp al, 0
    je scriplib_at_0ff3
    mov al, byte ptr [esi + 1]
    add esi, 2
    mov byte ptr [edi + 1], al
    add edi, 2
    cmp al, 0
    jne scriplib_at_0fdb
scriplib_at_0ff3:
    pop edi
    lea esi, [esp + 0x50]
    mov edi, esp
    push edi
    {load} sub ecx, ecx
    dec ecx
    mov al, 0
    repne scasb al, byte ptr es:[edi]
    dec edi
scriplib_at_1003:
    mov al, byte ptr [esi]
    mov byte ptr [edi], al
    cmp al, 0
    je scriplib_at_101b
    mov al, byte ptr [esi + 1]
    add esi, 2
    mov byte ptr [edi + 1], al
    add edi, 2
    cmp al, 0
    jne scriplib_at_1003
scriplib_at_101b:
    pop edi
    test ebx, ebx
    je scriplib_at_1046
    mov edi, esp
    mov esi, ebx
    push edi
    {load} sub ecx, ecx
    dec ecx
    mov al, 0
    repne scasb al, byte ptr es:[edi]
    dec edi
scriplib_at_102d:
    mov al, byte ptr [esi]
    mov byte ptr [edi], al
    cmp al, 0
    je scriplib_at_1045
    mov al, byte ptr [esi + 1]
    add esi, 2
    mov byte ptr [edi + 1], al
    add edi, 2
    cmp al, 0
    jne scriplib_at_102d
scriplib_at_1045:
    pop edi
scriplib_at_1046:
    lea esi, [esp + 0x50]
    mov edi, esp
    mov edx, esp
    push edi
    {load} sub ecx, ecx
    dec ecx
    mov al, 0
    repne scasb al, byte ptr es:[edi]
    dec edi
scriplib_at_1057:
    mov al, byte ptr [esi]
    mov byte ptr [edi], al
    cmp al, 0
    je scriplib_at_106f
    mov al, byte ptr [esi + 1]
    add esi, 2
    mov byte ptr [edi + 1], al
    add edi, 2
    cmp al, 0
    jne scriplib_at_1057
scriplib_at_106f:
    pop edi
    mov eax, ebp
    call WriteScriptRaw_
    add esp, 0x5c
    pop ebp
    pop edi
    pop esi
    pop ecx
    ret
    nop
WriteScriptNumber_:
    push esi
    push edi
    push ebp
    sub esp, 0x68
    mov dword ptr [esp + 0x64], eax
    mov ebp, edx
    test ecx, ecx
    je scriplib_at_109f
    mov byte ptr [esp], 0x7e
    xor bh, bh
    mov byte ptr [esp + 1], bh
    {disp32} jmp scriplib_at_114f
scriplib_at_109f:
    test ebx, ebx
    je scriplib_at_111f
    mov ah, 0x30
    mov dl, 0x78
    lea esi, [esp + 0x50]
    mov edi, esp
    {noimm8s} mov ebx, 0x10
    mov byte ptr [esp + 0x51], dl
    xor dh, dh
    mov byte ptr [esp + 0x50], ah
    mov byte ptr [esp + 0x52], dh
    push edi
scriplib_at_10c1:
    mov al, byte ptr [esi]
    mov byte ptr [edi], al
    cmp al, 0
    je scriplib_at_10d9
    mov al, byte ptr [esi + 1]
    add esi, 2
    mov byte ptr [edi + 1], al
    add edi, 2
    cmp al, 0
    jne scriplib_at_10c1
scriplib_at_10d9:
    pop edi
    lea edx, [esp + 0x50]
    lea esi, [esp + 0x50]
    mov eax, ebp
    mov edi, esp
    call _ltoa_
    push edi
    {load} sub ecx, ecx
    dec ecx
    mov al, 0
    repne scasb al, byte ptr es:[edi]
    dec edi
scriplib_at_10f4:
    mov al, byte ptr [esi]
    mov byte ptr [edi], al
    cmp al, 0
    je scriplib_at_110c
    mov al, byte ptr [esi + 1]
    add esi, 2
    mov byte ptr [edi + 1], al
    add edi, 2
    cmp al, 0
    jne scriplib_at_10f4
scriplib_at_110c:
    pop edi
    mov edx, esp
    mov eax, dword ptr [esp + 0x64]
    call WriteScriptRaw_
    add esp, 0x68
    pop ebp
    pop edi
    pop esi
    ret
scriplib_at_111f:
    {noimm8s} mov ebx, 0xa
    lea edx, [esp + 0x50]
    lea esi, [esp + 0x50]
    mov eax, ebp
    mov edi, esp
    call _ltoa_
    push edi
scriplib_at_1136:
    mov al, byte ptr [esi]
    mov byte ptr [edi], al
    cmp al, 0
    je scriplib_at_114e
    mov al, byte ptr [esi + 1]
    add esi, 2
    mov byte ptr [edi + 1], al
    add edi, 2
    cmp al, 0
    jne scriplib_at_1136
scriplib_at_114e:
    pop edi
scriplib_at_114f:
    mov edx, esp
    mov eax, dword ptr [esp + 0x64]
    call WriteScriptRaw_
    add esp, 0x68
    pop ebp
    pop edi
    pop esi
    ret
    {disp8} lea eax, [eax]
GetSpecificToken_:
    push ebx
    push edx
    mov ebx, eax
scriplib_at_1168:
    {noimm8s} mov eax, 1
    xor edx, edx
    call GetToken_
    {noimm8s} mov eax, OFFSET FLAT:_token
    mov edx, ebx
    call strcmp_
    test eax, eax
    jne scriplib_at_1168
    pop edx
    pop ebx
    ret
    nop
GetInteger_:
    push ebx
    mov ebx, eax
    mov eax, edx
    xor edx, edx
    call GetToken_
    {noimm8s} mov eax, OFFSET FLAT:_token
    call atoi_
    mov dword ptr [ebx], eax
    pop ebx
    ret
    {load} mov eax, eax
GetDouble_:
    push ebx
    mov ebx, eax
    mov eax, edx
    xor edx, edx
    call GetToken_
    {noimm8s} mov eax, OFFSET FLAT:_token
    xor edx, edx
    call strtod_
    fstp qword ptr [ebx]
    pop ebx
    ret
CountLinesInFile_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    {noimm8s} mov edx, 1
    mov eax, dword ptr [_scriptbuffer]
    xor ebx, ebx
    mov dword ptr [_script_p], eax
    mov dword ptr [_scriptline], edx
    mov dword ptr [_tokenready], ebx
    mov ecx, edx
scriplib_at_11e4:
    mov eax, ecx
    call TokenAvailable_
    test eax, eax
    je scriplib_at_11fb
    mov edx, ecx
    mov eax, ecx
    call GetToken_
    inc ebx
    jmp scriplib_at_11e4
scriplib_at_11fb:
    {noimm8s} mov esi, 1
    mov eax, dword ptr [_scriptbuffer]
    xor edi, edi
    mov dword ptr [_script_p], eax
    mov dword ptr [_scriptline], esi
    mov dword ptr [_tokenready], edi
    mov eax, ebx
    pop edi
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
ps_module_end:
