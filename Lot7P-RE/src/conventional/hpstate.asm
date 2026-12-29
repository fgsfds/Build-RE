.386
.model flat

; The anchor and head share a slot. The last free block is the
; sentinel's previous pointer in the heap record.
.data
public _lot7p_dos_limit
public _lot7p_heap_block_head, _lot7p_heap_anchor, _lot7p_heap_tail
public _lot7p_heap, _lot7p_heap_last_free_block
public _lot7p_program_break, _lot7p_stack_top, _lot7p_dos_extender_kind
public _lot7p_heap_grow_size

_lot7p_dos_limit dd 100h
_lot7p_heap_anchor label dword
_lot7p_heap_block_head dd 0
_lot7p_heap_tail dd 0
_lot7p_heap label byte
    dd 0, 0
    dd offset sentinel
    dd 0, 0ffffffffh, 0, 0
sentinel dd 0
_lot7p_heap_last_free_block dd offset sentinel
    dd offset sentinel
_lot7p_program_break dd 0
_lot7p_stack_top dd 0
_lot7p_dos_extender_kind db 0
    db 3 dup (0)
_lot7p_heap_grow_size dd 16

.data?
public _lot7p_heap_clean, _lot7p_errno_value
_lot7p_heap_clean db ?
    db 3 dup (?)
_lot7p_errno_value dd ?
end
