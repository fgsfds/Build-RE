# Minimal DWORD fill omitted between archived OMF literal records.
# Reconstructed 2026-11-25; see docs/KEYBOARD-RECORD-ALIGNMENT.md.
# Exact origins and record ends are checked by watcom_data_alignment.py.
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
    .zero ((-CODE_ORG) & 3)
ps_module_end:
