# Reconstructed save.c module; original Watcom register calling convention.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
savegame_:
    push ebx
    push ecx
    push edx
    sub esp, 0x50
    test ax, ax
    jl save_at_0011
    cwde
    cmp eax, 0xa
    jl save_at_0018
save_at_0011:
    xor eax, eax
    {disp32} jmp save_at_020f
save_at_0018:
    push eax
    {noimm8s} push OFFSET FLAT:__nullarea + 1344
    lea eax, [esp + 8]
    push eax
    call sprintf_
    add esp, 0xc
    {noimm8s} push 0x80
    {noimm8s} push 0x261
    lea eax, [esp + 8]
    push eax
    call open_
    mov ecx, eax
    add esp, 0xc
    cmp eax, -1
    je save_at_0011
    {noimm8s} mov ebx, 2
    {noimm8s} mov edx, OFFSET FLAT:_numsectors
    call write_
    movsx edx, word ptr [_numsectors]
    mov ebx, edx
    shl ebx, 3
    add ebx, edx
    shl ebx, 2
    mov eax, ecx
    add ebx, edx
    {noimm8s} mov edx, OFFSET FLAT:_sector
    call write_
    {noimm8s} mov ebx, 2
    {noimm8s} mov edx, OFFSET FLAT:_numwalls
    mov eax, ecx
    call write_
    {noimm8s} mov edx, OFFSET FLAT:_wall
    movsx ebx, word ptr [_numwalls]
    mov eax, ecx
    shl ebx, 5
    call write_
    {noimm8s} mov ebx, 0x2b000
    {noimm8s} mov edx, OFFSET FLAT:_sprite
    mov eax, ecx
    call write_
    {noimm8s} mov ebx, 0x802
    {noimm8s} mov edx, OFFSET FLAT:_headspritesect
    mov eax, ecx
    call write_
    {noimm8s} mov ebx, 0x2000
    {noimm8s} mov edx, OFFSET FLAT:_prevspritesect
    mov eax, ecx
    call write_
    {noimm8s} mov ebx, 0x2000
    {noimm8s} mov edx, OFFSET FLAT:_nextspritesect
    mov eax, ecx
    call write_
    {noimm8s} mov ebx, 0x802
    {noimm8s} mov edx, OFFSET FLAT:_headspritestat
    mov eax, ecx
    call write_
    {noimm8s} mov ebx, 0x2000
    {noimm8s} mov edx, OFFSET FLAT:_prevspritestat
    mov eax, ecx
    call write_
    {noimm8s} mov ebx, 0x2000
    {noimm8s} mov edx, OFFSET FLAT:_nextspritestat
    mov eax, ecx
    call write_
    {noimm8s} mov ebx, 0xc80
    {noimm8s} mov edx, OFFSET FLAT:_startumost
    mov eax, ecx
    call write_
    {noimm8s} mov ebx, 0xc80
    {noimm8s} mov edx, OFFSET FLAT:_startdmost
    mov eax, ecx
    call write_
    {noimm8s} mov ebx, 2
    {noimm8s} mov edx, OFFSET FLAT:_brightness
    mov eax, ecx
    call write_
    {noimm8s} mov ebx, 4
    {noimm8s} mov edx, OFFSET FLAT:_visibility
    mov eax, ecx
    call write_
    {noimm8s} mov ebx, 1
    {noimm8s} mov edx, OFFSET FLAT:_parallaxtype
    mov eax, ecx
    call write_
    {noimm8s} mov ebx, 4
    {noimm8s} mov edx, OFFSET FLAT:_parallaxyoffs
    mov eax, ecx
    call write_
    {noimm8s} mov ebx, 0x200
    {noimm8s} mov edx, OFFSET FLAT:_pskyoff
    mov eax, ecx
    call write_
    {noimm8s} mov ebx, 2
    {noimm8s} mov edx, OFFSET FLAT:_pskybits
    mov eax, ecx
    call write_
    {noimm8s} mov ebx, 2
    {noimm8s} mov edx, OFFSET FLAT:_inita
    mov eax, ecx
    call write_
    {noimm8s} mov ebx, 2
    {noimm8s} mov edx, OFFSET FLAT:_initsect
    mov eax, ecx
    call write_
    {noimm8s} mov ebx, 4
    {noimm8s} mov edx, OFFSET FLAT:_initx
    mov eax, ecx
    call write_
    {noimm8s} mov ebx, 4
    {noimm8s} mov edx, OFFSET FLAT:_inity
    mov eax, ecx
    call write_
    {noimm8s} mov ebx, 4
    {noimm8s} mov edx, OFFSET FLAT:_initz
    mov eax, ecx
    call write_
    {noimm8s} mov ebx, 2
    {noimm8s} mov edx, OFFSET FLAT:_levelnum
    mov eax, ecx
    call write_
    mov eax, ecx
save_at_0205:
    call close_
    {noimm8s} mov eax, 1
save_at_020f:
    add esp, 0x50
    pop edx
    pop ecx
    pop ebx
    ret
loadgame_:
    push ebx
    push ecx
    push edx
    sub esp, 0x50
    test ax, ax
    jl save_at_0227
    cwde
    cmp eax, 0xa
    jl save_at_022b
save_at_0227:
    xor eax, eax
    jmp save_at_020f
save_at_022b:
    push eax
    {noimm8s} push OFFSET FLAT:__nullarea + 1344
    lea eax, [esp + 8]
    push eax
    call sprintf_
    add esp, 0xc
    {noimm8s} push 0x100
    {noimm8s} push 0x202
    lea eax, [esp + 8]
    push eax
    call open_
    mov ecx, eax
    add esp, 0xc
    cmp eax, -1
    je save_at_0227
    {noimm8s} mov ebx, 2
    {noimm8s} mov edx, OFFSET FLAT:_numsectors
    call read_
    movsx edx, word ptr [_numsectors]
    mov ebx, edx
    shl ebx, 3
    add ebx, edx
    shl ebx, 2
    mov eax, ecx
    add ebx, edx
    {noimm8s} mov edx, OFFSET FLAT:_sector
    call read_
    {noimm8s} mov ebx, 2
    {noimm8s} mov edx, OFFSET FLAT:_numwalls
    mov eax, ecx
    call read_
    {noimm8s} mov edx, OFFSET FLAT:_wall
    movsx ebx, word ptr [_numwalls]
    mov eax, ecx
    shl ebx, 5
    call read_
    {noimm8s} mov ebx, 0x2b000
    {noimm8s} mov edx, OFFSET FLAT:_sprite
    mov eax, ecx
    call read_
    {noimm8s} mov ebx, 0x802
    {noimm8s} mov edx, OFFSET FLAT:_headspritesect
    mov eax, ecx
    call read_
    {noimm8s} mov ebx, 0x2000
    {noimm8s} mov edx, OFFSET FLAT:_prevspritesect
    mov eax, ecx
    call read_
    {noimm8s} mov ebx, 0x2000
    {noimm8s} mov edx, OFFSET FLAT:_nextspritesect
    mov eax, ecx
    call read_
    {noimm8s} mov ebx, 0x802
    {noimm8s} mov edx, OFFSET FLAT:_headspritestat
    mov eax, ecx
    call read_
    {noimm8s} mov ebx, 0x2000
    {noimm8s} mov edx, OFFSET FLAT:_prevspritestat
    mov eax, ecx
    call read_
    {noimm8s} mov ebx, 0x2000
    {noimm8s} mov edx, OFFSET FLAT:_nextspritestat
    mov eax, ecx
    call read_
    {noimm8s} mov ebx, 0xc80
    {noimm8s} mov edx, OFFSET FLAT:_startumost
    mov eax, ecx
    call read_
    {noimm8s} mov ebx, 0xc80
    {noimm8s} mov edx, OFFSET FLAT:_startdmost
    mov eax, ecx
    call read_
    {noimm8s} mov ebx, 2
    {noimm8s} mov edx, OFFSET FLAT:_brightness
    mov eax, ecx
    call read_
    {noimm8s} mov ebx, 4
    {noimm8s} mov edx, OFFSET FLAT:_visibility
    mov eax, ecx
    call read_
    {noimm8s} mov ebx, 1
    {noimm8s} mov edx, OFFSET FLAT:_parallaxtype
    mov eax, ecx
    call read_
    {noimm8s} mov ebx, 4
    {noimm8s} mov edx, OFFSET FLAT:_parallaxyoffs
    mov eax, ecx
    call read_
    {noimm8s} mov ebx, 0x200
    {noimm8s} mov edx, OFFSET FLAT:_pskyoff
    mov eax, ecx
    call read_
    {noimm8s} mov ebx, 2
    {noimm8s} mov edx, OFFSET FLAT:_pskybits
    mov eax, ecx
    call read_
    {noimm8s} mov ebx, 2
    {noimm8s} mov edx, OFFSET FLAT:_inita
    mov eax, ecx
    call read_
    {noimm8s} mov ebx, 2
    {noimm8s} mov edx, OFFSET FLAT:_initsect
    mov eax, ecx
    call read_
    {noimm8s} mov ebx, 4
    {noimm8s} mov edx, OFFSET FLAT:_initx
    mov eax, ecx
    call read_
    {noimm8s} mov ebx, 4
    {noimm8s} mov edx, OFFSET FLAT:_inity
    mov eax, ecx
    call read_
    {noimm8s} mov ebx, 4
    {noimm8s} mov edx, OFFSET FLAT:_initz
    mov eax, ecx
    call read_
    {noimm8s} mov ebx, 2
    {noimm8s} mov edx, OFFSET FLAT:_levelnum
    mov eax, ecx
    call read_
    xor edx, edx
    mov eax, ecx
    mov dword ptr [_lPlayerXVel], edx
    mov dword ptr [_lPlayerYVel], edx
    mov dword ptr [_nPlayerDAng], edx
    {disp32} jmp save_at_0205
savecompare_:
    {noimm8s} mov eax, 1
    ret
ps_module_end:
