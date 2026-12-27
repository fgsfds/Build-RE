.386
.model flat

; The four readers use the same EOF slot, 128 ASCII entries and 128
; unclassified high bytes as the game. Keep the data free of addresses.
class_run macro amount, bits_
    db amount dup (bits_)
endm
.data
public _lot7p_character_class, _lot7p_console_lookahead
public _lot7p_default_stream_translation
_lot7p_character_class label byte
include ctype.inc
    db 3 dup (0)
_lot7p_console_lookahead dd 0
_lot7p_default_stream_translation dd 100h

.data?
public _lot7p_stream_list
_lot7p_stream_list dd ?
end
