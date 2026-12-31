; Keep both public offsets within the assembler's 16-bit range.
; The sprite array ends the preceding storage contribution.
.386
.model flat
.data?
public _sector, _wall
_sector db 1024 * 40 dup (?)
_wall db 8192 * 32 dup (?)
end
