# Minimal WLINK DWORD zero-fill at Watcom debug module contribution boundaries.
# Extents, origins and allowed releases are checked by watcom_data_alignment.py.
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
    .zero ((-CODE_ORG) & 3)
ps_module_end:
