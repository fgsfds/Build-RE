; Link-only renderer storage for the front-end trial. Types and lengths
; follow rndhost.c. No initialized bytes or instructions live here.
.386P

; Establish segment order before WLINK extracts the GRAPH library.
graph_text SEGMENT BYTE PUBLIC USE32 'CODE'
graph_text ENDS

RASTER_BSS SEGMENT DWORD PUBLIC USE32 'BSS'
public _asm1
_asm1 dd ?
public _asm2
_asm2 dd ?
public _asm3
_asm3 dd ?
public _asm4
_asm4 dd ?
public _ebpbak
_ebpbak dd ?
public _espbak
_espbak dd ?
public _fpuasm
_fpuasm dd ?
public _globalx3
_globalx3 dd ?
public _globaly3
_globaly3 dd ?
public _reciptable
_reciptable dd 2048 dup (?)
public _ylookup
_ylookup dd 1201 dup (?)
public _vplce
_vplce dd 4 dup (?)
public _vince
_vince dd 4 dup (?)
public _bufplce
_bufplce dd 4 dup (?)
public _palookupoffse
_palookupoffse dd 4 dup (?)
RASTER_BSS ENDS
DGROUP GROUP RASTER_BSS
END
