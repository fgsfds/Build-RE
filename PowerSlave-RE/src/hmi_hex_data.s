# Reconstructed 2026-11-24: hexadecimal data declarations and base-16 arithmetic.
# Reference PROFILE.C copyright (c) 1993-95, HMI, Inc. All Rights Reserved.
# Reference SOSDEFS.H Copyright(c) 1993,1994 Human Machine Interfaces, All Rights Reserved.
# The original reference notice and provenance accompany this emitter.
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
_szHexNumbers:
    .long HMI_HEX_DIGITS
_wMultiplier:
    .set hmi_nibble_place, 0
    .rept 8
        .long 1 << (4 * hmi_nibble_place)
        .set hmi_nibble_place, hmi_nibble_place + 1
    .endr
ps_module_end:
