# PowerSlave-RE reconstruction of the protected-mode Watcom stream bank.
# Reconstructed 2026-11-24. See docs/DOS-DGROUP-NOTICE.txt for the original
# notices and licenses/SYBASE-OPEN-WATCOM.txt for the source-family license.
# Open Watcom v2 commit ea9d6d3f47b163555dc12174dd367316c18a168b.
.code32
.text

.globl ps_module_start, ps_module_end

.equ file_read, 1
.equ file_write, 2
.equ file_read_write, file_read | file_write
.equ o_text, 0x0100

# The protected-mode ABI packs these fields into a 26-byte FILE record.
.macro file_record cursor, count, base, flags, handle, capacity, pushback
    .long \cursor
    .long \count
    .long \base
    .long \flags
    .long \handle
    .long \capacity
    .word \pushback
.endm

ps_module_start:
___iob:
stdin_file:
    file_record 0, 0, 0, file_read, 0, 0, 0
stdout_file:
    file_record 0, 0, 0, file_write, 1, 0, 0
stderr_file:
    file_record 0, 0, 0, file_write, 2, 0, 0
stdaux_file:
    file_record 0, 0, 0, file_read_write, 3, 0, 0
stdprn_file:
    file_record 0, 0, 0, file_write, 4, 0, 0
unused_files:
    .rept 15
        file_record 0, 0, 0, 0, 0, 0, 0
    .endr

___tmpfnext:
    .ascii "a"
__fmode:
    .long o_text
_force:
    .long OPEN_STREAMS  # ___OpenStreams in Object 3 BSS.

    .balign 4, 0
ps_module_end:
