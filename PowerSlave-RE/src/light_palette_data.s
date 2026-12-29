# Reconstructed 2026-11-24 from published PCExhumed light.cpp declarations.
# Copyright (C) 2010-2019 EDuke32 developers and contributors.
# Copyright (C) 2019 sirlemonhead, Nuke.YKT.
# GPL version 2; original notice accompanies this source.
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
_GradList:
    .long GRAD_normal_rmp, GRAD_nodim_rmp, GRAD_torch_rmp
    .long GRAD_notorch_rmp, GRAD_brite_rmp, GRAD_redbrite_rmp
    .long GRAD_grnbrite_rmp, GRAD_normal_rmp, GRAD_nodim_rmp
    .long GRAD_torch_rmp, GRAD_notorch_rmp, GRAD_brite_rmp
_rtint:
    .long 0
_gtint:
    .long 0
_btint:
    .long 0
ps_module_end:
