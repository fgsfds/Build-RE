; The DOS assembler stores these public offsets in 16 bits. Start a
; new contribution after the large sprite array so each offset fits.
; Both wall bases address the same records after 2,048 sine words.
.386
.model flat
.data?
public _activation_sectors, _walls_and_sine, _activation_walls
_activation_sectors db 1024 * 40 dup (?)
_walls_and_sine dw 2048 dup (?)
_activation_walls db 8192 * 32 dup (?)
end
