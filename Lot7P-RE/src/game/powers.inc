; Return the address of the high-word-first decimal power table in EDI, retaining the caller return address.
lot7p_get_powers_:
    call capture_powers
    dd 0, 0
    dd 00h, 01h                  ; 10^0
    dd 00h, 0ah                  ; 10^1
    dd 00h, 064h                 ; 10^2
    dd 00h, 03e8h                ; 10^3
    dd 00h, 02710h               ; 10^4
    dd 00h, 0186a0h              ; 10^5
    dd 00h, 0f4240h              ; 10^6
    dd 00h, 0989680h             ; 10^7
    dd 00h, 05f5e100h            ; 10^8
    dd 00h, 03b9aca00h           ; 10^9
    dd 02h, 0540be400h           ; 10^10
    dd 017h, 04876e800h          ; 10^11
    dd 0e8h, 0d4a51000h          ; 10^12
    dd 0918h, 04e72a000h         ; 10^13
    dd 05af3h, 0107a4000h        ; 10^14
    dd 038d7eh, 0a4c68000h       ; 10^15
    dd 02386f2h, 06fc10000h      ; 10^16
    dd 01634578h, 05d8a0000h     ; 10^17
    dd 0de0b6b3h, 0a7640000h     ; 10^18
    dd 08ac72304h, 089e80000h    ; 10^19
    dd 0ffffffffh, 0ffffffffh
capture_powers:
    pop edi
    ret
