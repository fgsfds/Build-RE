; A new contribution keeps these publics within WASM's offset limit.
; Some profiles reach the first sector by stepping past the palette.
.386
.model flat
.data?
public _sqrtable, _tilesizy, _sintable, _radarang
_sqrtable dw 4096 dup (?)
_tilesizy dw 4096 dup (?)
_sintable dw 2048 dup (?)
_radarang dw 1280 dup (?)
public _palette, _sector
_palette db 768 dup (?)
_sector db 1024 * 40 dup (?)
end
