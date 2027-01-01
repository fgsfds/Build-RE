; GF1NOTE and GF1PATCH use different stack slots in Watcom 10.5.
; Each pair contains complete instructions in procedure order. Neither
; block is callable. The exact linker selects the second block of each
; pair only after checking the first against the compiler object.
        .386
        .model flat
        .code

; Note-on walks the layers and keeps a byte index into voices[].
; Both locals start at zero and advance independently on each iteration.
note_slots macro layer_num, voice_index
        mov     [ebp+layer_num],edi
        mov     [ebp+voice_index],edi
        mov     eax,[ebp+voice_index]
        mov     edx,[ebp+voice_index]
        mov     ecx,[ebp+voice_index]
        mov     esi,[ebp+layer_num]
        mov     [ebp+voice_index],ecx
        mov     [ebp+layer_num],esi
endm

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

        public note_compiled, note_original, patch_compiled, patch_original
note_compiled:
        note_slots -3ch, -1ch
        .errnz  $ - note_compiled - 8 * 3
note_original:
        note_slots -1ch, -3ch
        .errnz  $ - note_original - 8 * 3
patch_compiled:
        patch_slots -3ch, -34h
        .errnz  $ - patch_compiled - 15 * 3
patch_original:
        patch_slots -34h, -3ch
        .errnz  $ - patch_original - 15 * 3
        end
