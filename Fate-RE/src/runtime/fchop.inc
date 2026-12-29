; Shared by flat NASM, the menu OMF build and the startup WASM archive.
__CHP:
    push eax
    wait
    fnstcw [esp]
    wait
    push dword ptr [esp]
    mov byte ptr [esp+1],1fh
    fldcw [esp]
    frndint
    fldcw [esp+4]
    wait
    lea esp,[esp+8]
    ret
