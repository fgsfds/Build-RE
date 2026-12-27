; MemCheck protected-mode exceptions, stack marks and frame tracing.
; The C callbacks use Watcom register, cdecl and Pascal entry conventions.
; Addresses of data, callbacks and saved exception continuations are OMF
; operands. All relative branches within this module use local labels.
bits 32
segment _TEXT public align=1 use32 class=CODE

extern mc_vector_table_
extern mc_report_reset_error_
extern mc_get_last_operation_
extern MC_ENTER
extern mc_leave_
extern mc_end_exception_
extern mc_begin_exception_
extern mc_report_get_error_
extern mc_report_set_error_

extern _mc_exception_handler
extern _mc_exception_frame
extern _mc_registers
extern _mc_fault_cs
extern _mc_fault_ip
extern _mc_align_frames
extern _mc_saved_ds
extern _mc_saved_ss
extern _mc_initial_sp
extern _mc_stack_danger
extern _mc_danger_bytes
extern _mc_walk_es
extern _mc_walk_callback

global _mc_selector_limit
global mc_restore_vectors_
global mc_resume_exception_
global mc_dpmi_exception_
global mc_install_vectors_
global mc_save_segments_
global mc_current_stack_
global MC_STACK_BOUNDARY
global MC_STACK_OVERLAP
global mc_fill_stack_
global mc_scan_stack_
global mc_post_start_
global mc_call_opcode_
global mc_walk_frames_

; The original uses the register-destination encoding even for two
; registers. NASM normally selects the other direction. Encode just
; that form from the mnemonic and two equally sized register operands.
%macro registers 9
    %assign width %1
    %assign idx 0
    %rep 8
        %assign id_%2 idx
        %assign width_%2 width
        %assign idx idx + 1
        %rotate 1
    %endrep
%endmacro
registers 32, eax, ecx, edx, ebx, esp, ebp, esi, edi
registers 16, ax, cx, dx, bx, sp, bp, si, di
registers  8, al, cl, dl, bl, ah, ch, dh, bh

%assign op_mov 0x8a
%assign op_sub 0x2a
%assign op_or  0x0a
%assign op_xor 0x32
%assign op_cmp 0x3a
%macro reg 3
    %if width_%2 != width_%3
        %error register width mismatch
    %endif
    %if width_%2 = 16
        db 0x66
    %endif
    db op_%1 + (width_%2 != 8)
    db 0xc0 | (id_%2 << 3) | id_%3
%endmacro

; Offsets in the 32-byte DPMI saved frame, followed by the snapshot
; read by mc_selector_description. The table entries are seven bytes.
frame_ip    equ _mc_exception_frame + 12
frame_cs    equ _mc_exception_frame + 16
frame_sp    equ _mc_exception_frame + 24
frame_ss    equ _mc_exception_frame + 28
stack_mark  equ 0x4d433335

    db 0                        ; align first entry to a word

; cdecl selector argument. LSL sets ZF when the selector is accessible.
_mc_selector_limit:
    push ebp
    reg mov, ebp, esp
    push edx
    mov edx, dword [ebp + 8]
    lsl eax, edx
    je short .done
    mov eax, 0xfffffffe
.done:
    pop edx
    pop ebp
    ret

; Each entry holds a vector, a selector and a 32-bit offset. FF ends the list.
mc_restore_vectors_:
    pushad
    call mc_vector_table_
    reg mov, esi, eax
.next:
    lodsb
    cmp al, 0xff
    je short .done
    reg mov, bl, al
    lodsw
    reg mov, cx, ax
    lodsd
    reg mov, edx, eax
    mov ax, 0x203
    int 0x31
    jae short .next
    call mc_report_reset_error_
    jmp short .next
.done:
    popad
    ret

begin_callback:
    push es
    pushad
    call mc_get_last_operation_
    reg xor, ah, ah
    push eax
    call MC_ENTER
    mov ax, word [frame_cs]
    mov word [_mc_fault_cs], ax
    mov eax, dword [frame_ip]
    mov dword [_mc_fault_ip], eax
    popad
    pop es
    ret

end_callback:
    push es
    pushad
    call mc_leave_
    mov word [_mc_fault_cs], 0
    popad
    pop es
    ret

; DPMI returns here after the saved frame has been redirected. Save
; the fault registers before the optional user handler runs.
mc_resume_exception_:
    pushad
    push es
    push eax
    mov dword [_mc_registers +  0], eax
    mov dword [_mc_registers +  4], ebx
    mov dword [_mc_registers +  8], ecx
    mov dword [_mc_registers + 12], edx
    mov dword [_mc_registers + 16], esi
    mov dword [_mc_registers + 20], edi
    mov dword [_mc_registers + 24], ebp
    mov ax, word [frame_cs]
    mov word [_mc_registers + 32], ax
    mov ax, word [frame_ss]
    mov word [_mc_registers + 42], ax
    mov eax, dword [frame_sp]
    mov dword [_mc_registers + 28], eax
    o16 mov word [_mc_registers + 34], ds
    o16 mov word [_mc_registers + 36], es
    o16 mov word [_mc_registers + 38], fs
    o16 mov word [_mc_registers + 40], gs
    pushfd
    pop eax
    mov dword [_mc_registers + 44], eax
    pop eax
    cmp dword [_mc_exception_handler], 0
    je short .resume
    mov eax, dword [frame_ip]
    push eax
    push ebp
    reg mov, ebp, esp
    call begin_callback
    call dword [_mc_exception_handler]
    call end_callback
    pop ebp
    add esp, 4
.resume:
    call mc_end_exception_
    pop es
    popad
    jmp dword [frame_ip]

; Restore the old vectors first. Nested exceptions return immediately.
; For the first fault, redirect CS:EIP in the host frame to the callback.
mc_dpmi_exception_:
    call mc_restore_vectors_
    pushad
    push es
    call mc_begin_exception_
    reg or, ax, ax
    pop es
    popad
    je short .first
    retf
.first:
    push ebp
    reg mov, ebp, esp
    push ds
    push es
    pushad
    lea edi, [_mc_exception_frame]
    push ds
    pop es
    push ss
    pop ds
    lea esi, [ebp + 4]
    mov ecx, 0x10
    db 0xf3                     ; REP precedes the operand-size prefix
    movsw
    mov di, cs
    mov word [ebp + 0x14], di
    mov edi, mc_resume_exception_
    mov dword [ebp + 0x10], edi
    popad
    pop es
    pop ds
    pop ebp
    retf

; Save the old DPMI exception handler (0202h), then install ours (0203h).
mc_install_vectors_:
    push ebp
    reg mov, ebp, esp
    pushad
    push ds
    push es
    cld
    call mc_vector_table_
    reg mov, esi, eax
    reg xor, eax, eax
.next:
    lodsb
    reg xor, ebx, ebx
    reg mov, bl, al
    cmp bl, 0xff
    je short .done
    mov ax, 0x202
    int 0x31
    jae short .save
    call mc_report_get_error_
    add si, 6
    jmp short .next
.save:
    mov word [esi], cx
    mov dword [esi + 2], edx
    add si, 6
    mov cx, cs
    mov edx, mc_dpmi_exception_
    mov ax, 0x203
    int 0x31
    jae short .next
    call mc_report_set_error_
    jmp short .next
.done:
    pop es
    pop ds
    popad
    pop ebp
    ret

mc_save_segments_:
    o16 mov word [_mc_saved_ds], ds
    o16 mov word [_mc_saved_ss], ss
    ret

mc_current_stack_:
    reg mov, eax, esp
    sub eax, 4
    ret

; Discard the low frame-pointer tag when requested.
align_frame:
    cmp byte [_mc_align_frames], 0
    je short .done
    and ebx, 0xfffffffe
.done:
    ret

; Pascal argument gives the displacement from the caller frame.
MC_STACK_BOUNDARY:
    reg mov, ebx, ebp
    call align_frame
    mov ebx, dword [ss:ebx]
    call align_frame
    reg mov, eax, ebx
    reg mov, ebx, esp
    add eax, dword [ss:ebx + 4]
    ret 4

fs_stack_base:
    mov eax, dword [fs:4]
    ret

fs_stack_limit:
    mov eax, dword [fs:8]
    ret

; Stack arguments are the frame-tag flag, range size and start address.
; Return 0100h when the first frame at or above start lies in the range.
MC_STACK_OVERLAP:
    push ebp
    reg mov, ebp, esp
    mov ecx, dword [ebp + 0x10]
    reg mov, ebx, ebp
    reg xor, eax, eax
    mov al, byte [ebp + 8]
.next:
    reg or, al, al
    je short .test
    and ebx, 0xfffffffe
.test:
    reg cmp, ebx, ecx
    jge short .upper
    mov ebx, dword [ebx]
    reg or, ebx, ebx
    jne short .next
    jmp short .done
.upper:
    add ecx, dword [ebp + 0xc]
    reg cmp, ecx, ebx
    jle short .done
    inc ah
.done:
    reg xor, al, al
    cwde
    reg mov, esp, ebp
    pop ebp
    ret 0xc

; Mark the danger region with dwords for the high-water scan.
mc_fill_stack_:
    push eax
    push ecx
    push es
    push edi
    mov cx, ss
    o16 mov es, cx
    cld
    mov eax, stack_mark
    mov edi, dword [_mc_stack_danger]
    sub edi, dword [_mc_danger_bytes]
    add edi, 4
    and edi, 0xfffffffc
    reg mov, ecx, esp
    reg sub, ecx, edi
    sub ecx, 0x10
    shr ecx, 2
    rep stosd
    pop edi
    pop es
    pop ecx
    pop eax
    ret

mc_scan_stack_:
    push es
    push edi
    push ecx
    cld
    mov ax, ss
    o16 mov es, ax
    mov eax, stack_mark
    mov edi, dword [_mc_stack_danger]
    sub edi, dword [_mc_danger_bytes]
    add edi, 4
    and edi, 0xfffffffc
    mov ecx, 0xffffffff
    repe scasd
    reg mov, eax, edi
    pop ecx
    pop edi
    pop es
    ret

    db 0                        ; word alignment
mc_post_start_:
    ret
    db 0                        ; word alignment

; Test the /2 and /3 extensions of opcode FF (near and far CALL).
; AH is the ModR/M byte. Return the result in ZF.
mc_call_opcode_:
    and ah, 0x38
    cmp ah, 0x18
    je short .done
    cmp ah, 0x10
.done:
    ret

; Recognize the saved exception return address once.
match_fault:
    push ax
    mov ax, es
    cmp word [_mc_fault_cs], ax
    jne short .done
    cmp dword [_mc_fault_ip], edi
    jne short .done
    mov word [_mc_fault_cs], 0
.done:
    pop ax
    ret

; Check readability and the inclusive limit for CX:EDI. Success sets ZF.
check_selector:
    push edx
    verr cx
    jne short .done
    and ecx, 0xffff
    lsl edx, ecx
    jne short .done
    reg cmp, edi, edx
    ja short .done
    reg sub, dx, dx
.done:
    pop edx
    ret

; Test the opcodes before a possible return address. AL is 0 for an
; unrecognized frame, 1 for a far call and 2 for a near call.
classify_frame:
    reg xor, al, al
    mov edi, dword [ss:ebx + 4]
    call match_fault
    je near .far_call
    cmp byte [edi - 5], 0xe8
    je near .near_call
    cmp byte [edi - 3], 0xff
    jne short .indirect_2
    mov ah, byte [edi - 2]
    call mc_call_opcode_
    je short .near_jump
.indirect_2:
    cmp byte [edi - 2], 0xff
    jne short .indirect_4
    mov ah, byte [edi - 1]
    call mc_call_opcode_
    je short .near_call
.indirect_4:
    cmp byte [edi - 4], 0xff
    jne short .indirect_6
    mov ah, byte [edi - 3]
    call mc_call_opcode_
    je short .near_call
.indirect_6:
    cmp byte [edi - 6], 0xff
    jne short .far_calls
    mov ah, byte [edi - 5]
    call mc_call_opcode_
    je short .near_call
.far_calls:
    call match_fault
    je short .far_call
    cmp byte [edi - 5], 0x9a
    je short .far_call
    cmp byte [edi - 3], 0xe8
    jne short .far_3
    cmp byte [edi - 4], 0xe
    je short .far_call
    cmp byte [edi - 4], 6
    je short .far_call
    jmp short .far_3
    jmp short .far_call       ; retained branch island
.near_jump:
    jmp short .near_call
.far_3:
    cmp byte [edi - 3], 0xff
    jne short .far_4
    mov ah, byte [edi - 2]
    call mc_call_opcode_
    je short .far_call
.far_4:
    cmp byte [edi - 4], 0xff
    jne short .far_2
    mov ah, byte [edi - 3]
    call mc_call_opcode_
    je short .far_call
.far_2:
    cmp byte [edi - 2], 0xff
    jne short .invalid
    mov ah, byte [edi - 1]
    call mc_call_opcode_
    je short .far_call
.invalid:
    jmp short .done
.near_call:
    inc al
.far_call:
    inc al
.done:
    ret

; The frame callback receives 80h at entry, a classification per frame,
; 3 for a broken link and 81h at exit. Preserve the count across calls.
mc_walk_frames_:
    push ebp
    reg mov, ebp, esp
    push es
    o16 mov word [_mc_walk_es], es
    push edi
    push ecx
    push edx
    cmp dword [_mc_walk_callback], 0
    je short .first
    push es
    o16 mov es, word [_mc_walk_es]
    mov eax, 0x80
    push eax
    call dword [_mc_walk_callback]
    add esp, 4
    pop es
.first:
    reg mov, ebx, ebp
    call align_frame
    reg xor, edx, edx
    reg xor, ecx, ecx
    mov cx, cs
    o16 mov es, cx
.next:
    cmp dword [ss:ebx + 4], 0x100
    jbe short .count
    cmp ebx, dword [_mc_initial_sp]
    jae short .count
    inc edx
    call classify_frame
    reg xor, ah, ah
    push ebx
    push edx
    push edi
    push es
    push ecx
    push eax
    o16 mov es, word [_mc_walk_es]
    cmp dword [_mc_walk_callback], 0
    je short .restore
    call dword [_mc_walk_callback]
.restore:
    pop eax
    pop ecx
    pop es
    pop edi
    pop edx
    pop ebx
    reg or, al, al
    je short .failed
    cmp dword [ss:ebx], 1
    jbe short .count
    cmp ebx, dword [ss:ebx]
    jb short .advance
    mov al, 3
    reg xor, ah, ah
    cmp dword [_mc_walk_callback], 0
    je short .failed
    push es
    o16 mov es, word [_mc_walk_es]
    push eax
    call dword [_mc_walk_callback]
    add esp, 4
    pop es
    jmp short .failed
.advance:
    mov ebx, dword [ss:ebx]
    call align_frame
    jmp short .next
.count:
    reg mov, eax, edx
    jmp short .finish
.failed:
    mov eax, 0xffffffff
.finish:
    push eax
    cmp dword [_mc_walk_callback], 0
    je short .done
    mov eax, 0x81
    push es
    o16 mov es, word [_mc_walk_es]
    push eax
    call dword [_mc_walk_callback]
    add esp, 4
    pop es
    pop eax
.done:
    pop edx
    pop ecx
    pop edi
    pop es
    reg mov, esp, ebp
    pop ebp
    ret
