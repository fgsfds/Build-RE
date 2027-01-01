; Only GF1PATCH still exchanges two stack slots in Watcom 10.5.
; Neither block is callable. The exact linker selects the second
; group only after checking the first against the compiler object.
        .386
        .model flat
        .code

; Loading a patch keeps the layer limit while advancing the waveform
; cursor. The cursor is reset on each non-duplicate layer.
patch_slots macro layer_limit, wave_cursor
        mov     [ebp+layer_limit],edx
        mov     [ebp+wave_cursor],eax
        mov     edx,[ebp+wave_cursor]
        mov     edx,[ebp+wave_cursor]
        mov     eax,[ebp+wave_cursor]
        mov     eax,[ebp+wave_cursor]
        mov     edx,[ebp+wave_cursor]
        mov     eax,[ebp+wave_cursor]
        mov     edx,[ebp+wave_cursor]
        mov     edx,[ebp+wave_cursor]
        mov     eax,[ebp+wave_cursor]
        mov     eax,[ebp+wave_cursor]
        mov     eax,[ebp+wave_cursor]
        mov     [ebp+wave_cursor],eax
        mov     edx,[ebp+layer_limit]
endm

        public patch_compiled, patch_original
patch_compiled:
        patch_slots -3ch, -34h
        .errnz  $ - patch_compiled - 15 * 3
patch_original:
        patch_slots -34h, -3ch
        .errnz  $ - patch_original - 15 * 3
        end
