# Reconstructed 2026-11-24 from the Watcom floating-point scale consumer.
.code32
.text
.globl ps_module_start, ps_module_end

# Packed signed exponent followed by its binary64 scale multiplier.
.macro power_of_ten exponent, multiplier
    .word \exponent
    .double \multiplier
.endm

ps_module_start:
__BigPow10Table:
    power_of_ten 216, 1.0e216
    power_of_ten 108, 1.0e108
    power_of_ten  54, 1.0e54
    power_of_ten  27, 1.0e27
    power_of_ten  14, 1.0e14
    power_of_ten   8, 1.0e8
    power_of_ten   4, 1.0e4
    power_of_ten   1, 1.0e1
ps_module_end:
