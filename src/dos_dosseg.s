# PowerSlave-RE symbolic restoration, 2026-11-25.
# DOSSEG ordering marker; see docs/DOS-RUNTIME-95-PROVENANCE.md.
# Source-family: Open Watcom bld/clib/startup/a/seg086.asm.
# Portions Copyright (c) 1983-2002 Sybase, Inc. All Rights Reserved.
# License: licenses/SYBASE-OPEN-WATCOM.txt.
.code16
.text
.globl ps_module_start, ps_module_end, __DOSseg__
ps_module_start:
    .zero ((-CODE_ORG) & 1)  # WORD-aligned historical CODE contribution.
__DOSseg__:
    ret
ps_module_end:
