; Retained declarations from Rational Systems' 1992 bimodal serial example.
; See docs/SERIAL-BIMODAL-DEFAULTS.md for source attribution and transfer limits.
bits 32
org CODE_ORG
COM1 equ 1
IRQ4_VECTOR equ 8 + 4
COM1_BASE equ 03f8h
_com_id:   db COM1
_com_int:  db IRQ4_VECTOR
_com_port: dw COM1_BASE
