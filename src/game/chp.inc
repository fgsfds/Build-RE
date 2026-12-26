; __CHP truncates ST(0) toward zero and restores the caller's control word.
; The early runtime waits on both control-word loads.
__CHP:
    push eax
    wait
    fnstcw [esp]
    wait
    push dword ptr [esp]
    mov byte ptr [esp + 1], 01fh
    wait
    fldcw [esp]
    frndint
    wait
    fldcw [esp + 4]
    wait
    lea esp, [esp + 8]
    ret
