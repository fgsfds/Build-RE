# Reconstructed 2026-11-24 from the DOS setup filename buffer.
# Declaration comparison with 3D Realms config.c, GPL-2.0-or-later.
# Copyright (C) 1996, 2003 - 3D Realms Entertainment.
# See docs/SETUP-ERRNO-NOTICE.txt and licenses/GPL-2.0.txt.
.equ setup_filename_capacity, 128
.code32
.text
.globl ps_module_start, ps_module_end

ps_module_start:
_setupfilename:
    .asciz "SETUP.CFG"
    .zero setup_filename_capacity - (. - _setupfilename)
ps_module_end:
