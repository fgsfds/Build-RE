; Export the original public labels within a single uninitialized RGBStorage.
.386
; WASM 10.0 stores only the low word of a public offset in PUBDEF.
; Let WLINK order the adjacent storage instead of truncating a 256 KiB offset.
RGB_CUBE segment dword public use32 'BSS'
public _RGB_Lookup
_RGB_Lookup   db 64 * 64 * 64 dup (?)
RGB_CUBE ends

RGB_TABLES segment dword public use32 'BSS'
public _RGB_EGATable, _WeightBlue, _WeightGreen, _WeightRed
_RGB_EGATable db 16 dup (?)
_WeightBlue   dd 256 dup (?)
_WeightGreen  dd 256 dup (?)
_WeightRed    dd 256 dup (?)
RGB_TABLES ends
DGROUP group RGB_CUBE, RGB_TABLES
end
