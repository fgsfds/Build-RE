    db 0                        ; EOF
    class_run 9, 1              ; NUL through HT - 1
    class_run 5, 3              ; HT through CR
    class_run 18, 1             ; SO through US
    db 0ah                      ; space
    class_run 15, 0ch
    class_run 10, 38h           ; 0 through 9
    class_run 7, 0ch
    class_run 6, 58h            ; A through F
    class_run 20, 48h           ; G through Z
    class_run 6, 0ch
    class_run 6, 098h           ; a through f
    class_run 20, 088h          ; g through z
    class_run 4, 0ch
    db 1                        ; DEL

; Character classification for bytes 080h through 0ffh.
    class_run 128, 0
